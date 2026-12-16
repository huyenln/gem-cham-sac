-- Việc: mail khi giao việc + mail nhắc 8 giờ sáng (Anna duyệt 16/12/2026).
--
-- Dùng lại đường gửi mail có sẵn: pg_net → Edge Function `notify` →
-- notify_payload() → Gmail. Mail đơn / đặt workshop / lời nhắn giữ nguyên.
--
-- Thứ tự khi lên thật:
--   1. Deploy Edge Function `notify` bản mới (hiểu kind 'task' / 'digest').
--   2. Chạy file này.
--   3. Đặt staff.task_mail cho từng người (câu mẫu ở cuối file, không ghi
--      email vào repo).
--   4. Chạy câu kiểm GRANT-vs-policy trong docs/design.md.
--
-- Mail giao việc: gửi cho người được giao khi tạo việc hoặc đổi người làm.
-- Không gửi khi tự giao cho mình, khi việc đã Xong, khi chỉ sửa chỗ khác.
--
-- Mail nhắc 8:00 (giờ Việt Nam), theo staff.task_mail:
--   own            việc của mình: quá hạn, hạn hôm nay, hạn ngày mai
--   own_unassigned như own + việc chưa giao cho ai
--   all            mọi việc chưa xong của cả nhóm (tài khoản chung)
--   none           không nhận mail nhắc (mail giao việc vẫn nhận)
-- Không có việc nào để báo thì không gửi.

-- 1. Ai nhận mail nhắc kiểu nào -------------------------------------------

alter table public.staff
  add column if not exists task_mail text not null default 'own'
  check (task_mail in ('own', 'own_unassigned', 'all', 'none'));

comment on column public.staff.task_mail is
  'Mail nhắc Việc 8:00: own / own_unassigned / all / none. Đặt bằng SQL.';

-- 2. Nhật ký chống gửi trùng nhận thêm hai loại ---------------------------

alter table public.notify_log drop constraint if exists notify_log_kind_check;
alter table public.notify_log add constraint notify_log_kind_check
  check (kind in ('order', 'booking', 'note', 'task', 'digest'));

-- 3. Mỗi lần giao việc là một sự kiện riêng --------------------------------
-- Giao lại cùng một việc cho cùng một người vẫn phải có mail mới, nên không
-- chống trùng theo id việc mà theo id lần giao.

create table if not exists public.task_mail_events (
  id          uuid primary key default gen_random_uuid(),
  task_id     uuid not null references public.tasks(id) on delete cascade,
  assignee    uuid not null references public.staff(user_id) on delete cascade,
  assigned_by uuid references public.staff(user_id) on delete set null,
  created_at  timestamptz not null default now()
);

comment on table public.task_mail_events is
  'Mỗi lần giao việc (để gửi mail). Chỉ hàm SECURITY DEFINER đọc / ghi.';

-- Không ai ngoài các hàm dưới đây đụng vào bảng này.
alter table public.task_mail_events enable row level security;
revoke all on public.task_mail_events from anon, authenticated;

-- 4. Gọi Edge Function (dùng chung cho mail giao việc và mail nhắc) --------

create or replace function public.notify_post(p_kind text, p_id uuid)
returns void
language plpgsql
security definer
set search_path = ''
as $$
begin
  perform net.http_post(
    url := 'https://dxdovvqsfjeizsoprrfn.supabase.co/functions/v1/notify',
    body := jsonb_build_object('kind', p_kind, 'id', p_id),
    headers := jsonb_build_object('Content-Type', 'application/json',
      'x-notify-secret', (select decrypted_secret from vault.decrypted_secrets
                          where name = 'notify_secret' limit 1)),
    timeout_milliseconds := 10000);
exception when others then
  -- Gửi mail hỏng không bao giờ được làm hỏng việc đang lưu.
  raise warning 'notify_post(%): %', p_kind, sqlerrm;
end $$;

revoke all on function public.notify_post(text, uuid) from public, anon, authenticated;

-- 5. Trigger: giao việc → mail --------------------------------------------

create or replace function public.tasks_notify_assign()
returns trigger
language plpgsql
security definer
set search_path = ''
as $$
declare
  v_actor uuid;
  v_event uuid;
begin
  if new.assignee is null or new.status = 'done' then
    return new;
  end if;
  if tg_op = 'UPDATE' and old.assignee is not distinct from new.assignee then
    return new;
  end if;

  -- Người đang thao tác: tài khoản đăng nhập; Claude ghi bằng SQL thì không
  -- có auth.uid(), lúc tạo việc lấy created_by.
  v_actor := coalesce(auth.uid(), case when tg_op = 'INSERT' then new.created_by end);
  if v_actor is not distinct from new.assignee then
    return new;                       -- tự giao cho mình: không mail
  end if;

  begin
    insert into public.task_mail_events (task_id, assignee, assigned_by)
    values (new.id, new.assignee,
            (select s.user_id from public.staff s where s.user_id = v_actor))
    returning id into v_event;
    perform public.notify_post('task', v_event);
  exception when others then
    raise warning 'tasks_notify_assign: %', sqlerrm;
  end;
  return new;
end $$;

revoke all on function public.tasks_notify_assign() from public, anon, authenticated;

drop trigger if exists tasks_notify_assign on public.tasks;
create trigger tasks_notify_assign
  after insert or update of assignee on public.tasks
  for each row execute function public.tasks_notify_assign();

-- 6. Nội dung mail: thêm hai nhánh vào notify_payload() --------------------
-- Ba nhánh cũ (order / booking / note) giữ nguyên từng chữ.

create or replace function public.notify_payload(p_kind text, p_id uuid)
returns jsonb
language plpgsql
security definer
set search_path = ''
as $function$
declare v jsonb; v_at timestamptz; v_to jsonb;
  v_today date := (now() at time zone 'Asia/Ho_Chi_Minh')::date;
  v_mode text; v_ref uuid;
begin
  if p_kind = 'task' then
    select jsonb_build_object(
             'title', t.title, 'due_on', t.due_on, 'status', t.status, 'grp', t.grp,
             'note', t.note, 'link', t.link,
             'by', (select s.display_name from public.staff s where s.user_id = e.assigned_by)),
           e.created_at,
           (select coalesce(jsonb_agg(u.email), '[]'::jsonb) from auth.users u
             where u.id = e.assignee and u.email is not null)
      into v, v_at, v_to
      from public.task_mail_events e join public.tasks t on t.id = e.task_id
     where e.id = p_id;

    if v is null then return jsonb_build_object('error', 'not_found'); end if;
    if v_at < now() - interval '1 hour' then return jsonb_build_object('old', true); end if;

    insert into public.notify_log (kind, ref) values ('task', p_id) on conflict do nothing;
    if not found then return jsonb_build_object('dup', true); end if;
    return jsonb_build_object('data', v, 'to', v_to);
  end if;

  if p_kind = 'digest' then
    -- p_id = staff.user_id; mỗi người một mail mỗi ngày.
    select s.task_mail, (select coalesce(jsonb_agg(u.email), '[]'::jsonb) from auth.users u
                          where u.id = s.user_id and u.email is not null)
      into v_mode, v_to
      from public.staff s where s.user_id = p_id;

    if v_mode is null then return jsonb_build_object('error', 'not_found'); end if;
    if v_mode = 'none' then return jsonb_build_object('off', true); end if;

    select coalesce(jsonb_agg(jsonb_build_object(
             'title', t.title, 'due_on', t.due_on, 'status', t.status,
             'late', case when t.due_on is not null then v_today - t.due_on end,
             'who', (select s.display_name from public.staff s where s.user_id = t.assignee))
             order by t.due_on nulls last, t.created_at), '[]'::jsonb)
      into v
      from public.tasks t
     where t.status <> 'done'
       and case v_mode
             when 'all' then true
             when 'own' then t.assignee = p_id and t.due_on <= v_today + 1
             when 'own_unassigned' then (t.assignee = p_id or t.assignee is null)
                                        and t.due_on <= v_today + 1
           end;

    if jsonb_array_length(v) = 0 then return jsonb_build_object('empty', true); end if;

    v_ref := md5('digest:' || p_id || ':' || v_today)::uuid;
    insert into public.notify_log (kind, ref) values ('digest', v_ref) on conflict do nothing;
    if not found then return jsonb_build_object('dup', true); end if;

    return jsonb_build_object(
      'data', jsonb_build_object('mode', v_mode, 'today', v_today, 'items', v),
      'to', v_to, 'ref', v_ref);
  end if;

  if p_kind = 'order' then
    select to_jsonb(o) || jsonb_build_object('items', coalesce((
             select jsonb_agg(jsonb_build_object('name', i.name_vi, 'option', i.option_vi,
                                                 'qty', i.qty, 'price', i.price) order by i.name_vi)
             from public.order_items i where i.order_id = o.id), '[]'::jsonb)), o.created_at
      into v, v_at from public.orders o where o.id = p_id;
  elsif p_kind = 'booking' then
    select to_jsonb(b) || jsonb_build_object('starts_at', s.starts_at, 'workshop', w.name_vi), b.created_at
      into v, v_at
      from public.bookings b join public.sessions s on s.id = b.session_id
      left join public.workshop_types w on w.id = s.workshop_type_id
     where b.id = p_id;
  elsif p_kind = 'note' then
    select to_jsonb(n), n.created_at into v, v_at from public.notes n where n.id = p_id;
  else
    return jsonb_build_object('error', 'bad_kind');
  end if;

  if v is null then return jsonb_build_object('error', 'not_found'); end if;
  if v_at < now() - interval '1 hour' then return jsonb_build_object('old', true); end if;

  insert into public.notify_log (kind, ref) values (p_kind, p_id) on conflict do nothing;
  if not found then return jsonb_build_object('dup', true); end if;

  select coalesce(jsonb_agg(u.email), '[]'::jsonb) into v_to
    from public.staff st join auth.users u on u.id = st.user_id where u.email is not null;

  return jsonb_build_object('data', v, 'to', v_to);
end $function$;

revoke all on function public.notify_payload(text, uuid) from public, anon, authenticated;
grant execute on function public.notify_payload(text, uuid) to service_role;

-- 7. 8:00 sáng: mỗi người một lượt gọi ------------------------------------

create or replace function public.tasks_digest_kick()
returns void
language plpgsql
security definer
set search_path = ''
as $$
declare r record;
begin
  -- Sự kiện giao việc cũ không cần giữ.
  delete from public.task_mail_events where created_at < now() - interval '30 days';
  for r in select user_id from public.staff where task_mail <> 'none' loop
    perform public.notify_post('digest', r.user_id);
  end loop;
end $$;

revoke all on function public.tasks_digest_kick() from public, anon, authenticated;

-- 8. Lịch chạy: 01:00 UTC = 8:00 giờ Việt Nam, mọi ngày ---------------------

create extension if not exists pg_cron with schema pg_catalog;
select cron.schedule('gem-task-digest', '0 1 * * *', 'select public.tasks_digest_kick()');

-- 9. Đặt kiểu mail nhắc (chạy riêng, thay <email>; không commit email):
--   update public.staff s set task_mail = 'own_unassigned'
--     from auth.users u where u.id = s.user_id and u.email = '<email của Anna>';
--   update public.staff s set task_mail = 'all'
--     from auth.users u where u.id = s.user_id and u.email = '<email tài khoản chung>';
-- Người còn lại giữ mặc định 'own'.

-- Việc: shared to-do list for Gem's staff (admin.html → tab "Việc").
-- Only staff read and write it (is_staff()); customers never see it.
-- Kept flat on purpose: Claude reads and writes rows here too, by SQL.
--
-- Run once in Supabase → SQL Editor BEFORE merging the admin code.
-- Then run the GRANT-vs-policy check in docs/design.md: it must show no row
-- for tasks.
--
-- status: todo = Chưa làm, doing = Đang làm, waiting = Chờ người khác, done = Xong
-- grp:    event = Sự kiện, product = Sản phẩm, media = Truyền thông,
--         partner = Đối tác, ops = Vận hành (null = chưa chọn nhóm)

create table if not exists public.tasks (
  id          uuid primary key default gen_random_uuid(),
  title       text not null check (char_length(btrim(title)) between 1 and 200),
  assignee    uuid default auth.uid() references public.staff(user_id) on delete set null,
  created_by  uuid default auth.uid() references public.staff(user_id) on delete set null,
  due_on      date,
  status      text not null default 'todo'
              check (status in ('todo', 'doing', 'waiting', 'done')),
  grp         text check (grp in ('event', 'product', 'media', 'partner', 'ops')),
  note        text check (char_length(note) <= 4000),
  link        text check (char_length(link) <= 500 and link ~* '^https?://'),
  done_at     timestamptz,
  created_at  timestamptz not null default now(),
  updated_at  timestamptz not null default now()
);

comment on table public.tasks is 'Việc chung của nhân sự Gem (admin → Việc). status: todo/doing/waiting/done; grp: event/product/media/partner/ops.';

create index if not exists tasks_assignee_idx on public.tasks (assignee, status);

-- updated_at on every change; done_at set when a task becomes "done",
-- cleared when it is reopened.
create or replace function public.tasks_touch()
returns trigger
language plpgsql
set search_path = public
as $$
begin
  new.updated_at := now();
  if new.status = 'done' and (tg_op = 'INSERT' or old.status is distinct from 'done') then
    new.done_at := now();
  elsif new.status <> 'done' then
    new.done_at := null;
  end if;
  return new;
end $$;

drop trigger if exists tasks_touch on public.tasks;
create trigger tasks_touch before insert or update on public.tasks
  for each row execute function public.tasks_touch();

alter table public.tasks enable row level security;

create policy tk_select_staff on public.tasks for select to authenticated using (is_staff());
create policy tk_insert_staff on public.tasks for insert to authenticated with check (is_staff());
create policy tk_update_staff on public.tasks for update to authenticated using (is_staff()) with check (is_staff());
create policy tk_delete_staff on public.tasks for delete to authenticated using (is_staff());

-- RLS filters ROWS, GRANT opens the DOOR: both are needed. Nothing for anon.
grant select, insert, update, delete on public.tasks to authenticated;

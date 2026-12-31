-- Lời chúc ở Quán trà đá (tra-da.html) — 31/12/2026 (Anna).
--
-- Lời bình thường lên thẳng (approved); lời có từ nặng bị trả lại, khách bấm
-- "nhờ Gem xem lại" thì vào hàng chờ (pending) như lời nhắn Studio; có link /
-- số điện thoại thì từ chối. Lọc ở ĐÂY, không dựa vào lọc trên trang.
-- Phân khu: notes.place = 'studio' | 'tra-da'. Studio và quán mỗi nơi chỉ đọc
-- lời của mình; admin duyệt chung ở tab Lời nhắn.
-- post_note() (bảng lời nhắn Studio) giữ nguyên: vẫn chờ duyệt.
-- Mail báo nhân sự: chỉ khi lời đang chờ duyệt (lời lên thẳng không gửi mail,
-- để không ăn vào hạn mức Gmail của mail đơn hàng).
--
-- Từ bị lọc nhầm: sửa hai danh sách trong wish_rude().
-- CHẠY TRƯỚC KHI MERGE. Gỡ: drop function post_wish, wish_rude; tạo lại
-- trigger notes_notify không có WHEN.

alter table public.notes add column if not exists place text not null default 'studio'
  check (place in ('studio', 'tra-da'));

create or replace function public.wish_rude(p text) returns boolean
language sql immutable set search_path to '' as $$
  with x as (select lower(normalize(p, NFC)) as s)
  select exists (
      select 1 from x, regexp_split_to_table(x.s, '[^[:alpha:]]+') as w
      where w = any (array['địt','đjt','đụ','lồn','loz','cặc','buồi','đĩ','đéo','đm','đmm','đcm','đkm','đcmm','dcm',
        'vcl','vkl','vl','clgt','cmm','cmn','cứt','casino','sex','porn','fuck','fucking','shit','bitch','cunt','nigger','faggot']))
    or exists (select 1 from x where
         x.s ~ '(^|[^[:alpha:]])đ[^[:alpha:]]+(c[^[:alpha:]]*)?m([^[:alpha:]]|$)'
      or x.s ~ '(mẹ mày|bố mày|tổ sư|đồ chó|óc chó|thằng chó|con chó cái|chó chết|đồ ngu|khốn nạn|mất dạy|dit me|dit con me|du ma may|cai lon|con cac|cá cược|nổ hũ|lô đề|vay tiền|vay nóng|cộng tác viên)')
$$;

create or replace function public.post_wish(p_body text, p_name text default null, p_appeal boolean default false)
returns jsonb language plpgsql security definer set search_path to '' as $$
declare
  v_text text := btrim(regexp_replace(normalize(coalesce(p_body, ''), NFC), '\s+', ' ', 'g'));
  v_name text := nullif(btrim(regexp_replace(normalize(coalesce(p_name, ''), NFC), '\s+', ' ', 'g')), '');
  v_all text; v_rude boolean;
begin
  if char_length(v_text) < 1 or char_length(v_text) > 230 or char_length(coalesce(v_name, '')) > 40 then
    return jsonb_build_object('ok', false, 'error', 'bad_input');
  end if;
  v_all := lower(v_text || ' ' || coalesce(v_name, ''));
  if v_all ~ '(https?:|www\.|[[:alnum:]-]+\.(com|net|org|vn|xyz|top|shop|info|me|ly|io|site|online)([^[:alnum:]]|$))'
     or v_all ~ '([0-9][ .-]?){9,}' or v_all ~ '(.)\1{9,}' then
    return jsonb_build_object('ok', false, 'error', 'spam');
  end if;
  v_rude := public.wish_rude(v_all);
  if v_rude and not coalesce(p_appeal, false) then
    return jsonb_build_object('ok', false, 'error', 'rude');
  end if;
  if (select count(*) from public.notes where created_at > now() - interval '10 minutes'
        and place = 'tra-da' and status = case when v_rude then 'pending' else 'approved' end)
     >= (case when v_rude then 30 else 120 end) then
    return jsonb_build_object('ok', false, 'error', 'busy');
  end if;
  -- cùng một câu dán đi dán lại: nhận mà không ghi thêm
  if exists (select 1 from public.notes where created_at > now() - interval '1 day'
      and place = 'tra-da' and body = v_text and name is not distinct from v_name) then
    return jsonb_build_object('ok', true, 'live', not v_rude);
  end if;
  insert into public.notes (body, name, status, place)
    values (v_text, v_name, case when v_rude then 'pending' else 'approved' end, 'tra-da');
  return jsonb_build_object('ok', true, 'live', not v_rude);
end $$;

revoke all on function public.wish_rude(text) from public, anon, authenticated;
revoke all on function public.post_wish(text, text, boolean) from public;
grant execute on function public.post_wish(text, text, boolean) to anon, authenticated;

drop trigger if exists notes_notify on public.notes;
create trigger notes_notify after insert on public.notes
  for each row when (new.status = 'pending') execute function public.notify_new('note');

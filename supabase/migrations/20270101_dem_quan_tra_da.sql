-- Bộ đếm Quán trà đá (tra-da.html), 01/01/2027 (Anna).
--
-- Chỉ cộng TỔNG SỐ theo ngày (giờ Hà Nội): mở game, uống hết cốc, trông xong ca,
-- chụp ảnh. Không lưu IP, máy, giờ, mã khách: không có gì để biết ai là ai.
-- Khách chỉ gọi được count_play(); đọc số thì chỉ nhân sự (admin, tab Hôm nay).
-- Gỡ: drop function public.count_play(text); drop table public.game_counts;

create table public.game_counts (
  day date not null,
  event text not null check (event in ('open', 'tea', 'shift', 'photo')),
  n integer not null default 0,
  primary key (day, event)
);
alter table public.game_counts enable row level security;
revoke all on public.game_counts from public, anon, authenticated;
grant select on public.game_counts to authenticated;
create policy gc_select_staff on public.game_counts for select to authenticated using (public.is_staff());

create function public.count_play(p_event text) returns void
language plpgsql security definer set search_path to '' as $$
begin
  if p_event is null or p_event not in ('open', 'tea', 'shift', 'photo') then return; end if;
  insert into public.game_counts as g (day, event, n)
    values ((now() at time zone 'Asia/Ho_Chi_Minh')::date, p_event, 1)
    on conflict (day, event) do update set n = g.n + 1;
end $$;
revoke all on function public.count_play(text) from public;
grant execute on function public.count_play(text) to anon, authenticated;

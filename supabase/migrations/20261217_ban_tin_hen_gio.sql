-- Bản tin: hẹn giờ lên web, để bài Bản tin lên cùng lúc với bài Facebook / Instagram / Threads
-- đăng qua Buffer (Anna chọn cách B, 17/12/2026).
--
-- publish_at  giờ bài được hiện cho khách; trống = hiện ngay khi is_published bật.
-- sns_ref     mã bài trên Buffer (một bài web có thể đi kèm vài bài SNS), để đối chiếu về sau.
--
-- CHẠY TRƯỚC KHI MERGE PR: js/gem-db.js mới lọc theo publish_at, cột chưa có thì trang Bản tin lỗi.
-- Web cũ vẫn chạy với bảng mới (chỉ thêm cột, cột mới có mặc định).
--
-- Quyền: posts cấp quyền theo cả bảng (anon SELECT; authenticated SELECT / INSERT / UPDATE / DELETE),
-- nên cột mới không cần GRANT thêm. Có đổi policy po_read_public: khách chỉ thấy bài đã bật đăng
-- VÀ đã tới giờ. Nhân sự vẫn thấy mọi bài qua po_write_staff (ALL, is_staff()).
-- Sau khi chạy: chạy lại câu kiểm tra GRANT ↔ policy trong docs/design.md, kết quả không đổi.

alter table public.posts
  add column if not exists publish_at timestamptz,
  add column if not exists sns_ref    text[] not null default '{}';

drop policy if exists po_read_public on public.posts;
create policy po_read_public on public.posts
  for select to anon, authenticated
  using (is_published and (publish_at is null or publish_at <= now()));

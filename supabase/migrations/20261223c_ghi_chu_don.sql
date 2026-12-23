-- Ghi chú của Gem trên từng đơn — 23/12/2026 (Anna).
--
-- orders.staff_note: nhân sự ghi trong admin -> Đơn hàng, khách không thấy
-- (khác orders.note là lời khách gửi). Không thêm GRANT: authenticated đã có
-- SELECT / UPDATE trên cả bảng orders, RLS or_staff_all chỉ cho nhân sự; anon
-- không có quyền đọc bảng.
--
-- CHẠY TRƯỚC KHI MERGE.

alter table public.orders
  add column if not exists staff_note text check (staff_note is null or char_length(staff_note) <= 1000);

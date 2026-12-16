-- Admin › Đơn hàng: phân biệt đã nhận trả trước 30% / một phần / đủ tiền (Anna 16/12/2026).
-- Trước đây payment_status chỉ có unpaid / paid / refunded: bấm "Đã nhận trả trước" với hàng đặt
-- riêng là lưu thành paid luôn, mất dấu phần còn lại.
--
-- amount_paid   tổng tiền đã nhận tới giờ (nhân sự ghi, ghi đè, không cộng dồn)
-- agreed_total  giá chốt với khách (đơn có món "Liên hệ", kit theo yêu cầu); trống = dùng subtotal
-- paid_at       lần ghi tiền gần nhất
-- payment_status thêm 'partial' = đã nhận một phần (trả trước 30% hoặc số khác)
--
-- Chỉ thêm cột + nới ràng buộc: web cũ vẫn chạy (nó chỉ ghi unpaid / paid).
-- Quyền: authenticated có SELECT / UPDATE cả bảng, RLS or_staff_all (is_staff()) phủ cột mới.

alter table public.orders
  add column if not exists amount_paid  integer not null default 0 check (amount_paid >= 0),
  add column if not exists agreed_total integer check (agreed_total is null or agreed_total >= 0),
  add column if not exists paid_at      timestamptz;

alter table public.orders drop constraint if exists orders_payment_status_check;
alter table public.orders add constraint orders_payment_status_check
  check (payment_status = any (array['unpaid', 'partial', 'paid', 'refunded']));

-- Đơn đã đánh dấu paid từ trước (16/12/2026: không có đơn nào) coi như đã nhận đủ.
update public.orders
   set amount_paid = coalesce(agreed_total, subtotal)
 where payment_status = 'paid' and amount_paid = 0;

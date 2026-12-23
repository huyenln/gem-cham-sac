-- Gói quà khi đặt hàng — 23/12/2026 (Anna).
--
-- Hai cách gói là hai món trong products, danh mục 'goi-qua': không có lưới thẻ
-- trên trang Sản phẩm và không lên kệ Studio. Màn đặt hàng (js/basket.js) thêm
-- món được chọn vào p_items, nên create_order() cộng tiền và ghi dòng trong đơn
-- như mọi món khác. Giá sửa / ẩn trong admin -> Sản phẩm -> Gói quà.
-- Chỉ dữ liệu: không bảng, không cột, không GRANT. Chạy lại không sinh dòng thừa.

insert into public.products (sku, category, name_vi, name_en, price, sprite, in_stock, is_published, sort_order)
select v.sku, 'goi-qua', v.name_vi, v.name_en, v.price, 'gift', true, true, v.sort_order
  from (values ('goi-qua-giay', 'Gói quà bằng giấy gói quà', 'Gift wrap, wrapping paper', 20000, 900),
               ('goi-qua-vai',  'Gói quà bằng vải',          'Gift wrap, fabric',         50000, 910))
       as v(sku, name_vi, name_en, price, sort_order)
 where not exists (select 1 from public.products p where p.sku = v.sku);

-- Kit Giáng Sinh thành thẻ riêng — 16/12/2026 (Anna).
--
-- Mục Kit có 3 thẻ: kit thường (kit-kinusaiga, 9 Mẫu), kit theo yêu cầu
-- (kit-kinusaiga-theo-yeu-cau), kit Giáng Sinh (kit-kinusaiga-giang-sinh, 5 Mẫu).
-- Lý do (Anna): hết mùa chỉ cần ẩn / xoá thẻ Giáng Sinh; dịp lễ khác thêm thẻ riêng.
--
-- 1. kit-kinusaiga: bỏ 5 Mẫu Giáng Sinh khỏi options + gallery (đã thêm ở
--    20261216_kit_kinusaiga_giang_sinh.sql), mô tả về lại "9 mẫu tranh, độ khó từ 1 đến 5 sao".
--    Giữ giá 280.000đ, ghi chú (tên dụng cụ mới), còn / hết.
-- 2. kit-kinusaiga-giang-sinh: thẻ mới, 280.000đ, sort_order 30 (sau kit theo yêu cầu),
--    ghi chú chép từ kit thường. Ảnh thẻ: images/products/kit-kinusaiga-giang-sinh-thumb.jpg.
--
-- CHẠY SAU KHI MERGE (ảnh thẻ phải có trên web trước). Chỉ dữ liệu: không bảng,
-- không GRANT, không policy. Chạy lại không sinh dòng thừa.

update public.products p
   set options = jsonb_set(p.options, '{choices}',
         (select coalesce(jsonb_agg(c order by o), '[]'::jsonb)
            from jsonb_array_elements(p.options->'choices') with ordinality as e(c, o)
           where c->>'key' not in ('ong-gia-noel','meo-noel','cay-thong-noel','vit-noel','xe-tai-giang-sinh'))),
       gallery = array(select g from unnest(p.gallery) with ordinality as u(g, o)
                        where g not like 'images/products/kit-kinusaiga-%noel.jpg'
                          and g <> 'images/products/kit-kinusaiga-xe-tai-giang-sinh.jpg'
                        order by o),
       desc_vi = '9 mẫu tranh, độ khó từ 1 đến 5 sao',
       desc_en = '9 designs, difficulty from 1 to 5 stars',
       updated_at = now()
 where p.sku = 'kit-kinusaiga';

insert into public.products
  (sku, category, name_vi, name_en, desc_vi, desc_en, price, image, gallery,
   in_stock, is_published, sort_order, options, notes_vi, notes_en)
select 'kit-kinusaiga-giang-sinh', 'kit',
       'Kit DIY Kinusaiga Giáng Sinh', 'Christmas DIY Kinusaiga kit',
       '5 mẫu tranh Giáng Sinh', '5 Christmas designs',
       280000,
       'images/products/kit-kinusaiga-giang-sinh-thumb.jpg',
       array['images/products/kit-kinusaiga-ong-gia-noel.jpg',
             'images/products/kit-kinusaiga-meo-noel.jpg',
             'images/products/kit-kinusaiga-cay-thong-noel.jpg',
             'images/products/kit-kinusaiga-vit-noel.jpg',
             'images/products/kit-kinusaiga-xe-tai-giang-sinh.jpg'],
       true, true, 30,
       '{"label_vi": "Mẫu tranh", "label_en": "Design", "choices": [
          {"key": "ong-gia-noel", "vi": "Ông già Noel", "en": "Santa Claus", "image": "images/products/kit-kinusaiga-ong-gia-noel.jpg"},
          {"key": "meo-noel", "vi": "Mèo Noel", "en": "Christmas cat", "image": "images/products/kit-kinusaiga-meo-noel.jpg"},
          {"key": "cay-thong-noel", "vi": "Cây thông Noel", "en": "Christmas tree", "image": "images/products/kit-kinusaiga-cay-thong-noel.jpg"},
          {"key": "vit-noel", "vi": "Vịt Noel", "en": "Christmas duck", "image": "images/products/kit-kinusaiga-vit-noel.jpg"},
          {"key": "xe-tai-giang-sinh", "vi": "Xe tải Giáng Sinh", "en": "Christmas truck", "image": "images/products/kit-kinusaiga-xe-tai-giang-sinh.jpg"}
        ]}'::jsonb,
       k.notes_vi, k.notes_en
  from public.products k
 where k.sku = 'kit-kinusaiga'
   and not exists (select 1 from public.products where sku = 'kit-kinusaiga-giang-sinh');

-- Kiểm:
-- select sku, price, sort_order, jsonb_array_length(options->'choices'), array_length(gallery,1), desc_vi
--   from public.products where category = 'kit' order by sort_order;

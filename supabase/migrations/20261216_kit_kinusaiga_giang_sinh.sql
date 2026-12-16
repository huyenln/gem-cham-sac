-- Kit DIY Kinusaiga: 5 mẫu Giáng Sinh, đồng giá 280.000đ — 16/12/2026 (Anna).
--
-- 1. Thêm 5 Mẫu Giáng Sinh lên ĐẦU danh sách (ông già Noel, mèo Noel, cây thông Noel,
--    vịt Noel, xe tải Giáng Sinh), chưa có độ khó (`level`): nhân sự điền sau ở
--    admin → Sản phẩm → Sửa → "Độ khó (sao)". 9 Mẫu cũ giữ nguyên, kể cả còn / hết.
-- 2. Ảnh Mẫu + 5 ảnh đầu `gallery` = poster gộp (ảnh mở hộp có ghi tên món + hộp kit +
--    thành phẩm; xe tải chưa có thành phẩm). Poster có in giá 280.000đ.
-- 3. Giá cả thẻ 250.000đ → 280.000đ.
-- 4. Ghi chú: "dụng cụ thùa khuyết" → "dụng cụ nhét vải", "kéo cắt vải" → "kéo cắt"
--    (theo poster; EN "seam ripper" → "fabric-tucking tool", "thread snips" → "snips").
--
-- CHẠY SAU KHI MERGE: ảnh images/products/kit-kinusaiga-{ong-gia-noel,meo-noel,
-- cay-thong-noel,vit-noel,xe-tai-giang-sinh}.jpg phải có trên web trước.
-- Chỉ sửa dữ liệu một dòng `products`: không bảng, không GRANT, không policy.
-- Chạy lại không thêm Mẫu trùng (kiểm key 'ong-gia-noel').

update public.products
   set options = jsonb_set(options, '{choices}',
         '[
           {"key": "ong-gia-noel", "vi": "Ông già Noel", "en": "Santa Claus", "image": "images/products/kit-kinusaiga-ong-gia-noel.jpg"},
           {"key": "meo-noel", "vi": "Mèo Noel", "en": "Christmas cat", "image": "images/products/kit-kinusaiga-meo-noel.jpg"},
           {"key": "cay-thong-noel", "vi": "Cây thông Noel", "en": "Christmas tree", "image": "images/products/kit-kinusaiga-cay-thong-noel.jpg"},
           {"key": "vit-noel", "vi": "Vịt Noel", "en": "Christmas duck", "image": "images/products/kit-kinusaiga-vit-noel.jpg"},
           {"key": "xe-tai-giang-sinh", "vi": "Xe tải Giáng Sinh", "en": "Christmas truck", "image": "images/products/kit-kinusaiga-xe-tai-giang-sinh.jpg"}
         ]'::jsonb || (options->'choices')),
       gallery = array[
         'images/products/kit-kinusaiga-ong-gia-noel.jpg',
         'images/products/kit-kinusaiga-meo-noel.jpg',
         'images/products/kit-kinusaiga-cay-thong-noel.jpg',
         'images/products/kit-kinusaiga-vit-noel.jpg',
         'images/products/kit-kinusaiga-xe-tai-giang-sinh.jpg'
       ] || gallery,
       price = 280000,
       desc_vi = '14 mẫu tranh, có 5 mẫu Giáng Sinh',
       desc_en = '14 designs, including 5 for Christmas',
       notes_vi = replace(replace(notes_vi, 'dụng cụ thùa khuyết', 'dụng cụ nhét vải'), 'kéo cắt vải', 'kéo cắt'),
       notes_en = replace(replace(notes_en, 'a seam ripper', 'a fabric-tucking tool'), 'thread snips', 'snips'),
       updated_at = now()
 where sku = 'kit-kinusaiga'
   and not exists (select 1 from jsonb_array_elements(options->'choices') c where c->>'key' = 'ong-gia-noel');

-- Kiểm: 14 Mẫu, giá 280000, ghi chú đã đổi tên dụng cụ.
-- select price, jsonb_array_length(options->'choices'), gallery[1:5], notes_vi from public.products where sku = 'kit-kinusaiga';

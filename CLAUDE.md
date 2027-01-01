# Gem Chạm Sắc — Website Project

## Project at a glance

Static website cho cửa hàng **Gem Chạm Sắc** — pop-up store sustainability/handmade upcycling tại Hà Nội. Live tại `https://gemchamsac.com` (host on GitHub Pages, repo `huyenln/gem-cham-sac`).

**Tagline:** Chạm Xanh · Gửi Sắc
**Stack:** HTML + CSS + tiny vanilla JS. KHÔNG framework, KHÔNG build step.
**Ngôn ngữ:** Song ngữ — Tiếng Việt (mặc định) / English, chuyển bằng nút `VI · EN` trên header (xem `js/i18n.js`).
**Hosting:** GitHub Pages, deploy on push to `main`.

---

## Architecture

```
/
├── index.html                Trang chủ
├── cau-chuyen.html           Câu chuyện (mission/vision/values/commitments)
├── mo-hinh.html              Mô hình (process + roadmap 4 seasons)
├── doi-tac.html              Đối tác (logo đối tác + các gói hợp tác) — trang con thứ 3 của "Về Gem"
├── san-pham.html             Sản phẩm (4 categories + dịch vụ đặc biệt)
├── ghe-tham.html             Ghé thăm (địa chỉ + map + email signup)
├── season-02.html            Câu chuyện Season 02 (A Space To Stay + link FB reel)
├── chinh-sach.html           Chính sách mua hàng & bảo mật (giá, đặt hàng, thanh toán, nhận hàng, khiếu nại, thông tin cá nhân): link ở footer mọi trang + các form; luật yêu cầu, xem docs/design.md → "Pháp lý"
├── workshop.html             Đặt lịch workshop (đọc từ Supabase)
├── ban-tin.html              Bản tin — bài viết đọc từ Supabase
├── admin.html                Trang quản trị cho Anna + nhân viên (noindex, không có link từ nav); tab Kho vải
├── studio.html               Gem Studio 2D — công bố 14/11/2026: có trên menu + khối ở trang chủ; tranh vẫn là bản tạm từ ChatGPT (chữ KHÔNG ghi "vẽ tay")
├── 404.html                  Fallback page (Udon lạc đường)
├── CNAME                     gemchamsac.com (cho GitHub Pages custom domain)
├── css/style.css             Single CSS file, design tokens ở đầu
├── css/admin.css             Chỉ dùng cho admin.html
├── css/studio.css            Chỉ dùng cho studio.html
├── js/main.js                Mobile menu toggle, product TOC scroll, Udon popup
├── js/intro.js               Màn chào thêu tay ở index.html (12/2026): khung thêu, mã QR thêu chữ thập rồi kim khâu lại logo Gem, logo bay vào header. Chỉ chạy khi `?src=qr` (mã QR thêu tay trỏ tới `https://gemchamsac.com/?src=qr`, một lần mỗi tab; khách khác không thấy, Anna 16/12/2026); `?intro=qr` / `?intro=1` để xem lại; tắt khi giảm chuyển động. Script nhỏ trong `<head>` của index.html quyết định trước khi trang hiện. Nét logo là đường tâm lấy từ `gem_logo_master.png`, mã QR (`https://gemchamsac.com/?src=qr`, mức M, 29×29) lưu sẵn trong file. Chữ trên màn chào hiện cả tiếng Việt và tiếng Anh cùng lúc (khách quét QR có thể là người nước ngoài), chữ nằm ngay trong `js/intro.js`, không ở `STRINGS`
├── js/thread.js              Trang chủ (12/2026): một đường chỉ chạy khâu nối các mục dưới hero (`<div class="thread-run" data-thread>`): chui vào từng thẻ ở mép trên, ra ở mép dưới, mục không có thẻ thì đi ở lề phải; cuộn tới đâu hiện tới đó, nút chỉ ở chỗ vào thẻ, kim dẫn đầu. Chỉ trang trí (aria-hidden), không chữ; giảm chuyển động thì hiện cả đường, không kim. Thêm / bớt mục thì chỉ cần đặt `<section>` trong khối đó. Trang Câu chuyện, Mô hình (16/12/2026): `data-thread` ghi danh sách thẻ; đường chỉ đi ở lề phải, luồn vào mép phải các thẻ ở cột phải rồi ra ở gần đáy thẻ, không cắt ngang chữ. Các trang con khác (Sản phẩm, Chính sách, Ghé thăm, Workshop, Đối tác, Season 02, Bản tin) chỉ có đường may ngắn dưới h1: `<span class="hero-seam" aria-hidden="true">`, CSS thuần ở cuối `style.css`, may một lần khi mở trang, không kim. Studio 2D, admin, 404 không có
├── js/i18n.js                Song ngữ VI/EN: engine + STRINGS dictionary (data-i18n)
├── js/gallery.js             Carousel/lightbox ảnh sản phẩm (data-gallery, bắt click cả thẻ tạo sau) + bảng chi tiết kiểu Shopee cho món có lựa chọn (mùi / cỡ / mẫu), ký gửi hoặc ghi chú
├── js/catalog.js             san-pham.html: thẻ sản phẩm theo database (món mới tự có thẻ, đúng danh mục + thứ tự; nhãn "Ký gửi · …")
├── js/img-tools.js           Thu nhỏ ảnh (1280px WebP + thumb 600px) và "Xoá nền trắng" ngay trong trình duyệt
├── js/mailerlite.js          Email subscribe handler (fetch no-cors → inline success)
├── js/studio-teaser.js       Trang chủ: video xem trước Studio 2D (dọc / ngang theo màn hình, VI / EN), chạy khi thấy, dừng khi cuộn qua, nút tạm dừng
├── js/gem-db.js              Client Supabase tự viết bằng fetch (KHÔNG dùng supabase-js)
├── js/basket.js              Giỏ hàng + đặt đơn + chọn cách trả tiền
├── js/workshop.js            Danh sách buổi, form giữ chỗ, .ics
├── js/admin.js               Trang quản trị: Hôm nay / Việc / Đơn hàng / Đặt lịch / Sản phẩm
├── js/order-msg.js           Tin xác nhận đơn (admin → Đơn hàng): mẫu chữ gốc + ghép với đơn; mẫu sửa được lưu ở settings 'order_messages'
├── js/ban-tin.js             Danh sách bài + đọc bài (?bai=<slug>)
├── js/vietqr.js              Sinh mã VietQR ngay trong trình duyệt (EMVCo + QR encoder)
├── js/studio.js              Studio 2D: mặt tiền + cảnh trong, nhân vật + phụ kiện đeo thử, điểm bấm, bàn thiết kế, bảng lời nhắn; mua qua window.GemBasket (món có lựa chọn / ký gửi: bảng chi tiết ảnh thật + ô chọn); đàn tranh Việt Nam 16 / 19 dây cho món "Khu vực" / Khung bấm → "Chơi đàn tranh" (Web Audio, không file âm thanh; vùng nhấn bên trái nhạn ra Fa / Si, dây Bắc / Nam / Đảo, tông, tên Đô Rê Mi / Hò Xự Xang, bàn phím máy tính); thanh dưới ngoài phố có nút cho các điểm ngoài phố; hướng dẫn lần đầu (vuốt / cửa / trong studio, localStorage gem-guide), nhãn mép màn hình, nút "?"; chuông cửa + lời chào khi vào
├── js/patch.js               Bàn thiết kế (v2): món + kiểu ghép + tông + họa tiết + chất vải + hình vẽ + ghi chú → mã thiết kế, vẽ SVG (dùng chung với giỏ, tủ)
├── js/collection.js         Tủ sưu tầm: thiết kế đã lưu + món đã mua (localStorage gem-tu, rpc claim_collection)
├── js/phanloai.js           Trò "Phân loại rác" theo 6 poster Tagom (5 màn mở lần lượt: dụng cụ → 10 món → 60 giây → dọn bàn tiệc → tiệc chưa tàn; mang đi đâu); studio.js chỉ tải khi mở
├── js/racroi.js             "Bất ngờ ngoài phố": rác rơi ngoài phố, nhặt → thông điệp có nguồn, không kịp → Udon kéo lại; Sổ thông điệp trong Tủ sưu tầm (studio.js tải khi cần)
├── js/studio-layout.js        Định dạng + kiểm tra bố cục studio (dùng chung studio.html / admin.html)
├── js/wear.js                 Góc thử đồ: điểm tay / gáy từng khung nhân vật, cách đeo (products.wear), túi tự thiết kế (dùng chung studio.html / admin.html)
├── js/studio-editor.js        Tab "Lắp studio" trong admin (chỉ owner): kéo, đổi cỡ, xoay asset — cả trong studio lẫn ngoài cửa
├── supabase/functions/notify/ Edge Function báo mail cho nhân sự (đơn / workshop / lời nhắn; Việc: mail giao việc + nhắc 8:00 theo staff.task_mail) — xem docs/design.md
├── supabase/migrations/      SQL chạy tay trong Supabase SQL Editor (khi Claude không có quyền ghi)
├── tools/studio-assets.py    Chạy tay khi có tranh mới: ghép dải studio, tách nền nhân vật → images/studio/
├── tools/clean-white.py      Xoá phần giấy trắng còn sót trong asset đã tách nền
├── tools/design-assets.py    Chạy tay khi có tranh bàn thiết kế mới: cắt vải, khuôn mảnh, rổ, món → images/studio/vai/
├── tools/bag-assets.py       Chạy tay khi có tranh túi mới: dáng túi (tranh của Gem + dáng vẽ đứng thẳng), phần quai/lót/đáy → images/studio/vai/mon-*; `--pencil` cho tranh vẽ chì nền trong (ChatGPT, 10/2026)
├── tools/check-studio.py     Kiểm tra studio + trình lắp bằng Playwright (Supabase giả lập)
├── tools/studio-preview.py   Chạy tay khi cảnh ngoài phố đổi: chụp ảnh chia sẻ link (og-studio.jpg)
├── tools/studio-trailer.py   Chạy tay khi studio đổi (tranh, bố cục phát hành, kệ): quay video xem trước cho trang chủ → video/studio-2d-*, bản mạng xã hội ở tools/out/ (không commit)
├── tools/kv-swatches.py      Chạy tay khi làm lại ảnh các tấm vải nhập sẵn (ảnh gốc trên Drive) → images/studio/vai-that/
├── tools/rac-assets.py       Chạy tay khi có tranh Phân loại rác mới (ChatGPT) / poster Tagom → images/studio/rac/, tagom/
├── tools/wear-cuts.py        Tách túi từng Mẫu ra khỏi poster sản phẩm → images/studio/wear/<sku>-<mẫu>.webp (Góc thử đồ)
├── images/
│   ├── logo/                 Logo Gem variants
│   ├── mascot/               6 pose Udon (PNG transparent)
│   ├── products/             Product photos (full + thumb; -2/-3… cho ảnh thêm góc)
│   ├── studio/vai-that/      Ảnh 320px các tấm vải thật nhập sẵn (Kho vải); tấm mới thêm trong admin nằm ở gem-media
│   ├── studio/rac/, tagom/   Tranh trò Phân loại rác (ChatGPT + vài tranh いらすとや, có ghi nguồn) + 6 poster Tagom (dùng nguyên, Tagom cho phép 23/10/2026)
│   ├── space/                Ảnh studio + sự kiện (WebP, từ Portfolio 2026)
│   ├── workshop/             Ảnh workshop / Chạm Mùa (WebP)
│   └── partners/             Logo đối tác (mo-hinh.html)
├── video/                    Video hướng dẫn kit Kinusaiga (bản nén cho web; bản gốc 1080p không vào repo) + 4 video xem trước Studio 2D (studio-2d-{doc,ngang}-{vi,en}.mp4)
├── docs/
│   ├── design.md             Nguồn sự thật: quyết định, sprint, cấu hình, bảo mật
│   └── prompts.md            Ghi chú prompt
└── README.md                 Deploy guide cho Anna
```

**Backend (từ Sprint 3):** Supabase (project `dxdovvqsfjeizsoprrfn`, Singapore,
Postgres 17). Bảng: `products`, `orders`, `order_items`, `sessions`, `bookings`,
`workshop_types`, `staff`, `settings`, `posts`, `notes` (bảng lời nhắn Studio),
`tasks` (Việc chung của nhân sự, chỉ nhân sự đọc / ghi, 15/12/2026), `fabrics` (Kho vải: ai cũng đọc, nhân sự ghi) + `fabric_private` (chỗ để vải, chỉ nhân sự), `products.wear` (Góc thử đồ, cột GRANT riêng), `studio_layout` (bố cục studio, chỉ owner ghi), `studio_assets` (thư viện ảnh của trình lắp, chỉ owner), `studio_info` (loại + câu chuyện + lời thoại theo ảnh; khách đọc, owner ghi — SQL ở `supabase/migrations/20261006_studio_info.sql`). Kho ảnh: Storage bucket
`gem-media` (đọc công khai, tải lên chỉ nhân sự). Chi tiết ở `docs/design.md`.

> ⚠️ **Hai luật bảo mật, đọc trước khi đụng vào database:**
>
> 1. **KHÔNG BAO GIỜ** đưa `service_role` key vào repo hay vào trang web — key
>    đó bỏ qua toàn bộ RLS. Publishable key thì công khai được, nó vốn nằm
>    trong JavaScript của trang.
> 2. Bảng mới trong `public` **không có sẵn quyền** select/insert/update/delete
>    cho `anon` lẫn `authenticated` (default privileges của project đặt kiểu
>    "cấm trước"). **Policy RLS lọc DÒNG, GRANT mở CỬA — thiếu cái nào cũng
>    không vào được.** Đã dính lỗi này **ba lần**. Và khi kiểm tra thì phải kiểm
>    **cả ba vai** (khách, đăng nhập nhưng không phải nhân sự, nhân sự): chỉ
>    kiểm vai `anon` thì "thiếu GRANT" trông y hệt "bảo mật đang hoạt động".
>    Sau mỗi migration, chạy **câu kiểm GRANT-vs-policy** trong `docs/design.md`
>    (mục "Lưu loại workshop báo permission denied") — nó bắt đúng lỗi này
>    trong một lượt.
> 3. **KHÔNG đưa chữ người dùng nhập vào `innerHTML`.** Nội dung bài Bản tin,
>    tên khách, ghi chú đơn — tất cả đều là chữ người khác gõ. Dùng
>    `textContent`, hoặc `esc()` có sẵn trong từng file JS.
> 4. **Form nào thu thông tin khách** (đơn hàng, giữ chỗ, bản tin, lời nhắn…) phải có một dòng nói
>    thông tin dùng để làm gì, kèm link `chinh-sach.html`. Đổi cách làm (cách trả tiền, giao hàng,
>    dịch vụ lưu dữ liệu, thêm chỗ thu thông tin) thì sửa `chinh-sach.html` và ngày ở `policy.updated`
>    cùng lúc: trang đó phải nói đúng việc web đang làm. Căn cứ: `docs/design.md` → "Pháp lý".

**Naming conventions:**
- Files: lowercase kebab-case (`cau-chuyen.html`, `vai-vun-tui-deo-cheo.jpg`)
- Product image categories: `vai-vun-`, `vpp-`, `2hand-`, `gom-`, `tr-` (trang trí), `ky-gui-` (hàng ký gửi, WebP)
- Thumbnails: `<name>-thumb.jpg` (600x600 square crop)
- Full images: `<name>.jpg` (max 1600px long side, quality 85)

---

## Brand identity (đã LOCK, không thay đổi)

Quick reference:

- **Colors** (CSS variables ở đầu `css/style.css`):
  - `--sage-deep: #87965A` (primary)
  - `--sage-light: #C3C3A5`
  - `--paper-cream: #F0E1D2` (background)
  - `--kraft: #B89968` (accent)
  - `--ink-dark: #3D4A2E` (text dark)
- **Fonts:**
  - Heading: Nunito 700-800
  - Body: Be Vietnam Pro 400-500
  - Handwriting: Dancing Script (đã chốt — migration từ Caveat đã hoàn tất)
- **Voice tone:**
  - Xưng "chúng mình" (KHÔNG "chúng tôi")
- Chữ cho khách KHÔNG nhắc người riêng ("em gái mình", tên nhân sự…): trung tính, gọi là "Gem" / "Gem Chạm Sắc Studio" (Anna 14/10/2026)
  - Câu ngắn, line break theo nhịp đọc
  - Vintage handmade slow living — KHÔNG kawaii pop, KHÔNG corporate
  - KHÔNG slogan rỗng, KHÔNG superlatives ("tốt nhất", "số 1")
- **Mascot Udon:**
  - Chó tam thể marker-style đen đậm
  - 6 pose có sẵn: `udon_sit_stare`, `udon_sit_happy`, `udon_lying_smile`, `udon_lying_flat`, `udon_standing`, `udon_portrait`
  - Dùng tiết chế ở section thân thiện (hero, email signup, 404, empty state). KHÔNG dùng ở section serious.

---

## Decisions đã chốt (ĐỪNG hỏi lại)

**Scope & content:**
- Menu 7 mục: Trang chủ, "Về Gem" (Câu chuyện / Mô hình / Đối tác), Sản phẩm, **Studio 2D** (`studio.html`, từ 11/2026), Workshop, Bản tin, Ghé thăm. Bảy mục không vừa một hàng dưới 1100px nên ở 960–1099px mục "Trang chủ" ẩn đi (`.nav-home`, logo vẫn về trang chủ). Trang phụ: `season-02.html` (không nằm trong nav), `chinh-sach.html` (không nằm trong nav: link ở footer mọi trang, ở form đặt hàng / giữ chỗ / bản tin và bảng "?" của Studio), `admin.html` (nhân sự). Không tạo thêm trang mới trừ khi user yêu cầu rõ.
- **Có hiện giá** (quyết định D3 trong `docs/design.md`, đảo lại "không hiện giá" cũ). Giá đọc từ bảng `products`; món chưa có giá ghi "Liên hệ".
- Email signup: **Mailerlite đã tích hợp** (account `2380127`, form `41774242`). `js/mailerlite.js` submit bằng `fetch` mode `no-cors` rồi hiện success inline (`.ml-success`) — KHÔNG load script Mailerlite, KHÔNG redirect. Form ở `index.html`, `ghe-tham.html` và `ban-tin.html`. `action` phải là `…/forms/188507892064716532/subscribe` (mã dài) kèm hai ô ẩn `ml-submit`, `anticsrf`: `…/forms/41774242/subscribe` trả 404, mà `no-cors` không thấy lỗi nên trang vẫn báo thành công (lỗi ở `ban-tin.html`, sửa 12/11/2026).
- **Có giỏ hàng + đặt đơn** (`js/basket.js`): trả khi nhận (COD) hoặc chuyển khoản VietQR (D14). Cách nhận hàng: giao tận nơi hoặc đặt trước, tự đến lấy (`p_pickup`). Giao tận nơi từ 250.000đ phải chuyển khoản trước, tự đến lấy thì không; hàng đặt riêng và workshop Thứ Bảy, Chủ Nhật trả trước 30% (Gem nhắn Zalo); chuyển khoản xong khách gửi ảnh qua Zalo, nhân sự vẫn kiểm tiền về trong app ngân hàng. Chi tiết: `docs/design.md` → "Thanh toán: tự đến lấy, ngưỡng 250.000đ". KHÔNG có cổng thẻ, KHÔNG có tài khoản khách — đăng nhập chỉ dành cho nhân sự (`admin.html`). Khách xem lại món đã mua qua "Tủ sưu tầm" bằng mã đơn + SĐT.
- Chuyển khoản QR (11/2026): mã QR kèm số tiền **chỉ hiện khi giá đã chốt**. Giỏ có món khoảng giá hoặc "Liên hệ" thì màn cảm ơn chỉ có mã đơn + câu hẹn; nhân sự nhắn tổng tiền kèm mã QR sau (đơn vẫn lưu `payment_method = 'qr'`). Form đặt hàng: số điện thoại 9–15 chữ số, địa chỉ bắt buộc trừ khi tự đến lấy, lỗi hiện dưới từng ô. Chi tiết: `docs/design.md` → "Studio: công bố" → Đợt hai.

- **Workshop: đặt bằng tin nhắn là lối chính** (Anna 14/11/2026): khách đặt lúc nào cũng được, chỉ cần nhắn trước; hướng dẫn bằng tiếng Việt hoặc tiếng Anh. Khung "Đặt lịch" đầu `workshop.html` + nút "Đặt lịch" trên mọi thẻ (`?loai=<slug>#dat-mon`); lịch cố định + form giữ chỗ chỉ hiện khi có buổi. **Studio không nhận thẻ** (tiền mặt / chuyển khoản): chữ "không nhận thẻ" nằm ở nhiều chỗ, danh sách ở `docs/design.md` → §14 "Máy POS".

**Products (7 categories):**
0. Kit DIY Kinusaiga (`kit`, 13/11/2026): khối `#kit-kinusaiga` đầu `san-pham.html` = giới thiệu + video hướng dẫn (`video/kit-kinusaiga-huong-dan.mp4`, bản nén 720×1280) + "Trong bộ kit" + khối `#kit-tips` (23/12/2026: video "7749 tips", bấm từng tip để nhảy đoạn, mốc giây ở `data-seek`) + thẻ `kit-kinusaiga` (280.000đ từ 16/12/2026) có 9 Mẫu xếp từ dễ đến khó, mỗi Mẫu có độ khó 1–5 sao, bước nửa sao (`choices[].level`; admin có ô độ khó, thiếu ô đó thì lần lưu đầu xoá hết sao) + thẻ `kit-kinusaiga-theo-yeu-cau` (giá trống = "Liên hệ", "Từ 300.000đ" ở mô tả, trả trước 30% — viết "trả trước", không viết "cọc"; 18/11/2026, xem `docs/design.md` → "Kit Kinusaiga: 9 mẫu") + **thẻ theo mùa / dịp lễ riêng**, hiện có `kit-kinusaiga-giang-sinh` (5 Mẫu Giáng Sinh, 280.000đ, sort 30; ảnh Mẫu là poster gộp có in giá). Hết mùa thì ẩn / xoá thẻ đó trong admin, dịp khác thêm thẻ mới cùng danh mục `kit` (xem `docs/design.md` → "Kit Kinusaiga: 5 mẫu Giáng Sinh"). Video nằm ngoài `.category-block` để không bị ẩn cùng thẻ; không có nút tải (18/11, `controlslist="nodownload"` + `data-no-save`). **Mã QR trên tờ hướng dẫn trỏ tới `https://gemchamsac.com/san-pham.html#kit-kinusaiga` — đừng đổi id này.** Xốp EPS là "tái sử dụng", không viết "tái chế".
1. Phụ kiện vải vụn (14 sản phẩm — tên thương hiệu in sẵn trên ảnh: Origami Pouch, Oxford Shirt, Reimagine the Denim, Bloom Charm, Túi bút kẹp sổ, Thảm/Gối Chắp Sắc, Lót Cốc, Túi đeo chéo, Bookmark, Ví & thẻ vải ghép, Bìa sổ, Dây đeo cổ tay, Dây buộc tóc). Túi tái chế (13/10/2026): Túi đi chơi (6 mẫu), Túi đi chợ (2 mẫu), Túi đựng laptop — mỗi túi một chiếc, là một "Mẫu" trong thẻ, bán thì bấm Hết
2. Văn phòng phẩm bền vững (Sổ kraft spiral)
3. Quần áo 2hand (1 card → gallery 23 ảnh, mỗi ảnh tự ghi tên món)
4. Gốm sứ Nhật (1 card → gallery)
5. Set quà tặng (gift sets: Quà tốt nghiệp… — Bloom Charm + thiệp hoa + bookmark/scrunchie)
6. Hàng ký gửi (`ky-gui`, D22–D23): nến Tiny's Herbal (hũ 120g 13 mùi, cupcake, macaron), tất Re.socks, sổ khâu tay Tiệm sổ Cún Con. Mỗi thẻ có nhãn "Ký gửi · <nơi gửi>" (cột `consignor`). Món nhiều mùi / cỡ / mẫu = một thẻ + lựa chọn (cột `options`), ghi chú ở cột `notes_vi/en` — đều sửa trong admin. KHÔNG hiện số tồn, chỉ còn / hết từng lựa chọn.

Ảnh sản phẩm mới là full-size (1080px+), KHÔNG kèm `-thumb`. Thumbnail card 600×600 được tạo bằng Pillow (center-crop). `.heic` (vd `gom-2`) KHÔNG hiển thị trên browser — convert sang `.jpg` trước khi dùng.

**Thứ tự trên `san-pham.html`** (Anna 14/10/2026; Kit thêm 13/11/2026): Kit DIY Kinusaiga → Phụ kiện vải vụn → Hàng ký gửi → Set quà → Quần áo 2hand → Dịch vụ đặc biệt. **Văn phòng phẩm và Gốm sứ Nhật tạm ẩn**: khối `#van-phong-pham` / `#gom-su-nhat` có `hidden data-off` (catalog.js giữ ẩn), không có trong danh mục; mở lại thì bỏ hai thuộc tính đó và thêm lại mục danh mục.

**Loại trừ:**
- Generic pens (bút bi nhập), sticky notes, tiger cartoon bookmarks — **KHÔNG đăng lên web** dù có bán tại cửa hàng. Lý do: clash với brand vintage/sustainable.

**Season hiện tại:**
- **Season 02 — A Space To Stay** (đang diễn ra). Studio dài hạn, Open Studio 09:00–19:00 hàng ngày.
- Địa điểm hiện tại: Tầng 3, Trung tâm Văn hóa - Thông tin và Thể thao Phường Hai Bà Trưng, 114 Lê Gia Đỉnh, Hà Nội. (Season 01 pop-up ở Nguyễn Văn Huyên đã kết thúc.)
- Season 02 được kiến tạo bởi: Gem Chạm Sắc × Cool Vietnam × Âm Nhạc Vân Long. Trang `season-02.html` link tới FB reel `https://web.facebook.com/reel/1935073537146672`.
- "CLB Nghệ Uyển" (tên trong Portfolio) chỉ là tên hợp tác — **không** dùng làm tên không gian trên web.
- **Chạm Mùa** — chuỗi workshop cuối tuần 25/09 – 27/12/2026 (`workshop.html`, khoá `cm.*` trong `js/workshop.js`). Hết mùa thì gỡ — xem `docs/design.md` → "Portfolio 2026 + Chạm Mùa". Trải nghiệm âm nhạc / trang phục của Vân Long chỉ nhắc, không ghi giá. Ưu đãi "chia sẻ trải nghiệm" chỉ tính bài trên mạng xã hội, **không ghi Google Maps** (Google cấm đổi quà lấy đánh giá).
- Roadmap ở `mo-hinh.html`: card `.active` = Season đang diễn ra, card `.done` = season đã qua (badge "✓ đã qua"). Card Season 02 là `<a>` link sang `season-02.html`.
- 4 seasons total: 01 Pop-up, 02 A Space To Stay, 03 Circular Creative Community, 04 Social Enterprise & Learning Space.
- Địa chỉ/giờ mở cửa là chữ dịch trong `js/i18n.js` (`footer.address`, `home.season_addr`, `visit.addr_value`, `visit.hours_value`, `s2.*`…) — sửa ở đó, nhớ cập nhật cả fallback HTML + link Google Maps trong các trang.

**Tech:**
- Deploy: push lên `main` → GitHub Pages auto-deploy ~30s.
- HTTPS đã enforce qua Let's Encrypt.
- KHÔNG add npm/build tools. KHÔNG convert sang React/Vue/Next.
- KHÔNG move CSS sang Tailwind. Plain CSS với CSS variables là intentional.
- KHÔNG dùng JavaScript framework. Vanilla JS (mỗi tính năng một file trong `js/`, xem Architecture).
- `admin.html` và `studio.html` gắn `?v=YYYYMMDD` sau CSS/JS để điện thoại không giữ bản cũ — đổi số khi sửa các file đó.

**Đa ngôn ngữ (VI/EN):**
- Engine: `js/i18n.js` — toàn bộ chữ dịch được nằm trong object `STRINGS` (key → `{ vi, en }`). Mặc định `vi`, lưu lựa chọn ở `localStorage['gem-lang']`, áp dụng across pages.
- Trong HTML, đánh dấu chữ cần dịch bằng attribute:
  - `data-i18n="key"` → set `textContent`
  - `data-i18n-html="key"` → set `innerHTML` (dùng khi có `<br>`/`<em>`/`<strong>`)
  - `data-i18n-attr="placeholder:key|alt:key2"` → set attribute (placeholder, alt, aria-label, title…)
- Thêm/sửa chữ: cập nhật `STRINGS` trong `js/i18n.js` + gắn `data-i18n` trên element. Nhớ nhúng `<script src="js/i18n.js" defer></script>` trong `<head>` mỗi trang.
- Brand giữ nguyên, KHÔNG dịch: "Gem Chạm Sắc", "Chạm Xanh · Gửi Sắc", tên season (Pop-up Experience Store…).
- Script dựng chữ mới rồi cần dịch lại thì gọi `GemI18n.refresh()`, **KHÔNG** `setLang(getLang())`: setLang lưu "vi" như thể khách đã chọn, và thanh "Prefer English?" (nằm trong header) không hiện lại nữa (lỗi sửa 14/11/2026).
- Giá: bản Việt "39.000đ", bản Anh "39,000₫" (`money()` trong `workshop.js` / `basket.js`, `priceRange()` trong `patch.js`).

**Carousel ảnh sản phẩm:**
- Engine: `js/gallery.js` (chỉ nhúng ở `san-pham.html`). Mỗi `.product-card` có `data-gallery="base1,base2,…"` (tên file gốc trong `images/products/`, KHÔNG kèm path/đuôi) sẽ click mở được lightbox carousel.
- Thêm ảnh cho 1 sản phẩm: thả file theo convention (`<name>-2.jpg`, `<name>-3.jpg`…) vào `images/products/` rồi nối tên base vào `data-gallery` của card đó.
- Modal có sẵn câu CTA "Mời các bạn qua cửa hàng xem & mua nhé!" (key `products.modal_cta`).
- Món có lựa chọn / ký gửi / ghi chú: cùng modal mở thành bảng chi tiết (giá, ô lựa chọn, "Thêm vào giỏ", Ghi chú). Dữ liệu lấy qua `GemBasket.info()`; thêm vào giỏ qua `GemBasket.add(sku, el, null, null, key)`.

**Mạng xã hội (links chính thức):**
- Facebook: `web.facebook.com/gemchamsac`
- Instagram: `instagram.com/gemchamsac_studio`
- Threads: `threads.com/@gemchamsac_studio`
- YouTube: `youtube.com/channel/UCupMv7SO3-XLMTfST1RufHw`
- Footer (icon) trên 5 trang chính + danh sách text ở `ghe-tham.html`.
- Email: `gemchamsac@gmail.com` (footer + `ghe-tham.html`). TikTok: chưa có link.
- Nhắn tin (14/11/2026): hàng "Nhắn cho Gem" (`.msg-links`) ở footer, cuối menu điện thoại, `ghe-tham.html`: Zalo · Messenger (`m.me/gemchamsac`) · Instagram (`ig.me/m/gemchamsac_studio`, mở thẳng khung nhắn) · Threads. Bản tiếng Anh Instagram lên đầu, Zalo xuống cuối (CSS `html[lang="en"]`): khách nước ngoài nhắn qua Instagram, Messenger, Threads, email. Kênh của trang Workshop ở `CHANNELS` (`js/workshop.js`), của giỏ ở `CONFIG` (`js/basket.js`).
- Không đưa tiểu sử / liên hệ riêng của founder lên web.

---

## Code conventions

**HTML:**
- Vietnamese trong content, English trong code comments
- Semantic tags (`<section>`, `<article>`, `<nav>`, `<header>`, `<footer>`)
- Class names kebab-case: `.product-card`, `.season-banner`
- ARIA labels cho buttons/forms
- `loading="lazy"` cho ảnh không nằm trong viewport đầu tiên

**CSS:**
- 1 file `css/style.css`, organized với section comments (`/* HERO */`, `/* FOOTER */`)
- Design tokens ở `:root` đầu file
- Mobile-first: base styles cho mobile, `@media (min-width: 768px)` cho desktop
- KHÔNG inline style trong HTML trừ khi 1-time edge case
- KHÔNG `!important` trừ khi override third-party (Mailerlite embed)

**Tone of voice trong copy:**
- Đúng: "Để chúng mình báo bạn khi có workshop mới."
- Sai: "Chúng tôi sẽ thông báo các sự kiện đặc biệt đến quý khách."
- Đúng: "Mỗi sản phẩm độc bản — không cái nào giống cái nào."
- Sai: "Sản phẩm cao cấp số 1 thị trường."

---

## Anti-patterns (ĐỪNG LÀM)

1. ❌ **KHÔNG add framework/build step.** Project intentionally simple.
2. ❌ **KHÔNG add cookies/tracking/analytics** trừ khi user yêu cầu rõ. Privacy-first.
3. ❌ **KHÔNG inline images dạng base64.** Dùng file paths.
4. ❌ **KHÔNG dùng emoji trong UI** trừ khi user yêu cầu. Brand minimalist.
5. ❌ **KHÔNG over-animate.** Subtle fade/slide OK, parallax/scroll-jack KHÔNG OK.
6. ❌ **KHÔNG generate placeholder Lorem Ipsum.** Nếu thiếu content thật, hỏi user.
7. ❌ **KHÔNG đổi color palette / fonts** trừ khi task yêu cầu rõ.
8. ❌ **KHÔNG xóa CNAME file.** GitHub Pages cần để serve custom domain.

---

## Workflow recommended

Khi nhận task:
1. Đọc `docs/` (nếu có) xem task có chi tiết không
2. Nếu task không rõ, ask user clarification trước khi code
3. **Đọc file liên quan trước khi edit** (đừng đoán)
4. Edit → preview local bằng `python3 -m http.server 8000` → test trên browser
5. Commit message dạng `<scope>: <action>` (vd: `style: replace Caveat with Dancing Script`)
6. Push → đợi 30s → verify trên `gemchamsac.com`

Local dev server:
```bash
cd ~/path/to/gem-cham-sac
python3 -m http.server 8000
# Mở http://localhost:8000
```

---

## Self-verification workflow

For any change affecting visual output (CSS, HTML layout, components),
verify BEFORE committing by taking screenshots locally. This reduces
back-and-forth with the user significantly.

### Required setup (should already be done)

```bash
pip install playwright --break-system-packages
playwright install chromium
```

### Standard verification script

For visual changes, create and run /tmp/verify.py:

```python
import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch()

        # Standard viewports to test
        viewports = [
            ('mobile', 375, 844),
            ('tablet', 768, 1024),
            ('desktop', 1440, 900),
            ('desktop_wide', 1920, 1080),
        ]

        # Pages to test (change based on what you edited)
        urls = [
            'http://localhost:8000/san-pham.html',
            # Add more pages affected by your change
        ]

        for url in urls:
            page_name = url.split('/')[-1].replace('.html', '')
            for vp_name, w, h in viewports:
                context = await browser.new_context(
                    viewport={'width': w, 'height': h},
                    device_scale_factor=1,
                    is_mobile=(w < 768)
                )
                page = await context.new_page()
                await page.goto(url, wait_until='networkidle')
                await page.wait_for_timeout(800)

                filepath = f'/tmp/verify_{page_name}_{vp_name}.png'
                await page.screenshot(path=filepath, full_page=False)
                print(f"  {filepath}")
                await context.close()

        await browser.close()

asyncio.run(main())
```

### Workflow

1. Start local server in background:
   bash command: `cd /path/to/project && python3 -m http.server 8000 &`

2. Make code changes

3. Run /tmp/verify.py

4. Read each screenshot file with the `view` tool to inspect visually

5. If issues found, fix them — repeat from step 3

6. Only commit after screenshots match intent

7. Kill background server when done: `pkill -f "http.server"`

### When user reports a visual bug

If user shares a screenshot of a bug:

1. First read user's screenshot to understand the issue visually
2. Reproduce the bug by running verify.py on the relevant page
3. Compare your screenshot with user's screenshot — should match
4. Fix the issue
5. Re-run verify.py to confirm fix
6. Only then report back to user with new screenshot proof

### Don't ask user to re-test until self-verified

If you've fixed a bug, do NOT push and say "please test". Instead:
- Run verify.py first
- Compare before/after screenshots yourself
- Say "I've verified at viewports X, Y, Z — here's the result" with
  screenshot evidence
- Then push and let user confirm

This is the most important part. Self-verification means you've done
the testing before bothering the user.

---

## Active tasks

**Đã xong — Sprint 1 → 6, tất cả đã lên `main`:**
- ✅ Font tiếng Việt, Mailerlite, footer/social, TOC, carousel, song ngữ VI/EN
- ✅ Ảnh thật + giá thật (11/16 từ catalog, 5 món "Liên hệ")
- ✅ "Về Gem" thành mục cha (Câu chuyện + Mô hình + Đối tác là trang con; menu mở khi rê chuột)
- ✅ Supabase: đặt lịch workshop, sản phẩm, đơn hàng, thanh toán COD + QR, Bản tin
- ✅ Trang quản trị: Hôm nay / Đơn hàng / Đặt lịch / Sản phẩm / Bản tin
- ✅ UX đợt 2: bỏ lặp, căn trái đoạn dài, badge Season thành dải, vùng bấm 44px, lazy-load

**Gem Studio 2D (`studio.html`, công bố 14/11/2026 — trên menu, có khối ở trang chủ ngay dưới hero (18/11) với video xem trước quay từ studio thật (`tools/studio-trailer.py`, xem lại cả bốn video trước khi commit), ghi rõ là mô phỏng studio thật):** mặt tiền → vào studio, 4
nhân vật, phụ kiện đeo thử, bàn thiết kế, tủ sưu tầm, bảng lời nhắn; owner lắp
bố cục ở tab "Lắp studio". Chi tiết + cách đưa tranh mới vào: `docs/design.md`.
Kiểm tra nhanh sau khi sửa: `python3 tools/check-studio.py`.
Công bố (Anna 12/11/2026, chi tiết: `docs/design.md` → "Studio: công bố"):
- Tranh vẫn là bản tạm, chưa có ngày thay: chữ cho khách không ghi "vẽ tay", không gắn nhãn "bản thử"; đã bỏ `noindex`.
- Ảnh khi chia sẻ link: thẻ `og:*` trong `studio.html`, ảnh `images/studio/og-studio.jpg` (URL tuyệt đối). **Không thêm `og:url` / `rel=canonical`**: Facebook sẽ dẫn về địa chỉ đó và làm rơi `?d=` (thiết kế được chia sẻ) lẫn `?src=`. Cảnh ngoài phố đổi thì chạy `tools/studio-preview.py`, **mở ảnh xem ở kích thước thật**, đổi số sau `og-studio.jpg?v=` trong `studio.html` (địa chỉ mới thì Facebook / Zalo mới lấy ảnh mới), rồi bấm "Scrape again" ở Facebook Sharing Debugger. Công cụ chạy trình duyệt `vi-VN` và dừng nếu có gì đè lên cảnh (ảnh đầu tiên từng dính thanh "This site is also available in English").
- `?src=` trong link (`studio.html?src=fb`, `?src=qr`…): `js/basket.js` giữ trong `sessionStorage gem-src`, đơn đặt trong lượt ghé đó ghi `[nguồn: fb]` vào ghi chú. Không đếm gì khác.
- Lần tải đầu (`html.st-boot`): Udon + "Đang mở cửa studio…", thanh nút / "?" / giỏ ẩn cho tới khi bố cục về.
- Khu chỉ có tên tiếng Việt (Lắp studio) thì bản tiếng Anh dùng tên có sẵn của khu đó (`enName` trong `js/studio.js`); muốn tên riêng thì điền "Tên tiếng Anh".

**Quán trà đá (`tra-da.html`, 31/12/2026, Anna):** trò chơi một trang riêng, dùng tranh Studio + người vải vụn (`images/studio/trada/`).
- Pha trà (ấm trà, ấm nước, đá; không đá = trà nóng, mỗi ca 2 khách gọi nóng), trông quán 6 khách, phí 3 lần bà về mắng, khách tranh luận (`chat` trong `T`; Udon không chốt câu), ảnh kỷ niệm ghép trên máy khách.
- Giờ Hà Nội (`hour()`): 12-13h bà ngủ trưa, 22-6h đóng cửa, `EVE` = đêm mở xuyên, `NY` = ngày bà chúc năm mới. Thử: `#trua`, `#dem`, `#mo`, `#tet`.
- Nhạc: bản thu thật trong `audio/`, tới 6:00 01/01/2027 là "Auld Lang Syne" (U.S. Navy Band, phạm vi công cộng), sau đó "Carefree" (Kevin MacLeod, CC BY 4.0: **phải giữ dòng ghi nguồn ở cuối menu**). Không dùng nhạc AI (Anna 31/12). Nghe thử: `#tet`, `#mai`.
- Lưu ảnh: iPhone mở bảng chia sẻ, Android tải thẳng; trong Facebook / Zalo / Threads thì nút "Mở trình duyệt để lưu ảnh" (`webLink()` → `?anh=`, dựng lại ảnh ở trình duyệt; ảnh riêng của khách không gửi đi nên phải chọn lại).
- Giao thừa (`fwDraw()`, canvas `#fw`): 23:59 đếm ngược, 0:00 pháo hoa đường chỉ khâu + "2027", tới 6:00 ai vào cũng được xem một lượt. Mọi thứ vẽ theo giây tính từ 0 giờ (`MID`, `FEND`); năm sau đổi hai mốc này và chữ 2027. Thử: `#demnguoc`, `#tet`.
- Chữ cho khách gọi là "không gian mô phỏng" / "quán", không gọi là trò chơi / game (Anna 01/01/2027).
- Thông báo lúc vào (`#nt`, 01/01/2027, Anna): không gian mô phỏng, miễn phí, không mua bán, đừng bấm link lạ; mỗi lượt ghé hiện một lần, xem lại ở menu → "Về quán này". Menu ☰ có link của Gem nên chữ ghi "Link của Gem chỉ nằm trong menu", không ghi "không gắn link".
- Bộ đếm (01/01/2027, Anna yêu cầu): `tally()` → rpc `count_play` → bảng `game_counts` (tổng theo ngày: open / tea / shift / photo, không thông tin khách), xem ở admin → Hôm nay. Không đếm khi có hash thử, trình duyệt tự động, tên miền khác. Đã ghi trong `chinh-sach.html` (`policy.data_w6`): đếm thêm gì thì sửa ở đó.
- Mỗi ca 1 khách hỏi bà đi đâu (`where()`): đáp đúng lời bà dặn lúc đi (`gone`) hay sai thì khách nói khác nhau, không phạt.
- Uống từ 2 cốc trở lên thì có nút "ngồi nghe buôn chuyện" (`listen()` / `story()`): chuyện trong `chat` tự chạy nối nhau tới khi khách thôi.
- Mẹo và dữ kiện trong `chat` / `tip`: **chỉ thêm khi đã tra nguồn** (Anna 31/12). Đã tra: COP32 (UNFCCC), Net Zero 2050 (COP26), vỏ hộp sữa (Tetra Pak), khóa kéo, giày ẩm, bã trà. Mẹo xỏ kim đã bỏ (Anna 31/12).
- Ghế mây `vn-41`: đã thử ghế nhựa đỏ cắt từ tranh kinusaiga, Anna bỏ vì không hợp không gian (31/12).
- Chất Việt (01/01/2027, Anna chọn): khách nói thành ngữ (chỉ dùng câu quen, chắc nghĩa); khách đầu ca mở hàng (`mo` / `moy`), pha đúng thì trả 5 nghìn; có đổ phí thì cuối ca bà nói "phí của giời, mười đời chẳng có" (`phi`). Ca trọn vẹn (đủ 6 khách, không phí, không ai chê hay tự pha) thì bà tặng đĩa kẹo lạc bằng lời, không có hình (`e2`), và ảnh kỷ niệm thành "Chứng nhận trông quán tốt" có dấu "Bà khen" (`c6`-`c9`, `top` trong `draw()`).
- Rót quá ít (< 45%): khách trêu "ai cắt rốn cho mà keo thế" rồi tự rót, trả đủ 3 nghìn (`ron`, Anna 01/01/2027).
- Cốc vơi (45-70%) hoặc quá ít trà thì khách vẫn lấy, chê và trả 1 nghìn (`thin`, Anna 01/01/2027). Quá đậm, sai đá thì khách vẫn bắt pha lại.
- Không pha / pha dở / pha sai 2 lần thì khách tự pha (`takeOver()`), không ai trách, bà cảm ơn. Mỗi ca 1 khách quên trả tiền (`shift.forget`): gọi Udon, hoặc khách sau gửi hộ. Không có khách quỵt (Anna 31/12).
- Lời chúc: `post_wish()` lọc ở database, lời thường lên thẳng, từ nặng thì khách nhờ xem lại → admin → Lời nhắn (`notes.place = 'tra-da'`). Sửa từ lọc nhầm: `wish_rude()` + `RUDE` trong trang. Migration `20261231_loi_chuc_tra_da.sql` **đã chạy 31/12**.

**Studio — làm tiếp (ghi 10/2026, xem chi tiết ở `docs/design.md`):**
- ✅ Udon giáo viên ở Bàn thiết kế (xong 10/2026): `udon/ud-gv-1..4`, `ui/udgv-bang`.
  Thêm câu / dáng: `teach()` trong `js/studio.js`.
- 🎨 Bàn thiết kế "chơi" đợt 1 (10/2026): toàn màn hình, tâm trạng, rổ vải, May xong,
  thẻ chia sẻ 9:16, vải + rổ + món + Udon may bằng tranh (`tools/design-assets.py`).
  Chi tiết: `docs/design.md` → "Bàn thiết kế — chơi". Đợt 2: Mảnh hiếm (vải thật).
- 👕 Đợt 2 đồ mặc (áo) — chỉ làm nếu khách dùng nút "Đeo thử"; cần vẽ lại khung.
- 🧵 **Kho vải** (14/10/2026): rổ vải ở Bàn thiết kế = vải thật trong bảng `fabrics`
  (66 tấm nhập sẵn + 57 tấm "Phòng lớn, sau cửa treo đồ" 22/10, `20261022_kho_vai_sau_cua.sql`
  chạy sau khi merge; nhân sự thêm / Còn-Hết / chỗ để ở admin → Kho vải). Mã thiết kế: khoá
  `r<id>`. Kho vải cho khách (nút "Kho vải" ở rổ, hoặc Khu vực act `khovai`): chọn tối đa 8 tấm →
  "Ghép thử". Làm tiếp: (3) chỉnh họa tiết từng ô (khung = hình ô). Chi tiết: `docs/design.md` → "Kho vải".
- 🛍️ Ảnh cắt nền sản phẩm: giờ làm trong admin → Sản phẩm → Sửa → "Ảnh cắt nền"
  (nút "Xoá nền trắng", hoặc "Chọn từ thư viện" lấy ảnh đã tải ở Lắp studio). Tab
  "Sản phẩm thật" của trình lắp có mọi món (chưa cắt nền thì ảnh chụp trong khung);
  "Sửa thư viện" → chạm món = "Thay ảnh trên kệ" (ảnh thư viện / tải lên, món trên kệ đổi theo, giữ sku).
  `CUTOUT`/`THUMB`/`SHELVES` trong `js/studio.js` chỉ còn là
  bản dự phòng khi database chưa trả lời.
- 👜 Túi / cỡ / tuỳ chọn / giá thiết kế (14–15/10, **đã merge** #65): tab Túi + Túi laptop. Tab Túi còn
  3 dáng (tote, quai nơ, khoá kéo); tam giác + buộc vai tắt (Anna 20/10, `off: 1`). Năm túi vẽ lại bằng chì
  cho có khối (`bag-assets.py --pencil`). Tuỳ chọn túi:
  chần bông / túi trong / khoá kéo / nút bấm, cỡ riêng → báo giá, giá thiết kế tính cả ở database
  (`design_price`). Ba migration `20261015_kho_vai_photo.sql` → `20261015b_design_pricing.sql` →
  `20261015c_ke_ve_lai_xoay_vai.sql` **đã chạy 14/10** (#66 merge cùng ngày), câu kiểm GRANT-vs-policy
  và 3 vai đã kiểm. Con số giá là ước lượng — owner chỉnh ở admin → Sản phẩm → Giá thiết kế. Chi tiết:
  `docs/design.md` → "Bàn thiết kế — túi, cỡ, tuỳ chọn, giá".
- 📱 Studio trên điện thoại (14/10, Anna thử máy thật): xoay ngang không còn bị cắt; ảnh trong cảnh
  tải theo chỗ đang nhìn; bàn thiết kế điện thoại một cột cố định (rổ ngay dưới món, bỏ rổ neo);
  vải thả lên ô hiện ngay; cổ áo Oxford cắt theo nét vẽ; nếp gấp Origami hiện trên vải tối.
  Chi tiết: `docs/design.md` → "Studio trên điện thoại thật (14/10/2026)".
- 🧭 Bàn thiết kế 22/10 (Anna thử điện thoại): thẻ hướng dẫn 1-2-3 lần đầu + nút "?"; Màu riêng
  là bảng trượt từ đáy (không đẩy rổ xa món); kéo vải tới mép thì bàn tự cuộn; dây đeo một dây,
  ghép ngang / dọc + **thêu chỉ giữa dây / quai túi** (9 mẫu trên máy Janome, `e<mẫu><chỉ>`, chỉ
  chọn, không vẽ lên hình; migration `20261022b_day_deo_theu.sql` chạy **trước** khi merge);
  Bloom khoanh theo nét vẽ, 1 / 2 bông là tranh riêng (`mon-bloom1/2`, `ART.bloom.lays`); túi quai nơ
  cả quai một vải; Origami nền + 6 cánh (cánh khác nền / xen kẽ / mỗi cánh một vải), bỏ "Ghép
  theo nét vẽ". Chi tiết: `docs/design.md` → "Bàn thiết kế — hướng dẫn, Màu riêng, dây đeo, Bloom,
  quai nơ, Origami". Một vải thì không tính phí kiểu ghép; ghép theo nét vẽ hơn 6
  đường thì Gem báo giá (23/10, migration `20261023_mot_vai_net_bao_gia.sql` chạy **trước** khi
  merge); dây túi Oxford gắn sau cổ áo; Oxford "Thân ô vuông": mảng dưới cổ áo cùng vải thân hai bên.
- 👜 Góc thử đồ từ database (25/10, `20261025_thu_do.sql` chạy **trước** khi merge): món đeo thử = `products.wear`
  (admin → Sản phẩm → Sửa → "Đeo thử": cách đeo, cỡ, kéo trên hình); xem trước = nhân vật khách chọn; món có Mẫu thử
  từng mẫu (ảnh cắt nền của mẫu, `choices[].cut`); túi tự thiết kế thử được khi đã mua. Ảnh thật (Ảnh cắt nền) trước,
  tranh vẽ chỉ khi chưa có. Chi tiết: `docs/design.md` → "Góc thử đồ từ database".
- 🎨 Màu cơ bản + tâm trạng theo vải thật (25/10): 27 màu cơ bản (`GemPatch.BASIC`, khoá `c0<hex>`, chất vải
  Gem tư vấn) ở Kho vải, rổ và Màu riêng; mỗi tâm trạng = 5 màu cơ bản + 3 tấm in thật theo `id`; chip
  "Tâm trạng ngẫu nhiên" bốc lần lượt 5 bộ thêm (`MOOD_POOL`: Đêm nhung, Kem sữa, Kẹo ngọt, Nhiệt đới, Hoàng hôn).
  Không cần migration. Chi tiết: `docs/design.md` → "Bàn thiết kế — Màu cơ bản, tâm trạng theo vải thật".
  Gợi ý (tâm trạng / Ngẫu nhiên / Xáo mảnh) chỉ đặt **2–3 vải** (nền trơn + 1 hoa văn + màu phụ), xếp theo
  khuôn (`suggest` / `plan`, 3 công thức mỗi bộ ở `combos`); rổ vẫn 8 vải (Anna 25/10). Chi tiết: `docs/design.md` →
  "Bàn thiết kế — gợi ý chỉ 2–3 vải".
- ♻️ Phân loại rác cùng GemxTagom (23/10, tên đổi 24/10): poster Tagom treo tường (Lắp studio → nhóm "Poster Tagom", tự
  thành Khu vực `phanloai`) → màn 1 cái chai (chạm thẳng vào nắp / tem / thân chai) + 3 món bằng 3 dụng cụ
  (làm sạch / làm xẹp / gấp, hình trước → sau; gói snack làm sạch vụn rồi mới gấp; túi khí, snack kéo thử giãn), không giờ;
  sửa soạn theo poster Tagom ở mọi màn (màn 2–3 hiện sẵn đã sửa soạn; bàn tiệc: chai bóp bẹp, đồ đựng thức ăn bẩn
  ngẫu nhiên ~1/2 phải làm sạch), chạm nilon = bóp thử ở mọi màn; màn 2 phân loại 10 món vào 6 bao Tagom + ô Rác thường (hộp, cốc khó
  nhận ra có kí hiệu số theo poster Tagom; nilon bóp thử ("SỘT SOẠT!" kiểu truyện tranh / "~ ~ ~") và kéo
  thử bằng tay nắm; xốp, CD vào nhựa 6-7; đồ ăn thừa vào Rác thường), màn 3 thử thách 60 giây, màn 4 dọn
  bàn sau tiệc (90 giây, sao), màn 5 tiệc chưa tàn (món đặt thêm, mỗi món có giờ riêng, không kịp thì vào
  thùng rác, 5 món là thùng đầy ắp); màn mở lần lượt (`gem-pl.lv`); tranh đồ ăn thừa / chai bơm / xô / túi
  rác là của いらすとや (ghi nguồn cuối trang đầu),
  Udon kéo ống quần lần sai đầu (có lời thoại), thẻ "Cách chơi" lần đầu mỗi màn + nút "?", nhạc ngũ cung
  tạo bằng code (nút "Nhạc: bật / tắt"), poster đặt sát nhau chung một nhãn (Khu vực nào cũng vậy; ô "Ẩn nhãn"
  trong Lắp studio), gợi ý ngoài cửa nhắc góc phân loại rác, màn cuối chỉ
  Trạm Tagom + Gem (chỉ nhận xốp tấm phẳng nguyên, đĩa CD nguyên). `js/phanloai.js` tải khi mở. Chi tiết: `docs/design.md` → "Phân loại rác cùng GemxTagom". Trên điện thoại dụng cụ + bao ghim ở đáy bảng (`.pl-dock`), giỏ nổi ẩn khi trò chơi mở (`html.pl-open`); kiểm: `check-studio.py plphone`.
- 🗑️ Bất ngờ ngoài phố: rác rơi (05/11, `js/racroi.js`): chỉ ngoài phố, lần 1 sau 15–20 giây, lần 2 sau
  1–2 phút, sau đó 3–5 phút, tối đa 10–15 lần (ngẫu nhiên mỗi lượt ghé); nhặt → thẻ thông điệp **luôn có nguồn link**; không kịp → Udon cắn
  ống quần kéo lại (câu vui `rr.l*`); huy hiệu 100/200/500 chỉ để vui; Sổ thông điệp trong Tủ sưu tầm; tắt ở
  bảng "?" (`gem-batngo`). 55 thông điệp (Tagom, US EPA, EEA, Ủy ban châu Âu, Ellen MacArthur, Climate Box
  của UNDP — bản Đông Nam Á cho khí hậu, sách 2015 cho mẹo) — câu mới chỉ thêm khi đã mở trang nguồn kiểm; không dùng Báo điện tử Chính phủ / mức phạt (Anna 06/11). Chi tiết: `docs/design.md` → "Bất ngờ ngoài phố: rác rơi". Test: `check-studio.py racroi`.
- ⚖️ Pháp lý (12/11/2026, rà theo luật đang có hiệu lực): đã có `chinh-sach.html`, dòng thông báo ở các form, nội dung đơn
  trên màn cảm ơn (khách không có tài khoản để xem lại đơn). 18/11: thêm người bán (HỘ KINH DOANH GEM CHẠM SẮC, mã số
  thuế ở footer 10 trang (`footer.legal`); địa chỉ đăng ký — khác địa chỉ studio — chỉ ở mục "Ai đứng sau trang này"; mục
  "Đổi hàng, hàng lỗi và huỷ đơn". Còn chờ chủ shop: số / ngày / nơi cấp giấy đăng ký nếu luật mới bắt, biểu phí và
  thời gian giao, thời hạn trả lời khiếu nại, cùng các thủ tục với cơ quan nhà nước. Danh sách chi tiết nằm ở tài liệu riêng của chủ shop, **không để trong repo**
  (repo và GitHub Pages đều công khai). Chi tiết: `docs/design.md` → "Pháp lý".
- Mail báo nhân sự: `notify_log` có hai dòng lời nhắn (04/10, 01/11), theo code thì chỉ ghi khi Gmail đã
  cấu hình và gửi không lỗi; chưa có đơn / giữ chỗ thật nào đi qua. Nên đặt thử một đơn thật rồi huỷ
  (các bước bật mail: `docs/design.md` → "Bật gửi mail thật").

**Còn lại:**
- 📸 **Buổi chụp ảnh** — việc chặn nhiều thứ nhất. 8/19 ảnh hiện tại là poster
  Instagram có chữ in sẵn, nên hero và grid trang chủ phải chọn theo *ảnh nào
  sạch* chứ không theo *sản phẩm nào đẹp*. Cũng chặn trang Câu chuyện (U6).
- 📦 Nén ảnh sản phẩm (`gom-1.jpg` 3 MB) — nên làm cùng lúc với ảnh mới
- ✅ Thêm / sửa sản phẩm hoàn toàn trong admin (ảnh, thư viện ảnh, ảnh cắt nền, kệ
  Studio, ký gửi, lựa chọn, ghi chú) — thẻ trên `san-pham.html` và kệ Studio tự theo.
  Danh mục mới thì vẫn cần thêm khối HTML (`<div class="product-grid" data-cat="…">`)
  + `CATEGORIES` trong `js/admin.js`. Món có lựa chọn bày được trong Studio: một hình
  vẽ trên kệ, chạm vào mở bảng chi tiết có ảnh thật + ô chọn (`pdSheet` trong `js/studio.js`).
- 🕯️ Hàng ký gửi (13/10/2026): sau khi merge, chạy
  `supabase/migrations/20261013b_ky_gui_products.sql` (9 món ký gửi + 3 thẻ túi tái chế + chuyển sổ Cún Con).
  Ảnh tất Re.socks đợt 2 (14/10, `20261014c_resocks_photos.sql`): cả 6 món Re.socks đã có ảnh và mở bán;
  thẻ = poster "Ký gửi tại Gem Chạm Sắc", ảnh Re.socks xếp sau. Suôn Sẻ chưa có ảnh riêng.
  Chi tiết: `docs/design.md` → "Hàng ký gửi + lựa chọn".
- 📝 Bản dịch EN là first-pass — Anna review & chỉnh trong `STRINGS` (`js/i18n.js`)
- 🚚 Chọn đối tác giao hàng cho COD
- ✅ Ngưỡng bắt buộc chuyển khoản: 250.000đ, chỉ đơn giao tận nơi (18/11/2026; đặt bằng SQL sau khi merge, admin chưa có màn cài đặt)

---

## Reference docs

- **`docs/design.md`** — nguồn sự thật: mọi quyết định, từng sprint, cấu hình
  (Supabase, tài khoản ngân hàng, owner), ghi chú bảo mật, và các lỗi đã gặp
  kèm nguyên nhân. Đọc file này trước khi đụng vào backend.
- `docs/prompts.md` — Ghi chú prompt
- `README.md` — Deploy guide for Anna

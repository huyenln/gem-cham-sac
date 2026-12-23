# Gem Chạm Sắc — Design Document

> Bản thiết kế cho loạt sprint sắp tới. Gom toàn bộ thay đổi đã làm, quyết định
> đã chốt, và những gì còn phải chốt. Cập nhật lần cuối: 2026-08.
>
> Tài liệu này thay thế 3 bản báo cáo rời trước đó và là nguồn duy nhất
> (single source of truth).

---

## 0. Mục lục

1. [Trạng thái hiện tại](#1-trạng-thái-hiện-tại)
2. [Quyết định đã chốt](#2-quyết-định-đã-chốt)
3. [Ba quyết định lớn](#3-ba-quyết-định-lớn)
4. [Thanh toán](#4-thanh-toán)
5. [Kiến trúc](#5-kiến-trúc)
6. [Data model](#6-data-model)
7. [Trang quản trị](#7-trang-quản-trị)
8. [Đặt lịch workshop](#8-đặt-lịch-workshop)
9. [Trang Bản tin](#9-trang-bản-tin)
10. [Rà soát UX](#10-rà-soát-ux)
11. [Information architecture](#11-information-architecture)
12. [Bảo mật](#12-bảo-mật)
13. [Chia sprint](#13-chia-sprint)
13b. [Thông tin cấu hình](#13b-thông-tin-cấu-hình)
14. [Còn phải chốt](#14-còn-phải-chốt)
15. [Không làm](#15-không-làm)
16. [Cần cập nhật CLAUDE.md](#16-cần-cập-nhật-claudemd)

---

## 1. Trạng thái hiện tại

**Nhánh:** `claude/online-shopping-options-u6qkya` · **commit:** `b6c11a1` · đã push,
**chưa merge vào `main`** → `gemchamsac.com` hiện chưa đổi gì.

| File | Trạng thái | Nội dung | Dòng |
|---|---|---|---:|
| `gio-hang.html` | mới | Trang thử nghiệm giỏ hàng. Không trong nav, có `noindex`. 16 sản phẩm. | 284 |
| `js/basket.js` | mới | `CATALOG`, 16 sprite SVG tạm, giỏ bay, panel, form đặt hàng, bộ chọn kênh chat, `localStorage` | 835 |
| `css/basket.css` | mới | Style riêng cho prototype, tách khỏi `style.css` để dễ bỏ | 597 |
| `js/i18n.js` | sửa | Thêm `GemI18n.add()` cho script ngoài đăng ký chữ dịch | 13 |

Không file nào khác bị chạm. `san-pham.html`, `index.html`, `CNAME` giữ nguyên.

**6 lỗi đã phát hiện & sửa trong lúc làm:** vòng lặp i18n vô hạn · `form.name` bị
shadow bởi thuộc tính của `HTMLFormElement` · chỉ báo “+N” khuất sau vành giỏ do
stacking context · animation chạy lại toàn bộ pile mỗi lần thêm · trùng tên class
`.gb-back` · nút “Thêm vào giỏ” xuống dòng xấu ở mobile.

---

## 2. Quyết định đã chốt

### Bán hàng & sản phẩm

| # | Quyết định | Ghi chú |
|---|---|---|
| D1 | **Giỏ hàng → đơn hàng thật**, người xác nhận từng đơn | Không phải e-commerce tự động |
| D2 | **“Độc bản” là kiểu dáng, không phải số lượng** | Sản phẩm làm lại được → đặt giá theo loại là hợp lý |
| D3 | **Hiện giá trên web** | Đảo lại quyết định “KHÔNG hiện giá” trong `CLAUDE.md` |
| D4 | **Khách chọn kênh liên hệ:** Zalo / Messenger / email | Zalo & Messenger không nhận prefilled text qua URL → nội dung giỏ tự copy vào clipboard |
| D5 | **Một sprite cho mỗi sản phẩm**, không phải mỗi danh mục | 16 hình tạm đã có, chờ tranh vẽ tay thay vào |
| D6 | **2hand chưa cho vào giỏ** | 23 món riêng biệt, cần dữ liệu từng món |
| D7 | **KHÔNG tự động trừ tồn kho** | Vì bán cả tại cửa hàng → số online sẽ sai theo hướng tệ nhất. Đặt tay: còn hàng / sắp hết / hết |
| D8 | **Giữ GitHub Pages** | Backend ≠ đổi host |
| D22 | **Hàng ký gửi là một mục riêng trên trang Sản phẩm**, mỗi thẻ ghi “Ký gửi · <nơi gửi>” | 13/10/2026. Một mục chung cho mọi nơi gửi: thêm người ký gửi chỉ cần admin, không sửa code. Giá bán = giá trên đơn ký gửi. Không hiện số tồn (giữ D7) |
| D23 | **Món có nhiều mùi / cỡ / mẫu = một thẻ + lựa chọn kiểu Shopee** | 13/10/2026. Một nhóm lựa chọn, chung một giá; còn / hết đặt tay cho từng lựa chọn. Xem [Hàng ký gửi + lựa chọn](#hàng-ký-gửi--lựa-chọn-13102026) |

### Đặt lịch workshop

| # | Quyết định | Ghi chú |
|---|---|---|
| D9 | **Tự xây trên Supabase**, không thuê Cal.com | 3 giờ cố định/tuần không phải bài toán tính availability phức tạp |
| D10 | **3 buổi cố định mỗi tuần + đường “nhắn hẹn giờ khác”** | Chủ Nhật không lên lịch, chỉ qua tin nhắn |
| D11 | **Thời lượng theo từng buổi**, không cố định toàn hệ thống | 1–3h tuỳ nội dung |
| D12 | **Số chỗ theo từng buổi, mặc định 8** | Thuê thêm người thì sửa số của buổi đó |
| D13 | **Nhắc lịch bằng Zalo tay**, chưa làm email tự động | ~3 phút/buổi, hiệu quả hơn email ở VN |

### Thanh toán — xem chi tiết ở [§4](#4-thanh-toán)

| # | Quyết định | Ghi chú |
|---|---|---|
| D14 | **Trên web: COD + chuyển khoản QR** | ⚠️ Đã đổi — trước đây là cổng thẻ quốc tế |
| D15 | **Tại cửa hàng: tiền mặt + chuyển khoản QR, không nhận thẻ** (Anna 14/11/2026) | Trước đây định mở máy POS cho khách nước ngoài; chưa làm. Web nói rõ “không nhận thẻ” để khách mang tiền mặt |
| D16 | **Vẫn thiết kế sẵn các trường thanh toán** cho thẻ online sau này | Gắn cổng sau là *thêm vào*, không phải *làm lại* |
| D17 | Cân nhắc **đăng lên Klook / Airbnb Experiences** | Giải cả bài toán tìm khách, không chỉ thanh toán |

### Đã bị đảo lại

| # | Quyết định cũ | Trạng thái |
|---|---|---|
| ~~D18~~ | ~~Pages CMS để quản trị nội dung~~ | ❌ **BỎ** — xem [§3.3](#33-trang-quản-trị-riêng) |
| ~~D19~~ | ~~Refactor `CATALOG` → `data/products.json`~~ | ❌ **BỎ** — sản phẩm vào Supabase |
| ~~D20~~ | ~~Cổng thẻ quốc tế VNPAY/OnePay cho web~~ | ❌ **HOÃN** — thay bằng COD + QR ([§4](#4-thanh-toán)) |
| D21 | ~~Trang “Hoạt động”~~ → **trang “Bản tin”** | ✅ đổi tên, xem [§9](#9-trang-bản-tin) |

---

## 3. Ba quyết định lớn

### 3.1 Trang riêng hay gộp vào Sản phẩm?

**Quyết định: trang riêng `workshop.html`, VÀ đưa vào nav chính.**

Lý do từ góc độ UX:

- **URL chia sẻ được.** Đây là lý do quyết định. Cần dán được một link vào bio
  Instagram, in QR lên poster ở studio, trả lời DM bằng một đường dẫn. Không thể
  gửi ai đó “phần đặt lịch ở cuối trang Sản phẩm”.
- **Việc có mục đích khác việc dạo xem.** Đặt lịch là một *task*; xem sản phẩm là
  *khám phá*. Trộn luồng giao dịch vào trang dạo xem làm loãng cả hai.
- **`san-pham.html` đã quá dài rồi:** 5.805px desktop, 7.425px mobile. Gắn lịch
  vào cuối là chôn nó.
- **SEO riêng.** “workshop tái chế Hà Nội” là truy vấn khác “túi vải vụn”.

**Nhãn nav “Workshop”**, không phải “Đặt lịch” — nav nên đặt tên *sự vật*, không
phải *hành động*; người ta quét nav tìm danh từ.

Thẻ “Workshop trải nghiệm” ở `san-pham.html#dich-vu` **giữ lại** làm cửa thứ hai.

### 3.2 Khách nước ngoài có trả trước không?

**Quyết định: không, ít nhất là chưa.** Xem [§4](#4-thanh-toán) — COD + QR đều là
cơ chế nội địa, nên khoảng trống “khách nước ngoài trả trước online” tạm để mở.
Kế hoạch cũ là máy POS ở cửa hàng cho khách du lịch trả thẻ tại chỗ; **14/11/2026
studio vẫn không nhận thẻ**, nên web ghi rõ “tiền mặt hoặc chuyển khoản, không nhận thẻ”
(xem “Khách nước ngoài: đặt lịch bằng tin nhắn…” ở cuối §13).

Trường `require_prepay` và `card_online` vẫn giữ trong schema để bật sau.

### 3.3 Trang quản trị riêng

**Quyết định: xây trang quản trị riêng `admin.html` trên Supabase.**

Nó **đảo lại hai quyết định cũ**:

- ❌ **Pages CMS bỏ.** Chỉ sửa được file trong repo — không hiện được đơn hàng hay
  lịch đặt. Muốn một chỗ xem cả đơn, trạng thái, lịch đặt và sản phẩm thì phải là
  trang tự xây đọc từ Supabase.
- ❌ **`data/products.json` bỏ.** Sửa sản phẩm cùng chỗ với đơn hàng ⇒ sản phẩm
  phải cùng database. Một hệ thống, không phải hai.

Và **thêm ba thứ mới**:

- ➕ **Đơn hàng thành dòng dữ liệu, không còn là email.** `basket.js` sẽ ghi vào
  Supabase; email chỉ còn là thông báo.
- ➕ **Đăng nhập thật** — Supabase Auth + RLS theo role (`owner` / `staff`).
- ➕ **Supabase Storage** cho ảnh sản phẩm.

**Đánh đổi phải nói rõ:** sản phẩm chuyển sang fetch lúc chạy → tên sản phẩm không
còn trong HTML → **SEO trang sản phẩm yếu đi một chút.** Ở quy mô này lưu lượng
đến từ Instagram/Facebook nhiều hơn Google nên chấp nhận được. Nếu sau này SEO
thành ưu tiên: giữ tên/mô tả/ảnh trong HTML tĩnh, chỉ fetch giá và tình trạng.

**Vẫn không cần đổi host.**

---

## 4. Thanh toán

> ⚠️ **Mục này vừa thay đổi.** Trước đây kế hoạch là cổng thẻ quốc tế
> (VNPAY / OnePay). Nay đổi thành **COD + chuyển khoản QR**.

### Ba kênh, ba đối tượng

| Nơi | Hình thức | Phục vụ ai |
|---|---|---|
| **Trên web** | COD · chuyển khoản QR | Khách Việt |
| **Tại cửa hàng** | Tiền mặt · QR (**không nhận thẻ**, 14/11/2026) | Tất cả; khách nước ngoài thường trả tiền mặt |
| **Workshop** | Giữ chỗ miễn phí, trả tại studio | Tất cả |

**Khoảng trống còn lại:** khách nước ngoài **trả trước online**. COD cần địa chỉ
giao ở VN; QR cần app ngân hàng Việt — cả hai đều không dùng được từ nước ngoài.
Chấp nhận tạm, vì khách du lịch dù sao cũng đến tận studio. Studio chưa có máy POS
(14/11/2026), nên khách nước ngoài trả tiền mặt; trang Workshop, Ghé thăm và Chính
sách đều nói trước điều này.

### COD — thanh toán khi nhận hàng

Hình thức phổ biến nhất ở Việt Nam. Cần lưu ý:

- **Cần đối tác giao hàng** thu hộ: GHTK, GHN, Viettel Post, J&T. Họ thu tiền rồi
  chuyển lại, có phí mỗi đơn.
- **Rủi ro:** khách từ chối nhận hàng → shop chịu phí chiều về. Rất phổ biến.
- **Giảm rủi ro:** xác nhận qua Zalo trước khi gửi — việc này đang làm rồi, chỉ
  cần giữ nguyên trong quy trình.
- **Đề xuất:** đơn trên một mức nào đó thì yêu cầu chuyển khoản trước thay vì COD.
  Ngưỡng cụ thể là **dữ liệu**, chỉnh trong admin, không cần sửa code.

### QR — chuyển khoản VietQR

- **Bắt buộc nhúng sẵn số tiền VÀ mã đơn** (`orders.code`) vào nội dung chuyển
  khoản. Không có mã đơn thì không đối soát được — đây là yêu cầu kỹ thuật, không
  phải tuỳ chọn.
- **Web không tự biết tiền đã về.** Tiền vào tài khoản ngân hàng, không có gì báo
  cho website. Anna mở app ngân hàng, thấy tiền, rồi bấm “đã nhận” trong admin.
- **Tự động hoá sau này:** **Casso** hoặc **SePay** — dịch vụ Việt Nam theo dõi
  tài khoản ngân hàng và bắn webhook khi có chuyển khoản khớp mã đơn. Rẻ, và là
  cách nâng cấp tự nhiên khi số đơn tăng. **Chưa làm trong loạt sprint này.**

### Trạng thái thanh toán

`chưa trả` → `chờ chuyển khoản` → `đã trả` &nbsp;&nbsp;+ `đã hoàn`

- COD: tạo đơn ở `chưa trả`, chuyển `đã trả` khi shipper báo đã thu
- QR: tạo đơn ở `chờ chuyển khoản`, Anna xác nhận thành `đã trả`

---

## 5. Kiến trúc

```
                     gemchamsac.com  (GitHub Pages, CNAME, không build step)
                                │
   ┌────────────────────────────┼────────────────────────────┐
   │                            │                            │
Trang tĩnh                 Trang động                   admin.html
(SEO, nội dung)            (fetch Supabase)             (Supabase Auth)
   │                            │                            │
index.html                 san-pham.html               ├ Hôm nay
cau-chuyen.html              └ sản phẩm + giá          ├ Đơn hàng
mo-hinh.html               workshop.html              ├ Đặt lịch
ghe-tham.html                └ buổi + chỗ còn         ├ Sản phẩm
season-02.html             ban-tin.html               ├ Bản tin
404.html                     └ bài viết               └ Cài đặt (owner)
                                │
                                ▼
                    ┌───────────────────────┐
                    │  Supabase             │
                    │  Postgres + RLS       │
                    │  Auth (nhân sự)       │
                    │  Storage (ảnh)        │
                    │  RPC (book_session)   │
                    └───────────────────────┘
```

Không Vercel, không Netlify, không framework, không build step. Chỉ thêm backend.

> `ban-tin.html` bắt đầu ở dạng **tĩnh** (Sprint 2) rồi mới chuyển sang đọc
> Supabase (Sprint 6) — xem [§9](#9-trang-bản-tin).

---

## 6. Data model

### Sản phẩm

```sql
products
  id, slug, category, sort_order
  name_vi, name_en, desc_vi, desc_en
  price                -- VND, số nguyên
  availability         -- 'in_stock' | 'low' | 'out'   (đặt tay, xem D7)
  sprite_key           -- khớp với SPRITES trong basket.js
  images[]             -- Supabase Storage paths, ảnh đầu là thumbnail
  is_published
  created_at, updated_at
```

> Bản vẽ ban đầu — bảng thật khác vài tên cột (`sku`, `in_stock`, `gallery[]`,
> `image`, `cutout`, `shelf`). Thêm 13/10/2026: `consignor`, `options` (jsonb),
> `notes_vi` / `notes_en`, và `order_items.option_vi` — xem
> [Hàng ký gửi + lựa chọn](#hàng-ký-gửi--lựa-chọn-13102026).

### Đơn hàng

```sql
orders
  id, code                       -- mã ngắn, đọc qua điện thoại được, DÙNG TRONG NỘI DUNG CHUYỂN KHOẢN
  customer_name, phone, email
  address, is_pickup
  note
  status
  subtotal                       -- chốt lúc đặt, KHÔNG đọc lại từ bảng giá
  channel                        -- 'web' | 'zalo' | 'messenger' | 'instore'
  payment_method                 -- 'cod' | 'qr' | 'cash' | 'card_onsite' | 'card_online' | 'marketplace'
  payment_status                 -- 'chưa trả' | 'chờ chuyển khoản' | 'đã trả' | 'đã hoàn'
  amount, currency, provider_ref, paid_at
  shipping_partner, tracking_code   -- cho COD
  created_at, updated_at

order_items
  id, order_id, product_id
  name_snapshot, unit_price, qty  -- snapshot để đơn cũ không sai khi đổi giá
```

**Trạng thái đơn hàng:**

`mới` → `đã xác nhận` → `đang chuẩn bị` → `đã gửi` \| `đã giao` → `xong`
&nbsp;&nbsp;+ `đã huỷ` (từ bất kỳ trạng thái nào)

> `payment_status` **tách riêng** khỏi `status`. Một đơn COD có thể ở
> `đã gửi` + `chưa trả` — hai chiều khác nhau, không gộp làm một.

### Workshop

```sql
workshop_types
  id, slug, name_vi, name_en, desc_vi, desc_en
  duration_minutes     -- 1–3h tuỳ loại (D11)
  price
  require_prepay       -- để sẵn, chưa bật (§3.2)
  is_published

sessions
  id, workshop_type_id
  starts_at            -- timestamptz
  capacity             -- mặc định 8 (D12)
  status               -- 'open' | 'closed' | 'cancelled'
  note

bookings
  id, session_id, code
  name, phone, email, seats, note
  status
  payment_method, payment_status, amount, currency, provider_ref, paid_at
  created_at
```

**Trạng thái đặt lịch:**

`giữ chỗ` → `đã xác nhận` → `đã đến` \| `không đến` &nbsp;&nbsp;+ `đã huỷ`

> `không đến` không để phán xét khách — nó là dữ liệu để sau này biết có cần thu
> cọc hay không.

### Bản tin

```sql
posts
  id, slug
  title_vi, title_en, excerpt_vi, excerpt_en, body_vi, body_en
  cover_image, images[]
  event_date           -- ngày diễn ra, khác ngày đăng
  location             -- 'BUV', 'UN Youth Day'…
  external_url         -- link bài gốc trên Facebook/Instagram
  is_published
  created_at
```

### Nhân sự

```sql
staff
  user_id              -- khớp auth.users
  display_name
  role                 -- 'owner' | 'staff'
```

### Ba trường quan trọng nhất

| Trường | Vì sao quan trọng |
|---|---|
| `amount` / `unit_price` | Lưu số tiền **tại thời điểm đặt**. Đổi bảng giá không làm sai đơn cũ. Lỗi kinh điển của hệ thống tự làm. |
| `orders.code` | Vừa là mã đọc cho khách qua điện thoại, **vừa là khoá đối soát chuyển khoản QR**. Phải ngắn, không nhầm lẫn (tránh O/0, I/1). |
| `require_prepay` | Để sẵn cho ngày bật thẻ online, không phải sửa schema lúc đó. |

### Chống tranh chỗ cuối

Một hàm Postgres, gọi qua `supabase.rpc('book_session', …)`:

```
BEGIN
  SELECT capacity FROM sessions WHERE id = ? FOR UPDATE;   -- khoá dòng
  SELECT sum(seats) FROM bookings WHERE session_id = ? AND status <> 'đã huỷ';
  IF đã_đặt + seats > capacity THEN RETURN 'full';
  INSERT INTO bookings …;
  RETURN mã giữ chỗ;
END
```

Tất cả trong **một transaction**. Đây là thứ khiến chỗ cuối cùng chỉ về một người.

---

## 7. Trang quản trị

`admin.html` · `noindex` · **không** trong nav công khai · Supabase Auth.

### Nguyên tắc thiết kế — quan trọng nhất

**Thiết kế cho điện thoại trước, không phải máy tính.**

Em gái bạn đứng ở cửa hàng cả ngày — sẽ mở bằng điện thoại giữa lúc đang gói hàng,
không phải ngồi trước laptop. Nên:

- Mobile-first thật sự, nút to, ít phải gõ chữ
- Đổi trạng thái bằng **một lần bấm**, không phải mở form rồi Save
- **Mọi số điện thoại là link bấm gọi / mở Zalo.** Đây là thao tác dùng nhiều
  nhất, không phải sửa sản phẩm.
- Màn hình mặc định là **“Hôm nay”**, không phải dashboard số liệu

### Các mục

| Mục | Nội dung | Quyền |
|---|---|---|
| **Hôm nay** | Đơn mới cần xử lý · đơn QR chờ xác nhận tiền · buổi học hôm nay + danh sách người đến kèm SĐT | staff |
| **Đơn hàng** | Danh sách, lọc theo trạng thái **và trạng thái thanh toán**, chi tiết, đổi trạng thái, đánh dấu “đã nhận tiền” | staff |
| **Đặt lịch** | Buổi sắp tới + số chỗ · danh sách người đăng ký · tạo/sửa/huỷ buổi | staff |
| **Sản phẩm** | Thêm/sửa/ẩn, upload ảnh, giá, tình trạng còn hàng, thứ tự | staff |
| **Bản tin** | Viết/sửa bài, upload ảnh | staff |
| **Cài đặt** | Loại workshop, giá, ngưỡng bắt buộc chuyển khoản, tài khoản nhân viên | **owner** |

### Việc của Anna mỗi tuần

| Việc | Tần suất | Thời gian |
|---|---|---|
| Xác nhận đơn mới + kiểm tra tiền QR về | hằng ngày | ~1 phút/đơn |
| Nhắn Zalo nhắc trước buổi học | mỗi buổi | ~3 phút |
| Đăng buổi học (mở trước ~4 tuần) | ~1 lần/tháng | ~2 phút |
| Cập nhật giá / thêm sản phẩm | khi cần | — |

---

## 8. Đặt lịch workshop

Mô hình đã chốt ở D9–D13. Đề xuất lịch:

| Thứ | Giờ | Nội dung |
|---|---|---|
| Tư | 17:00–19:00 | Bìa sổ vải vụn |
| Bảy | 10:00–12:00 | Giấy tái chế |
| Bảy | 14:30–16:30 | Bìa sổ vải vụn |
| CN | — | Không lên lịch, chỉ qua tin nhắn |

Lý do: thứ Tư chiều muộn hợp người đi làm/đi học; **hai buổi dồn vào thứ Bảy chỉ
cần một lần chuẩn bị và dọn dẹp**, mà thứ Bảy khách cũng rảnh nhất.

**Đây là dữ liệu, sửa lúc nào cũng được — không chặn việc code.**

### Luồng của khách

1. **Danh sách buổi** — chủ đề, ngày & giờ, thời lượng, giá, `Còn 5/8 chỗ`.
   Đủ chỗ thì “Đã đủ chỗ”.
2. **Chọn buổi** → form ngắn: tên, SĐT (bắt buộc), số người, email, ghi chú.
3. **Xác nhận** — mã giữ chỗ + nút **tải `.ics`** (sinh phía browser, không cần server).
4. **Nhắc trước** — Anna nhắn Zalo trước một ngày, cũng là lúc chốt số vật liệu.

### Rủi ro: khách không đến

Đặt miễn phí, không cọc là mô hình có tỉ lệ vắng cao nhất. **Không đề nghị thu cọc**
— nó chặn đúng những người mới tò mò muốn thử. Thay vào đó:

- Bắt buộc SĐT (là kênh nhắc, không phải thông tin cho vui)
- Anna nhắn Zalo trước một ngày từ danh sách trong admin
- Dùng chữ **“giữ chỗ”**, không dùng “đã đặt”
- **Chỉ chuẩn bị vật liệu sau khi nhắn xác nhận**, không theo số đăng ký

Theo dõi bằng trạng thái `không đến`. Vắng nhiều thì lúc đó hãy tính cọc.

---

## 9. Trang Bản tin

`ban-tin.html` · nhãn nav **“Bản tin”** — bài viết về sự kiện đã qua: workshop ở
BUV, hội chợ UN Youth Day…

### Vì sao “Bản tin” hợp hơn “Hoạt động”

- Rộng hơn: chứa được cả sự kiện đã qua, tin studio, thông báo season mới
- **Nối liền với form đăng ký email đang có** (Mailerlite). Trang Bản tin là kho
  lưu công khai, email là kênh gửi. Một câu chuyện: *“đọc bản tin cũ ở đây, đăng
  ký để nhận số tiếp theo.”* Hai thứ đang rời rạc giờ đỡ cho nhau.
- Đúng giọng “chúng mình” hơn một chữ mang tính phân loại

### KHÔNG nhúng feed mạng xã hội

Đã cân nhắc và loại:

- Script nhúng của Facebook/Instagram **nặng và có tracking** → trái anti-pattern
  #2 trong `CLAUDE.md` (privacy-first)
- Embed feed Instagram cần token + app review, hay hỏng
- Giao diện embed không theo brand
- **Bài gốc bị xoá là mất luôn nội dung trên web của mình**
- **Embed không giúp gì cho SEO.** “Workshop tái chế tại BUV” là cụm người ta tìm;
  Google không đọc bài Facebook nhúng như nội dung của bạn.

### Làm thay vào đó — hai giai đoạn

| Giai đoạn | Cách làm | Vì sao |
|---|---|---|
| **Sprint 2** | HTML **tĩnh**, bài viết viết thẳng vào file | Chỉ có 2–3 bài (BUV, UN Youth Day). Xây CMS cho 3 bài là thừa. Bù lại **SEO hoàn hảo** vì nội dung nằm trong HTML. |
| **Sprint 6** | Chuyển sang đọc Supabase + mục Bản tin trong admin | Khi Anna thật sự có nhịp đăng bài đều |

Mỗi bài: tiêu đề · ngày diễn ra · địa điểm · ảnh bìa · 2–3 đoạn giọng “chúng mình”
· gallery ảnh · link bài gốc (không bắt buộc).

Đã có tiền lệ trong repo: `season-02.html` chính là mô hình này.

### Hạn chế phải nói rõ

Sau Sprint 6, bài render phía browser từ `?slug=…` → **Google index yếu hơn HTML
tĩnh.** Đây là lý do Sprint 2 làm tĩnh trước: mấy bài đầu — những bài quan trọng
nhất cho SEO — sẽ nằm trong HTML thật.

---

## 10. Rà soát UX

Rà soát trên bản đang chạy, chụp ở 390px và 1440px. Số đo thật:

| Trang | Cao (mobile) | Cao (desktop) | Số ảnh |
|---|---:|---:|---:|
| `index` | 5.614px | 4.394px | 13 |
| `cau-chuyen` | **7.974px** | 5.678px | **2** |
| `mo-hinh` | 5.838px | 3.383px | **2** |
| `san-pham` | 7.425px | 5.805px | 20 |
| `ghe-tham` | 3.898px | 2.914px | 4 |

**Điểm tốt:** không trang nào tràn ngang · mọi ảnh đều có `alt` · mỗi trang đúng
một `<h1>`.

### Ưu tiên cao → Sprint 1

| # | Vấn đề | Đề xuất |
|---|---|---|
| U1 | **Hero trang chủ không có sản phẩm nào.** Màn đầu chỉ có chữ + mascot. Một thương hiệu thủ công *trực quan* mà màn đầu không cho thấy mình làm ra cái gì. Ảnh patchwork trong thẻ Season 02 đẹp và thuyết phục hơn Udon nhiều — mà nằm dưới màn đầu | Đưa ảnh sản phẩm / studio lên hero |
| U2 | **Teaser sản phẩm trang chủ chỉ hiện 1 món** (carousel). Shop có 19 sản phẩm. Carousel có tỉ lệ xem qua slide 2 rất thấp | Đổi thành grid 3–4 món |
| U3 | **Trang chủ không nhắc gì đến workshop** | Thêm section workshop |
| U4 | **Không có gì ở màn đầu nói đây là cái gì, ở đâu** | Thêm “Hà Nội · mở 09:00–19:00 hàng ngày” gần đầu trang |
| U5 | **Khách nước ngoài gặp bức tường tiếng Việt.** VI/EN là pill nhỏ góc phải | ⚠️ **Đã đổi cách làm khi implement:** không tự động chuyển ngôn ngữ. Rất nhiều người Việt dùng điện thoại cài tiếng Anh — tự chuyển sẽ đẩy khách Việt (nhóm chính) sang bản tiếng Anh, tệ hơn vấn đề cần giải. Thay bằng **một thanh gợi ý nhỏ, tắt được**: “This site is also available in English.” Gợi ý, không phải quyết định thay khách. |

### Ưu tiên trung bình → Sprint 6

| # | Vấn đề | Đề xuất |
|---|---|---|
| U6 | `cau-chuyen.html` gần **8.000px mobile và chỉ 2 ảnh** (đều là logo). Trang kể chuyện của brand thủ công mà không có ảnh studio, người làm, quá trình | Thêm ảnh thật, cắt bớt chữ |
| U7 | Chữ ở `cau-chuyen` **căn giữa** trong đoạn dài | Căn trái, ~65 ký tự/dòng |
| U8 | **“Ba điều chúng mình giữ” lặp nguyên văn** ở trang chủ và Câu chuyện | Bỏ một chỗ hoặc làm khác đi |
| U9 | Badge “Season 02” **bị ẩn ở mobile** → khách mobile không biết đang mở cửa | Hiện ở mobile, dạng gọn |
| U10 | **17–21 phần tử bấm nhỏ hơn 40px** (icon social footer, link nav) | Nâng vùng bấm lên 44px |
| U11 | Số 01–04 ở phần cam kết **không phải chuỗi tuần tự** — các việc song song, số chỉ để trang trí | Bỏ số hoặc đổi cấu trúc |
| U12 | Ảnh sản phẩm 1–4MB (đã có trong backlog `CLAUDE.md`) | Nén, thêm `loading="lazy"` |

---

## 11. Information architecture

Nav hiện có 5 mục. Thêm Workshop + Bản tin là **7** — quá chật, nhất là desktop
khi nav nằm cùng hàng với badge season và nút VI/EN. Repo đã từng có lỗi tràn nav
ở mobile (commit `3b7d818`).

**Đề xuất: gộp “Câu chuyện” + “Mô hình” thành “Về Gem”** → về lại 6 mục.

```
Trang chủ · Về Gem · Sản phẩm · Workshop · Bản tin · Ghé thăm
```

Phương án khác: bỏ “Mô hình” khỏi nav, link từ trong “Câu chuyện”.

**13/10/2026: Về Gem có 3 trang con** — Câu chuyện · Mô hình · **Đối tác** (`doi-tac.html`).
- Đối tác + Các gói hợp tác chuyển từ cuối `mo-hinh.html` sang trang riêng (góp ý: "scroll mãi
  mới thấy, nhiều người không scroll"). Logo đối tác nằm ngay dưới tiêu đề trang. Chữ vẫn
  dùng khoá `model.pt_*` / `model.co_*`; tiêu đề trang `partners.*`, menu `nav.partners`.
- Thanh tab "Về Gem" trên điện thoại (< 480 px) ẩn chữ "VỀ GEM" cho 3 tab vừa màn hình.
- Menu "Về Gem" mở khi rê chuột (máy tính) từ trước, nhưng giữa chữ "Về Gem" và khung menu
  có khe 12 px: rê chuột xuống là menu đóng giữa đường, nên trông như phải bấm. Sửa:
  `.nav-sub::before` phủ khe đó, và menu đóng trễ 0,25 giây (visibility + opacity thay cho
  display) để tay lệch một chút vẫn kịp. Bấm vẫn mở / đóng như cũ (điện thoại, bàn phím).

---

## 12. Bảo mật

**Phần quan trọng nhất của cả loạt sprint.** Làm sai là SĐT và địa chỉ của toàn bộ
khách nằm công khai trên internet.

| Nguyên tắc | Chi tiết |
|---|---|
| **RLS là biên bảo mật thật, không phải màn đăng nhập** | `admin.html` là file công khai — ai cũng tải được. Cái bảo vệ dữ liệu là policy trong database. |
| Khách (anon) **chỉ** đọc | `products` (published) · `posts` (published) · `workshop_types` · thông tin buổi + **số chỗ còn lại** qua view |
| Khách **không bao giờ** đọc | `bookings`, `orders`, `order_items`, `staff` |
| Khách ghi **chỉ qua RPC** | `book_session()` và `create_order()` — không `INSERT` trực tiếp |
| Số chỗ còn lại đi qua **view** | View chỉ trả con số, không trả thông tin khách |
| `staff` đọc/ghi đơn & lịch; **chỉ `owner`** sửa loại workshop, giá, tài khoản | Hai role, không nhiều hơn |
| Publishable key công khai là **bình thường** | Được thiết kế để lộ — nhưng chỉ đúng khi RLS đúng |

Sẽ kiểm tra bằng cách thử đọc `bookings` bằng anon key và xác nhận bị chặn.

---

## 13. Chia sprint

Mỗi sprint **dùng được ngay**, không phải chờ sprint sau. Sprint 1 và 2 không cần
Supabase, không chờ quyết định nào — làm được ngay hôm nay.

| Sprint | Nội dung | Cần Supabase | Ước lượng |
|---|---|:---:|---|
| **1** | UX ưu tiên cao + giỏ hàng lên thật | — | ~2 ngày |
| **2** | Trang Bản tin (tĩnh) | — | ~1,5 ngày |
| **3** | Nền Supabase + Workshop + admin (Hôm nay, Đặt lịch) | ✓ | ~4 ngày |
| **4** | Sản phẩm & Đơn hàng vào Supabase + admin (Sản phẩm, Đơn hàng) | ✓ | ~4 ngày |
| **5** | Thanh toán COD + QR | ✓ | ~2 ngày |
| **6** | UX đợt 2 + Bản tin vào Supabase | ✓ | ~2,5 ngày |

Tổng ~16 ngày làm việc. Sau đó: thẻ quốc tế, Casso/SePay đối soát tự động.

### Sprint 1 — UX + giỏ hàng lên thật · ✅ XONG

Đã làm xong, nằm trên nhánh, **chưa merge vào `main`**.

- Nút **“Đăng ký workshop”** trên thẻ Workshop ở `san-pham.html` (hiện chưa có
  nút nào) — tạm link tới `ghe-tham.html`, đổi sang `workshop.html` ở Sprint 3
- **U1** hero có sản phẩm · **U2** grid thay carousel · **U3** section workshop ·
  **U4** dòng “Hà Nội · 09:00–19:00” · **U5** tự nhận ngôn ngữ
- **Gộp giỏ hàng vào `san-pham.html`** (bỏ trang `gio-hang.html` thử nghiệm).
  Đơn vẫn gửi qua email như hiện tại — đổi sang Supabase ở Sprint 4.

**Xong sprint này:** website đẹp hơn rõ rệt và đã bán được hàng qua giỏ.

#### ⚠️ Phát hiện khi làm: ảnh sản phẩm phần lớn là poster, không phải ảnh chụp

Kiểm tra cả 19 ảnh thumbnail: **8 ảnh có chữ in sẵn trong ảnh** (“ORIGAMI POUCH”,
“BLOOM CHARM”, “SỔ KHÂU TAY TÁI CHẾ”, “Quà tốt nghiệp”, “100% từ vải vụn”…) —
đây là ảnh thiết kế để đăng Instagram, không phải ảnh sản phẩm.
Ảnh full-size còn nặng hơn: có logo Gem và địa chỉ web in chồng lên.

Hệ quả thực tế:

- Chỉ **11/19 ảnh dùng được** cho những chỗ có chữ đi kèm (hero, grid trang chủ) —
  vì nếu không thì tên sản phẩm hiện hai lần, một lần trong ảnh một lần dưới ảnh.
- Grid trang chủ vì thế phải chọn theo *ảnh nào sạch*, không phải theo *sản phẩm
  nào đẹp nhất*. Gối, thảm, túi đeo chéo may là sạch; Origami Pouch, Bloom Charm,
  Oxford Shirt thì không.
- Ảnh sạch nhất cũng chỉ 600×600, nên hero không phóng to quá ~440px được.

→ **Một buổi chụp ảnh tử tế sẽ cải thiện website nhiều hơn bất kỳ việc code nào.**
Chụp: không gian studio, bàn tay đang làm, sản phẩm trên nền trơn, người làm.
Dùng lại được cho cả Instagram và cho listing Klook/Airbnb (hai sàn này từ chối
listing ảnh kém). Đây cũng là thứ chặn U1 và U6 làm cho tới nơi tới chốn.

#### Đã làm trong Sprint 1

| Việc | Ghi chú |
|---|---|
| Nút “Xem lịch & đăng ký” trên thẻ Workshop | ~~Tạm trỏ `ghe-tham.html`~~ → đã trỏ `workshop.html` ở Sprint 3 |
| U1 hero có sản phẩm | Ảnh túi đeo chéo + Udon nhỏ lại, nấp ở góc, giữ nguyên easter egg |
| U2 grid thay slideshow | 6 ảnh sạch, bỏ ~55 dòng JS slideshow |
| U3 section workshop ở trang chủ | Có ảnh + CTA |
| U4 dòng “Hà Nội · 09:00–19:00” | Trong hero, ngay dưới h1 |
| U5 thanh gợi ý ngôn ngữ | Xem ghi chú ở §10 — đã đổi cách làm |
| Giỏ hàng vào `san-pham.html` | 16 thẻ có `data-sku` + `.gb-slot`; xoá `gio-hang.html`; gộp `basket.css` vào `style.css` |
| Giá | Tất cả `price: null` → hiện **“Liên hệ”**. Không có con số bịa nào lên web. |

*(Giá thật đã vào sau đó — xem “Giá từ catalog” ngay dưới Sprint 3.)*

**Lỗi phát hiện & sửa trong sprint:** `.gb-slot` ở chế độ hàng ngang làm
`min-content` của thẻ sản phẩm không co lại được → vỡ grid ở 768–1100px (thêm
`flex-wrap: wrap`); và tổng giỏ hiện “0đ” khi chưa món nào có giá — nghe như
miễn phí → đổi thành “Liên hệ”.

### Sprint 2 — Trang Bản tin tĩnh · ~1,5 ngày

- `ban-tin.html` + trang chi tiết cho 2–3 bài đầu, viết thẳng vào HTML
- Thêm vào nav (cùng lúc gộp “Về Gem” — **U + §11**)
- Nối với form đăng ký email đang có
- Cần từ bạn: nội dung + ảnh cho bài BUV và UN Youth Day

**Xong sprint này:** có nội dung SEO thật, và câu chuyện “bản tin + đăng ký email”
trở nên liền mạch.

### Sprint 3 — Supabase + Workshop · ~4 ngày · **ĐÃ XONG**

**Xong sprint này:** khách đặt lịch được, Anna quản lý được lịch từ điện thoại.

#### Database

Sáu migration trên project `gem-cham-sac` (§13b):

| Migration | Nội dung |
|---|---|
| `gem_core_tables` | `staff`, `workshop_types`, `sessions`, `bookings` |
| `gem_rls_policies` | Bật RLS mọi bảng; anon không đọc được bảng nào |
| `gem_public_view_and_booking_rpc` | View `sessions_public` + hàm `book_session` |
| `gem_grant_workshop_types_read` | `GRANT SELECT` cho `workshop_types` |
| `gem_tighten_function_grants` | Thu hồi quyền gọi `gen_booking_code` của anon |
| `gem_auto_assign_owners` | Trigger tự gán `owner` cho ba email ở §13b |
| `gem_grant_staff_table_access` | `GRANT` cho `authenticated` trên `staff`/`sessions`/`bookings` |
| `gem_me_function` | Hàm `me()` — trả đúng dòng nhân sự của người đang đăng nhập |

Hai điểm đáng nhớ:

- **`sessions_public` cố ý để `security_invoker = false`.** Nhờ vậy khách xem
  được *còn mấy chỗ* mà không hề đọc được bảng `bookings` — view tự cộng hộ.
- **`book_session` khoá dòng buổi học (`for update`) trước khi đếm chỗ.** Hai
  người bấm giữ chỗ cùng lúc thì người sau bị từ chối, không có chuyện đặt quá.

Đã seed 12 buổi (Thứ Tư 17:00, Thứ Bảy 10:00, Thứ Bảy 14:30 × 4 tuần, 8 chỗ)
và 2 loại workshop, `price: null` → web hiện “Liên hệ”.

#### Trang

| File | Ghi chú |
|---|---|
| `js/gem-db.js` | Client Supabase tự viết bằng `fetch` — **không** dùng supabase-js. Không script bên thứ ba, không CDN, đúng nguyên tắc “không build step”. |
| `js/workshop.js` | Danh sách buổi, form giữ chỗ, màn xác nhận, tải `.ics`. Giờ luôn hiện theo **giờ Hà Nội**, kể cả khách đang ở múi giờ khác. |
| `workshop.html` | Trang khách xem |
| `admin.html` + `js/admin.js` + `css/admin.css` | `noindex`, không có link từ nav. Mặc định mở tab **Hôm nay**. Mọi số điện thoại là link gọi + link Zalo. Token giữ ở `sessionStorage` → đóng tab là thoát. |

#### Lỗi phát hiện & sửa trong sprint

- **`workshop_types` anon đọc không được** dù policy RLS đã đúng — thiếu
  `GRANT SELECT` ở mức bảng. RLS lọc *dòng*, GRANT mở *cửa*; thiếu cái nào
  cũng chặn. Bài kiểm tra bảo mật phát hiện ra.
- **Seed sai giờ** (ra Thứ Năm 07:00 thay vì Thứ Tư 17:00): `date_trunc('week', …)`
  trả về **timestamptz**, nên `17:00` thành 17:00 UTC rồi `at time zone` cộng
  thêm 7 tiếng nữa, vượt qua nửa đêm. Sửa bằng cách ghép `date + time` thành
  timestamp *không* múi giờ rồi mới đổi đúng một lần.
- **Vòng lặp vô hạn i18n** (lần thứ hai gặp): `translate()` → `setLang()` →
  `gem:langchange` → vẽ lại → `translate()`. Sửa bằng cách so ngôn ngữ trước
  khi vẽ lại.

#### Hai lỗi phát hiện sau, khi đăng nhập thật

**1. Đăng nhập báo “tài khoản chưa được cấp quyền quản trị”.**
Đúng lỗi `workshop_types` hôm trước, nhưng rộng hơn. Project này để **default
privileges kiểu “cấm trước”**: bảng mới trong `public` chỉ có `Dxtm`
(TRUNCATE/REFERENCES/TRIGGER), không có `select/insert/update/delete` cho cả
`anon` lẫn `authenticated`. Nên `staff`, `sessions`, `bookings` tuy policy đúng
nhưng cửa vẫn đóng — nhân sự đăng nhập xong không đọc nổi dòng của chính mình.

*Vì sao không phát hiện sớm:* bài kiểm tra bảo mật chỉ chạy vai `anon`, mà ở vai
đó **“bị chặn” chính là kết quả đúng** — thiếu GRANT trông y hệt như bảo mật
đang hoạt động. Kiểm tra chỉ vai bị-từ-chối không phân biệt được “chặn đúng”
với “chặn tất cả”. Từ Sprint 4 trở đi, mỗi bảng mới phải kiểm **cả hai vai**.

Migration `gem_grant_staff_table_access`. Cố ý **không** grant `insert` trên
`bookings`: giữ `book_session()` là đường duy nhất tạo giữ chỗ, vì đó là chỗ có
khoá dòng và đếm chỗ.

**2. `whoAmI()` có thể trả về nhầm người.** Policy `staff_read` là `is_staff()`
— nhân sự nào cũng đọc được *toàn bộ* bảng `staff`, nên `rows[0]` là dòng
Postgres trả trước, không chắc là dòng của người đang đăng nhập. Hiện chưa gây
hại vì cả hai tài khoản đều là `owner`, nhưng khi thêm nhân viên `staff` thì
người đó có thể nhận nhầm vai `owner` và tên người khác trên giao diện. (RLS
vẫn chặn thao tác owner thật ở tầng database — sai ở giao diện, không phải lộ
dữ liệu.) Sửa bằng hàm `me()` trả đúng một dòng của người gọi; `gem-db.js` gọi
`rpc/me` thay vì đọc thẳng bảng.

Kiểm lại sau khi sửa, **ba vai**:

| | `staff` | `sessions` | `bookings` | `sessions_public` |
|---|---|---|---|---|
| `anon` | chặn ✓ | chặn ✓ | chặn ✓ | 12 buổi ✓ |
| đăng nhập, **không** phải nhân sự | 0 dòng ✓ | 0 dòng ✓ | 0 dòng ✓ | đọc được |
| đăng nhập, là nhân sự | đọc được ✓ | 12 ✓ | đọc được ✓ | đọc được |

`me()` trả đúng 1 dòng (`lgnhuyen / owner`), không phải 2.

#### Đã kiểm tra

Chạy thử với vai `anon` (đúng vai khách vào web):

- `bookings`, `sessions`, `staff` — **chặn** ✓
- `sessions_public`, `workshop_types` — đọc được, không lộ tên khách ✓
- `gen_booking_code` — **chặn** ✓
- `book_session` — đặt được; từ chối đúng khi buổi đầy / buổi đã qua / thiếu
  số liên lạc / số chỗ vô lý ✓
- Sức chứa: 8 chỗ → đặt 3 (còn 3) → từ chối 5 → đặt 3 (còn 0) → từ chối 1 ✓

Giao diện admin kiểm ở 390px và 1100px: không tràn ngang, không lỗi console.

> ⚠️ Sandbox của Claude chặn `supabase.co`, nên **đường mạng thật chưa chạy thử
> từ trình duyệt được** — phần database kiểm qua kết nối Supabase trực tiếp,
> phần giao diện kiểm bằng dữ liệu giả. Việc đầu tiên khi bạn mở
> `workshop.html` thật: xem danh sách buổi có hiện lên không.

#### Sửa sau khi Anna dùng thử

**Thẻ “Đã giữ chỗ” lệch sang trái.** `.ws-done` và `.ws-form-wrap` có
`max-width` nhưng thiếu `margin-inline: auto` — khung ngoài căn giữa, còn thẻ
bên trong thì nằm sát trái. Giờ lệch 0px ở 320 / 390 / 1280px.

**Lịch dàn thành 12 thẻ giống hệt nhau.** Đây là câu hỏi thiết kế, không phải
lỗi. Ba việc đã làm:

1. **Tách “loại workshop” khỏi “lịch”.** Mô tả, thời lượng và giá giờ nằm ở
   phần loại trên đầu — nói một lần cho mỗi loại. Trước đây mỗi thẻ buổi đều
   chép lại nguyên đoạn mô tả, nên 12 buổi của 2 loại trông như 12 bản sao.
   Mỗi dòng lịch giờ chỉ còn: giờ · tên · còn mấy chỗ · nút.
2. **Gom theo tuần rồi theo ngày.** Tiêu đề “Tuần này” / “Tuần sau”, sau đó là
   khoảng ngày. Thứ Bảy có hai buổi thì hai buổi nằm chung dưới một ngày, thay
   vì lặp lại ngày hai lần.
3. **Mã màu theo loại** — viền trái và số giờ đổi màu, năm màu trong bảng màu
   vintage của Gem, gán theo `slug` nên một loại luôn giữ đúng một màu qua các
   tuần.

Kết quả: mỗi buổi cao **84px** thay vì 138px trên điện thoại 390px.

**Vì sao không làm lịch dạng tháng** (dù bạn có hỏi): mỗi tuần chỉ có 3 buổi,
nên lưới 7 cột trên màn 375px cho ra ô ~50px mà gần hết là ô trống — rất nhiều
khung viền cho rất ít thông tin. Câu hỏi của khách là “buổi nào mình đi được?”,
danh sách gom nhóm trả lời thẳng, còn lưới bắt họ đi tìm. Lưới tháng cũng cần
nút qua lại giữa các tháng trong khi lịch chỉ mở trước ~4 tuần. Nếu sau này một
tuần có 6–8 buổi thì tính lại — lúc đó lưới bắt đầu có lý.

**Token khoảng cách thiếu.** `--space-5` và `--space-10` chưa từng được định
nghĩa; dùng tới là cả dòng CSS bị bỏ, mất luôn khoảng cách. Đã bổ sung vào
`:root` cho đủ thang đo (1.25rem và 2.5rem, đúng nhịp 0.25rem sẵn có). Hai chỗ
cũ dùng `var(--space-5, 1.25rem)` có fallback nên giá trị không đổi.

#### Còn lại của Sprint 3 — việc của bạn

1. Vào Supabase → **Authentication → Users → Add user**, tạo ba tài khoản
   (§13b) kèm mật khẩu. Trigger tự gán vai `owner`, không phải làm gì thêm.
2. Mở `admin.html`, đăng nhập thử.
3. Merge nhánh vào `main` — chưa merge thì chưa có gì lên `gemchamsac.com`.

### Giá từ catalog

Đã lấy giá thật từ `Gem_Catalog.pdf` cho **11/16** sản phẩm. Năm món chưa có
trong catalog vẫn `price: null` → “Liên hệ”: bìa sổ, dây đeo cổ tay, thảm (hàng
đặt theo yêu cầu), gốm, set quà.

Catalog có giá theo **khoảng** (“120.000–200.000đ”), nên `basket.js` thêm
`priceMax`. Tổng giỏ khi có món giá khoảng hiện **“từ …đ”** thay vì một con số
giả vờ chính xác.

### Sprint 4 — Sản phẩm & Đơn hàng · **ĐÃ XONG**

**Xong sprint này:** em gái bạn tự sửa giá, bật/tắt hàng, xử lý đơn — không
cần mình.

#### Database

| Migration | Nội dung |
|---|---|
| `gem_products_and_orders` | `products`, `orders`, `order_items` + `gen_order_code()` |
| `gem_products_orders_rls` | RLS **và** GRANT cho cả `anon` lẫn `authenticated` |
| `gem_create_order_rpc` | Hàm `create_order()` |
| `gem_settings_and_payment` | Bảng `settings` (khoá `payment`) — Sprint 5 |
| `gem_create_order_payment_method` | `create_order()` nhận thêm cách trả tiền + kiểm ngưỡng — Sprint 5 |

Ba điểm đáng nhớ:

- **`order_items` chép lại giá tại thời điểm đặt.** Đã thử: đổi Origami Pouch
  từ 66.000 lên 99.000 → đơn cũ vẫn 66.000. Đổi bảng giá không bao giờ làm sai
  đơn đã đặt.
- **`create_order()` luôn tra giá từ bảng, không nhận giá từ trình duyệt.**
  Trình duyệt chỉ gửi `sku` và số lượng. Tin giá client gửi lên thì ai cũng đặt
  được đơn 0đ — đây là lỗ hổng kinh điển của giỏ hàng.
- **Cố ý không `grant insert` trên `orders`.** Đơn chỉ sinh qua `create_order()`,
  nơi có kiểm tra đầu vào và tra giá.

**Khách không đọc được đơn hàng, kể cả đơn của chính mình.** Không có tài khoản
khách nên không có cách nào chứng minh “đơn của tôi” — hễ tra được đơn người
khác là lộ tên, số điện thoại, địa chỉ của cả cửa hàng. Khách tra đơn thì nhắn
Zalo kèm mã đơn, đúng cách đang làm với giữ chỗ workshop.

#### Trang Sản phẩm

`basket.js` đọc giá thật từ Supabase; `CATALOG` trong file thành **bản dự
phòng** — mất mạng hay Supabase trục trặc thì trang vẫn chạy với giá đã biết
thay vì trắng trơn. Trang vẽ ngay bằng bản dự phòng rồi cập nhật khi database
trả lời, nên không phải chờ mạng mới thấy gì.

- Hàng `in_stock = false` → nút mờ đi, không bấm được
- Hàng bị ẩn hoặc gỡ khỏi bảng → giấu luôn thẻ, và bỏ khỏi giỏ nếu đang có
- Đặt xong hiện **mã đơn** (`GD` + 5 ký tự) để khách nhắn Zalo hỏi cho nhanh
- Mất mạng giữa lúc gửi → rơi về mở app email, không nuốt đơn của khách

#### Trang quản trị

**Đơn hàng:** lọc Cần xử lý / Xong / Tất cả; mỗi đơn có số điện thoại bấm gọi +
Zalo, từng món kèm giá đã chốt, và **một nút cho bước tiếp theo** (Mới → Đã xác
nhận → Đang gói → Đã gửi → Xong).

**Sản phẩm:** gom theo danh mục; sửa giá tại chỗ (ô “Giá” và ô “đến” cho hàng
bán theo khoảng, để trống = “Liên hệ”); bật/tắt còn hàng và đang bán bằng một
chạm. Hàng đang ẩn hiện mờ + viền đứt.

#### Đã kiểm tra

Vai `anon`: đọc được `products`, đặt được đơn, **không** đọc được `orders` /
`order_items` (chặn ngay ở cửa bảng). Sáu lần đặt đơn hỏng — thiếu tên, thiếu
số điện thoại, giỏ rỗng, sku bịa đặt, số lượng âm, số lượng 9999 — đều bị từ
chối đúng và **không để lại đơn cụt nào**.

#### Chưa làm, cần biết

- **Thêm sản phẩm mới qua admin chưa có.** Sửa giá, ẩn/hiện, còn/hết thì được.
  Thêm món mới cần cả ảnh, thư viện ảnh, vị trí trong danh mục — nên vẫn phải
  sửa `san-pham.html`. Việc này để Sprint 6.
- **Storage cho ảnh chưa dựng.** Ảnh vẫn nằm trong repo, cột `image` giữ đường
  dẫn tương đối. Cột này chịu được cả URL Storage nên sau này chuyển được mà
  không phải sửa bảng.

### Sprint 5 — Thanh toán COD + QR · **ĐÃ XONG**

#### `js/vietqr.js` — tự sinh mã QR, không gọi ai

Mã QR mang số tài khoản, số tiền và mã đơn. Gọi sang dịch vụ sinh QR bên ngoài
là đưa dữ liệu thanh toán cho bên thứ ba, và thêm một chỗ có thể chết vào đúng
lúc khách đang đứng chờ trả tiền. File này không gọi mạng, không phụ thuộc gì,
chạy được cả khi mất mạng — đúng nguyên tắc “không build step, không script bên
thứ ba” của dự án.

**Đã kiểm tra kỹ vì đây là chỗ dính đến tiền:**

- Bộ mã hoá QR so khớp **từng ô** với thư viện chuẩn (Python `qrcode`):
  **536/536 trường hợp khớp tuyệt đối**, qua 20 phiên bản × 4 mức sửa lỗi ×
  8 mặt nạ.
- Lỗi bắt được nhờ phép so này: bảng vị trí ô căn chỉnh của phiên bản 18 ghi
  80 thay vì 82. Một số sai, cả mã QR hỏng — mà mắt thường không thể thấy.
- CRC-16/CCITT-FALSE khớp giá trị kiểm tra chuẩn (`"123456789"` → `29B1`).
- Hai chuỗi VietQR (tĩnh và động) sinh ra **trùng khít** chuỗi đã ghi ở §13b.

#### Luồng khách

Chọn **Trả khi nhận hàng** hoặc **Chuyển khoản QR** ngay trong form đặt hàng.
Chọn QR thì màn cảm ơn hiện mã QR có sẵn số tiền và mã đơn.

**Một chi tiết dễ bỏ sót:** khách thường mở web trên chính điện thoại của mình,
nên không quét được mã hiện trên màn hình đó. Vì vậy màn này luôn kèm ngân
hàng / số tài khoản / chủ tài khoản / số tiền / nội dung ở dạng **bấm-là-chép**,
và một dòng nhắc họ có thể chụp màn hình rồi quét từ ảnh. Số tiền hiện
“185.000đ” cho dễ đọc nhưng chép ra `185000` — app ngân hàng không nhận dấu
chấm và chữ đ.

#### Ngưỡng bắt buộc chuyển khoản

Bảng `settings`, khoá `payment`. **Mặc định đang tắt (`prepay_threshold = 0`)**
— đơn nào cũng chọn COD được, vì bạn chưa chốt có đặt ngưỡng hay không (§14).
Đặt số > 0 là đơn từ mức đó trở lên phải chuyển khoản trước.

Kiểm ở **hai tầng**: trình duyệt khoá nút COD cho khách biết sớm, database từ
chối là chỗ thật. Đơn to chọn COD thì **từ chối chứ không im lặng đổi hộ** sang
QR — đổi hộ là khách tưởng trả khi nhận rồi đến lúc giao mới bị đòi trả trước.

Đã thử với ngưỡng 500.000đ: đơn 66.000 COD qua ✓, đơn 1.080.000 COD bị từ chối
✓, cùng đơn đó chọn QR thì qua ✓.

#### Trang quản trị

Thêm bộ lọc **“Chờ tiền”** (đơn chuyển khoản chưa thấy tiền về, có đếm số) và
nút **“Đã nhận tiền”** trên từng đơn. Web không tự biết tiền đã về — mở app
ngân hàng, thấy nội dung chuyển khoản trùng mã đơn, rồi bấm nút.

#### Còn lại — việc của bạn

- [ ] Chuyển khoản thật một đơn nhỏ, xem mã QR quét có ra đúng số tiền + mã đơn
- [ ] Quyết định có đặt ngưỡng bắt buộc chuyển khoản không, và bao nhiêu

### Bản tin — **ĐÃ XONG**

Bảng `posts` + kho ảnh `gem-media` trên Supabase Storage. Anna viết bài, tải
ảnh, bấm đăng — không cần sửa code.

`ban-tin.html` + `js/ban-tin.js`: danh sách bài và đọc một bài trên cùng một
trang. Mở bài thì địa chỉ đổi thành `?bai=<slug>` nên **gửi link cho nhau
được**, và nút Back của trình duyệt quay lại danh sách đúng như người dùng
mong đợi. Slug giữ nguyên khi sửa bài, kẻo link đã gửi thành hỏng.

**Chữ do người dùng gõ không bao giờ vào `innerHTML`.** Mỗi đoạn thành một
`<p>` bằng `textContent`. Nội dung bài là chữ Anna nhập trong trang quản trị —
ghép thẳng vào HTML là mở cửa cho mã lạ chạy trên trang.

Kho ảnh `gem-media`: **đọc thì ai cũng được** (ảnh nằm trên trang công khai),
**tải lên thì chỉ nhân sự**. Đã thử vai `anon`: bị chặn ở tầng RLS
(`new row violates row-level security policy`). Thiếu policy đó là ai cũng
tải file lên kho của bạn được — vừa tốn tiền vừa thành chỗ chứa rác.

Mục **Bản tin** trong trang quản trị: viết/sửa/xoá bài, tải ảnh bìa và ảnh
trong bài, bật tắt đăng. Bài chưa đăng hiện mờ + viền đứt.

> ⚠️ **Đường tải ảnh lên chưa chạy thử thật.** Sandbox chặn `supabase.co` nên
> mình chỉ kiểm được phần giao diện bằng dữ liệu giả. Việc đầu tiên cần thử:
> tải một ảnh bìa lên xem có hiện ra không.

#### Hẹn giờ lên web, đi cùng bài SNS qua Buffer (17/12/2026)

Anna muốn mỗi bài Facebook / Instagram / Threads (Claude đăng qua Buffer) có một bài Bản tin đi
kèm, và hai bài lên **cùng lúc** (Anna chọn cách B). Buffer tự đăng theo giờ hẹn; web thì không
ai bật tay đúng giờ được, nên bài web cũng hẹn giờ ở database.

- Cột `posts.publish_at` (giờ lên web; trống = lên ngay khi bật đăng) và `posts.sns_ref`
  (mã bài trên Buffer). Migration `20261217_ban_tin_hen_gio.sql`, **chạy trước khi merge**.
- Policy `po_read_public`: khách chỉ thấy bài `is_published` **và** `publish_at` đã qua.
  `GemDB.posts()` lọc thêm như vậy, vì tab admin gửi token nhân sự (thấy cả bài hẹn giờ).
- Admin › Bản tin: ô **Giờ lên web** (giờ Việt Nam); danh sách ghi “hẹn dd/mm/yyyy hh:mm”.
- Ảnh tải lên ở Bản tin giờ được thu nhỏ (cạnh dài 1600px) và lưu **JPG**: Buffer không đăng
  WebP lên Instagram. `GemImg.shrink(f, { max: 1600, jpeg: true })`. 5 bài cũ giữ nguyên.
- Quy trình: Anna (hoặc nhân sự) tải ảnh vào một bài nháp; Claude soạn chữ, Anna duyệt nội dung,
  kênh và giờ; rồi Claude hẹn bài trên Buffer và ghi chữ + `publish_at` + `sns_ref` vào bài web
  cùng giờ. Không bài nào lên khi Anna chưa đồng ý.

### Sprint 6 — UX đợt 2 · **ĐÃ XONG (trừ phần chờ ảnh)**

| | Việc | Kết quả |
|---|---|---|
| U6 | Ảnh thật cho trang Câu chuyện | **Chưa làm — chờ buổi chụp ảnh** |
| U7 | Căn trái đoạn dài ở Câu chuyện | Câu trích dài chuyển sang căn trái có vạch bên trái. Căn giữa để dành cho câu ngắn kiểu khẩu hiệu — đoạn dài mà căn giữa thì mỗi lần xuống dòng mắt lại phải dò tìm điểm bắt đầu |
| U8 | Bỏ lặp “Ba điều chúng mình giữ” | Bỏ khỏi Câu chuyện, giữ ở trang chủ |
| U9 | Badge “Season 02” ở mobile | Xem ghi chú bên dưới |
| U10 | Vùng bấm 44px | Icon mạng xã hội ở footer: 36px → 44px |
| U11 | Bỏ số 01–04 ở phần cam kết | Bốn việc song song, không phải bốn bước — đánh số gợi ý sai thứ tự. MISSION/VISION giữ vì đó là nhãn thật |
| U12 | `loading="lazy"` | Thêm cho 7 ảnh; ảnh hero giữ `eager` |

**Badge “Season 02” — đổi cách làm giữa chừng.** Ý ban đầu là cho badge hiện
inline ở mobile. Nhưng thêm mục “Bản tin” là nav có 6 mục, mà khung nav chốt ở
`--container-max` nên màn rộng thêm cũng không có thêm chỗ: badge inline đẩy
nút VI/EN xuống hàng ở **mọi** khổ desktop. Nên chuyển badge thành **dải mảnh
dưới thanh nav ở mọi khổ màn hình** — dễ thấy hơn hẳn, nhất quán, và nav thêm
mục nữa cũng không vỡ.

Nhân tiện bắt được một lỗi của chính mình: dải badge đầu tiên dùng
`width: 100%` cộng padding, rộng hơn hàng nên đẩy cả trang tràn ngang ở
960–1100px. Đổi sang `flex: 1 0 100%`.

### Thêm / xoá / sửa buổi workshop và sản phẩm — **ĐÃ XONG**

Sót lớn: `createSession`, `createProduct`, `workshopTypes` đã viết trong
`gem-db.js` từ Sprint 3–4 nhưng **chưa hề được nối vào giao diện**. Tầng dữ
liệu có, nút bấm thì không.

**Hệ quả đáng lẽ phải thấy sớm:** database seed 12 buổi = 4 tuần. Hết 4 tuần
là trang Workshop trống trơn và Anna không có cách nào thêm buổi.

#### Buổi workshop

Form “+ Thêm buổi” tạo **nhiều tuần một lúc**: chọn loại, ngày đầu, giờ, số
chỗ, rồi lặp lại 1/2/4/6/8/12 tuần. Có dòng xem trước (“Tạo 4 buổi, Thứ Tư
hằng tuần lúc 17:00, từ 16/09 đến 07/10”) để thấy sai trước khi bấm. Nếu mỗi
lần thêm phải nhập từng buổi thì rất dễ quên, và trang Workshop sẽ lặng lẽ
trống.

Giờ nhập vào ghép kèm `+07:00`, nên luôn là giờ Hà Nội bất kể máy người nhập
đặt múi giờ nào. Việt Nam không đổi giờ mùa nên một mốc cố định là đủ.

**Xoá buổi được chặn hai lớp.** `bookings.session_id` là `ON DELETE CASCADE`:
xoá một buổi là xoá luôn danh sách người đã đặt, không dấu vết. Nhân sự bấm
nhầm một lần là mất sạch tên và số điện thoại khách.

- Giao diện: nút “Xoá buổi” chỉ hiện khi chưa ai đặt
- Database: trigger `sessions_guard_delete` từ chối kèm câu giải thích rõ
  (“Buổi này đã có 2 người đặt chỗ. Đóng buổi thay vì xoá…”)

Chặn ở database mới là thật — giao diện có thể bị sửa, bị bỏ qua, hoặc bị gọi
thẳng qua API. Đã thử: đặt 2 chỗ rồi xoá → bị chặn, buổi và người đặt còn nguyên.

#### Loại workshop

Mục gấp mở ngay dưới lịch (cùng tab — chúng đi liền nhau, mà thêm tab nữa thì
thanh tab trên điện thoại đã chật). Sửa tên VI/EN, mô tả, thời lượng, giá;
bật/tắt hiện; tạo loại mới. Loại mới tạo ở **dạng ẩn** để Anna điền xong mới
cho hiện.

#### Sản phẩm

Form đầy đủ: tên VI/EN, danh mục, mã hàng, mô tả, giá (kèm giá khoảng), ảnh
tải lên Storage, còn hàng, đang bán. Thêm mới và xoá được.

**Mã hàng khoá lại khi sửa** — nó nối sản phẩm với thẻ trên `san-pham.html` và
với các đơn đã đặt. Mã trùng báo bằng tiếng người (“Mã hàng ‘x’ đã có rồi”)
thay vì để lộ câu lỗi của Postgres.

Xoá sản phẩm **không** làm hỏng đơn cũ: `order_items.product_id` là
`ON DELETE SET NULL`, còn tên và giá thì đã chép sang `order_items` lúc đặt.

> **Món mới thêm ở đây vào được giỏ hàng và đơn hàng, nhưng chưa có thẻ riêng
> trên trang Sản phẩm** — thẻ đó nằm trong HTML cùng ảnh và thư viện ảnh. Ghi
> chú này hiện ngay trên đầu danh sách trong trang quản trị.

### Nút lưu ảnh QR — **ĐÃ XONG**

`GemVietQR.png()` vẽ mã thẳng từ ma trận lên canvas rồi xuất PNG (636×636,
mỗi ô 12px). **Không đi đường SVG → ảnh:** nạp SVG vào `<img>` thì một số
trình duyệt đánh dấu canvas là “nhiễm bẩn” và chặn `toBlob`, nên đường đó hay
chết đúng lúc cần.

**Trên iPhone, nút tải xuống lưu vào Tệp chứ không vào Ảnh — mà app ngân hàng
lại đọc từ Ảnh.** Nên nút này ưu tiên bảng chia sẻ của máy (`navigator.share`
với file) vì bảng đó có “Lưu vào Ảnh”; máy nào không có thì tải xuống như
thường.

Đã kiểm bằng cách **đọc ngược ảnh khách tải về**: giải nén PNG, dựng lại ma
trận, đọc mặt nạ từ thông tin định dạng, rồi so với ma trận thư viện chuẩn
sinh ra từ chuỗi mong đợi → **0 ô lệch**. Nghĩa là ảnh tải về quét ra đúng số
tiền và đúng mã đơn.

### Trang giới thiệu workshop — **ĐÃ XONG**

Bấm vào thẻ loại workshop mở trang riêng tại `?loai=<slug>` — gửi link cho
nhau được, nút Back của trình duyệt quay lại lịch.

Cột mới trên `workshop_types`: `long_vi/en` (giới thiệu dài), `what_vi/en`
(“Bạn sẽ làm gì”), `note_vi/en` (“Cần biết trước”), `cover`, `images`. Cách
nhập: mô tả dài cách đoạn bằng dòng trống, hai mục kia mỗi dòng một ý — không
cần biết HTML.

Trang gồm: ảnh bìa, tên, thời lượng + giá, giới thiệu dài, hai ô thông tin,
thư viện ảnh, và **danh sách buổi sắp tới của đúng loại đó** kèm nút giữ chỗ.
Vào form giữ chỗ từ đây thì nút “Quay lại” trả về chính trang giới thiệu, chứ
không nhảy về lịch chung — mất chỗ đang đọc là bực.

Nội dung dài **không** nhét vào `sessions_public`: làm thế là chép nguyên bài
giới thiệu lên từng buổi. Trang gọi thêm một lượt `workshop_types` cho nhẹ.

Chữ do người viết gõ dựng bằng `textContent`, không ghép vào `innerHTML`.

> **Nội dung hiện tại là bản tạm.** Mình viết sẵn hai bài đúng giọng Gem để
> Anna sửa lại chứ không phải viết từ đầu — cuối mỗi bài có ghi “(Đây là nội
> dung tạm)”. Sửa trong **Quản trị → Đặt lịch → Loại workshop**. Chưa có ảnh
> bìa và ảnh trong bài, tải lên ở cùng chỗ đó.

### Lưu loại workshop báo "permission denied" — **ĐÃ SỬA**

Bấm **Lưu** trong Quản trị → Đặt lịch → Loại workshop trả về
`permission denied for table workshop_types`. **Lần thứ ba dính đúng cái bẫy
GRANT.** Policy `wt_write_owner` (`ALL`, `is_owner()`) đã đúng từ đầu, nhưng
bảng chỉ được `GRANT SELECT` ở Sprint 3 — lúc đó chỉ cần khách *đọc*. Commit
thêm giao diện sửa loại workshop kèm policy ghi, nhưng không kèm migration
GRANT. Policy lọc **dòng**, GRANT mở **cửa**.

Chữ trong lỗi phân biệt được hai tầng — đáng nhớ để lần sau đọc là biết ngay:

| Câu lỗi | Tầng chặn |
|---|---|
| `permission denied for table X` | thiếu **GRANT** |
| `new row violates row-level security policy` | **RLS** chặn (INSERT) |
| không lỗi, sửa 0 dòng | **RLS** chặn (UPDATE/DELETE) |

Migration `gem_grant_workshop_types_write`: `grant insert, update, delete`, kèm
trigger `workshop_types_guard_delete`. Khoá ngoại `sessions.workshop_type_id`
là `ON DELETE RESTRICT` nên xoá loại còn buổi sẽ phun tên constraint bằng tiếng
Anh; trigger chặn sớm và trả câu tiếng Việt, y như `sessions_guard_delete`.

`workshop_types` **cố ý** để `is_owner()` chứ không `is_staff()` như
`products`/`posts` — chỉ chủ mới sửa được loại workshop.

#### Câu kiểm để không dính lần thứ tư

Chạy sau **mỗi** migration. Nó liệt kê mọi bảng có policy cho phép một lệnh mà
GRANT lại không cho — nhanh hơn kiểm ba vai bằng tay, và bắt đúng lỗi này:

```sql
select distinct r.grantee, p.tablename, c.priv
from pg_policies p
cross join lateral unnest(
  case p.cmd when 'ALL' then array['SELECT','INSERT','UPDATE','DELETE']
             else array[p.cmd] end) as c(priv)
cross join lateral unnest(p.roles) as r(grantee)
where p.schemaname='public'
  and r.grantee in ('anon','authenticated')
  and not has_table_privilege(r.grantee, 'public.'||p.tablename, c.priv);
```

Hiện còn đúng hai dòng, **cả hai đều cố ý**: `orders`/`order_items` không có
`INSERT` vì `create_order()` (SECURITY DEFINER) là đường duy nhất tạo đơn —
giống `bookings` với `book_session()`. Muốn câu kiểm về 0 dòng cho dễ đọc thì
tách `or_staff_all`/`oi_staff_all` từ `ALL` thành ba policy
`SELECT`/`UPDATE`/`DELETE`, đúng kiểu `bookings` đang làm. Chưa làm.

#### Đã kiểm — ba vai

| vai | ghi `workshop_types` |
|---|---|
| `anon` | `permission denied` — chặn ở GRANT ✓ |
| đăng nhập, không phải owner | `violates row-level security policy` — chặn ở RLS ✓ |
| owner | insert + update + delete đều chạy ✓ |
| owner xoá loại còn 8 buổi | trả câu tiếng Việt ✓ |

Giao diện kiểm ở 375 / 768 / 1440px: không tràn ngang, nút Xoá cao 44px. Ba
nhánh của nút: huỷ confirm (không gọi database), xoá được (toast thường, tải
lại danh sách), database chặn (toast đỏ đúng câu của database, nút bấm lại
được).

### Chưa làm — cần biết

- **Nén ảnh sản phẩm.** `loading="lazy"` đã thêm, nhưng ảnh gốc vẫn nặng
  (`gom-1.jpg` 3 MB, vài ảnh 1,5–2,3 MB). Nén thật cần chạy công cụ trên ảnh
  gốc — nên làm cùng lúc với ảnh mới từ buổi chụp.
- ~~Thêm sản phẩm mới qua admin~~ — xong 10/2026, xem "Sản phẩm + thư viện ảnh
  từ database". Còn thiếu: tạo **danh mục** mới vẫn cần HTML + `CATEGORIES`.

---

## 13b. Thông tin cấu hình

### Liên hệ

| | |
|---|---|
| Email shop | `gemchamsac@gmail.com` (đã vào `js/basket.js`) |
| Điện thoại / Zalo | `(84) 82 496 4996` |
| Messenger | `m.me/gemchamsac` |

### Tài khoản nhận tiền — cho VietQR (Sprint 5)

| | |
|---|---|
| Ngân hàng | Techcombank |
| Mã ngân hàng (BIN) | `970407` — *quét thử một lần để xác nhận* |
| Số tài khoản | `9607060038` |
| Chủ tài khoản | HO KINH DOANH GEM CHAM SAC |

Số tài khoản này **không phải bí mật** — nó sẽ nằm trong QR trên web và dán ở
quầy. Nhưng repo là public, nên cứ biết là nó công khai theo đúng nghĩa đen.

**Chuỗi VietQR tĩnh** (bằng đúng 2 ảnh QR hiện có — không có số tiền, không có mã đơn):

```
00020101021138540010A00000072701240006970407011096070600380208QRIBFTTA53037045802VN6304803C
```

**Chuỗi động** (ví dụ 185.000đ, mã đơn `GEMA7K3`) — đây là thứ Sprint 5 sinh ra cho từng đơn:

```
00020101021238540010A00000072701240006970407011096070600380208QRIBFTTA530370454061850005802VN62110807GEMA7K363041024
```

Cấu trúc: chuẩn EMVCo (NAPAS bản địa hoá thành VietQR), ghép theo
`thẻ(2) + độ dài(2) + giá trị`, kết thúc bằng CRC-16/CCITT-FALSE.
Hai trường quan trọng: `54` = số tiền, `6208` = nội dung chuyển khoản (mã đơn).
Trường `01` = `11` là QR tĩnh, `12` là QR cho một đơn.

**Quy tắc mã đơn:** chỉ chữ HOA + số, 7–10 ký tự, bỏ O/0 và I/1 cho dễ đọc
qua điện thoại, không dấu tiếng Việt (nhiều ngân hàng cắt dấu). Dạng `GEM` + 4 ký tự.

### Supabase

| | |
|---|---|
| Project | `gem-cham-sac` |
| Ref / ID | `dxdovvqsfjeizsoprrfn` |
| URL | `https://dxdovvqsfjeizsoprrfn.supabase.co` |
| Region | `ap-southeast-1` (Singapore) |
| Postgres | 17 |
| Publishable key | `sb_publishable_jRv5IBMv5j7OAs1-x15IDw_DJ_HZqZs` |

Publishable key **được thiết kế để lộ ra ngoài** — nó nằm trong JavaScript của
trang, ai xem source cũng thấy. Cái bảo vệ dữ liệu là RLS trong database
([§12](#12-bảo-mật)), không phải việc giấu key này.

⚠️ **Không bao giờ đưa `service_role` key vào repo hay vào trang web.** Key đó
bỏ qua toàn bộ RLS.

**Trạng thái:** 4 bảng + 1 view + 1 hàm, RLS bật hết, đã seed 12 buổi workshop
(Sprint 3). Client đọc/ghi qua `js/gem-db.js`.

**Studio Gem 2D — Tủ sưu tầm** (migration `gem_claim_collection_rpc`): hàm
`claim_collection(p_code, p_phone)`, `security definer`, chỉ `execute` cho
`anon` + `authenticated`. Cần **đúng mã đơn VÀ khớp 9 số cuối SĐT** mới trả
về, và chỉ trả `{ ok, code, received, items:[sku] }` — không tên, không địa
chỉ, không giá. Đơn `cancelled` không lấy được. Tủ lưu ở `localStorage['gem-tu']`
trên máy khách, không lưu SĐT. Đã kiểm vai `anon`: sai định dạng → `bad_input`,
sai SĐT → `not_found`, đúng → danh sách sku (thử trong transaction rồi rollback).
Rủi ro còn lại: đoán được mã đơn + SĐT của người khác thì thấy họ mua món gì —
chấp nhận được cho bản thử; nếu lên menu chính thì cân nhắc giới hạn số lần thử.

**Nguồn đơn** (không dùng analytics): `js/basket.js` thêm dòng cuối vào ghi
chú đơn `[nguồn: studio | san-pham | link-chia-se | web]` (lấy từ
`<body data-order-source>`, link chia sẻ `studio.html?d=` ghi đè trong phiên).
Đếm bằng `select count(*) from orders where note like '%[nguồn: studio]%'`.
Chưa thành cột riêng vì phải thay hàm `create_order` đang chạy — làm khi số
liệu cho thấy đáng.

**Bảng lời nhắn** (migration `gem_notes_wall`): bảng `notes` (body ≤ 280,
name ≤ 40, status `pending | approved | hidden`). Khách gửi **chỉ qua**
`post_note()` (security definer; không grant insert). Khách đọc được lời
`approved` (RLS). Nhân sự (`is_staff()`) đọc tất cả, đổi `status`, xoá — tab
"Lời nhắn" trong `admin.html`. Chặn xả rác: ô bẫy cho bot, 60 giây/lần trên
mỗi máy, và hàm từ chối khi có ≥ 30 lời chờ duyệt trong 10 phút. Hiển thị chỉ
bằng `textContent` / `esc()`.
Đã kiểm ba vai (trong transaction, rollback): `anon` gửi được qua hàm, insert
thẳng / update → `permission denied`, không thấy lời chờ duyệt; đăng nhập
không phải nhân sự → không thấy lời chờ, update 0 dòng; nhân sự → thấy hết,
duyệt được, sau đó `anon` thấy lời đã duyệt.
Câu kiểm GRANT-vs-policy giờ báo thêm `authenticated / notes / UPDATE` —
**cố ý**: GRANT update chỉ mở cột `status` (column-level), câu kiểm chỉ nhìn
quyền cả bảng.

### Bàn thiết kế v2 (góp ý đợt 1 — đợt B)

Bỏ kiểu "tô từng ô" (v1). Thiết kế giờ là **bản yêu cầu cho thợ**: món, kiểu
ghép (Ô vuông / Nhà gỗ / Ngôi sao / Chong chóng; dây buộc tóc: Một tấm / Ghép
hai vải; "Theo hình mình vẽ"), tông màu (tối đa 2), họa tiết (chọn nhiều), chất
vải (chọn nhiều + ô "Khác"), hình tự vẽ (lưới 64×64, 4 màu bút, tối đa 700
điểm) và ghi chú (≤ 200 chữ). Mục nào cũng có "Để Gem chọn", nên đặt được ngay
— chỉ kiểu "Theo hình mình vẽ" mới cần vẽ vài nét.

Mã thiết kế (trong link `studio.html?d=`, giỏ hàng, ghi chú đơn):
`2~món~kiểu~tông~họa tiết~chất vải~khác~hình vẽ~ghi chú`. Mọi phần trừ "khác"
và "ghi chú" đều so với bảng trong `js/patch.js`; hai phần chữ tự do được
mã hoá phần trăm, giới hạn độ dài, và chỉ hiển thị qua `textContent` / `esc()`.
Mã v1 cũ không đọc được nữa — giỏ và tủ tự bỏ (đã chốt: không chuyển đổi).

Bốn kiểu ghép hiện là **tạm**, chờ ảnh mẫu ghép vải của mẹ Mai để thay.

### Tranh nhân vật (4 bạn) — cách đưa tranh mới vào

Nguồn: `ch-pN-dung` (đứng: trước / nghiêng / ¾), `ch-pN-di` (đi, 4 khung),
`ch-pN-day-xe` (đẩy xe, 3 khung), đuôi `.png` hoặc `.webp`. Tool nhận hai kiểu tờ:

- **Đã xoá nền sẵn** (nền trong suốt, cỡ nào cũng được): tool giữ nguyên viền của tờ.
  Nên dùng kiểu này.
- Nền giấy trắng 1536×1024: tool tự tách nền, nhưng để lại viền sáng quanh người và
  giấy trắng kẹt trong tóc.

Chạy `python3 tools/studio-assets.py --cast <thư mục>` → 10 khung WebP mỗi bạn
trong `images/studio/char/` (cùng chiều cao 720px, chân sát đáy, nền trong) và
in ra `ANCHOR`. Chạy tiếp `--hands` → nắm tay `pN-<khung>-tay.webp` và `WEAR_AT`
(nắm tay cắt từ chính các khung vừa ra). Dán cả hai vào `js/studio.js`, đổi số
`?v=` trong `studio.html`. Khung chạm nhau (mũi xe sát người bên cạnh) thì tool
tự cắt ở cột thưa nét nhất; mũi giày lấn qua đường cắt thì được trả về đúng
khung của nó; với tờ nền giấy, giấy trắng kẹt giữa chân và tay xe cũng được xoá.
Máy chạy tool cần `pip install numpy pillow`.

**Bộ khung 07/10/2026:** cắt lại từ 12 tờ đã xoá nền (2000×1414): hết viền trắng
quanh người và giấy trắng kẹt trong tóc. Vẫn là tranh cũ, nên mỗi khung lệch
nhiều nhất vài px bề ngang; `CART_RIM` giữ nguyên (mép lót xe lệch ≤ 1px trên
720). Ai là ai: `p1` cô áo kem đeo túi chắp vải, `p2` cậu đeo kính, `p3` cô váy
xanh búi tóc, `p4` cô áo len hồng.

**Bộ tranh 2 (10/2026):** `--strip2 <thư mục z1..z5.png>` ghép 5 cảnh mới
thành `bg/strip.webp` (6264px; tủ trống ở khu 3 được giữ để bày ảnh sản phẩm thật — `DISPLAY` trong `js/studio.js`).
`--pieces` (đồ mặc, Udon, giấy UI — tên trong `PIECES`) và `--batch`
(`sheet-` tờ sticker → tách từng món, `pr-` một món đồ, `set-` nhiều món,
`full-` giữ nguyên) cho phần còn lại. Thư viện chưa dùng hết: `cay/`,
`cay2/`, `deco/`, `vn/`, `props/`, `ui/`, `wear/`, `bg/nen-*` (tường trống
để sau này đặt đồ tách lớp).

**File gốc nặng không cần lên GitHub** (bản PNG gốc trong `images/gem2d-assets/` đã xoá khỏi repo 10/2026, gốc giữ ở Drive). Trang chỉ dùng bản WebP (~55 KB/khung).
Giữ gốc ở Drive, chỉ commit bản đã xử lý.

### Lắp studio (admin.html → tab "Lắp studio", chỉ owner)

Bảng `studio_layout` (migration `gem_studio_layout`): hai dòng `draft` / `live`,
cột `data` jsonb. RLS: `anon` + `authenticated` chỉ đọc `live`; `is_owner()`
đọc cả hai và ghi. Đã kiểm 4 vai trong transaction (rollback): khách và tài
khoản thường chỉ thấy `live`, update 0 dòng / insert bị chặn; nhân sự
(`staff`) cũng chỉ thấy `live`, update 0 dòng; owner thấy cả hai, update được.
Câu kiểm GRANT-vs-policy: không thêm dòng mới.

- `js/studio-layout.js`: định dạng + `sanitize()` (dùng cả hai phía). Ảnh chỉ
  được từ `images/studio/`, `images/products/` hoặc bucket `gem-media`; số đều
  bị kẹp; studio chỉ gán `img.src` và style, không `innerHTML` từ JSON.
- `js/studio-editor.js`: kéo để di chuyển, kéo góc để đổi cỡ (giữ tỉ lệ), nút
  tròn để xoay (hít về 0°), lớp trước/sau nhân vật, lên/xuống, lật, khung gỗ
  (cho ảnh sản phẩm), nhân bản, xoá, Ctrl+Z. Thư viện đọc
  `images/studio/assets.json` (`python3 tools/studio-assets.py --manifest .`
  sau khi thêm tranh). "Tải ảnh mới" đưa lên `gem-media` (tối đa 3 MB).
  Vùng bấm, chỗ dừng của nhân vật, Udon, điểm xuất phát cũng kéo được.
- "Lưu nháp" → `draft`; "Xuất bản" → `draft` + `live`; `studio.html?nhap=1`
  (cùng tab đã đăng nhập) xem bản nháp.
- Chưa xuất bản bố cục nào thì studio vẫn dùng dải tranh vẽ sẵn như cũ.
- **Bố cục đã lưu (profile)** — migration `gem_studio_layout_profiles`: thêm
  dòng `p-<slug>` + cột `name` (vd "Tết 2027"). Trong trình lắp: Mở (nạp vào
  để sửa), Cho chạy ngay (chép thành `live`), Xoá, Lưu vào bố cục đang mở, Lưu
  thành bố cục mới. `live.name` = tên bố cục đang chạy. Quyền không đổi: khách
  và nhân sự vẫn chỉ đọc `live` (đã kiểm lại 3 vai + id sai bị từ chối).
- Nền trống: `bg/strip-trong.webp` (`--strip-empty`, 5 tường trống nối bằng cột).
- **Cảnh ngoài cửa** (10/2026): `studio.html` mở ở mặt tiền, chạm cửa thì nhân
  vật đi tới rồi mờ dần vào studio; ô chọn nhân vật trong studio có nút "Ra
  ngoài cửa". Trong cùng lượt (sessionStorage `gem-scene`) đã vào rồi thì mở
  thẳng trong studio; link chia sẻ thiết kế cũng vào thẳng. Nền
  `bg/ngoai.webp` (`--outside <mặt tiền.png>`: tranh 1536px, hai bên nối
  thêm tường trơn giữ thớ giấy cho đủ rộng màn máy tính). Bố cục nằm trong
  cùng JSON, khoá `outside` ({ bg, items, hot: { enter }, start }); chưa lắp
  thì dùng `OUTSIDE` mặc định trong `js/studio-layout.js`. Trình lắp: nút
  "Trong studio / Ngoài cửa" đổi cảnh đang sửa; lưu / xuất bản lưu cả hai.
  Tranh mặt tiền dọc có sẵn Udon (`bg/mat-tien.webp`) chưa dùng — khổ dọc
  không hợp sân khấu ngang.
- **Thư viện thêm (10/2026):** `chuon/` 15 chuồn chuồn tre (2 tờ sticker, đã
  bỏ 6 con trùng mẫu + trùng kiểu đế), `props/ke-gia-day` và `props/thu-do-day`
  (bản đầy đồ của kệ + giá treo, góc thử đồ).
  Thêm `may/` (41 đồ may & len) và `nha/` (31 thảm, gối, bàn ghế, đèn…) từ 2
  tờ sticker; đã bỏ 10 món trùng với thư viện cũ, tách 2 hình dính nhau.
- **Nhóm trong thư viện = chỗ đặt khi lắp**, không theo tờ sticker gốc: Nội
  thất · Cây & hoa · Treo tường & trần · Đồ để bàn, kệ · Vải, gối & thảm · Đồ
  may & len · Đồ mặc · Giấy & khung · Udon · Ảnh sản phẩm. File vẫn nằm ở thư
  mục theo tờ gốc (bố cục đã lưu trỏ theo đường dẫn), chỉ `assets.json` nhóm
  lại: `FOLDER_GROUP` (mặc định theo thư mục) + `PICK` (từng file) trong
  `tools/studio-assets.py`. Thêm tranh mới → thêm tên vào `PICK` nếu không hợp
  nhóm mặc định, rồi `--manifest .`.

- **Tường trơn** (10/2026): `bg/strip-tron.webp` (`--plain <tường.png>`, 5.792px):
  phần giữa của một bức tường vẽ (1536×1024) làm thành đoạn lặp liền mạch, nhân
  5 lần, góc phòng ở hai đầu. Không cửa, không cửa sổ — chúng là món trong nhóm "Cửa &
  cửa sổ" (cỡ + chỗ đặt ban đầu đúng tỉ lệ: `START_H` / `START_Y` trong tool).
  Bố cục mới mặc định dùng nền này.
- **Mở rộng khu vực:** nút "Ngắn lại / Dài thêm" trong trình lắp, mỗi lần một
  đoạn tường (Tường trơn 1.040px, Mặt tiền 400px), tối đa 20.000px. Nền vẽ
  thành 3 phần: tranh (bỏ góc phải) + đoạn lặp liền mạch (`bg/tuong-lap.webp`,
  `bg/ngoai-lap.webp`) + góc phòng — `EXTEND` / `bgParts()` trong
  `js/studio-layout.js`, số do `--plain` in ra. Nền khác (có cửa, tranh vẽ sẵn)
  không nối dài được.
- **Trình lắp gọn lại (10/2026):** một hàng công cụ (Trong / Ngoài cửa, nền,
  Hoàn tác, thu phóng, "Khung bấm" ẩn/hiện khung xanh, "Xoá hết" món trong cảnh
  đang sửa — Hoàn tác lấy lại được); lưu / xuất bản / bố cục đã lưu gom vào
  menu "Lưu". Điện thoại: thư viện một hàng cuộn ngang ngay dưới sân khấu. Nền
  chỉ hiện loại hợp cảnh (`scene` trong `assets.json`).
- **Giấy trắng sót trong asset:** `tools/clean-white.py` (đã chạy cho giá treo
  trống, 2 bàn may, 2 tủ kệ, quầy Udon). `--loose` quét thêm bóng giấy ở đáy;
  `--ink N` cho tranh có lông / sơn trắng trùng màu giấy (Udon). Xem kết quả
  trước khi commit.
- `admin.html` / `studio.html` gắn `?v=YYYYMMDD` sau CSS/JS — điện thoại từng giữ
  bản cũ (không thấy nút Ngoài cửa). Đổi số mỗi lần sửa.
- **Kiểm tra:** `python3 tools/check-studio.py` (mặt tiền ↔ trong, phụ kiện 4×10
  khung, trình lắp: thêm / xuất bản / Xoá hết / nền theo cảnh). Supabase giả lập,
  không ghi gì thật; ảnh chụp ở `/tmp/gem-check/`.

### Góp ý thử nghiệm đợt 2 (10/2026)

- **Vuốt để đi:** người thử đều vuốt ngang thay vì chạm. Kéo ngang trên sân
  khấu = kéo cả cảnh theo ngón tay, nhân vật đi theo; thả nhanh thì đi thêm
  một đoạn. Chạm vẫn đi tới chỗ chạm. Sân khấu `touch-action: pan-y`.
- **Sheet kiểu bottom sheet (Material):** có tay nắm, kéo xuống quá 25% hoặc
  vuốt nhanh thì đóng; nội dung cuộn tới đỉnh mới kéo được. Mỗi sheet và việc
  vào studio là một bước lịch sử (`history.pushState`), nên nút / cử chỉ Back
  đóng sheet → ra mặt tiền → mới rời trang. `overscroll-behavior` chặn kéo để
  tải lại / vuốt về trang trước ngay trong studio.
- **Udon kéo thả:** kéo Udon thả lên nhân vật = vào xe đẩy, đi theo 3 giây;
  thả lên giỏ góc màn hình = nằm trong giỏ 3 giây; rồi nhảy về quầy. Chạm =
  câu gợi ý. Bộ ảnh Udon mới (`udon/`), tách nền bằng `clean-white.py --ink 5`.
- **Ảnh tham khảo ở Bàn thiết kế:** khách tải ảnh (thu nhỏ ≤1280px JPEG trong
  trình duyệt) lên kho **riêng** `gem-design` (migration `gem_design_uploads`):
  khách chỉ thêm được, tên phải là 20 ký tự ngẫu nhiên + `.jpg`, tối đa 1,5 MB;
  chỉ nhân sự xem / xoá. Đã kiểm 3 vai trong transaction: khách thêm được,
  tên sai / sang kho khác bị chặn, khách và tài khoản thường thấy 0 dòng, nhân
  sự thấy. Tên ảnh nằm ở cuối mã thiết kế (`…~<ghi chú>~<ảnh>`); trang Đơn hàng
  có nút "Xem ảnh khách gửi" (tải bằng token nhân sự). Rủi ro còn lại: ai cũng
  có thể đẩy ảnh rác vào kho (giới hạn cỡ + định dạng) — dọn tay nếu cần.
- **Sản phẩm thật trên kệ:** món có `sku` trong bố cục (hoặc kệ khu 3 của tranh
  vẽ sẵn) = chạm mở thẻ, kéo thả vào xe / giỏ là thêm vào giỏ hàng. Ảnh cắt nền
  ở `images/studio/sp/<sku>.webp` (nhóm "Sản phẩm thật" trong thư viện, tự gắn
  sku); món không có ảnh cắt nền dùng ảnh sản phẩm trong khung gỗ. Trình lắp:
  ô "Sản phẩm" gắn bất kỳ món nào với một sản phẩm (nhãn SP). Tab Sản phẩm (owner):
  dòng "Studio 2D: đang bày n chỗ" + nút "Đặt vào Studio".
- **Thiết lập từng vùng bấm** (`layout.spots`): tắt (không hiện, nút dưới cũng
  ẩn; trừ cửa vào ở mặt tiền), đổi tên VI / EN (textContent), mở trang khác
  (trang của site hoặc `https://`, kiểm bằng `linkOk`). Chọn khung trong trình lắp
  để chỉnh.
- Tên trang: **Gem Studio 2D**. Giỏ góc màn hình: xe đẩy gỗ trên nút giấy tròn
  có viền + bóng, để không lẫn với đồ trong tranh.

### Udon giáo viên (Bàn thiết kế, 10/2026)

Trên cùng bàn thiết kế: Udon đeo kính cạnh tấm bảng có **ảnh món thật** Gem đã
may, để khách hình dung món thật chứ không chỉ bản vẽ. Mở bàn → Udon nói (dáng
4) + ảnh món đang chọn. Đổi món → gõ que 2 nhịp (dáng 1↔2) rồi đổi ảnh. Chọn
tông / họa tiết → nâng kính (dáng 3) rồi gợi ý món có sẵn gần màu (`similarTo`).
Chạm bảng → ảnh món thật khác (món đó, rồi các món chắp vải trong `REAL`). Chỉ
động khi khách đổi lựa chọn, 3 giây sau về dáng chỉ bảng; giảm chuyển động thì
đổi dáng không gõ. Tranh: `udon/ud-gv-1..4.webp` (tờ `sheet-udgv`, tách nền
`clean-white --ink 5`), bảng `ui/udgv-bang.webp` (ô giấy: cách mép 9% / 12% trên
/ 26% dưới). Ảnh trên bảng là ảnh sản phẩm hiện có — vài ảnh còn chữ poster,
thay khi có buổi chụp.

Udon ở quầy: chạm không còn câu nhắc — kéo được là để khách tự khám phá.

### Góp ý đợt 4 (10/2026)

- **Nét vẽ thẳng, mượt:** trong lúc vẽ giữ toạ độ mịn (không làm tròn theo ô) và
  vẽ bằng đường cong; nhấc tay thì nét được rút gọn (Ramer–Douglas–Peucker,
  `GemPatch.settle`) rồi mới bám ô 64×64 để vào mã. Kéo thẳng = 2 điểm.
- **Bàn thiết kế thêm 5 món:** Túi Origami (lục giác 6 cánh + khoen), Túi áo
  Oxford (áo có cổ, nẹp nút, quai), Bloom Charm (5 cánh + khoen), Bookmark (dải
  dài + tua), Dây đeo cổ tay (vòng vải + móc). Kiểu: một vải / ghép hai vải /
  (Oxford, Bookmark thêm ô vuông) / theo hình vẽ. Vẽ trong `SHAPES` của
  `js/patch.js`. Hàng món thành một dòng cuộn ngang.
- **Kệ hàng một cửa sổ có tab:** Phụ kiện · Túi & sổ · Gối & quà · Tất cả. Bấm kệ
  nào mở đúng tab đó, chuyển tab tại chỗ.
- **Chọn hành động cho vùng bấm** (`spots.<id>.act`, danh sách `GemLayout.ACTS`):
  chọn nhân vật, góc nghỉ, 2hand, thử phụ kiện, kệ hàng (theo tab), bàn thiết kế,
  tủ, quầy, bảng lời nhắn, vào studio, mở trang khác, hoặc không làm gì. Để trống
  = hành động mặc định của điểm đó.

### Sản phẩm + thư viện ảnh từ database (10/2026)

Mục tiêu: thêm / sửa sản phẩm **không cần sửa code**.

**Migration** `gem_studio_assets_and_product_media` + `gem_products_shelf_seed`:
- `products.cutout` (ảnh tách nền, đứng trên kệ Studio) và `products.shelf`
  (`pegboard` / `display` / `cabinet` / null = không bày). Đã điền kệ cho 16 món
  theo `SHELVES` cũ; `set-qua` trước nằm ở cả hai kệ, giờ chỉ ở `cabinet` (mỗi món một kệ).
- Bảng `studio_assets` (src, w, h, grp, name): policy `sa_owner_all` (`is_owner()`) +
  `GRANT select, insert, update, delete` cho `authenticated`, không gì cho `anon`.
  Đã kiểm ba vai: anon → `permission denied`; đăng nhập không phải owner →
  `violates row-level security policy`; owner → ghi + đọc được. Câu kiểm
  GRANT-vs-policy không có dòng nào của `studio_assets`. (Câu kiểm hiện ra 3 dòng:
  `orders`/`order_items` INSERT như đã ghi, thêm `notes` UPDATE — có từ trước, chưa xem lại.)

**Ảnh** (`js/img-tools.js`, chạy trong trình duyệt, không cần công cụ ngoài):
- Thu nhỏ: dài nhất 1280px, WebP chất lượng 0.82 (Safari cũ không xuất WebP →
  JPEG, hoặc PNG nếu có trong suốt). Ảnh thẻ: vuông 600px cắt giữa.
- "Xoá nền trắng": lấy màu nền từ viền ảnh, loang từ mép vào những điểm gần màu đó
  (chỉ phần nối ra mép — trắng nằm trong món được giữ), viền mờ dần, cắt sát món.
  Ô "Mức xoá" chỉnh độ rộng.
- Tải lên kèm `cache-control: max-age=31536000` (tên file luôn mới nên không bao giờ đổi nội dung).

**Admin → Sản phẩm → Sửa:** ảnh chính (→ ảnh thẻ 600px + ảnh lớn đứng đầu thư viện),
thư viện ảnh (thêm nhiều, đổi thứ tự, bỏ), ảnh cắt nền (Xoá nền trắng hoặc chọn
ảnh đã tách; chỉ tải lên khi bấm Lưu), Kệ trong Studio.

**Trang Sản phẩm** (`js/catalog.js`): HTML tĩnh là bản dự phòng. Khi database trả lời
(sự kiện `gem:products` do `basket.js` phát), thẻ có sẵn lấy tên / mô tả / ảnh /
thư viện từ database, món mới được tạo thẻ trong `.product-grid[data-cat=…]` của
danh mục, tất cả xếp theo `sort_order`. `gallery.js` bắt click trên document nên
thẻ tạo sau vẫn mở lightbox; `GemBasket.bindCard` gắn giá + nút giỏ.
`GemDB.products()` chỉ gọi mạng một lần mỗi trang.

**Studio:** ảnh thẻ, ảnh cắt nền, các tab kệ đọc từ `GemBasket.info()` / `skus()`
(database); `THUMB` / `CUTOUT` / `SHELVES` trong `js/studio.js` chỉ dùng khi chưa có.

**Trình lắp:** "+ Tải ảnh" → chọn tab (có sẵn hoặc "+ Nhóm mới…"), tên, tuỳ chọn
Xoá nền trắng → thu nhỏ, tải lên, lưu vào `studio_assets`. Chọn được nhiều ảnh một
lượt (tối đa 20): bỏ bớt bằng ×, cả lượt chung một tab + một lựa chọn Xoá nền trắng,
tên lấy theo tên file; xử lý lần lượt từng ảnh, ảnh lỗi ở lại trong khung để thử lại.
Một ảnh thì đặt luôn vào cảnh; nhiều ảnh thì chỉ mở tab (đặt hết vào giữa sẽ chồng lên nhau). "Sửa thư viện": đổi
tên / chuyển tab / bỏ ảnh đã tải lên. Bỏ chỉ xoá dòng trong thư viện, file vẫn ở
Storage để bố cục đang dùng không vỡ. Tab "Sản phẩm thật" có **mọi** sản phẩm, đã
nối sẵn sku: ảnh cắt nền trước; món chưa có ảnh cắt nền xếp sau, hiện ảnh chụp với
nhãn "chưa cắt nền" (đặt vào thì thành ảnh trong khung gỗ, như "Đặt vào Studio";
món đang ẩn ghi thêm "đang ẩn") — 13/10/2026, trước đó món mới không hiện ở tab này.

**Ảnh cắt nền từ thư viện (13/10/2026):** admin → Sản phẩm → Sửa → "Ảnh cắt nền" →
**Chọn từ thư viện** (chỉ owner, vì `studio_assets` chỉ owner đọc được): lưới ảnh đã
tải lên ở Lắp studio, mới nhất trước, có ô tìm theo tên; bấm một ảnh → thành ảnh cắt
nền, Lưu là xong, không tải lại file. 3 món nến (`nen-thom-120`, `nen-cupcake`,
`nen-macaron`) đã được gán ảnh cắt nền có sẵn trong thư viện bằng SQL ngày 13/10.

**Thay ảnh trên kệ (13/10/2026):** “Xoá nền trắng” chỉ xoá được nền trắng trơn —
thử trên ảnh sản phẩm thật (poster túi / tất / nến, ảnh chụp có nền màu) thì ăn vào cả
món mà vẫn sót chữ, nên không thêm nút cắt nền tự động trong trình lắp. Thay vào đó,
**Lắp studio → “Sửa thư viện” → chạm một món trong “Sản phẩm thật”** (hoặc chọn món
đang đặt trên kệ → “Thay ảnh trên kệ…”): chạm một ảnh trong thư viện (ảnh đã cắt nền /
hình vẽ, vd tab “Ảnh sản phẩm”) hoặc “Tải ảnh đã cắt nền” (PNG / WebP, tự vào tab
“Ảnh sản phẩm” để dùng lại) →
- ảnh thành `products.cutout` của món (vẫn là món đó trong “Sản phẩm thật”, giữ sku);
- món đó đang đặt trong bố cục bằng **ảnh chụp hoặc ảnh cắt nền cũ** (trong + ngoài
  cửa) đổi sang ảnh mới, giữ chỗ và chiều cao, vẫn gắn sku (bỏ tick “Đổi luôn” nếu
  không muốn); hình vẽ khác của món giữ nguyên. Nhớ Phát hành.

**Kiểm:** `tools/check-studio.py library | product | prodlib | catalog` (Supabase giả lập có
Storage giữ file tải lên, nên kiểm được cả cỡ ảnh lẫn độ trong suốt).

### Hàng ký gửi + lựa chọn (13/10/2026)

Quyết định D22, D23. Hàng ký gửi đầu tiên: nến Tiny's Herbal (đơn 01/10, 37 món),
tất Re.socks (tồn cuối tháng 9: 44 đôi), sổ khâu tay Tiệm sổ Cún Con (chuyển từ
Văn phòng phẩm sang).

**Database** — `supabase/migrations/20261013_ky_gui_options.sql` (đã chạy, migration
`gem_ky_gui_options`):
- `products.consignor` (≤ 80 chữ, null = đồ Gem làm), `products.notes_vi/en` (≤ 4000),
  `products.options` jsonb: `{ label_vi, label_en, choices: [{ key, vi, en, note_vi,
  note_en, image, out }] }`. **`key` không bao giờ đổi** sau khi lưu: giỏ của khách
  và đơn giữ key. `out: true` = lựa chọn tạm hết.
- Hình dạng `options` kiểm bằng `product_options_ok()` trong CHECK: 1–60 lựa chọn,
  key `[a-z0-9-]`, không trùng, tên ≤ 60, mô tả ≤ 300, ảnh chỉ là
  `images/products/…` hoặc ảnh trong kho `gem-media`. Hàm chạy bằng quyền người
  ghi nên `authenticated` có EXECUTE, `anon` thì không.
- `create_order()`: món có lựa chọn thì mỗi dòng phải gửi `option` (key) → sai /
  thiếu: `need_option`, đã hết: `option_out` (cả đơn không ghi). Tên lựa chọn chụp
  vào `order_items.option_vi`. Món không có lựa chọn bỏ qua `option` — bản web cũ
  (chỉ gửi sku + qty) vẫn đặt được như trước.
- `notify_payload()` thêm `option` cho mỗi món; Edge Function `notify` (v5) in
  “Nến thơm hũ 120g · Camp Fire × 2”.
- Kiểm: câu GRANT-vs-policy vẫn đúng 3 dòng cũ. Ba vai sửa `options`: nhân sự →
  ghi được; đăng nhập không phải nhân sự → 0 dòng (RLS); anon → `permission denied`.
  `create_order` thử trong giao dịch rồi huỷ: thiếu lựa chọn, lựa chọn hết, key lạ,
  đơn thường, `option` gửi kèm món thường — đều đúng; không để lại đơn nào.

**Dữ liệu** — `supabase/migrations/20261013b_ky_gui_products.sql`, **chạy SAU KHI
MERGE** (ảnh `images/products/ky-gui-*.webp` và khối HTML phải có trên web trước):
9 món ký gửi + 3 thẻ túi tái chế + chuyển sổ Cún Con. Sinh từ một file dữ liệu soạn tay; chạy lại không sao
(`on conflict do nothing`). Đã chạy thử trong giao dịch rồi huỷ: qua mọi CHECK.
- Tiny's Herbal: **Nến thơm hũ 120g** — 13 mùi, 170.000đ (giá trên đơn ký gửi,
  Gem giữ 30%); nến cupcake 179.000đ; nến macaron 108.000đ.
- Re.socks: Tái Xinh cổ ngắn (Đen / Xám nhạt · S / M, 29.000đ) và Hà Nội sợi cà
  phê (S / M / L, 79.000đ) hiện luôn, ảnh là poster Gem tự thiết kế. Tái Xinh trơn
  (đen), Đất Nước (Tất Thắng / Suôn Sẻ), Học Đường (Bác Học / Gấu Che), hộp “Cái Thứ
  Gì” **để ẩn** đến khi nhân sự tải ảnh trong admin.
- Ảnh nến: cắt từ catalogue Tiny's Herbal (535px, đủ cho thẻ), Matcha Latte và
  Lotus Grace là ảnh nét hơn chủ shop gửi. Mô tả mùi (hương đầu / giữa / cuối) đọc
  từ nhãn hũ.
- **Túi tái chế của Gem** (cùng file, mục Phụ kiện vải vụn, ngay sau Reimagine the
  Denim): **Túi đi chơi** (6 mẫu, 80.000–300.000đ), **Túi đi chợ** (2 mẫu,
  60.000–260.000đ), **Túi đựng laptop** (250.000–400.000đ). Mỗi túi chỉ có một chiếc
  nên là một “Mẫu”: bán chiếc nào bấm Hết chiếc đó. Khoảng giá do chủ shop đưa; giá
  đúng chốt khi nhắn khách (giỏ tự ghi “từ …”). Ảnh = poster Gem tự thiết kế, ảnh
  thẻ là phần vuông của poster (bỏ logo). Ba túi jeans để trong Túi đi chơi như
  poster ghi; thẻ Reimagine the Denim giữ nguyên.

**Trang Sản phẩm:** khối `#hang-ky-gui` (`data-cat="ky-gui"`) và hai mục danh mục
ẩn sẵn, `catalog.js` hiện khi có thẻ. Nhãn “Ký gửi · …” (`.pc-consign`) dựng từ
`consignor`. Thẻ có lựa chọn: nút “Chọn mùi hương” / “Chọn cỡ” mở **bảng chi tiết**
(`gallery.js`, cùng modal với lightbox): ảnh khung vuông cố định (đổi mùi không làm
nút nhảy), giá, các ô lựa chọn (ô hết: viền đứt, không bấm được), mô tả lựa chọn,
“Thêm vào giỏ”, “Xem giỏ hàng”, Ghi chú. Chưa chọn mà bấm thêm → nhắc “Bạn chọn mùi
hương trước nhé.” Món không có lựa chọn / ký gửi / ghi chú vẫn mở lightbox cũ.

**Giỏ** (`basket.js`): mỗi lựa chọn là một dòng (`opt` trong `gem-basket`), ảnh dòng
là ảnh của lựa chọn đó. Khi database trả lời, dòng có lựa chọn đã hết / không còn bị
bỏ ra. `GemBasket.add` từ chối món có lựa chọn khi thiếu `opt` (hoặc lựa chọn đã hết).

**Lỗi đã sửa (14/10/2026): món chỉ database biết rơi khỏi giỏ khi sang trang khác.**
`load()` lúc mở trang lọc giỏ theo `CATALOG` (16 món gốc), trước khi database trả lời —
nên món thêm qua admin (cả hàng ký gửi, túi thiết kế) biến khỏi giỏ ở trang sau (huy hiệu
về 0), và lần lưu giỏ kế tiếp xoá hẳn. Giờ các dòng đó được **giữ riêng** (`waiting`),
vẫn ghi lại vào `gem-basket`, và quay về giỏ khi database trả lời (món đã gỡ thì bỏ như
cũ). Cùng lúc: dòng **thiết kế** của túi có "Mẫu" không còn bị bỏ vì "thiếu lựa chọn".
Kiểm tra: `check-studio.py choices` (sang `san-pham.html` với 3 món ký gửi trong giỏ).

**Studio (bổ sung 13/10/2026):** món có lựa chọn / ký gửi / ghi chú bày được trong
Studio. Trên kệ chỉ cần **một hình vẽ** cho cả dòng (một hũ nến cho 13 mùi, một đôi
tất cho mọi cỡ); khách chạm vào thì mở **bảng chi tiết** (`pdSheet` trong
`studio.js`) — na ná bảng ở trang Sản phẩm: nhãn “Ký gửi · …”, tên, giá, ảnh thật
(`gallery`, mũi tên khi nhiều ảnh), ô lựa chọn (chọn mùi → ảnh hũ đó + mô tả), “Thêm
vào giỏ”, Ghi chú. Ô lựa chọn, giá, ghi chú dùng chung class `.pg-*` của
`style.css`; khung bảng là `.st-pd` (`studio.css`). Điện thoại: tên + giá, ảnh, rồi
ô chọn; máy tính: ảnh trái, phần còn lại bên phải.
- Chưa chọn mà bấm thêm → “Bạn chọn mùi hương trước nhé.”, con trỏ nhảy vào ô đầu.
- **Kéo** món có lựa chọn vào giỏ → mở bảng và nhắc chọn (trước đây báo “đã vào giỏ”
  mà không vào). Món không lựa chọn vẫn kéo thẳng được.
- Ảnh trong giỏ: lựa chọn có ảnh riêng (mùi nến, mẫu túi) → ảnh đó; không có ảnh
  riêng (cỡ tất) → hình của món trên kệ, như cũ.
- Danh sách “Kệ hàng”: nút “Chọn mùi hương” mở bảng thay cho “Thêm vào giỏ”.
- Món của Gem không ký gửi / ghi chú / lựa chọn (Origami Pouch…) giữ thẻ nhỏ cũ.
- Admin bỏ chặn: chọn Kệ và “Đặt vào Studio” được cho mọi món.
- Gắn hình trên kệ vào sản phẩm: admin → Lắp studio → bấm hình → Loại “Sản phẩm” →
  chọn món → Phát hành. Hình đặt trước khi sản phẩm có trong database (vd nến,
  `tui-6` đặt 12/10) đang là “Trang trí” — phải gắn lại như vậy.
- Kiểm: `python3 tools/check-studio.py choices` (điện thoại + máy tính).

**Admin → Sản phẩm → Sửa:** “Hàng ký gửi của”, khung “Lựa chọn cho khách” (tên
lựa chọn VI / EN; mỗi ô: tên, mô tả ngắn, ảnh riêng, Còn hàng / Hết, Lên trước, Bỏ),
Ghi chú VI / EN. Danh sách ghi “Ký gửi · Tiny's Herbal · Mùi hương: 13 (1 hết)”.
Tab Đơn hàng hiện lựa chọn: “Nến thơm hũ 120g · **Camp Fire** × 2”.

**Còn treo:**
- Cỡ M của Đất Nước / Học Đường: bảng giá Re.socks ghi Đất Nước (vớ nữ) M = chân
  36–39, bảng size chung ghi M = 40–44. Ghi chú đang theo bảng giá — xem nhãn rồi
  sửa trong admin trước khi bật hai món này.
- Ảnh hũ nâu đều là cỡ 250g (nhãn in “250 grams”); ghi chú đã nói rõ hũ ở Gem là
  120g. Có ảnh hũ 120g thì thay. Lavender Linen / Rosie Blush: catalogue ghi 100g,
  đơn ghi 120g — đang theo đơn.
- Shopee của Tiny's để giá từ 199.000đ; web Gem 170.000đ theo đơn ký gửi.

**Kiểm:** Playwright với Supabase giả lập ở 375 / 768 / 1440 / 1920, VI + EN: khối
hiện 6 thẻ (4 món Re.socks ẩn không lộ), không tràn ngang, không lỗi script; luồng
mua trên điện thoại và máy tính: nút thẻ mở bảng, nhắc chọn trước, đổi ảnh + mô
tả theo mùi, ô hết không chọn được, giỏ 2 dòng Camp Fire × 2 + Matcha Latte × 1,
đơn gửi `option` đúng key; nến cupcake (không lựa chọn) thêm thẳng; Origami Pouch
vẫn mở lightbox cũ; đổi EN khi đang mở bảng. Admin ở 390 / 1280: sửa, thêm lựa
chọn (key tự sinh), Hết, lưu một PATCH, chặn Kệ, báo lựa chọn thiếu tên.
`tools/check-studio.py`: all ok.

### Bàn thiết kế — "chơi" (đợt 1, 10/2026)

Góp ý: bàn thiết kế giống tờ khảo sát, bản vẽ trông rẻ, chia sẻ chỉ là link.
Đợt 1 đổi sang *tự tay chắp*:

- **Toàn màn hình** (`openSheet(html, true)`): kéo thả trong bàn nên chỉ tay
  nắm trên cùng kéo xuống đóng được.
- **Tâm trạng** (`GemPatch.MOODS`): 5 bộ chọn sẵn (bảng vải + kiểu ghép). Tên là
  nháp, Anna đổi trong `js/patch.js`. Món mới mở ra đã mặc tâm trạng đầu.
  (25/10: mỗi bộ = 5 màu cơ bản + 3 tấm in thật, xem "Màu cơ bản, tâm trạng theo vải thật".)
- **Vải từng ô:** danh mục 45 vải = 5 tông × 9 kiểu (`KINDS`: trơn, caro, sọc,
  chấm bi, hoa nhí, ren, hoa to, ô nhỏ, thổ cẩm), id = tông × 9 + kiểu. Mã thiết
  kế thêm trường thứ 11 (sau ảnh, có thể rỗng): một chữ B64 mỗi ô. Mã cũ vẫn đọc.
  Ghi chú đơn liệt kê "vải từng mảnh: Hoa nhí hồng – đỏ ×2, …".
- **Rổ vải:** 8 mảnh trên khay `props/gio.webp`. Chạm mảnh rồi chạm ô, hoặc kéo
  thả; chạm ô khi chưa cầm gì = đổi sang mảnh kế tiếp trong rổ. "Lục rổ" lấy 8
  mảnh ngẫu nhiên; "Xáo mảnh" rải lại vải trên món.
- **May xong:** sợi chỉ chạy theo các đường may (`.pt-seam` → `.pt-thread`), món
  phồng lên, Udon reo, rồi hiện tên (`GemPatch.title`: tên tâm trạng, hoặc hai tông
  chính) + số mẫu (`serial`: băm từ mã, cùng thiết kế luôn cùng số) + thẻ.
- **Thẻ 1080×1920** vẽ bằng canvas, làm sẵn trước khi bấm (trình duyệt chỉ mở bảng
  chia sẻ ngay sau cú chạm). "Chia sẻ ảnh" gửi *file ảnh* qua bảng chia sẻ của máy;
  máy không gửi được file thì tải ảnh về + chép link. Tên người thiết kế lưu ở
  `localStorage['gem-designer']`, đi trong link `&by=` (không vào mã thiết kế), vẽ
  bằng `fillText` / hiện bằng `textContent`.
- **Link mở lại:** `studio.html?d=…&by=Linh` → "Linh đã thiết kế mẫu này" + "Đặt
  may giống vậy" / "Tự làm bản của bạn".

**Tranh đã vào (10/2026)** — `images/studio/vai/`, làm bằng
`python3 tools/design-assets.py <thư mục ảnh gốc>` (ảnh gốc không để trong repo):
- `vai-<tông>-<1..9>.webp`: 45 mẫu vải, **mỗi tấm tự khớp mép** nên lát thẳng cạnh nhau
  (`fabricPattern` trong `js/patch.js`) không thấy đường nối.
  - Trước 14/10 lát 2×2 có lật gương: caro / kẻ sọc bị gập thành hình mũi tên ở trục gương,
    hoa thành hoa văn đối xứng (Anna: "trông lộn xộn quá"). Màu riêng dùng tranh `vai-lam-*`
    nên cũng sửa theo.
  - Cách làm khớp mép: `seamless()` trong `tools/design-assets.py` (chạy trong `swatches()`;
    `--seamless` cho ảnh đã có, **chỉ chạy một lần**). Bản cuộn nửa tấm (mép của nó là phần
    giữa nên tự khớp) được vá đường nối giữa bằng phần giữa của tấm, cắt theo đường hai bản
    giống nhau nhất và đi qua nền, không cắt ngang họa tiết. Caro / sọc / caro nhỏ / thổ cẩm /
    ren cắt đúng số chu kỳ trước (giữ tỉ lệ), cuộn đúng bội chu kỳ.
  - Ngoại lệ, đã xem từng tấm: ren hồng (`vai-hong-6`) vốn tự khớp, giữ nguyên; hoa to nền
    nâu (`vai-nau-7`) hoa to bằng nửa tấm nên không cắt quanh được → dùng khối 2×2 lật gương
    thu nhỏ một nửa làm tấm.
- `dang-1..9.webp`: khuôn mảnh vải (vừa làm mask, vừa làm lớp bóng multiply) cho rổ.
- `ro-truoc.webp`: thành trước của rổ, vải đứng *sau* nó và ló lên khỏi vành.
- `mon-goi|lotcoc|scrunchie-mask/-bong.webp`: gối, lót cốc, dây buộc tóc vẽ bằng
  tranh — vải nằm trong mask, bóng của tranh nhân lên trên (`artPiece`). Gối đã lọc
  bỏ đường may vẽ sẵn để mỗi kiểu ghép tự vẽ đường may của nó. Năm món còn lại
  vẫn vẽ bằng code (nhưng dùng vải tranh).
- `mood-<id>.webp` trên nút tâm trạng; `the-khung.webp` làm nền thẻ chia sẻ.
- `udon/ud-may`, `ud-reo`, `kim-chi`: Udon ngồi may cạnh món, kim chạy theo đường
  may, xong thì Udon nhảy reo.
- Thẻ: ảnh trong SVG không tự tải khi vẽ vào canvas, nên `inlineImages()` đổi
  chúng sang data URL lúc chạy rồi mới vẽ.
- `printBody()` (họa tiết vẽ bằng code) giờ chỉ còn cho chấm tròn trong chip
  "Tự chỉnh" và làm màu tạm cho vải màu riêng lúc chưa nhuộm xong.
- Đợt tranh 2: túi Origami, túi áo Oxford, Bloom Charm, dây đeo, bookmark góc
  sách (hình vuông có vạt tam giác kẹp góc trang), lót cốc vuông. Móc / khoen
  kim loại tách ra lớp `-top` vẽ đè lên vải (`PIECES` trong `design-assets.py`).
  Kiểu "Ghép hai vải" theo món thật: Origami xen kẽ cánh, Oxford hai nửa,
  Bloom = cuống + nút + nụ giữa / hai nụ bên, bookmark chia theo đường chéo.
- **Lót cốc tròn / vuông:** cùng sản phẩm (`sku lotcoc`), hai dáng `lotcoc` /
  `lotcocv`; nút "Dáng" chỉ hiện ở lót cốc. Ghi chú đơn ghi rõ "Lót cốc tròn" /
  "Lót cốc vuông".
- **Màu riêng (color picker):** nút "Màu riêng" ở rổ → bảng trượt từ dưới lên (22/10) với chọn màu của máy + 8
  màu gợi ý (25/10: thành 27 màu cơ bản) → "Nhuộm vào rổ": rổ thành 9 kiểu vải của màu đó. Nhuộm ngay trong
  trình duyệt từ tranh vải xanh lam (`customSrc`): điểm xanh nhận sắc mới, độ đậm
  so với chính tranh đó; nền kem, ren trắng, lá xanh giữ nguyên. Mã thiết kế thêm
  trường 12: `<kiểu 0-8><hex>` cách nhau bằng dấu chấm (tối đa 19 màu); mỗi ô dùng
  chữ 45+ trỏ vào danh sách đó. Ghi chú đơn: "Hoa nhí màu riêng #7a4fa0 ×2".
  Tên thẻ khi phần lớn ô là màu riêng: "Sắc tím". Lời hứa kèm: Gem tìm vải gần màu
  nhất và nhắn ảnh duyệt trước khi may.

**Sửa theo góp ý (10/2026):**
- Chọn tâm trạng chỉ đổi vải, giữ kiểu ghép đang chọn (`applyMood(d, mood, true)`).
  Ít ô thì vải có thể khớp nhiều tâm trạng: tâm trạng khách bấm được nhớ
  (`d.moodId`) và đi trong link (`&m=`).
- May xong: trang cuộn lên món trước rồi mới may (thấy Udon may + reo), cuộn
  xuống thẻ sau khi reo xong.
- Tên mẫu sửa được (ô nhập ngay trên thẻ); tên riêng vẽ lên thẻ và đi trong link
  (`&t=`, tối đa 40 ký tự, chỉ hiện bằng `value` / `fillText`).
- Giỏ hàng (góc + danh sách + hình bay vào giỏ) dùng hình thật: thiết kế riêng
  → SVG của thiết kế, món có sẵn → ảnh cắt nền hoặc ảnh sản phẩm; sprite cũ chỉ
  còn làm dự phòng. Đồ trong giỏ cũng nằm trong xe nhân vật đẩy (`.st-cargo`, vành
  xe đo từ tranh: `CART_RIM`). (Ảnh cắt nền nào được chọn: xem "Studio: góp ý đợt 5".)

**Xếp lại phần dưới (10/2026):**
- Udon giáo viên ngồi ở góc dưới bên trái món (`.pt-stage .gv-udon`); câu của Udon
  là bóng thoại ngay dưới món (`.gv-say`), nhường chỗ cho hướng dẫn khi đang cầm
  vải hoặc đang vẽ (`.pt-hint`). Ảnh món thật là tấm polaroid ghim góc trên bên
  phải (`.gv-polaroid`): chạm để phóng to, nút › xem món khác. Udon tạm ẩn khi
  Udon ngồi may xuất hiện.
- Bỏ hẳn chip "Tông màu" / "Họa tiết": tâm trạng + rổ + Màu riêng thay thế. Thêm
  tâm trạng "Gem chọn giúp": bỏ vải từng ô, tông và họa tiết = Gem chọn.
- "Theo hình mình vẽ": vẽ thẳng lên món — canvas trong suốt phủ lên hình món, chỉ
  vẽ nét đang kéo; nét xong vào SVG của món (nằm trong hình món, có bóng). Thanh
  bút ngay dưới món.
- "Tự chỉnh" thành **Tờ nhắn gửi Gem**: giấy kraft có ghim, chất vải dạng nhãn may,
  lời nhắn trên giấy kẻ dòng (Dancing Script), ảnh tham khảo là polaroid trống.

**Góp ý tiếp (10/2026):** đường may gợi ý mờ đi (`stroke-opacity 0.4`); đồ trong xe
chìm sâu hơn dưới vành; polaroid phóng to tự thu lại khi chạm chỗ khác; tự vẽ có
vải nền (kiểu "tuve" có 1 ô vải: chạm / kéo mảnh trong rổ vào; tẩy vẽ lại vải nền);
thẻ sau May xong có nút "Đặt Gem may" + giá riêng.

**Ghép theo nét vẽ (kiểu `net`, 10/2026):** nét vẽ của khách cắt món thành mảnh.
`netRegions()` trong `js/patch.js`: làm mượt nét như trên màn hình, đầu nét hở
trong 3.2 ô (lưới 64) thì "hít" vào mép / nét gần nhất / điểm đầu của chính nó,
vẽ nét thành tường trên lưới 160×160, loang tìm vùng kín. Vùng < 0,8% diện tích
gộp vào vùng bên cạnh; tối đa 12 mảnh (`NET_MAX`, Udon báo khi phải gộp). Mảnh
đánh số từ trên-trái, nên cùng nét = cùng mảnh = mã thiết kế không cần lưu gì
thêm (nét + vải từng ô đã có). Chạm (không kéo) trên canvas = chạm mảnh bên dưới;
vẽ thêm nét thì vải cũ giữ cho các mảnh đầu, mảnh mới lấy vải từ rổ (`refit`).
Ghi chú đơn: "cắt N mảnh theo nét vẽ (xem hình)". Chưa tính phụ phí. Lưu ý: với
món hẹp (Bloom, dây đeo) vùng nằm ngoài hình món vẫn tính là một mảnh.

**Chưa làm (đợt 2–3):** vải thật dạng "Mảnh hiếm" (bảng `fabrics` + admin), tường
thiết kế của khách, Thiết kế của tháng.

### Đàn tranh ngoài cửa (13/10/2026)

Chọn giữa "đàn tranh ngoài cửa" và "chụp ảnh check-in gắn chibi": làm đàn tranh trước
vì nhẹ nhất — không xin quyền camera, không tải file âm thanh, không xử lý ảnh lớn
trên điện thoại. Check-in để sau (nếu làm: `<input type="file" capture>` + canvas,
dùng lại phần thẻ chia sẻ của Bàn thiết kế, ảnh không rời máy khách).

- **Bật:** Lắp studio → **Ngoài cửa** → chọn hình đàn tranh → Loại **Khu vực** (hoặc một
  **Khung bấm**) → Khi
  bấm **Chơi đàn tranh** (`dantranh` trong `ACTS`) → Phát hành. Nhãn mặc định "Đàn
  tranh" (đổi ở "Tên hiện"). Đặt được cả trong studio.
- **Bảng đàn** (`zitherSheet` trong `js/studio.js`, CSS mục `ĐÀN TRANH`), toàn màn hình
  (13/10, sau góp ý "phím hơi dễ gảy lẫn"): **16 dây** (truyền thống, mặc định, Rê³ → Rê⁶)
  hoặc **19 dây** (đàn cải tiến, La² → Mi⁶), chọn ở đầu bảng. Hàng dây chia hết chiều cao
  màn hình (điện thoại 390×844: 36 px / dây với 16 dây, 30 px với 19 dây). Tên nốt (Đô Rê Mi
  Sol La, Đô tô xanh) ở đầu dây, tắt được. Nút giỏ hàng ẩn khi đang chơi (nó che mấy dây cao).
- **Đàn tranh Việt Nam, không phải cổ tranh:** lên dây Bắc theo ngũ cung Sol La Đô Rê Mi (cổ
  tranh Trung Quốc thường lên Rê Mi Fa# La Si); dây thép, tiếng sáng (`ZT_BRIGHT` 0,42, lọc
  9,5 kHz); **rung** bật sẵn (chậm, rộng: 4,6 Hz, ±34 cent, vào sau ~0,2 giây).
- **Bản 3 (13/10, góp ý "Fa với Si hơi khó chuyển", tham khảo một trang cổ tranh trên mạng
  nhưng làm khác đi):**
  - **Vùng nhấn:** đàn thật tay phải gảy bên phải nhạn, tay trái nhấn bên trái nhạn. Dây nào
    nhấn ra nốt *không dây nào có* thì có chữ nhỏ viền đứt ngay bên trái nhạn (dây Bắc: "Fa"
    trên dây Mi, "Si" trên dây La). Chạm trong khoảng ≤ 96 px bên trái nhạn (không tính ô tên
    dây) = gảy nốt nhấn luôn, có tiếng luyến ngắn (~0,1 giây) và **giữ** ở nốt đó khi buông.
    Vuốt qua vùng này vẫn ra dây buông. Giữ ngón sau khi gảy (bên phải nhạn) vẫn luyến lên rồi
    về như bản 2. Trang tham khảo dùng giữ phím Space + gảy; mình theo vị trí tay trên đàn.
  - **Lên dây** (`ZT_HOI`): Bắc (Sol La Đô Rê Mi, mặc định) · Nam (Sol Si♭ Đô Rê Fa — Nam Ai,
    Nam Xuân) · Đảo (Sol La Đô Rê Fa). Đổi dây = dây Mi / La lên nửa cung, như dời nhạn; nhấn
    lên nốt kế tiếp trong 7 nốt của hơi (Bắc: Mi → Fa, La → Si · Nam: Sol → La, Rê → Mi♭ ·
    Đảo: La → Si♭, Rê → Mi). Nguồn: diễn đàn Đam San, Nhạc cụ Tiến Mạnh — **chưa phải giáo
    trình, cần người chơi đàn ở Gem nghe lại**; hơi Nam thật có nốt non / già (lệch dưới nửa
    cung) chưa làm. Dây Oán chưa có nguồn đáng tin nên chưa làm.
  - **Tông** −/+ từng nửa cung (±6), hiện "Tông Rê" (EN "Key D"); tên nốt giữ nguyên (Đô
    vẫn là nốt chủ, kiểu "đổi tông" khi hát). Mỗi lần bấm gảy dây Đô giữa đàn cho nghe tông mới.
  - **Tên nốt:** Đô Rê Mi · Hò Xự Xang · Ẩn. Hò Xự Xang tính từ Hò = Sol: Hò Xự Xang Xê Cống
    = Sol La Đô Rê Mi, Xư = Si♭, Phan = Fa (theo bài Viện Âm nhạc về Dạ cổ hoài lang: Hò Xự
    Xư Xang Xê Cống Phan cách nhau 0-2-3-5-7-9-10 nửa cung). Nốt không có tên cổ (Si, Mi♭)
    thì ghi kiểu Đô Rê Mi. Dây Hò tô xanh thay dây Đô. **Cũng cần người chơi đàn xác nhận.**
  - **Bàn phím máy tính:** A S D F G H J K L ; rồi Q W E R T Y U I O (dây trầm → cao), Shift
    = nhấn. Tên phím hiện trên dây sau lần gõ đầu. Gõ khi đang ở ô chọn thì không gảy.
  - Lựa chọn của khách (16/19, dây, tông, tên, rung) nhớ trong `localStorage['gem-zt']`.
  - Chạm dây hiện ô xanh dương (góp ý 13/10): lớp tô mặc định của Chrome điện thoại cho nút
    (`rgba(51,181,229,0.4)`) — mỗi dây là một `<button>`. Tắt bằng `-webkit-tap-highlight-color:
    transparent` cho cả `.zt-wrap`; nút tông / 16-19 có màu `:active` riêng thay vào.
- **Gảy:** dây kêu khi ngón **băng qua đường dây**, không phải mép hàng — ngón đặt trên dây
  rung nhẹ, hay lướt giữa hai dây, không gảy thêm. Vuốt nhanh vẫn kêu đủ từng dây đi qua.
  Chạm = gảy một dây; Tab + Enter cũng gảy; cú click cuối mỗi lần chạm / giữ bị bỏ (đã kêu
  lúc ấn). "Rải dây" chạy một lượt hết số dây đang chọn.
- **Tiếng:** Web Audio, thuật toán dây gảy Karplus–Strong tính một lần cho mỗi cao độ lúc
  gảy lần đầu (~2,4 giây), `playbackRate` chỉnh cao độ chính xác (lệch tối đa ~1,4 cent).
  Compressor để gảy dồn không rè. iPhone (Safari 17+): `navigator.audioSession.type =
  'playback'` để kêu cả khi gạt im lặng; máy cũ hơn thì dòng nhắc "Không nghe tiếng?…".
- Tắt hiệu ứng: dây không rung hình, tiếng vẫn có.
- Dùng **"Khung bấm"** ngoài cửa (Khi bấm "Chơi đàn tranh") cũng được. Lỗi đã sửa
  13/10: nhãn của mọi khung ngoài phố (trừ cửa) đưa khách vào studio trước — `visit()`
  coi nó như nút điều hướng. Giờ khung nằm ngoài phố thì mở ngay tại chỗ.
- **Thanh dưới ngoài phố** (13/10, khách báo "trên iPhone chỉ thấy bên phải cửa, không
  sang được chỗ đàn"): điện thoại dọc chỉ thấy ~740 px quanh cửa, đàn ở x 281–855 nằm
  ngoài khung hình, và thanh dưới chỉ có "Vào studio". Vuốt ngang / chạm sàn bên trái vẫn đi
  được (đã thử bằng ngón tay giả lập), nhưng không có gì báo bên trái còn đồ. Giờ
  `streetNav()` thêm nút cho mọi **Khung bấm** / **Khu vực** ngoài phố có việc để làm (bỏ
  "Không làm gì"), theo thứ tự trên phố quanh nút "Vào studio" (bên trái cửa thì đứng trước),
  mỗi việc một nút, tên lấy từ "Tên hiện". Bấm = đi tới đó và mở luôn. Vào studio thì
  các nút này rời thanh.
- **Kiểm trên nền tảng khác (13/10):** WebKit (lõi Safari, bản WebKitGTK 2.52 trên Linux —
  không có iPhone thật) + Chromium cỡ Android 360 / 412, iPad dọc / ngang, điện thoại
  ngang, máy tính: không lỗi script, không tràn ngang, đàn mở đủ 16 / 19 dây. Firefox
  không cài được (mạng chặn). Safari < 15.4 không hiểu `svh` / `:has()`: mọi dòng `svh`
  trong `css/studio.css` có dòng `vh` đứng trước. **Còn lại:** điện thoại xoay ngang (cao
  ~330 px) chỉ thấy ~7 dây, phải cuộn bảng ở mép ngoài dây; iOS vuốt từ mép trái màn hình
  là "Quay lại" của Safari (không chặn được bằng JS).
- **Kiểm:** `tools/check-studio.py zither` (đếm lời gọi Web Audio, không nghe thật), máy
  tính + điện thoại (ngón tay thật qua CDP): 16 dây có tên, hàng ≥ 30 px nằm trọn màn hình,
  chạm, ngón rung trên dây / lướt giữa hai dây không gảy thêm, vuốt đủ 16, giữ Mi → Fa
  (×1,0595), giữ La → Si (×1,1225), buông không gảy thêm, Enter, chữ nhỏ Fa / Si đúng dây,
  chạm "Fa" / "Si" ra ngay nốt nhấn, chạm tên dây ra dây buông, vuốt qua vùng nhấn ra dây buông,
  19 dây từ La, Rải dây 19 + rung, dây Nam / Đảo, tông +2 / chặn ở +6 / về Đô, Hò Xự Xang, ẩn
  tên, lưu lựa chọn rồi mở lại đúng như cũ, phím A / Shift+S / gõ trong ô chọn, EN, nút giỏ ẩn
  rồi hiện lại, không tràn ngang.
- **Thanh dưới ngoài phố** (13/10, khách báo "trên iPhone chỉ thấy bên phải cửa, không
  sang được chỗ đàn"): điện thoại dọc chỉ thấy ~740 px quanh cửa, đàn ở x 281–855 nằm
  ngoài khung hình, và thanh dưới chỉ có "Vào studio". Vuốt ngang / chạm sàn bên trái vẫn đi
  được (đã thử bằng ngón tay giả lập), nhưng không có gì báo bên trái còn đồ. Giờ
  `streetNav()` thêm nút cho mọi **Khung bấm** / **Khu vực** ngoài phố có việc để làm (bỏ
  "Không làm gì"), theo thứ tự trên phố quanh nút "Vào studio" (bên trái cửa thì đứng trước),
  mỗi việc một nút, tên lấy từ "Tên hiện". Bấm = đi tới đó và mở luôn. Vào studio thì
  các nút này rời thanh.
- **Kiểm trên nền tảng khác (13/10):** WebKit (lõi Safari, bản WebKitGTK 2.52 trên Linux —
  không có iPhone thật) + Chromium cỡ Android 360 / 412, iPad dọc / ngang, điện thoại
  ngang, máy tính: không lỗi script, không tràn ngang, đàn mở đủ 16 / 19 dây. Firefox
  không cài được (mạng chặn). Safari < 15.4 không hiểu `svh` / `:has()`: mọi dòng `svh`
  trong `css/studio.css` có dòng `vh` đứng trước. **Còn lại:** điện thoại xoay ngang (cao
  ~330 px) chỉ thấy ~7 dây, phải cuộn bảng ở mép ngoài dây; iOS vuốt từ mép trái màn hình
  là "Quay lại" của Safari (không chặn được bằng JS).
- **Kiểm:** `tools/check-studio.py zither` (đếm lời gọi Web Audio, không nghe thật), máy
  tính + điện thoại (ngón tay thật qua CDP): 16 dây có tên, hàng ≥ 30 px nằm trọn màn hình,
  chạm, ngón rung trên dây / lướt giữa hai dây không gảy thêm, vuốt đủ 16, giữ Mi → Fa
  (×1,0595), giữ La → Si (×1,1225), buông không gảy thêm, Enter, 19 dây từ La, Rải dây 19
  + rung, ghi chú Fa / Si, tắt tên nốt, nút giỏ ẩn rồi hiện lại, EN, không tràn ngang.

### Hướng dẫn trong Studio + chuông cửa (13/10/2026)

Thay 2 câu chào tự tắt (6–7 giây, mỗi máy một lần, không xem lại được) — khách báo không
biết bên trái cửa có đàn tranh. Theo NN/g (mobile onboarding, instructional overlays,
onboarding vs contextual help) và tài liệu làm game: không tour nhiều bước; mỗi lần một gợi
ý, đúng lúc cần, tự tắt khi khách làm đúng việc đó, luôn có nút tắt, không chặn thao tác, và
luôn xem lại được. Code: mục `GUIDE` + `THE SHOP BELL` trong `js/studio.js`, CSS mục `GUIDE`.

- **Gợi ý lần đầu** (thẻ giấy viền đứt giữa cảnh, chạm xuyên qua được, trừ ✕ và "Bỏ qua
  hướng dẫn"):
  - `swipe` — ra phố: "Vuốt sang trái, phải để đi dạo." (chấm tròn trượt giữa ‹ ›; máy tính:
    "Kéo chuột hoặc bấm phím ← →"). Tắt khi khách đi lần đầu (vuốt, chạm sàn, ← →, nhãn mép,
    nút dưới).
  - `door` — 1,5 giây sau lần đi đầu: "Chạm vào cửa để vào studio. Ngoài này còn có đàn tranh
    để chơi và góc phân loại rác để bạn thử tài." (vế sau kể những gì ngoài phố đang có: chỗ
    "Chơi đàn tranh", góc "Phân loại rác" — 23/10). Tắt khi vào cửa / mở bảng.
  - `inside` — trong studio, sau lời chào: "Chạm một món để xem tên, chạm lần nữa để mở."
    (máy tính: "Rê chuột…, bấm để mở"). Tắt khi mở bảng đầu tiên.
  - Ghi trong `localStorage['gem-guide']` = `{seen: {swipe, door, inside}, off}`, theo trình
    duyệt (ẩn danh / xoá dữ liệu / máy khác thì thấy lại). Gợi ý cho tính năng mới sau này =
    id mới → khách cũ chỉ thấy đúng cái mới. ✕ tắt một gợi ý; "Bỏ qua hướng dẫn" tắt hết.
  - Tắt hiệu ứng: chấm tròn đứng yên.
- **Nhãn mép màn hình** (luôn có): chỗ gần nhất đang khuất mỗi bên ("‹ Chơi đàn tranh",
  "Vào studio ›"), lấy từ mọi Khung bấm / Khu vực / điểm bấm có việc để làm, mỗi việc một
  nhãn. Chạm = đi tới, nhãn của chỗ đó nhún lên. Chỗ đã gần khuất (giữa cách mép < 50 px) thì
  nhãn gốc ẩn đi, nhường nhãn mép (trước đây nhãn gốc bị cắt nửa ở mép).
- **Nút "?"** góc dưới trái (đối xứng nút giỏ): bảng "Cách chơi" — cách đi, cách mở, nhãn mép;
  "Ở đây có gì" + "Đi tới" từng chỗ của cảnh đang đứng; "Xem lại hướng dẫn từ đầu".
- **Chuông cửa + lời chào:** mỗi lần đi qua cửa vào studio: tiếng chuông đồng nhỏ gõ 2 tiếng
  (G6 rồi E6, mỗi tiếng 4 họa âm sine tắt dần — Web Audio, không file) và Udon nói "Chào mừng
  bạn đến Gem Studio 2D!" (3,2 giây), rồi mới tới gợi ý `inside` (lần đầu). Điện thoại chỉ cho
  phát tiếng trong một cú chạm, nên cú chạm vào cửa "mở khoá" âm thanh (`bellReady`), chuông
  kêu khi cảnh trong hiện ra. iPhone: chuông theo nút gạt im lặng (`audioSession` "ambient");
  đàn tranh vẫn "playback". Tải lại trang khi đang ở trong: không chào lại, không chuông
  (bong bóng chào che các nhãn phía trên trong 3 giây — chỉ đáng khi vừa bước vào).
- **Kiểm:** `tools/check-studio.py guide` (điện thoại + máy tính): gợi ý vuốt + chạm xuyên
  qua, vuốt là tắt và lưu, gợi ý cửa có đàn tranh, nhãn mép đi tới đàn, chuông (8 oscillator)
  + lời chào, gợi ý trong studio, "?" + "Đi tới", lần sau không gợi ý / không chuông, xem lại,
  bỏ qua, ← trên máy tính, ✕, EN, tắt hiệu ứng. Các nhóm kiểm khác tắt hướng dẫn (`GUIDE_OFF`).

### Kho vải — vải thật ở Bàn thiết kế (14/10/2026)

Anna chọn phương án B (mockup trong buổi bàn 14/10): rổ vải ở Bàn thiết kế chỉ có **vải thật
Gem đang có**, nhân sự tự thêm tấm mới trong admin.

- **Database** (`supabase/migrations/20261014_kho_vai.sql`, đã chạy):
  - `fabrics`: tên VI/EN, tông (5 họ màu của Bàn thiết kế), hoa văn (9 kiểu), chất liệu,
    ảnh vuông 320px, `in_stock`, `is_visible`, `sort_order`.
    - Ai cũng **đọc** được, kể cả tấm đã hết, để thiết kế cũ vẫn hiện đúng ảnh. Chỉ
      `is_staff()` được **ghi**.
    - Cột `img` có ràng buộc: chỉ nhận đường dẫn `images/…` trong repo hoặc URL kho
      `gem-media`.
  - `fabric_private`: **chỗ để** từng tấm. Chỉ nhân sự đọc/ghi; `anon` không có GRANT nào.
    Chỗ để nằm bảng riêng vì RLS lọc dòng chứ không lọc cột.
  - Đã kiểm cả ba vai, có dữ liệu thật:
    - khách: đọc chỗ để hay ghi đều bị chặn ở GRANT;
    - đăng nhập nhưng không phải nhân sự: đọc được 0 chỗ để, sửa được 0 dòng;
    - nhân sự: đọc/ghi được, tấm mới nhận số 72.
  - Câu kiểm GRANT-vs-policy: không có dòng nào của hai bảng này.
- **71 tấm nhập sẵn** (`20261014b_kho_vai_seed.sql`, đã chạy):
  - Nguồn: 94 ảnh Drive "Vải". A = phòng lớn, tủ trưng bày vàng; B = phòng nhỏ, ngăn dưới
    cùng tủ vải to. Bỏ các ảnh trùng tấm.
  - Ảnh nằm ở `images/studio/vai-that/` (khoảng 1,8 MB), làm bằng `tools/kv-swatches.py`.
  - Tên, chất liệu, hoa văn là **đoán từ ảnh**: Anna sửa trong admin.
  - **Lọc lại 14/10** (`20261014d_kho_vai_gop.sql`): Drive có 2–3 ảnh cho một số tấm (gần,
    xa, mặt trái), seed đã tính mỗi ảnh một tấm. Xoá 5 dòng trùng (3→2, 16→15, 14→12,
    57→59, 53→41), còn **66 tấm**. Mã thiết kế cũ có `r3`… vẫn hiện đúng vải nhờ bảng
    `MERGED` trong `js/patch.js`.
  - **Màu thật:** "Caro xanh lá" là xanh lá + trắng kem (Anna 14/10), ảnh chụp ra ô sáng xanh
    bạc hà vì đèn cửa hàng. `WHITE` trong `tools/kv-swatches.py`: phần sáng nhất (1/5) của ảnh
    được đưa về màu thật, phần còn lại theo đó. Tấm nào lệch màu thì thêm một dòng vào `WHITE`
    rồi chạy lại riêng ảnh đó (`python3 tools/kv-swatches.py <thư mục ảnh> <tên ảnh>`).
  - **Vải kẻ / caro vẽ lại cho thẳng** (Anna 14/10: "pattern vải thật vẫn lệch, chỉnh cho thẳng
    như vải vẽ, không được thì vẽ lại"). Đường kẻ trong ảnh cong theo nếp vải; thử nắn thẳng
    chính ảnh (dò pha từng đường kẻ) thì chỉ tấm sọc đen trắng ra đẹp, các tấm có nếp gấp bị rách
    hình. Nên 6 tấm được **dệt lại** từ số đo (`DRAWN` trong `tools/kv-swatches.py`): lưới 1 cm
    đặt lên ảnh để đếm, màu lấy từ ảnh; sợi dọc / sợi ngang theo dải cm, chỗ hai màu bắt chéo là
    vân chéo twill (ô giữa caro, răng cưa houndstooth tự ra). Caro trám là vải in nên vẽ thêm ô
    vuông. Chỉ ảnh lớn cho bàn thiết kế (`lon/`) là bản vẽ (photo_k 3, `20261015c_ke_ve_lai_xoay_vai.sql`); thẻ Kho vải vẫn là ảnh
    thật. Sáu tấm: Caro xanh lá, Sọc đen trắng, Ô nhỏ xanh coban, Kẻ ô nâu đen, Nhung đen kẻ sọc,
    Caro lớn xanh đen. Ba tấm sau là bản gần đúng (hoạ tiết phức tạp) — tấm nào chưa giống thì
    sửa dải màu trong `DRAWN` rồi chạy lại riêng ảnh đó.
  - **Vải kẻ / caro chụp nghiêng thì xoay thẳng** trước khi cắt ảnh (Anna 14/10: "kẻ dọc
    nhưng chụp bị chéo"). Góc đo bằng độ sắc của đường chiếu dọc / ngang (lần lượt thử từng
    góc, lấy góc mà các đường kẻ thẳng hàng nhất). Đã xoay: #46 −45° (đổi tên "Kẻ ô nâu
    đen"), #13 −25° ("Caro lớn xanh đen"), #63 −3,8°. Vải chéo thật (twill #62, hạt trám
    #68) giữ nguyên.
- **Đợt 3: 57 tấm "Phòng lớn, sau cửa treo đồ"** (22/10/2026, `20261022_kho_vai_sau_cua.sql`):
  - Nguồn: 60 ảnh trong thư mục Drive cùng tên (tên ảnh gốc `IMG_20261021_<giờ>[_edit].jpg`,
    trong script là dòng `C-<giờ>`). Ba tấm chụp hai lần đã bỏ: 145415 (= 145309),
    145600 (= 145509), 152252 (= 152320). So với 66 tấm cũ không có tấm nào trùng chắc chắn;
    "Đỏ huyết dụ" gần màu "Đỏ đô" nhưng vải trơn thì ảnh không phân biệt được, nên vẫn giữ.
  - Thêm 57 dòng (id tiếp theo, sort_order 720–1280), chỗ để "Phòng lớn, sau cửa treo đồ".
    Chạy được hai lần (tấm nào đã có ảnh thì bỏ qua). **Chạy sau khi merge**: ảnh phải lên
    trước, không thì rổ vải hiện ô trống.
  - Phòng này sáng hơn hai phòng cũ, nên ảnh không làm sáng thêm (`LIFT['C']`): lần đầu làm sáng
    như A/B thì vàng rêu thành vàng chanh, cam đất thành cam san hô. Ba tấm trắng (camera chụp
    thành xám nhạt) đưa về trắng bằng `WHITE`. Vàng / cam xếp vào "Nâu đất".
- **Xử lý ảnh** (cùng một cách ở `tools/kv-swatches.py` và `GemImg.fabric` trong
  `js/img-tools.js`):
  - **Vải trơn** được vẽ lại cho phẳng hẳn: màu của chính tấm vải (trung vị, nên nếp gấp
    không kéo lệch) nhân với thớ sợi của nó (chi tiết nhỏ nhất của ảnh). Satin/lụa/nhung giữ
    chút bóng mềm; nhung tăm/thun gân giữ gân.
  - **Vải hoa văn** chỉ làm đều chỗ sáng chỗ tối. Nếp gấp làm méo hoa văn thì **không sửa**:
    vẽ lại thì không còn là vải thật.
  - Sau đó làm sáng kiểu "C" (Anna duyệt 14/10):
    - bớt ám vàng đỏ của đèn, đo trên toàn bộ ảnh từng phòng, giữ 60% (phòng B lệch đỏ rõ:
      R 125 / B 109); vải kem/be thì không bớt ám, kẻo ngả xanh bạc hà;
    - nâng sáng (phân vị 97 lên khoảng 0,9, tối đa ×1,35), gamma 0,94, độ tươi ×1,06.
  - Trên món, lớp bóng vẽ (`mon-*-bong`) phủ 60% thay vì 80% khi món có vải thật. Ảnh thật đã
    có bóng sẵn; phủ 80% thì vải trông tối, cũ.
- **Mã thiết kế:** vải thật là khoá `r<id>`, nằm chung danh sách `d.cus` với màu riêng
  (`{r: id}`, field 12 ghi `r12`).
  - 45 vải vẽ cộng màu riêng cộng vải thật vẫn tối đa 64 chữ.
  - Mã cũ (vải vẽ) đọc và vẽ y như trước.
  - Tấm không còn trong kho thì vẽ màu trơn của họ màu, tên ghi "Vải #id".
  - Dòng đơn hàng ghi tên thật; tấm đang hết có "(đã hết)"; bỏ "chất vải: Gem chọn" khi mọi
    mảnh đều là vải thật.
- **Bàn thiết kế** (`js/studio.js`):
  - Lần mở đầu chờ tối đa 1,5 giây để danh sách vải về; danh sách được tải từ lúc vào trang.
  - Rổ có 8 tấm đang còn và đang hiện. Chip lọc theo tông (kèm số tấm). "Lục rổ" đi lần lượt
    qua mọi tấm của lọc đang chọn.
  - Tâm trạng tự chọn tấm thật gần nhất: cùng tông và cùng hoa văn, rồi cùng nhóm hoa văn,
    rồi cùng tông (`nearReal`). (25/10: tâm trạng ghi đích danh 3 tấm in; `nearReal` chỉ còn
    thay tấm đang hết / đang ẩn.)
  - Cầm một tấm thì gợi ý ghi cả chất liệu. Dòng "Vải trên món: …" nằm dưới món.
  - Database có ít hơn 8 tấm, hoặc không trả lời: dùng lại vải vẽ như trước.
- **Admin → Kho vải** (mọi nhân sự):
  - Lưới thẻ: ảnh, tên, `#id`, tông · hoa văn · chất liệu, chỗ để. Chip lọc: Tất cả / 5 tông
    / Đang hết / Đang ẩn. Nút Còn ↔ Hết.
  - Sửa / "+ Thêm vải": chụp hoặc chọn ảnh, kéo khung vuông, chỉnh cỡ khung và độ sáng
    (±30). Ô "Làm phẳng" mặc định theo hoa văn: Trơn thì "vẽ lại phẳng", khác thì "làm đều
    sáng tối", có thêm "giữ nguyên". Xem trước ảnh khách sẽ thấy.
  - Bấm Lưu thì tải ảnh 320px WebP lên `gem-media`, ghi dòng, rồi ghi chỗ để; chỗ để không
    đổi thì không ghi lại.
  - Xoá có hỏi lại, và nhắc rằng hết vải thì bấm "Hết" chứ đừng xoá.
- **Admin → Đơn hàng:** đơn có thiết kế riêng hiện khung **"Vải cần lấy"**: ảnh, tên, số mảnh
  (nhân số lượng ở dòng "Thiết kế riêng × 2 — …"), chỗ để. Lấy từ link `studio.html?d=` trong
  ghi chú đơn, nên `admin.html` nạp thêm `js/patch.js`.
- **Kiểm:**
  - `tools/check-studio.py vai`: rổ thật, ảnh trên món, lớp bóng 60%, "Vải trên món", chip
    tông, lục rổ, tấm hết/ẩn không ra, chất liệu khi cầm, đắp lên ô, mã đọc lại, dòng đơn, link
    chia sẻ, không bao giờ hỏi `fabric_private`, database rỗng thì dùng vải vẽ.
  - `tools/check-studio.py kho`: thẻ, lọc, Còn → Hết, thêm mà không có ảnh, khung vuông kéo
    được, vải trơn thì nếp biến mất còn "giữ nguyên" thì vẫn còn, tải 320px WebP, chỗ để, sửa,
    xoá, đơn có "Vải cần lấy" (đếm 18 mảnh).
- **Kho vải cho khách** (bước 2, 14/10):
  - Mở từ nút "Kho vải" ở rổ vải trên Bàn thiết kế, hoặc từ một "Khu vực" mà owner chọn hành
    động "Kho vải" trong Lắp studio (act `khovai`).
  - Lưới mọi tấm đang còn (ảnh, tên, chất liệu), chip lọc theo tông. Chạm để chọn hoặc bỏ;
    chọn tối đa 8 tấm, tấm thứ 9 thì báo "Rổ đầy".
  - Thanh dưới hiện các tấm đã chọn và nút "Ghép thử": các tấm đó thành rổ vải và được đắp lên
    món. Kiểu "Ghép theo nét vẽ" thì vải xếp theo các vùng đã vẽ, còn kiểu "Theo hình mình vẽ"
    chỉ thay rổ.
  - "‹ Về bàn thiết kế" giữ rổ cũ.
  - Code: `khoSheet` / `khoClick` trong `js/studio.js`; `designerSheet(true)` giữ nguyên rổ.
    Kiểm trong `tools/check-studio.py vai`.
- **Làm tiếp (Anna duyệt luồng 14/10, không chụp lại vải):**
  - (3) **Chỉnh họa tiết từng ô**: chạm một ô thì thấy ảnh cả tấm; khung đúng hình ô (vuông,
    tam giác, vùng tự vẽ), khách không tự chọn hình khung. Khách kéo và xoay khung; cỡ khung
    theo kích thước thật của mảnh. Mã lưu vị trí từng ô; đơn hiện khung trên ảnh cả tấm cho
    nhân viên cắt.
    - Cần ảnh cả tấm, lấy từ ảnh đã chụp (1600px), và một con số "ảnh rộng khoảng … cm" cho
      từng tấm. Ảnh cũ không có thước, nên số này là ước lượng.
    - Vải vụn bị cắt dần, nên web phải ghi "Gem cắt sát chỗ bạn chọn nhất có thể".

### Bàn thiết kế trên điện thoại: món và rổ cùng một màn hình (14/10/2026)

Anna: "rổ vải ở tận dưới phải scroll qua lại hơi bất tiện". Bản đầu (#66) cho rổ **neo**
(sticky) trên thanh "May xong". Thử máy thật thì Anna thấy "khi scroll thì bố cục bị thay đổi
nhìn hơi amateur": rổ nhảy giữa đáy màn hình và chỗ của nó, đè lên món, nền mờ để lộ chữ phía sau.

Bản hiện tại (điện thoại đứng, dưới 768px): **một cột, thứ tự cố định, không gì dính trừ thanh
hành động**.
- `.pt-view` và `.pt-side` thành `display: contents`; thứ tự bằng `order`: sản phẩm → món →
  gợi ý → thẻ "May xong" → **rổ vải** → vải trên món → Udon → tâm trạng → kiểu ghép → cỡ →
  tờ nhắn. Rổ ngay dưới món nên chạm vải rồi chạm ô không phải cuộn.
- Món co theo màn hình: `max(220px, min(420px, 100svh - 470px))`. Dòng giới thiệu dưới tiêu đề
  ẩn trên điện thoại (gợi ý dưới món đã nói việc cần làm).
- Thanh hành động là phần tử **cuối cùng** của cột, nên cuộn tới cuối nó vẫn ở đáy (sheet
  không có padding dưới). Thanh 2 phần: giá + cách tính, rồi "Đặt Gem may" và "May xong!" cạnh
  nhau; góc phải để cho giỏ hàng nổi.
- Sheet cao `100dvh`: cuộn bàn thiết kế làm thanh địa chỉ ẩn đi, `100svh` cũ để hở dải nền tối
  dưới đáy. Trang studio cũng `100dvh`.
- "Xoay vải" nằm trong lớp của món (`.pt-stage` z-index 1), không còn đè lên rổ.
- Máy tính giữ 2 cột. Test: `check-studio.py design`.

### Studio trên điện thoại thật (14/10/2026)

Anna thử trên máy Android thật sau khi #66 lên, báo một loạt:

- **Xoay ngang bị cắt, không kéo được** (máy ngang chỉ cao 250–340px; cảnh `min-height: 320px`
  trong trang `100svh` + `overflow: hidden`). Giờ `@media (orientation: landscape) and
  (max-height: 520px)` (cuối `css/studio.css`, "PHONE ON ITS SIDE"):
  - Một thanh duy nhất: logo + Danh sách + Hiệu ứng + VI/EN, rồi các nút khu (cuộn ngang).
    Dùng grid trên `.studio-page` với `main.st { display: contents }`.
  - Cảnh lấy hết chiều cao còn lại (studio.js tự co tranh theo chiều cao). "?" và giỏ hàng ở
    hai góc dưới.
  - Các bảng là bottom sheet cao gần hết màn hình, cuộn bên trong.
  - Bàn thiết kế: món bên trái (dính khi cuộn, cao theo màn hình), rổ và lựa chọn bên phải,
    thanh hành động một hàng (ẩn cách tính giá cho đỡ cao). Rổ neo kiểu điện thoại đứng không
    dùng khi xoay ngang.
- **Mở trang hơn 10 giây.** Đo với bố cục live: vào trong studio tải ~6 MB cùng lúc (93 ảnh,
  70 ảnh từ bucket), trong đó ~35 ảnh tải **hai lần** (thẻ `<img>` không CORS + bản `alphaOf`
  có CORS để đọc độ trong suốt). Giờ:
  - Ảnh của bucket gắn `crossOrigin` như `alphaOf` → một lần tải (70 request thay vì 105).
  - **Ảnh theo chỗ đang nhìn** (`LAZY`, `wake()` trong `render()`): ảnh trong màn hình và
    1,5 màn hình hai bên tải ngay; phần còn lại 2,5 giây sau tải dần 6 ảnh mỗi 0,4 giây, gần
    trước xa sau. Đi tới đâu ảnh ở đó tải ngay.
  - Ngoài phố không còn đọc ảnh "Khu vực" và tường trong studio ngay lúc mở; `insideSoon()`
    lấy sau 2,5 giây.
  - Kết quả đo (2 giây đầu): trong studio 2,2 MB (trước ~6 MB), ngoài phố 1,9 MB (trước 2,7 MB).
- **Thả vải lên ô ~1 giây mới lên màu**: ảnh lớn (`lon/`) tải lúc đắp lần đầu. Giờ ảnh lớn của
  vải trong rổ tải trước (`GemPatch.warm`, cả lúc chạm vào mảnh). Chưa về thì ô mặc **ô nhỏ**
  (đã có sẵn vì rổ đang hiện), đặt ở giữa đúng chỗ của nó trong ảnh lớn; ảnh lớn về thì phủ lên.
- **Cổ áo Oxford "cắt không clean"**: đa giác 12 điểm đo tay để lộ dải hồng ở mép cổ, và cổ vẽ
  sau quai nên chân quai thành khối đỏ sẫm. Giờ cổ là path dò từ chính nét vẽ (hai vạt + phần
  cổ vòng sau gáy; vạt dò bằng flood fill trên nét mực lọc top-hat). Phần có `over: 1` (quai)
  vẽ sau cùng, số thứ tự của phần (mã thiết kế) giữ nguyên.
- **Vải che mất nếp gấp Origami** (vải tối như Gấm lá xanh): bóng `multiply` chỉ làm tối, trên
  vải tối gần như không thấy gì. Giờ thêm lớp sáng `mon-origami-sang.webp`: chỗ sáng của tranh
  (mặt các cánh gấp), `mix-blend-mode: screen`, độ mạnh `SANG` 0.22. Món nào cần thì
  `ART[x].sang: 1` và chạy `python3 tools/design-assets.py --sang <món>`.

### Bàn thiết kế — túi, cỡ, tuỳ chọn, giá (14–15/10/2026)

Anna: "cứ thử làm hết rồi mình duyệt một thể". Đã merge (#65, 14/10). Migration chạy theo thứ tự:
`20261015_kho_vai_photo.sql` (ảnh lớn của từng tấm), `20261015b_design_pricing.sql` (giá thiết
kế), rồi `20261015c_ke_ve_lai_xoay_vai.sql` (sau #65: 6 tấm kẻ vẽ lại có `photo_k` 3; `design_price`
nhận mã 14 trường — xoay vải). **Cả ba đã chạy 14/10/2026** (migration `kho_vai_photo`,
`design_pricing`, `ke_ve_lai_xoay_vai`; policy `st_read_public` đổi bằng `alter policy`, cùng
kết quả với file). Câu kiểm GRANT-vs-policy vẫn đúng 3 dòng cố ý. Đã kiểm 3 vai trong một giao
dịch hoàn tác: khách đọc `design_pricing` + `photo`/`photo_k`, ghi settings / fabrics bị chặn ở
GRANT, gọi `design_price` bị chặn; đăng nhập không phải nhân sự ghi 0 dòng (RLS); nhân sự ghi
được. `create_order` của khách: gối thiết kế 150.000đ (không phải giá món may sẵn 120.000đ), túi
buộc vai thắt nơ 190.000–220.000đ, mã 14 trường cùng giá, field 14 sai → `bad_design`, cỡ riêng
→ chưa có giá; không còn đơn thử nào sót lại.

- **A. Vải thật không còn "chéo vải"**
  - Mỗi tấm có thêm một ảnh lớn (`images/studio/vai-that/lon/`, 640px, cột `photo`), kèm
    `photo_k` là cạnh ảnh lớn gấp mấy lần ô 320px. Ô 320px là khoảng 13 cm vải (`SWATCH_CM`).
  - Mỗi mảnh đặt ảnh lớn theo đúng tỉ lệ thật của món (`PRODUCTS[x].span`, số cm của khung
    340), lệch ngẫu nhiên. Không lặp, không lật, nên mảnh này cho thấy một chỗ khác trên tấm vải
    so với mảnh kia.
- **B. Món nhiều phần** (`ART[x].parts` là đa giác hoặc path SVG; vải của các phần nằm sau vải
  của các mảnh thân):
  - Oxford: thân + cổ + quai.
  - Bloom: dây + 1, 2 hoặc 3 bông.
  - Bookmark: hai mảnh rời, vuông và tam giác.
  - Dây đeo: một dây, ghép ngang hoặc ghép dọc hai vải (22/10; trước là "mặt ngoài / mặt trong").
  - Mã thiết kế cũ được đổi qua bảng `LEGACY`.
- **F. Túi** (`tools/bag-assets.py`):
  - Tab **"Túi"** có 5 dáng (từ 20/10 còn 3: tam giác + buộc vai tắt, xem "Vẽ chì cho có khối" bên dưới):
    - 4 dáng từ tranh túi của Gem: tote, quai nơ (size nhỏ / vừa), khoá kéo đeo vai, tam giác.
    - **Túi buộc vai** (mẫu Anna gửi 14/10, thay túi bán nguyệt vì dáng bán nguyệt trông già): thân
      2 đỉnh nhô, miệng khoét, mảnh hông/đáy, hai đỉnh buộc trên vai. **Kiểu buộc vai** là một
      lựa chọn (field 13 `t<i>`): **dây thẳng** (mặc định, đã gồm trong giá), **thắt nơ +10–40k
      tuỳ cỡ nơ** (Anna chốt; giá khoảng, xem C), **dây xoắn = dây nhún bèo** (+30k, Anna chốt), **dây viền ren** = dây thẳng may thêm ren dọc
      hai mép (+20k, tạm; ren vẽ màu kem trên dây vải). "Dây tạo kiểu thì cộng thêm tiền" (Anna
      14/10). Mỗi kiểu một bộ tranh `mon-tuibuoc-<kiểu>-*`.
    - Túi dây rút đã bỏ (Anna 14/10: không làm chính).
  - Tote **vẽ lại cho đứng thẳng, không rủ như ảnh** (Anna 14/10): đáy phẳng, miệng thẳng, quai
    vòng đều, tab quai may chữ X.
  - **Vẽ chì cho có khối** (Anna 17/10: túi trông phẳng so với gối / Origami / Oxford). Bóng cũ
    của túi do code tự tính (tối dần ở mép), tranh túi có vải hoa nên phải làm phẳng gần hết khi
    đổi sang bóng xám. Anna vẽ lại bằng ChatGPT theo đúng phong cách gối / Origami / Oxford: vải
    trắng không màu, nét chì + bóng xám, nền trong, nhìn thẳng (prompt + ảnh mẫu phong cách ghép từ
    lớp bóng của ba món đó).
    - Đã thay: **khoá kéo, quai nơ, tote, laptop, laptop có quai**
      (`tools/bag-assets.py --pencil <thư mục tranh>`, tranh gốc không để trong repo).
    - **Tam giác** và **buộc vai** chưa vẽ lại → **tắt** (Anna 20/10: "bỏ túi tam giác với túi buộc
      đi, mấy túi mà chưa gen bằng ChatGPT"). Tab "Túi" còn 3 dáng.
      - `PRODUCTS[x].off = 1`: `groupOf` không đưa hai dáng này vào hàng chọn dáng. Ngoại lệ là thiết
        kế đang mở chính là dáng đó (link chia sẻ, tủ sưu tầm, đơn cũ): vẫn mở, vẽ, tính giá được, có
        cả kiểu buộc vai.
      - Admin → Giá thiết kế ẩn thẻ hai dáng này; khi lưu thì giữ nguyên giá đã có của chúng.
      - Định nghĩa, tranh, giá vẫn giữ để mở lại: bỏ `off` là xong (nhớ vẽ lại bằng chì trước).
      - Đã có tranh chì ba kiểu buộc vai nơ / xoắn / viền ren, nhưng chưa vào; dây thẳng chưa vẽ.
    - Cách làm: tranh chính là lớp bóng. Nền giấy được đưa về trắng; vân vải lanh vẽ trong tranh
      giữ 35% (`WEAVE`), vì để nguyên thì vải satin, vải hoa cũng trông như vải lanh. Nét viền,
      đường may, nếp, độ phồng giữ nguyên. Mỗi phần là polygon trong khung 340 (`PENCIL`), cắt theo
      alpha của tranh: quai đứng tự do trên nền trong nên polygon chỉ cần đúng ở chỗ nối (tab, gốc
      nút thắt). Nét chì quá nhạt để tô loang tự tách phần, nên không dùng cách đó.
    - Tên và thứ tự các phần giữ như cũ (quai / lot / tui / day), nên mã thiết kế cũ vẫn đúng ô.
    - Khoá kéo, khoen chữ D, đầu kéo khoá nằm luôn trong tranh, nhân theo màu vải; bỏ lớp `-top`
      của khoá kéo / laptop / laptop có quai. Đầu kéo khoá laptop nằm ngoài khung thân nên không
      có vải, trông như miếng da màu kem.
    - Laptop có quai giờ là tranh riêng, cùng cỡ với laptop (trước là tranh laptop thu nhỏ + quai
      vẽ bằng code).
    - Chạy `bag-assets.py <thư mục tranh cũ>` (cách cũ) sẽ bỏ qua các túi đã có trong `PENCIL`.
  - Tab **"Túi laptop"**: không quai / có quai đeo. Bản có quai là chính tranh đó thu nhỏ, thêm
    quai vẽ và khoen chữ D.
  - Kiểu ghép của túi: một vải, trên – dưới, sọc dọc (`doc`, 5 dải), ô vuông, theo nét vẽ, theo
    hình vẽ. Các phần riêng: quai, lót (chỗ lộ ra), mảnh giữa, đáy, túi ngoài, viền miệng.
  - **Tuỳ chọn** (`PRODUCTS[x].opts`):
    - chần bông (lưới trám may chỉ trên thân);
    - túi trong: luôn có sẵn 1 túi miễn phí, thêm tối đa 5;
    - khoá kéo: có sẵn, miễn phí ở túi khoá kéo và túi laptop; các túi khác thêm
      thì tính tiền;
    - nút bấm.
  - Túi thiết kế được đặt dưới sku của túi may sẵn cùng loại: tote là `tui-di-cho`, laptop là
    `tui-laptop`, các dáng còn lại là `tui-di-choi`.
    - Không bắt chọn "Mẫu" và không chặn khi túi may sẵn đã hết, vì thiết kế là may theo đơn.
    - Món khác (gối, oxford…) đặt theo thiết kế cũng không còn bị chặn khi bản may sẵn hết hàng.
- **E. Cỡ** (`SIZES` trong `js/patch.js`):
  - Mỗi món có cỡ thường, vài món có cỡ lớn hơn:
    - gối 40 / 45 / 50;
    - túi Oxford 16 × 12;
    - Origami rộng khoảng 10 cm (theo các mẫu trên mạng);
    - túi laptop 13 / 14 / 15,6 inch;
    - tote 35 × 40 / 40 × 45.
  - Khách có thể điền **cỡ riêng** (rộng × cao, 3–200 cm). Khi đó dòng đơn ghi "báo giá sau":
    đơn không tính giá dòng đó, giống món "Liên hệ".
  - Cỡ lớn hơn thì ảnh vải thật trông nhỏ lại theo đúng tỉ lệ.
  - Mã thiết kế thêm field 13, ví dụ `s1.q.p2.z.n` hoặc `c30x25`. Khi field này có mặt thì
    field 11–12 được phép rỗng.
- **Xoay vải từng ô** (Anna 14/10: "cho phép xoay vải khi ghép, vd vải kẻ dọc thành kẻ chéo"):
  - **Chạm ô = chọn ô** (14/10, Anna: "bấm ô vải sẽ đổi trước, lại phải đổi lại cho đúng mảnh
    mong muốn rồi mới nhấn xoay vải được"): không cầm vải thì chạm ô chỉ chọn ô đó (viền xanh,
    vải giữ nguyên), rồi nút **"Xoay vải"** ở góc món xoay vải ô đang chọn 45° mỗi lần (0 → 45 →
    90 → 135 → 0). Cầm vải mà chạm ô thì đắp vải như cũ; chạm ô đã có đúng vải đang cầm thì chỉ
    chọn, không tự xoay. Bỏ hai cách cũ: chạm ô không cầm vải thì đổi sang vải kế trong rổ, và
    chạm lại ô cùng vải thì xoay.
  - **Bỏ chọn** (15/10, Anna: "allow unselecting, since the green square affects the visual"):
    viền xanh chỉ để biết "Xoay vải" xoay ô nào, nên chạm lại ô đang chọn, hay chạm bất cứ đâu
    khác trong bàn thiết kế (chỗ trống, dòng gợi ý, mảnh trong rổ, nút khác, May xong / Đặt Gem
    may) đều bỏ chọn — một luật ở đầu `designerClick`, trừ ô, nút "Xoay vải" và khung vẽ.
    Kiểu "Ghép theo nét vẽ": chạm ngoài món qua khung vẽ cũng bỏ chọn, vẽ thêm nét cắt (ô đánh
    số lại) cũng bỏ. Đắp vải lên ô không chọn ô đó nữa (trước đây đắp xong ô có viền). Viền
    mỏng lại 4 → 3.
  - **Chạm cạnh món = chạm ra ngoài**: vải được đắp dưới mặt nạ hình món (`mon-*-mask.webp`),
    mà mặt nạ chỉ che hình chứ không chặn chạm — ô vuông của lót cốc tròn chạy ra tận góc
    khung, ô của túi phủ cả khoảng trống quanh túi. Nên chạm được kiểm theo hình món:
    `GemPatch.silhouette(d)` cho ảnh mặt nạ (dây đeo "hai" vẽ hai lần, lệch ±52), `studio.js`
    đọc ảnh một lần thành lưới 170×170, chừa 6 đơn vị quanh mép cho ngón tay. Chạm ngoài hình
    = bỏ chọn, không chọn ô khác, cầm vải cũng không đắp. Kéo thả vải thì giữ như cũ (dễ dãi).
  - Mã thiết kế thêm **field 14**: một chữ số cho mỗi ô (0–3, × 45°), bỏ số 0 ở cuối; không có
    ô nào xoay thì không có field này. Ô xoay thì field 11 (vải từng ô) bắt buộc.
  - Vẽ: mẫu vải của ô quay quanh tâm ô (`patternTransform`); ảnh vải thật được phóng đủ phủ ô
    ở góc đó. Dòng đơn ghi "vải xoay: mảnh 5 90°" (hoặc tên phần, vd "Quai 45°").
  - Không tính thêm tiền (`design_price` nhận mã 14 trường, chỉ kiểm định dạng field 14 —
    `20261015c_ke_ve_lai_xoay_vai.sql`). Cắt
    xéo tốn vải hơn: nếu muốn thu thêm thì thêm phí vào bảng giá sau.
- **D. Chất liệu**:
  - Danh sách có thêm Kaki / canvas, Lụa / satin, Nỉ / dạ.
  - Trong "Màu riêng" có hàng "Chất liệu bạn thấy ổn": chọn nhiều loại, hoặc "Để Gem chọn"
    (không chọn loại nào).
- **C. Giá thiết kế** (`PRICING` trong `js/patch.js`, settings `design_pricing`):
  - Giá = nền (cỡ thường) + công kiểu ghép + mỗi vải từ vải thứ hai + cỡ lớn hơn + tuỳ chọn.
  - Mỗi vải thêm tính +5k cho món nhỏ, +10k cho gối, oxford và túi. Kiểu ghép khó thì cộng
    nhiều hơn, ví dụ gối: sao +50k, nhà gỗ +30k, chong chóng +30k, nét vẽ +40k.
  - Gem tự chọn vải thì tính theo số vải ước của kiểu ghép (`PRICING.gem`).
  - Anna chốt (14/10): túi quai nơ 220k size nhỏ, 250k size vừa; túi tam giác 100k; dây xoắn +30k;
    thắt nơ +10–40k tuỳ cỡ nơ. Túi buộc vai 180k và dây viền ren +20k là số tạm ("còn lại oke").
  - **Giá theo khoảng** (chỉ kiểu buộc vai, `ties[i] = [từ, đến]`): bàn thiết kế và giỏ hiện
    khoảng ("190.000–220.000đ"), tổng giỏ cộng mức thấp và ghi "từ", dòng đơn ghi "thắt nơ
    +10–40k (tuỳ cỡ nơ, Gem tư vấn cỡ)". `design_price` trả thêm `max`; `create_order` ghi
    `price` = từ, `price_max` = đến, như món có khoảng giá. Admin: ô "… đến" (trống = một giá).
  - **Các con số còn lại là ước lượng của Claude**, chưa có đối chiếu: giá nền túi 160–290k, chần
    bông 50–70k, túi trong 20k, khoá kéo 30k, nút bấm 10k. Không tìm được bảng phí chần bông
    tin cậy trên mạng. Dây đeo cổ tay chưa có giá trong database, đang tạm để 35k. Owner sửa ở
    **admin → Sản phẩm → Giá thiết kế**.
  - **Database tính lại khi đặt đơn**:
    - giỏ gửi kèm mã thiết kế (`items[].spec`) nhưng không gửi giá;
    - `create_order` gọi `design_price(spec, sku)`, cùng phép tính với `GemPatch.price()` (đã
      đối chiếu 10 mã mẫu, rồi 9 mã túi kể cả nơ theo khoảng, khớp hết);
    - sai sku hoặc mã lạ thì trả lỗi `bad_design`.
  - Settings `design_pricing`: khách đọc được, vì policy `st_read_public` giờ cho cả
    `payment` lẫn `design_pricing`. Chỉ nhân sự ghi được.
  - Bàn thiết kế hiện giá và dòng chi tiết ("Giá nền 160.000đ · Kiểu ghép +20.000đ · Thêm 2 vải
    +20.000đ · Chần bông +70.000đ"). Giỏ hàng tính dòng thiết kế theo mã.
- **Kiểm tra**: `python3 tools/check-studio.py tui` kiểm dáng, tuỳ chọn, giá, cỡ riêng, laptop,
  chất liệu, giỏ, `create_order` nhận mã chứ không nhận giá, settings, và editor giá trong admin.

### Bàn thiết kế — hướng dẫn, Màu riêng, dây đeo, Bloom, quai nơ, Origami (22/10/2026)

Anna thử trên điện thoại (22/10) và gửi ảnh lỗi.
- **Hướng dẫn 1-2-3:** lần đầu mở bàn thiết kế hiện thẻ "Bàn thiết kế" có ba bước (Chọn món,
  Đắp vải, May xong), mỗi bước một hình nhỏ lấy từ tranh có sẵn (gối, rổ + mảnh vải bay lên,
  Udon đang may). Thẻ chỉ hiện một lần, đánh dấu `gem-guide.seen.ban`; "Bỏ qua hướng dẫn" ngoài
  phố cũng tắt thẻ này. Nút "?" cạnh hàng món mở lại thẻ, kèm phần "Các nút khác là gì?" giải
  thích Lục rổ, Màu riêng, Kho vải, hàng tông màu, Xoay vải, Kiểu ghép, Tâm trạng, Cỡ & tuỳ
  chọn, Giá. Code: `introHtml` / `introOpen` trong `js/studio.js`.
- **Màu riêng thành bảng trượt** từ đáy màn hình (`position: fixed`). Trước đây khung này mở
  ngay giữa trang, đẩy rổ xuống xa món gần một màn hình, nên không kéo vải lên món được. Trong
  bảng có ba bước: chọn màu → "Nhuộm vào rổ" → kéo mảnh lên món. Bấm nhuộm thì bảng đóng, rổ
  rung nhẹ, trên rổ hiện dòng "Rổ đã nhuộm màu bạn chọn. Kéo một mảnh lên món nhé."; dòng này
  tắt khi đắp mảnh đầu tiên.
- **Kéo vải tới mép trên hoặc mép dưới** (mép dưới là phía trên thanh giá) thì bàn tự cuộn theo
  (`edgeScroll`), nên món đang khuất vẫn kéo tới được.
- **Dây đeo cổ tay:** Anna giải thích dây chỉ có một mặt lộ ra ngoài, và mặt đó ghép từ 2 vải.
  - Bỏ kiểu hiện hai dây (mặt ngoài / mặt trong). Cách đó còn có lỗi: vùng chạm của dây phải
    phủ lên dây trái, nên chỉ đổi được vải một bên.
  - Kiểu mới: Một vải / Ghép ngang (nửa trên, nửa dưới, cắt ở y 120) / Ghép dọc (hai dải, đường
    may ở x 170) / Tự vẽ.
  - Mã cũ `hai` mở thành `ngang`, giữ cả hai vải (`LEGACY`).
- **Thêu chỉ giữa dây / giữa quai** (máy Janome của Gem): tuỳ chọn `e`, mã field 13
  `e<mẫu><màu chỉ>`.
  - Có ở dây đeo và mọi túi có quai: tote, quai nơ, khoá kéo, laptop có quai (cả túi tam giác
    đang tắt). Túi laptop không quai thì không. Tên hiện theo món (`embName`): "Thêu chỉ giữa dây"
    / "Thêu chỉ giữa quai" (Anna 23/10).
  - **Không vẽ lên hình** (Anna 23/10): dây vẽ có khối, đường thêu 2D đè lên trông "lợm khợm".
    Khách chỉ chọn mẫu + màu chỉ; đơn ghi rõ, vd "thêu chỉ giữa quai: dây lá, chỉ kem". Khi Anna
    nghĩ ra cách minh họa đẹp thì làm lại.
  - 9 mẫu (`STITCHES`) lấy từ dải mẫu trên máy Janome (ảnh Anna chụp 23/10): zíc zắc, lông vũ,
    sóng, dây lá, hình thoi, chữ X, vỏ sò, răng cưa, tường thành. Mã chỉ có 1 chữ số cho mẫu nên
    tối đa 9. Icon trong ô chọn vẽ ngang như trên máy (`stitchIcon`, mẫu satin tô đặc). Máy còn
    tổ ong, núi ΛΛΛ, chữ T, trăng khuyết, chuỗi hạt — muốn đổi thì sửa `STITCHES` + `stitchIcon`
    (đơn cũ lưu số thứ tự, nên chỉ thêm vào cuối hoặc thay khi chưa có đơn dùng mẫu đó).
  - 7 màu chỉ (`THREADS`).
  - Giá `products.<món>.embroider`, tạm 10.000đ; owner sửa ở admin → Giá thiết kế, mục "Tuỳ chọn".
  - `supabase/migrations/20261022b_day_deo_theu.sql` thêm giá thêu (dây + các túi có quai, chỉ
    chỗ chưa có) và sửa `design_price` cho nhận token `e..`.
    **Phải chạy trước khi JS lên web**, nếu không đơn có thêu bị từ chối.
- **Bloom:** mỗi bông được khoanh theo đúng nét mực trong tranh, kể cả miệng hoa (mặt trong).
  - Trước đây là đa giác khoảng 10 điểm: vải của dây lộ vào miệng hoa, và bông này lấn sang
    bông kia.
  - Cách làm (một lần, script trong scratchpad, không để trong repo):
    1. Tách vùng giữa các nét mực của `mon-bloom-bong`.
    2. Gán phần nét mực và phần tối trong lòng hoa cho bông gần nhất.
    3. Cắt cuống ở đúng mép trên của từng bông (đo tay trên ảnh phóng to).
  - `ART.bloom.buds[].d` là đường viền bông.
  - **1 bông / 2 bông là tranh riêng** (Anna 23/10). Trước đó ẩn bông từ tranh 3 bông: sau bông
    bị ẩn tranh không vẽ gì (đoạn cuống, dải dây bị bông che), nên cuống lởm chởm. Anna nhờ
    ChatGPT vẽ lại từ ảnh 3 bông (cùng nét, cùng móc khoá): `mon-bloom1-*`, `mon-bloom2-*`
    (`tools/design-assets.py`, tranh gốc không để trong repo). `ART.bloom.lays` chọn tranh + bông
    theo kiểu (`artOf()`); 2 bông là "Bông trái" (trước) + "Bông phải", 1 bông là "Bông".
  - Hai tranh này vải trắng trên giấy trắng: tách nền theo "giấy phẳng, vải có thớ"
    (`flat_paper`, `FLAT`), lỗ thật (vòng móc, khe giữa hai cuống) là vùng giấy lớn và phẳng hơn
    chỗ sáng của vải; móc khoá + đầu bọc lấy theo màu vàng (`metal(..., flat)`).
  - Khoanh bông (script trong scratchpad): vùng giữa nét mực → hạt giống bông (dưới mép trên
    của bông) + hạt giống dây (vùng trên các bông, đọc trên ảnh phóng to) → mỗi điểm về hạt gần
    nhất → lấp lỗ.
- **Túi quai nơ:** phần "Quai" trước chỉ gồm cái nơ, hai dải quai bên dưới ăn theo vải thân
  (với kiểu sọc dọc thì mỗi dải một màu sọc).
  - Giờ cả quai từ nơ xuống tới góc miệng túi, ra hai bên hông hơi thấp hơn, là một vải
    (`PENCIL.tuino` trong `tools/bag-assets.py`).
  - Khung thân `box` bắt đầu từ y 142, nên các kiểu ghép thân chỉ chia phần thân.
- **Túi Origami: nền + 6 cánh** (Anna 22/10: các cánh gấp được gắn riêng từng cánh, không ghép
  vải kiểu thường; cánh phải tách màu khỏi nền túi; bỏ "Ghép theo nét vẽ").
  - 6 cánh là hình thoi khoanh trên tranh (sau khi làm nổi các đường gấp): một đỉnh ở tâm
    (192.5, 199), đỉnh ngoài ở góc lục giác, mép ngoài hơi phồng như trong tranh
    (`ART.origami.petals`).
  - Kiểu ghép:
    - Một vải.
    - Cánh khác nền `canh`: nền một vải, 6 cánh một vải.
    - Cánh xen kẽ `xen`: cánh 1, 3, 5 một vải; cánh 2, 4, 6 một vải.
    - Mỗi cánh một vải `moi`: nền + 6 cánh, tối đa 7 vải.
    - Tự vẽ.
  - Mặc định là `canh`. Mã cũ `hai` mở thành `canh` (vải 1 là nền, vải 2 là cánh); mã cũ `net`
    mở thành một vải.
  - Giá khởi điểm 5k / 10k / 15k; migration `20261022b` thêm vào bảng giá nếu chưa có.
    Ghi chú đơn ghi "Nền túi: … · Cánh: …".
  - Vải nền không còn lộ qua khoen móc chìa khoá (`ART.origami.body`).
- Kiểm tra: `python3 tools/check-studio.py guidance`.

### Bàn thiết kế — một vải không tính phí ghép, ảnh "Đồ thật", nét vẽ phức tạp, dây Oxford (23/10/2026)

- **Một vải thì không tính phí kiểu ghép** (Anna 23/10).
  - Mọi ô của món mang cùng một vải (field 11 chỉ có một chữ khác nhau) thì kiểu ghép không còn
    là ghép, nên bỏ phí kiểu ghép. Dòng giá ghi "Một vải nên không tính phí kiểu ghép".
  - Vẫn tính cho Tự vẽ (phí là phần vẽ) và Bloom 1–3 bông (phí là số bông). "Gem chọn" (field 11
    trống) tính như cũ.
  - `KEEP_FEE` + `price().waived` trong `js/patch.js`. `design_price` làm giống hệt:
    `supabase/migrations/20261023_mot_vai_net_bao_gia.sql`, **chạy trước khi merge**, nếu
    không thì trang báo giá thấp hơn đơn thật.
- **Ảnh dưới món ghi đúng ảnh của ai.** Udon gợi ý món có sẵn cùng tông (đổi tâm trạng / tông /
  họa tiết) hoặc khách chạm ảnh để xem món khác, nhưng chữ dưới ảnh vẫn ghi "Đồ thật". Khi câu
  của Udon không còn thì trông như ảnh sai (túi denim dưới lót cốc).
  - Giờ ảnh của chính món ghi "Đồ thật", ảnh món khác ghi tên món đó (tối đa 2 dòng).
  - May xong thì ảnh quay về món đang thiết kế.
- **Ghép theo nét vẽ hơn 6 đường thì Gem báo giá** (Anna 23/10: phức tạp quá thì Gem cần xem có
  may được không, rồi mới báo giá công).
  - Từ đường thứ 7 (`NET_QUOTE` trong `js/patch.js`), giá hiện "từ …", kèm dòng
    "Nét vẽ phức tạp (hơn 6 đường): Gem xem có may được không rồi báo giá công…". Đơn ghi
    "Báo giá sau", giống cỡ riêng.
  - `design_price` đếm số nét ở field 8 và làm giống hệt, cùng migration ở trên.
- **Túi áo Oxford: dây gắn phía sau cổ áo** (Anna 23/10, ảnh túi thật). Cổ áo hiện trọn vải của
  nó; dây chỉ lộ phía trên mép cổ.
  - Dây không còn `over`, nên được vẽ trước, cổ áo đè lên.
  - Tranh gốc vẽ dây đè lên dải sau cổ. Chỗ đó (x 145.5–190.5, y 91.5–113.5) được vẽ lại bằng
    hai bên của chính dải cổ, lấy đối xứng rồi trộn ở giữa: `collar_over_strap()` trong
    `tools/design-assets.py`. Hàm này tự chạy khi cắt lại tranh Oxford.
- **Kiểu "Thân ô vuông": mảng dưới cổ áo cùng vải thân hai bên** (Anna 23/10). Phần giữa hai
  vạt cổ (xuống tới đường nối hàng ô trên / dưới) là thân trước, nên nửa trái mang vải ô dưới
  trái, nửa phải mang vải ô dưới phải, không phải vải hai ô vai. Đó là chính ô đó (chạm vào
  là ô đó), nên không ghép vải khác vào được. `neck` trong `ART.shirt` (`js/patch.js`).
  Kiểu "Hai nửa" vốn đã vậy; "Ghép theo nét vẽ" thì theo nét khách vẽ.
- Kiểm tra: `onefab()` trong `tools/check-studio.py`.

### Bàn thiết kế — Màu cơ bản, tâm trạng theo vải thật, Tâm trạng ngẫu nhiên (25/10/2026)

Anna: "phần phối màu hiện tại đang không hợp với vải có tại Gem". Tâm trạng cũ đặt theo cặp
(tông, hoa văn) rộng, trong khi kho thật nhiều màu tươi / đậm, nền đen in hoa, rất ít xanh lá.

- **Màu cơ bản** (`GemPatch.BASIC`, 27 màu, 6 nhóm `BASIC_GROUPS`): Trung tính (Trắng, Kem, Be,
  Xám, Đen) · Đỏ – hồng (Đỏ tươi, Đỏ đô, Hồng phấn, Hồng sen, Cam san hô) · Cam – vàng – nâu
  (Cam tươi, Vàng tươi, Vàng nghệ, Vàng mù tạt, Nâu) · Xanh lá (Xanh nõn chuối, Xanh lá tươi,
  Xanh xô thơm, Xanh lục đậm) · Xanh dương (Xanh da trời, Xanh ngọc, Xanh cổ vịt, Xanh coban,
  Xanh than) · Tím (Tím pastel, Tím tươi, Tím mận). Màu không theo chất liệu: Gem tư vấn và chọn
  chất vải cùng khách. Anna muốn màu tươi, nên bộ màu cố ý sáng.
  - Mỗi màu là một "màu riêng" trên kiểu trơn, khoá `c0<hex>`: mã thiết kế, giá, đơn hàng
    không đổi gì, **không cần migration**. Tên lấy từ `BASIC`: đơn ghi "Đỏ tươi (màu cơ bản)",
    và vì không phải vải thật nên đơn vẫn có dòng "chất vải: …" (Gem chọn nếu khách không chọn).
  - Nhuộm kiểu trơn (`customSrc`, kiểu 0) giờ phủ cả tấm bằng đúng màu, giữ vân vải làm sáng /
    tối quanh độ sáng của màu. Cách cũ chỉ nhuộm phần xanh nên màu tươi ra nhạt. Áp cho mọi
    màu riêng kiểu trơn, không riêng 27 màu. Các kiểu khác (caro, hoa…) vẫn nhuộm như cũ.
  - Kho vải: chip "Màu cơ bản 27" cạnh "Tất cả", 6 nhóm có tên, ô màu nhỏ (điện thoại 5 ô một
    hàng; máy tính 3 nhóm một hàng). Chọn chung giới hạn 8 với vải thật. Rổ ở bàn thiết kế
    cũng có chip "Màu cơ bản" ("Lục rổ" đi qua cả 27). Bảng "Màu riêng": 27 chấm màu cơ bản
    thay 8 chấm cũ.
  - "Vải trên món": có màu cơ bản thì ghi thêm "màu cơ bản thì Gem tư vấn và chọn chất vải
    cùng bạn" (không nói "đúng các tấm Gem đang có" cho màu cơ bản).
- **Tâm trạng = 5 màu cơ bản + 3 tấm in thật** (`mood()` trong `js/patch.js`; số trong ngoặc là
  `id` bảng `fabrics`):
  - Hà Nội mùa thu: Nâu, Vàng nghệ, Be, Kem, Đỏ đô + lá phong nền kem (48), kẻ chéo nâu đen (46),
    hoa nhí nền kaki (103)
  - Vintage nhà bà: Hồng phấn, Kem, Trắng, Xanh xô thơm, Tím pastel + 29, 32, 123
  - Biển chiều: Xanh da trời, Xanh cổ vịt, Xanh coban, Trắng, Cam san hô + 11, 12, 15
  - Đồng xanh: Xanh nõn chuối, Xanh lá tươi, Xanh lục đậm, Vàng tươi, Kem + 2, 4, 5
  - Tết sum vầy: Đỏ tươi, Đỏ đô, Vàng nghệ, Vàng tươi, Hồng sen + 40, 41, 31
  - Tấm in đang hết / ẩn: tấm gần nhất còn hàng cùng tông + hoa văn (`nearReal`). Database
    không trả lời: màu cơ bản + vải vẽ cùng tông / hoa văn.
- **Tâm trạng ngẫu nhiên** (chip `data-mood="mix"`, thay cho "Đêm nhung" / "Kem sữa" đề xuất
  làm chip riêng): mỗi lần chạm một bộ trong `MOOD_POOL`, hết một vòng 5 bộ mới lặp, không
  bao giờ ra lại bộ đang trên món (`nextMix`). Giữ kiểu ghép khách đã chọn, như các tâm trạng
  khác. Hình trên chip là 4 ô vải của bộ đang dùng (chưa chọn: 4 ô của 4 bộ), không cần tranh
  mới. Chip ghi "Ngẫu nhiên: <tên bộ>". Tên bộ lên thẻ chia sẻ và đi trong link (`&m=`).
  - Đêm nhung: Đen, Tím mận, Đỏ đô, Xanh than, Xanh lục đậm + 66, 70, 75
  - Kem sữa: Trắng, Kem, Be, Xám, Hồng phấn + 120, 61, 126
  - Kẹo ngọt: Hồng phấn, Tím pastel, Xanh da trời, Xanh nõn chuối, Vàng tươi + 30, 15, 36
  - Nhiệt đới: Xanh ngọc, Cam tươi, Hồng sen, Vàng tươi, Xanh lá tươi + 6, 38, 52
  - Hoàng hôn: Cam san hô, Cam tươi, Tím tươi, Hồng sen, Vàng nghệ + 39, 18, 51
  - Nút "Ngẫu nhiên" ở Kiểu ghép (đổi cả kiểu ghép) cũng bốc từ cả 10 bộ.
- Thêm / đổi bộ: sửa `MOODS` / `POOL` trong `js/patch.js` (hex viết thường, đúng một màu trong
  `BASIC`; tấm in ghi `[id, tông, hoa văn]`, tông / hoa văn dùng khi tấm đó không còn trong bảng).
- Kiểm tra: `python3 tools/check-studio.py mau`. `fabric_rows()` giả lập giờ đánh id từ 73
  cho 57 tấm "sau cửa" như database thật (thật bỏ qua 72), vì tâm trạng gọi tấm theo id.

### Bàn thiết kế — gợi ý chỉ 2–3 vải, xếp theo khuôn (25/10/2026)

Anna: chọn tâm trạng thì gối 9 ô ra 8 vải khác nhau, "xấu cái gối"; gợi ý ngẫu nhiên phải đẹp.
Khách muốn thêm vải thì tự kéo từ rổ.

- **Mỗi gợi ý** (chạm tâm trạng, Tâm trạng ngẫu nhiên, "Ngẫu nhiên", "Xáo mảnh", món mới mở) đặt
  **2 hoặc 3 vải** (`GemPatch.suggest`):
  - một màu trơn làm **nền**, đậm nhạt khác hẳn vải hoa văn;
  - **một** vải hoa văn;
  - (món có chỗ) một màu trơn thứ hai **điểm xuyết**, lấy từ màu trong vải hoa văn.
- Mỗi tâm trạng có **3 công thức phối** chọn bằng mắt trên ảnh vải thật (`combos` trong
  `mood()`, `[nền, hoa văn, màu phụ]` theo vị trí trong `basic` / `prints`). Anna sửa được ở đó.
  Mỗi lần chạm lấy ngẫu nhiên một công thức + một kiểu xếp, không trùng cách đang trên món.
- **Xếp theo khuôn** (`plan()`), không rải lung tung:
  - Ô vuông: bàn cờ (ô giữa là màu phụ); sọc ngang; hoặc (3 vải) hoa văn ở 4 góc quanh chữ thập
    trơn, ô giữa màu phụ. Lưới 4×4: khung trơn quanh ô hoa văn, màu phụ ở góc.
  - Nhà gỗ: ô giữa màu phụ, nửa trên-phải một vải, nửa dưới-trái vải kia.
  - Ngôi sao: nền, cánh sao, ô giữa. Chong chóng: nền, cánh.
  - Sọc dọc (túi): nền – hoa văn – màu phụ – hoa văn – nền.
  - Origami: nền một vải, cánh hoa văn (xen kẽ / mỗi cánh: hoa văn và màu phụ xen nhau).
  - Bloom: dây là nền, bông hoa văn (3 bông: giữa là màu phụ).
  - Oxford, túi: thân một vải thì cổ áo / quai là vải kia; thân ghép thì cổ / quai là màu phụ.
- **Rổ vẫn đủ 8 vải** của bộ để khách tự thêm.
- **Đổi món / đổi kiểu ghép**: giữ đúng các vải đang trên món, xếp lại theo khuôn của món mới
  (`arrange`). Trên món có hơn 3 vải (khách tự chọn) thì rải đủ các vải đó như trước.
- **Kho vải → "Ghép thử"**: dùng đủ các tấm khách chọn (≤ 3 tấm thì xếp theo khuôn).
- **"Xáo mảnh"**: món đang theo tâm trạng → một cách phối khác cùng bộ. Món có hơn 3 vải khách
  chọn → đổi chỗ các vải đó. Còn lại → 2–3 vải từ rổ (một hoa văn + màu trơn, `pick`).
- Ít vải hơn nên phần "Thêm N vải" trong giá thiết kế cũng ít hơn.
- Kiểm tra: `python3 tools/check-studio.py phoi` (mọi tâm trạng × mọi món × mọi kiểu ghép: ≤ 3
  vải, 1 hoa văn, vẫn đúng tâm trạng; các khuôn; bấm trên bàn thiết kế điện thoại + máy tính).

### Phân loại rác cùng GemxTagom (23/10/2026; tên đổi 24/10, Anna)

Trang đầu ghi rõ: trò chơi do Gem Chạm Sắc phát triển, dựa trên cách phân loại của Tagom (`pl.lead`,
Anna 24/10).

Chọn trong bốn ý: bốc thẻ thông điệp, nhặt rác ngoài phố (Udon cắn), phân loại rác theo
Tagom, poster treo tường + câu đố. Làm **phân loại theo 6 poster của Tagom**, poster treo
tường là lối vào. Bỏ "nhặt rác ngoài phố có đếm giờ": nặng nhất (vòng lặp game, nhân vật
đi nhặt, va chạm) mà ít ý nghĩa nhất.

- **Poster Tagom dùng nguyên** (Tagom cho phép, Anna 23/10): Nilon cứng, Nilon mềm, Nhựa 1
  dễ, Nhựa 1 khó, Nhựa 2-4-5, Nhựa 6-7 khó. `images/studio/tagom/<id>.webp` (cao 420, treo
  tường) + `tagom/to/<id>.webp` (cao 1400, mở to). Không vẽ lại, không sửa chữ của Tagom;
  không ghi chú thích dưới poster (Anna 23/10).
- **Bật:** Lắp studio → nhóm **Poster Tagom (Phân loại rác)** → kéo poster lên tường. Poster
  tự thành **Khu vực**, Khi bấm **Phân loại rác** (`phanloai` trong `ACTS`; khoá `zone` trong
  `assets.json`) → Phát hành. Chạm poster = mở chính poster đó to + nút "Chơi phân loại".
  Treo nhiều tấm thì thanh dưới / nhãn mép chỉ hiện một "Phân loại rác". Khung bấm đặt
  "Phân loại rác" thì mở trang đầu (6 poster).
- **Nhãn chung** (Anna 23/10, "mỗi poster 1 cái button hơi loạn"): các Khu vực cùng "Khi bấm"
  (và cùng link) đặt sát nhau (khoảng hở dưới 80 px của dải) chỉ có **một nhãn**, ở giữa phía trên
  cả nhóm, mang "Tên hiện" của món có đặt tên (không thì tên chức năng). Nhãn chung mở chỗ đó
  nói chung (trò chơi: trang đầu 6 poster). Từng hình vẫn mở riêng: chạm lần đầu hiện tên, chạm
  lần nữa mở (chuột: một lần bấm), như sản phẩm. `groupTags()` / `groupBox()` trong `js/studio.js`.
  Áp dụng cho mọi loại Khu vực, không riêng poster.
- **Ẩn nhãn** (Lắp studio → món Khu vực → ô "Ẩn nhãn", `zone.notag`): món đó không có nhãn,
  không tham gia nhãn chung; chạm hình lần đầu hiện tên, lần nữa mở.
- **Nhạc** (Anna 23/10, chọn nhạc tạo bằng code, không tải file): một giai điệu ngũ cung tự viết
  (Sol La Đô Rê Mi, 2 câu × 8 nhịp, 84 nhịp / phút, ~46 giây rồi lặp) gảy bằng tiếng dây tạo
  trong trình duyệt (cùng cách với đàn tranh, mềm hơn), nhỏ dưới trò chơi; tiếng ngắn khi bỏ
  đúng (2 nốt đi lên) / sai (2 nốt trầm xuống). Bắt đầu khi khách vào một màn (điện thoại chỉ cho
  phát tiếng sau một lần chạm). Nút "Nhạc: bật / tắt" cạnh "?" tắt cả nhạc lẫn tiếng, nhớ ở
  `gem-pl` (`nhac: 0`). Tắt khi đóng trò chơi hoặc chuyển tab, mở lại tab thì chơi tiếp. Đổi
  giai điệu: `TUNE` / `BASS` trong `js/phanloai.js`.
- **Nhẹ:** `js/phanloai.js` (34 KB) chỉ tải lần đầu mở trò chơi (`phanloaiSheet` trong
  `js/studio.js`, cùng `?v=` với `studio.js`); vào studio không tải gì của trò chơi. Mở từ
  poster ≈ 135 KB (script + poster to); chơi hết cả hai màn ≈ 615 KB (phép kiểm đo, chặn
  ở 800 KB). Hiệu ứng bằng CSS (mục `PHÂN LOẠI RÁC` trong `css/studio.css`), không thư viện.
- **Màn 1 — Cái chai và các dụng cụ** (Anna 24/10: "thêm phần nhỏ về các dụng cụ để liên kết
  với màn 4"): chạy trên cái bàn của màn 4 (`table('chai')`, `TABLE.chai.intro`), không đồng
  hồ, không trừ: nhầm thì Udon kéo quần lần đầu + gợi ý việc đúng ("Chạm vào nắp chai để tháo").
  Phần 1: chai nước (hình to), **chạm thẳng vào từng phần** (Anna 24/10: "bấm trực tiếp vào phần
  cần làm oke hơn"): chạm nắp (1/3 trên của hình) → nắp thành món riêng → Nhựa 2-4-5; chạm tem
  (giữa hình) → Nilon cứng; tháo cả hai rồi chạm chai → hình bẹp xuống ("BẸP!") → Nhựa 1 dễ.
  Bấm phím Enter trên chai = làm bước kế tiếp (`tapThing()`, `partAt()`). Phần 2–4, từng món, bằng
  dụng cụ: ly trà sữa còn trà (Làm sạch → Nhựa 1 khó), túi khí (Làm xẹp → Nilon mềm), gói snack
  còn vụn bánh (**Làm sạch rồi mới Gấp gọn** → Nilon cứng; Anna 24/10 — gấp trước là nhầm,
  `pl.order_gap`; vụn bánh vẽ bằng SVG đè lên tranh, `CRUMBS`, mất khi làm sạch). Nút "Rửa sạch"
  đổi tên **"Làm sạch"** (dùng chung cho ly và gói snack). Túi khí và gói snack sửa soạn xong thì có hai tay nắm để **kéo thử**
  (túi khí giãn, snack không giãn) và chạm để bóp — như nilon ở màn 2. Xong: Udon nhảy trên bàn,
  nút "Sang màn 2". Màn 1 chỉ có 6 bao Tagom.
- **Màn 2 — Phân loại 10 món:** 10 món ngẫu nhiên trong 34 (`ITEMS`), 6 bao của Tagom + ô
  **Rác thường** (ít nhất một món mỗi ô). Sai: hiện bao đúng + lý do (`pl.w.<id>`) + nút
  "Xem poster" (ô Rác thường không có poster). Màn 2–3 không có dụng cụ nên món cần sửa soạn hiện
  sẵn dạng đã sửa soạn (`READY`, tên `pl.r.<id>`): chai trần **đã bóp bẹp** (`chai-bep`), túi khí
  **đã làm xẹp**, gói snack **đã làm sạch, gấp gọn**, túi vải **đã gấp gọn**, lọ thuốc **đã tháo nắp** (`lo-thuoc-tran`, cắt
  nắp bằng `tools/rac-assets.py`); màn 4–5 vẫn phải sửa soạn. Lời dẫn màn 2 (`pl.g2_p`) nói rõ món nào
  cũng đã sửa soạn sẵn.
- **Một luật cho cả 5 màn** (Anna 24/10, "các màn không thống nhất"): chai nhựa số 1 lúc nào cũng
  bóp bẹp trước khi vào bao — chạm vào chai = bóp bẹp, chạm vào nilon = bóp thử (SỘT SOẠT / ~ ~ ~,
  ở cả bàn màn 4–5). Chai 1,5 lít và chai dầu ăn trong bỏ khỏi màn 2–3 (bẹp rồi trông y hệt chai
  nước); chai 1,5 lít vẫn có trên bàn tiệc. Chai trần trên bàn (`chai-tran`, `chai-to`) có nhãn
  "Chưa bóp bẹp", chạm là bẹp. Dụng cụ vẫn tên **"Làm xẹp"** (đúng chữ poster Tagom; Anna 25/10,
  sau một hôm đổi thử thành "Xả hơi").
- **Rà soát theo poster Tagom** (Anna 25/10, "kiểm tra lại tất cả các cái khác"): nhựa 1 dễ = tháo
  nắp, bóc tem, làm bẹp chai; nhựa 1 khó = vệ sinh sạch, khô; nilon cứng = làm sạch, khô, gấp gọn;
  nilon mềm = làm xẹp cột khí; 2-4-5, 6-7 không ghi bước nào. Theo đó:
  - **Đồ đựng thức ăn trên bàn tiệc bẩn ngẫu nhiên** (~1/2, `DIRTY` + `dirt()` trong `table()`): hộp
    bánh, khay đen, nắp cầu, hũ sữa chua, đĩa, thìa, hộp cơm, lọ kẹo, vỏ bánh, túi zip. Món bẩn có
    vết thức ăn + vụn vẽ bằng SVG, che theo đúng hình món (`smear()`, `<mask>` bằng chính tranh), nhãn
    "Còn thức ăn" (vỏ bánh: "Còn vụn bánh"); "Làm sạch" là sạch. Món sạch bỏ thẳng vào bao — người
    chơi phải nhìn kỹ (Anna chọn ngẫu nhiên thay vì luôn bẩn).
  - **Lọ thuốc** còn nắp → màn 2–3 hiện đã tháo nắp (nắp sang 2-4-5 như màn 1 dạy).
  - **Màng xốp hơi**: Tagom chỉ bảo làm xẹp cột khí, nên lý do sửa thành "nilon mềm, kéo thì giãn"
    (trước ghi "xả hơi rồi mang đi" mà game không bắt làm).
  - **Túi vải không dệt**: theo Tagom phải gấp gọn → màn 2–3 hiện đã gấp, "(đã gấp gọn)" (tranh
    `tui-vai-gap`, ChatGPT 25/10, prompt ở `docs/prompts.md` mục 9; `READY['tui-vai']`). Phép kiểm
    `phanloai`: món nào ở màn 2–3 cần sửa soạn (`PREP`) đều phải có tranh đã sửa soạn (`READY`).
  - Còn lại đã khớp: lọ kẹo, hũ kem không nắp; nắp can giặt, bình sữa, chai bơm cũng là 2-4-5 (chung
    bao); đĩa CD, xốp, xô, đồ chơi, túi bóng, màng bọc, túi gói hàng không cần bước nào.
- **Nút × của bảng** (24/10): phần đầu trò chơi (`.pl-head`, `position: relative`) nằm đè lên ×
  nên chạm × không tắt được trên điện thoại. `.st-close { z-index: 5 }`; thẻ Cách chơi đóng khi
  chạm ra ngoài thẻ (nền mờ của nó phủ lên ×). 25/10: bảng dài hơn màn hình điện thoại (trang đầu trò chơi, màn 1, màn
  4) cuộn xuống tới các bao thì × trôi khỏi màn hình theo nội dung → × luôn ở góc trên của bảng
  (dời xuống đúng bằng đoạn đã cuộn, `bindSheetDrag()` trong `js/studio.js`; nền giấy + bóng nhẹ
  `.st-close.is-pinned` khi nằm đè lên chữ). Áp dụng cho mọi bảng của studio.
- **Rác thường + tranh いらすとや** (Anna 24/10, "dùng luôn của irasutoya, có chú thích"): ô thứ 7
  từ màn 2 (`ALL_BINS`, hình túi nilon trắng `tui-rac`, nhãn xám — không phải của Tagom). Món:
  xương cá, vỏ trứng, lõi táo (thức ăn thừa, Tagom không nhận) → Rác thường; chai có vòi bơm, xô
  nhựa vỡ → Nhựa 2-4-5 (poster 2-4-5 có vòi bơm; xô dẻo, đàn hồi, đơn lớp). Móc áo bỏ (không có
  trên poster Tagom). Tranh của いらすとや dùng nguyên; ghi nguồn cuối trang đầu (`pl.credit`,
  link irasutoya.com). Quy định của いらすとや: dùng thương mại tối đa 20 tranh / sản phẩm —
  đang dùng 3 tranh. Bỏ ô "Mang tới Gem" (Anna 23/10): **xốp vào nhựa 6-7 (PS số 6)**, đĩa CD vào
  nhựa 6-7 (có trên poster Tagom); chuyện Gem nhận xốp tấm, đĩa CD chỉ là thông tin ở màn cuối.
- **Kí hiệu nhựa** (Anna 23/10, đối chiếu poster Tagom: nhựa 1 dễ / khó = số 1 PET, 2-4-5 = HDPE
  / LDPE / PP, 6-7 = PS / OTHER; nilon không có số, nhận biết bằng cảm giác): chỉ hiện ở món khó
  nhận ra bằng mắt — hộp, cốc, khay, lọ, can (`code` trong `ITEMS`: lọ kẹo, hũ mỹ phẩm, ly trà
  sữa, nắp cầu, hộp bánh, khay đen, lọ thuốc = 1; can nước giặt, bình sữa = 2; hộp thực phẩm = 5;
  hũ sữa chua, đĩa nhựa = 6). Không hiện ở chai trong, nắp chai, đồ chơi, thìa, bàn chải, đĩa
  CD, xốp. Tam giác mũi tên + số + tên viết tắt vẽ bằng SVG ở góc hình (`codeMark()`, không file
  ảnh). Nilon không ghi số (túi thật hay in số 4 / 2, nếu hiện thì dễ bỏ nhầm vào nhựa 2-4-5).
- **Nilon: bóp thử, kéo thử** (Anna 23/10; Tagom phân biệt hai loại nilon bằng tay):
  - Chạm vào túi = bóp: hình bóp lại. Nilon cứng hiện chữ kiểu SFX truyện tranh **"SỘT SOẠT!"**
    (chữ vàng viền mực, nghiêng, có tia toả quanh, hai chữ "sột" nhỏ) + tiếng sột soạt ngắn. Nilon
    mềm chỉ hiện **"~ ~ ~"** nhạt, không có tiếng.
  - Hai tay nắm ở hai mép hình: kéo sang ngang thì hình giãn theo ngón tay, buông ra bật về.
    Nilon mềm giãn tới ~1,6 lần + "GIÃÃN~"; nilon cứng chỉ nhích (≤ 1,05), rung + "KHÔNG GIÃN!" +
    tiếng sột soạt. Kéo chính hình (không phải tay nắm) vẫn là kéo vào bao.
  - Chữ và tiếng tạo bằng code (`squeeze()`, `stretch()`, `sfx()`, `crinkle()` trong
    `js/phanloai.js`), không file. "Nhạc: tắt" tắt cả tiếng sột soạt. Chữ: `pl.sfx_*`.
- **Udon:** lần sai đầu tiên của mỗi màn, Udon chạy vào kéo gấu quần (ống quần thò từ mép
  trái, một tranh cho mọi nhân vật), có lời thoại phía trên (`pl.ud_prep` / `pl.ud_wrong` / `pl.ud_tool`,
  Anna 23/10); các lần sau chỉ hiện gợi ý. Đúng thì Udon nhảy. Không trừ điểm. Máy đặt giảm
  chuyển động: một khung, không chạy.
- **Cách chơi** (Anna 23/10): mỗi màn, lần đầu vào thì hiện thẻ 3 bước có hình (giống thẻ
  1-2-3 của Bàn thiết kế), nút "?" cạnh tên màn mở lại. Đã xem thì nhớ ở `localStorage`
  `gem-pl` (`{chai: 1, sort: 1}`). Chữ: `pl.g1_*`, `pl.g2_*`.
- **Xem poster giữa lượt:** nút "← Chơi tiếp" quay về lượt đang chơi, sang món kế tiếp.
- **Năm màn, mở lần lượt** (Anna 23/10: "chơi xong màn 1 thì đến màn 2, màn 3"; màn 3–5 từ ý
  "kết hợp màn 1 và màn 2", bỏ ý băng chuyền). Trang đầu liệt kê 5 màn; màn chưa mở mờ, có ổ
  khoá + "Xong màn N để mở". Tiến độ ở `gem-pl` (`lv` = màn cao nhất đã xong, `b3` = kỷ lục
  màn 3, `b4` / `b5` = `{s: sao, t: giây còn}`). Nút "Chơi phân loại" dưới poster mở màn đầu
  tiên chưa xong. Màn xong khi: 1 chai + 3 món vào đúng bao; 2 hết 10 món; 3 hết 60 giây; 4 dọn sạch bàn
  (hết giờ mà còn món thì chưa mở màn 5). Bảng `LEVELS` trong `js/phanloai.js`.
  - **Đồng hồ (màn 3–5):** thanh + số giây, Udon ngồi cuối thanh. Đếm 3-2-1 "Bắt đầu!" sau thẻ
    Cách chơi; trước đó bấm bao không tính. Chỉ chạy khi đang thấy (thẻ Cách chơi / "?" mở
    hoặc chuyển tab thì dừng). 10 giây cuối: thanh đỏ, số giây đập, tích tắc mỗi giây, nhạc
    nhanh lên (`tempo()`: 84 → màn 3 100 / 126, màn 4 92 / 116, màn 5 100 / 126 nhịp / phút).
    Trừ giờ thì "−N giây" bay lên cạnh đồng hồ.
  - **Màn 3 · Thử thách 60 giây:** món ngẫu nhiên trong 34 món, liên tục; đúng → món mới ngay,
    sai bao → −3 giây, bao đúng sáng lên, món mới sau ~1 giây. Không có Udon kéo quần. Kỷ lục
    lưu trên máy; màn cuối liệt kê món nhầm kèm lý do.
  - **Màn 4 · Dọn bàn sau buổi tiệc:** 8 món trên bàn (4 món cần sửa soạn + 4 món tiệc ngẫu
    nhiên trong `PARTY`, có cả đồ ăn thừa), 90 giây. Nhãn hồng dưới món nói món còn gì: chai nước
    hoặc chai dầu ăn (ngẫu nhiên) còn nắp / còn tem / chưa bóp bẹp; ly trà sữa còn trà; túi khí
    còn hơi; gói snack còn vụn bánh + chưa gấp (nhãn riêng từng món: `pl.c.<bước>.<id>`, `own()`)
    (`PREP`). Chai cao gấp đôi ô khác (`.is-bottle`, chiếm 2 hàng), chạm thẳng vào nắp / tem /
    thân chai như màn 1 (không trừ giờ khi chạm chỗ chưa làm được, chỉ chọn món). 3 dụng cụ, hình
    trước → sau (SVG tự vẽ, `ICON`): Làm sạch (ly còn trà → ly sạch có giọt nước), Làm xẹp (túi khí
    phồng → dẹt), Gấp gọn (gói snack → gấp lại) — chọn món rồi chạm dụng cụ, hoặc kéo món lên dụng
    cụ. Nắp, tem tháo ra thành món riêng trên bàn (nắp → 2-4-5, tem → nilon cứng). Dùng dụng cụ không
    cần: −2 giây. Bỏ vào bao khi chưa sửa soạn xong, hoặc nhầm bao: −5 giây (lần đầu Udon
    kéo quần). Sao: 3 sao nếu nhầm ≤ 1 lần và còn ≥ 40% thời gian; 2 sao nếu nhầm ≤ 3; còn lại 1.
  - **Màn 5 · Tiệc chưa tàn:** như màn 4 nhưng 6 món có sẵn (2 món cần sửa soạn), 10 món đặt
    thêm, món đầu sau 9 giây, càng về sau càng nhanh (9 → 7 giây, `gap`); bàn trống thì món kế tới
    ngay; 150 giây. **Mỗi món có giờ riêng** (Anna 24/10, thay luật "quá 10 món trên bàn"): vạch dưới
    món ngắn dần, 33 giây + 8 giây cho mỗi bước cần làm (`life`, `per` trong `TABLE.tiec`); 6 món đầu
    hết giờ so le 7 giây (`apart`, không rơi cùng lúc). Hết giờ thì món vào **thùng rác** cạnh Udon (thùng vẽ SVG đầy dần,
    `binDraw()`); đồ tái chế = rác chôn lấp, tính vào thùng; đồ ăn thừa thì vốn vào rác thường,
    không tính. 5 món trong thùng = **"Thùng rác đầy ắp rồi!"**: thua, hiện tranh thùng đầy
    (`thung-day`) + danh sách món thành rác chôn lấp và đáng lẽ vào bao nào. Sao màn 5: 3 sao nếu
    thùng trống và nhầm ≤ 1; 2 sao nếu thùng ≤ 2 và nhầm ≤ 3; còn lại 1. **Độ khó** (Anna 24/10:
    "làm màn 5 dễ hơn chút", bản đầu 15 + 5 giây, món đến 6 → 4 giây, 120 giây: người chơi giả lập
    biết hết đáp án thua từ 1,5 giây mỗi lần chạm). Giờ: 2 giây mỗi lần chạm thắng cả 3 ván thử
    (1–3 sao), 2,5 giây thua 2/3 ván. Khi gói snack thêm bước làm sạch và chai trần trên bàn phải
    bóp bẹp (24/10), `life` 26 → 29 giây. Khi đồ đựng thức ăn bẩn ngẫu nhiên (25/10, nhiều việc hơn
    hẳn; Anna: "khó chút cũng được, người khéo và nhớ vẫn qua được"): `life` 33 giây, `gap` 9 → 7
    giây, `apart` 7 giây — người chơi giả lập chạm 2 giây một lần thắng 3/3 ván (1–2 sao, còn 29–38
    giây), 2,5 giây thua sát nút (còn 2–5 món). Người chơi giả lập chọn món rồi chạm bao = 2 lần
    chạm; người thật kéo thả một lần nên nhanh hơn thế. Người chơi giả lập: `scratchpad` của phiên
    24/10 (chạm món sắp hết giờ trước, rồi dụng cụ / bao; nắp, tem tháo ra thì bỏ bao ngay); muốn dễ
    nữa thì tăng `life` / `per`, giãn `gap`. Tăng riêng `life` gần như không đỡ: cái nghẽn là tổng
    số việc so với nhịp món đến.
  - **Tranh trước / sau** (ChatGPT, Anna 24/10, `sheet-don-ban`): ly còn trà `ly-tra-sua-day`, túi
    khí xẹp `tui-khi-xep`, snack gấp `goi-snack-gap`, chai dầu ăn nắp đỏ `chai-dau-nap` (tháo nắp
    trên hình: cắt 12% trên cùng, chai nước 14%). `BOTTLE`, `STEP_PIC`, `thingPic()`.
  - **Nhẹ:** `js/phanloai.js` ~95 KB (nén khi tải ≈ 28 KB); chơi hết màn 1–2 ≈ 812 KB đo ở máy
    thử (server không nén script, online nhẹ hơn ~65 KB); phép kiểm chặn 900 KB (từ 800, vì màn 1
    thêm 3 món có tranh trước / sau).
  - Chữ: `pl.lv*`, `pl.fast_*`, `pl.ban_*`, `pl.tiec_*`, `pl.t.*` (dụng cụ), `pl.c.*` (nhãn),
    `pl.h.*` (gợi ý), `pl.tap.*` / `pl.did_*` (chạm vào chai), `pl.g3_*` → `pl.g5_*`. Kiểm tra: `python3 tools/check-studio.py phanloai_lv`
    (đồng hồ của trang chạy nhanh bằng Playwright).
- **Màn cuối:** số món đúng, các món nhầm kèm lý do, và **Mang rác đi đâu?**:
  - Trạm Tagom: Số 105B1 (mặt sau), ngõ 3 Khuất Duy Tiến, Thanh Xuân Bắc (dãy nhà đối diện
    trường mầm non Thanh Xuân Bắc); T2–T6 14h–19h, T7–CN 9h–19h, nghỉ trưa 12h–14h; nút Chỉ
    đường + fanpage `facebook.com/tagom.tamer`. Đổi: `TAGOM_ADDR`, `pl.tagom_*` trong
    `js/phanloai.js`.
  - Gem: chỉ nhận **xốp tấm phẳng, nguyên tấm** (không lỗ khoét, không bẻ vụn) và **đĩa CD
    nguyên tấm, không vỡ** (`pl.gem_what`). Địa chỉ / giờ lấy từ `footer.address`,
    `visit.hours_value`; link Chỉ đường viết sẵn trong `js/phanloai.js`. Đổi địa chỉ Gem thì
    sửa cả chỗ này.
- **Tranh:** ChatGPT (prompt: `docs/prompts.md` → "Phân loại rác"), cắt bằng
  `python3 tools/rac-assets.py <thư mục ảnh gốc>` → `images/studio/rac/` (Udon 240 px, món
  300 px, kéo quần 720 px) + poster. Thêm món: vẽ thêm tờ, thêm vào `SHEETS`
  + `ITEMS` + chữ `pl.i.<id>`, `pl.w.<id>`. Ảnh gốc 24/10 ở Drive, thư mục "elements" (Gem -
  Elements 75–79): đặt tên lại `sheet-don-ban`, `thung-day`, `irasutoya-nhua`, `tui-rac`,
  `irasutoya-an-thua` rồi chạy script (đồ ăn thừa nằm sát nhau: `GAP` 14; móc áo chạm xô: bỏ theo
  màu xanh lá, `CLEAN`).
- **Kéo thả (sửa 23/10, Anna: "không kéo được bằng tay"):** hình món đang kéo (`.pl-ghost`) gắn
  vào `body` nhưng z-index 99, nằm **dưới** bảng (`.st-modal` 800): kéo vẫn chạy nhưng không thấy
  gì di chuyển, chỉ thấy món mờ đi. Giờ z-index 1000 (trên cả giỏ hàng 900). Kéo chuột không
  bôi đen chữ (`user-select: none` ở sân chơi và hàng bao). Đã kiểm: Chromium máy tính (chuột) +
  điện thoại (ngón tay thật qua CDP); WebKit (lõi Safari, WebKitGTK qua WebDriver + Xvfb) bằng
  chuột thật: nhặt, thấy hình đi theo, thả đúng bao. Firefox: không cài được (mạng chặn).
- **Kiểm tra:** `python3 tools/check-studio.py phanloai` (màn 1–2) và `phanloai_lv` (màn 3–5).

### Bất ngờ ngoài phố: rác rơi (05/11/2026, Anna)

Ngoài phố thỉnh thoảng có rác rơi cạnh chân nhân vật; khách chạm để nhặt. Chỉ để vui: không
điểm, không phạt. Code: `js/racroi.js` (`window.GemRacRoi`, tải khi lần đầu cần), lịch hẹn giờ +
nút bật / tắt ở cuối `js/studio.js` (`bn*`, "Bất ngờ ngoài phố").

- **Khi nào rơi:** chỉ ngoài phố. Lần 1 sau 15–20 giây, lần 2 sau 1–2 phút, từ lần 3 cách nhau
  3–5 phút, tối đa 10–15 lần một lượt ghé (bốc ngẫu nhiên một lần khi mở trang, Anna 06/11; `bnMax`, `bnGap`). Đồng hồ chỉ chạy khi đang ở ngoài phố,
  không mở bảng nào, không có thẻ hướng dẫn, tab đang mở (sessionStorage `gem-bn` = {n, left}:
  tải lại trang không đếm lại từ đầu). Vào studio khi rác đang nằm đó: rác biến mất, không đếm,
  lát nữa rơi lại.
- **Một lần rơi:** 80% là 1 món, còn lại 2–3 món (10 giây, thêm 3 giây mỗi món). Món lấy trong
  `images/studio/rac/` (chai, ly trà sữa, gói snack… dùng chung tranh với Phân loại rác). Rác nằm
  giữa khung nhìn (hai góc dưới có giỏ hàng và nút "?"), cạnh chân nhưng không đè lên nhân vật,
  không chồng lên nhau, cao ít nhất 44 px trên màn hình (điện thoại xoay ngang). Dải trên cùng
  báo "Ơ, có rác rơi!" + vòng đếm ngược. Chạm vào rác không làm nhân vật đi.
- **Không nhặt kịp:** Udon chạy vào từ phía có rác, cảnh cận Udon cắn ống quần (~3 giây, một câu
  ngẫu nhiên `rr.l1`–`rr.l8`, kiểu "Một bước chân qua, một cái chai ở lại." — vui, không bi kịch),
  nhân vật bị kéo lùi về chỗ rác, Udon ngồi chờ cạnh đó tới khi nhặt ("Udon chờ bạn nhặt nè").
  Kéo lùi dùng `dragTo` trong `js/studio.js` (vuốt / chạm chỗ khác thì thôi kéo).
- **Nhặt xong:** thẻ quà là **một thông điệp** (mẹo về rác, phân loại…), luôn kèm **nguồn có
  link** (mở tab mới). Thông điệp chưa xem ra trước, xem hết thì ngẫu nhiên. Số rác đã nhặt + các
  thông điệp đã mở lưu ở localStorage `gem-rac` = {n, seen, badges}. Huy hiệu khi đủ 100 / 200 / 500
  món ("Lá non", "Cây xanh", "Rừng nhỏ") — chỉ để vui. Đếm ngay khi nhặt món cuối, không đợi đóng thẻ.
- **Tủ sưu tầm:** mục "Nhặt rác ngoài phố" (số món) + nút "Mở Sổ thông điệp" (huy hiệu + các
  thông điệp đã mở, kèm nguồn).
- **Tắt:** bảng "?" → "Bất ngờ ngoài phố" (công tắc, localStorage `gem-batngo` = '0'). Tên chung để
  sau này thêm trò ngẫu nhiên khác vào cùng công tắc.
- **Thông điệp (`MSGS`, 55 câu, soạn 05–06/11/2026):** mỗi câu phải có **nguồn mở được, đã đọc
  trang kiểm** — không viết theo trí nhớ, không suy diễn quá lời nguồn. Sáu nhóm (`rr.cat.*`):
  - *Phân loại rác* + *Bỏ rác đúng* (`tg-*`, 14 câu): 6 poster Tagom (fanpage Tagom).
  - *Bỏ rác đúng / Đồ cũ / Bớt rác* (`ep-*`): US EPA — What You Can Do, Used Lithium-Ion Batteries,
    Electronics Donation and Recycling, Preventing Wasted Food At Home, Composting At Home.
  - *Vải và tái chế / Đồ cũ* (`ee-*`, `ec-01`, `em-01`): Cơ quan Môi trường châu Âu (EEA: trang
    Textiles, FAQ, hai báo cáo "role of design" và "management of used and waste textiles"), Ủy ban
    châu Âu (Textiles Strategy), Ellen MacArthur Foundation.
  - *Khí hậu* (11 câu) — Climate Box của UNDP:
    - `cs-*` (7 câu): **bản Đông Nam Á** (2024), đọc qua bản thảo dịch tiếng Việt 13/06/2025 (YPWG + Live &
      Learn) Gem gửi trên Drive, thư mục "Climate Box" (bản thảo chỉ có Phần 1–2). Link: trang UNDP Thái Lan của
      bản Đông Nam Á (undp.org chặn truy cập tự động, mở bằng trình duyệt thì được). Bản in tiếng Anh
      `Final_ClimateBox2024PRINT_SEA.pdf` (29 MB) công cụ Drive không đọc được.
    - `cb-*` (4 câu + 1 câu Đồ cũ): mẹo thực hành từ **sách 2015** (Phần 3: dấu chân carbon, tiết kiệm
      năng lượng — bản thảo Đông Nam Á không có phần này), link trang thư viện UN CC:Learn; số liệu là ví
      dụ của sách, ghi "khoảng". Bỏ câu "xe đạp thay ô tô" (không hợp cách đi lại ở Hà Nội) và câu quả táo (Anna 06/11). Khi có Phần 3 bản
      Đông Nam Á thì thay `cb-*`.
  - **Bỏ nhóm "Quy định"** (Anna 06/11): không dùng Báo điện tử Chính phủ; mức phạt không phân loại
    rác trên thực tế gần như chưa áp dụng nên không nhắc.
  - Không dùng được: unep.org, loveyourclothes.org.uk, thuvienphapluat.vn, climate-box.com
    (Cloudflare chặn truy cập tự động), hanoi.gov.vn (máy chủ ngắt kết nối), vbpl.vn (đường dẫn văn
    bản cũ chuyển về trang chủ). Số liệu WRAP về "kéo dài đời quần áo 9 tháng" khác nhau giữa các
    báo cáo (4–10%, 5–10%, 20–30%) nên không đưa vào.
  - Nguồn hiện theo ngôn ngữ (`source` / `source_en`). Thêm câu: một dòng trong `MSGS` (`id`, `cat`,
    `vi`, `en`, `source`, `source_en` nếu cần, `url`); `id` không đổi về sau (Sổ thông điệp nhớ theo
    `id`; id đã bỏ thì tự lọc khỏi sổ). Nhóm mới thì thêm chữ `rr.cat.<nhóm>`.
- **Chữ:** `rr.*` trong `js/racroi.js`; `studio.bn_*`, `studio.tu_rac_*`, `studio.tu_book` trong
  `js/studio.js`.
- **Kiểm tra:** `python3 tools/check-studio.py racroi` (điện thoại: rơi trong khung, nhặt, thẻ có
  nguồn, đếm; máy tính: hết giờ → Udon kéo, ngồi chờ; vào trong thì dọn; công tắc tắt; huy hiệu
  100 + Sổ thông điệp). Các phần kiểm khác tắt sẵn trò này (`BN_OFF`) cho rác khỏi đè lên chỗ
  chúng chạm.

### Studio: công bố (14/11/2026)

Anna chốt 12/11/2026, sau một lượt kiểm toàn bộ web (11/11):

- **Lối vào:** mục "Studio 2D" trên menu (sau Sản phẩm, cả menu điện thoại) + khối "Studio 2D"
  ở trang chủ, giữa Sản phẩm và Workshop. Ảnh của khối là bản tĩnh
  (`images/studio/xem-truoc-mat-tien.webp`), **không nhúng studio thật**: studio tải khoảng 3 MB
  tranh, và vuốt để đi dạo sẽ tranh với cuộn trang. (18/11: khối lên ngay dưới hero, ảnh tĩnh thay
  bằng video — xem "Trang chủ: Studio 2D ngay dưới hero".) PR #47 (ra mắt thử 12/10, chưa merge) được
  thay bằng đợt này.
- **Menu 7 mục** không vừa một hàng dưới 1100px (nút ngôn ngữ rớt xuống hàng hai, đo ở cả hai
  ngôn ngữ). Ở 960–1099px mục "Trang chủ" ẩn đi (`.nav-menu > .nav-home`); logo vẫn về trang chủ.
- **Tranh vẫn là bản tạm (ChatGPT), chưa có ngày thay.** Vì vậy chữ cho khách không ghi "vẽ
  tay" (câu mô tả cũ của `studio.html` có ghi), và cũng không gắn nhãn "bản thử" hay hứa "đang
  vẽ lại". Đã bỏ `noindex`.
- **Ảnh khi chia sẻ link:** `studio.html` có `og:title` / `og:description` / `og:image`
  (1200×630, `images/studio/og-studio.jpg`, URL tuyệt đối — Facebook và Zalo không nhận đường
  dẫn tương đối; `index.html` và `season-02.html` cũng sửa thành tuyệt đối). **Cố ý không có
  `og:url` và `rel=canonical`:** Facebook lấy địa chỉ đó làm đích của bài đăng, nên link thiết kế
  (`?d=…`) và link có nguồn (`?src=…`) sẽ rơi mất phần sau dấu hỏi.
  Hai ảnh chụp từ chính trang thật bằng `python3 tools/studio-preview.py` (trang đọc bố cục đã
  phát hành từ Supabase, công cụ giấu thanh nút và nhãn rồi chụp). Chạy lại khi cảnh ngoài phố
  đổi, commit hai file, **đổi số sau `og-studio.jpg?v=` trong `studio.html`** (Facebook và Zalo
  giữ ảnh theo địa chỉ, địa chỉ mới thì mới lấy ảnh mới), rồi vào Facebook Sharing Debugger bấm
  "Scrape again" — Facebook giữ ảnh cũ rất lâu.
  **Lỗi đã gặp (12/11/2026):** hai ảnh đầu tiên lên `main` có dính thanh "This site is also
  available in English" ở góc dưới trái. Công cụ chụp chạy trình duyệt tiếng Anh nên trang hiện
  thanh mời đổi ngôn ngữ (`.lang-hint` trong `js/i18n.js`), và ảnh chỉ được xem ở cỡ thu nhỏ nên
  không ai thấy. Phát hiện khi kiểm bản live sau merge, chụp lại ngay trong ngày. Công cụ giờ
  chạy trình duyệt `vi-VN`, giấu `.lang-hint`, và **dừng lại không lưu ảnh** nếu còn thứ gì nằm
  đè lên cảnh (dò từng điểm cách nhau 24px). Ảnh tạo ra thì mở xem ở kích thước thật.
- **Nguồn của đơn:** `js/basket.js` đọc `?src=` (chữ thường / số / gạch, tối đa 24 ký tự) vào
  `sessionStorage gem-src`; đơn đặt trong lượt ghé đó ghi `[nguồn: …]` vào ghi chú. Bài đăng
  dùng `…/studio.html?src=fb`, thẻ QR ở quầy `?src=qr`… Không có link thì nguồn là trang đặt
  (`studio` / `web`), link thiết kế được chia sẻ là `link-chia-se`. Không đếm lượt xem, không
  gửi đi đâu.
- **Lần tải đầu:** trước đây trong lúc chờ bố cục (khoảng 2 giây trên 4G tốt, 5 giây trên 4G
  chậm) màn hình trống, bên dưới là thanh nút của bên trong studio, bấm không ăn. Giờ `<html>`
  mang thêm lớp `st-boot` cho riêng lần chờ này (`st-wait` còn dùng cho mỗi lần qua cửa): Udon
  và dòng "Đang mở cửa studio…" hiện sau 0,6 giây, thanh nút / "?" / giỏ ẩn tới khi cảnh dựng
  xong. Thêm `preconnect` tới Supabase.
- **Tên tiếng Anh của các khu:** khu chủ đặt tên tiếng Việt mà để trống "Tên tiếng Anh" thì bản
  tiếng Anh từng hiện tên Việt ("Góc thử đồ", "Quầy thu ngân"…). Giờ dùng tên tiếng Anh có sẵn
  của việc khu đó làm (`enName` → `ACT_NAME`); khu loại "link" giữ chữ của chủ vì không có tên
  sẵn. Muốn tên riêng thì điền "Tên tiếng Anh" trong Lắp studio.
- **Kiểm tra:** `python3 tools/check-studio.py launch` (tên khu hai ngôn ngữ, `?src=`, thẻ chia
  sẻ) và `slow` (dòng chờ, thanh nút ẩn).

**Deploy kẹt 06/11 — đáng nhớ.** Lượt Pages #121 (PR #91): bước "Deploy to GitHub Pages" đứng ở
`updating_pages` 10 phút rồi `Timeout reached, aborting!`. Bấm chạy lại thì lượt đó nằm mãi ở
"Queued" mà không tạo job nào (huỷ qua API cũng bị từ chối: `Cannot cancel a workflow re-run
that has not yet queued`), nên bản live chậm hơn `main` một lần merge suốt 6 ngày mà không ai
biết. Gỡ bằng **một commit mới trên `main`** (PR #92): lượt #122 chạy 51 giây. Sau mỗi lần merge
nên nhìn bản live (`?v=` trong `studio.html`), đừng chỉ tin là đã lên.

**Đợt hai (cùng tuần công bố): điện thoại và đơn hàng.**

- **Mã QR chỉ hiện khi giá đã chốt.** Giỏ có món khoảng giá (túi 80.000–300.000đ, "giá tuỳ từng
  chiếc") hoặc món "Liên hệ" mà chọn chuyển khoản thì màn cảm ơn từng điền sẵn tổng các giá
  thấp nhất vào mã QR và ghi "Chuyển xong bạn không cần báo lại". Giờ (`priceOpen()` trong
  `js/basket.js`): form ghi "Gem nhắn bạn tổng tiền kèm mã QR sau khi chốt giá", màn cảm ơn chỉ
  có mã đơn và câu hẹn, không mã QR, không số tiền. Đơn vẫn lưu `payment_method = 'qr'`, nên
  **nhân sự thấy đơn chuyển khoản chưa trả thì nhắn tổng tiền kèm mã QR** (từ app ngân hàng;
  admin chưa có nút tạo QR). Database không đổi. Giá đã chốt mà giao tận nơi thì dưới mã QR có
  thêm dòng "Số tiền trên chưa gồm phí giao hàng"; tự đến lấy thì lựa chọn trả khi nhận ghi
  "Trả tại cửa hàng khi bạn đến lấy".
- **Form đặt hàng.** Số điện thoại: bỏ dấu cách / chấm / gạch / ngoặc rồi phải còn 9–15 chữ số
  (nhận `+84…` và số nước ngoài); trước đây gõ "abc" vẫn gửi được, mà số điện thoại là cách duy
  nhất Gem liên lạc với khách. Số gửi lên database là dạng đã bỏ dấu. Địa chỉ bắt buộc, trừ khi
  chọn tự đến lấy. Lỗi hiện ngay dưới ô sai (`fieldError`), ô đầu tiên được đưa vào giữa màn
  hình; dòng lỗi chung của form nằm trên nút gửi (trước nằm dưới nút, khuất trên điện thoại).
  Mới kiểm ở trình duyệt; `create_order()` vẫn chỉ kiểm "không rỗng" — thêm kiểm ở database
  khi có dịp sửa hàm đó.
- **Phân loại rác trên điện thoại.** Vùng nhìn thật của iPhone trong Safari khoảng 390×664, máy
  Android nhỏ 360×640: ở màn 1 và 4 toàn bộ bao (màn 4 cả dụng cụ) nằm dưới mép màn hình, đồng
  hồ thì đang chạy, và kéo một món không làm bảng cuộn. Giờ dụng cụ, dòng trả lời và bao nằm
  chung trong `.pl-dock`, ghim ở đáy bảng trên điện thoại (dọc, và cả khi xoay ngang); bàn đồ
  cuộn phía trên. Màn bắt đầu thì bảng tự cuộn cho đồng hồ lên đầu (`settle()` trong
  `js/phanloai.js`). Giỏ nổi từng đè lên bao cuối: ẩn khi trò chơi mở (`html.pl-open`, gỡ trong
  `openSheet` / `closeSheet` của `js/studio.js`). Máy tính không đổi.
- **Kiểm tra:** `python3 tools/check-studio.py order` và `plphone`.

**Để sau công bố:** ảnh 5 bài Bản tin cũ nặng 6–8 MB cần nén lại (ảnh mới đã được thu nhỏ
khi tải lên từ 17/12/2026), trang Workshop không còn buổi nào sắp tới mà đầu trang vẫn
mời "chọn buổi", kiểm số điện thoại ở database, nút tạo QR trong admin, bố cục hai cột cho trò
chơi khi xoay ngang.

### Pháp lý: trang chính sách, thông báo ở form (12/11/2026)

Rà website theo luật đang có hiệu lực (11/2026) trước ngày công bố Studio. Website là một
"nền tảng thương mại điện tử kinh doanh trực tiếp có chức năng đặt hàng trực tuyến" (shop tự bán,
có giỏ và form gửi đơn). Văn bản chính:

| Việc | Văn bản |
|---|---|
| Nội dung phải công khai, quy trình đặt hàng, thông báo website | Luật Thương mại điện tử 122/2025/QH15 (từ 1/7/2026), Điều 11, 12, 14, 16; Nghị định 248/2026/NĐ-CP Điều 4–14, 22–24. Nghị định 52/2013 và 85/2021 đã hết hiệu lực |
| Thông tin cho người tiêu dùng khi mua từ xa | Luật Bảo vệ quyền lợi người tiêu dùng 19/2023/QH15 Điều 15–17, 37–38 |
| Dữ liệu cá nhân | Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15 (từ 1/1/2026), Nghị định 356/2025/NĐ-CP; xử phạt: Nghị định 330/2026/NĐ-CP |
| Thư quảng cáo | Nghị định 91/2020/NĐ-CP (nhãn "[QC]", cách từ chối, tối đa 3 thư / 24 giờ) |
| Nhãn hàng hoá (nội dung phải có trên trang bán) | Nghị định 37/2026/NĐ-CP Điều 41–42; hàng đã qua sử dụng được miễn (Điều 35) |
| Trang thông tin, tên miền, trò chơi trên mạng | Nghị định 147/2024/NĐ-CP |
| Quảng cáo | Luật Quảng cáo (sửa 2025, Luật 75/2025/QH15); Thông tư 12/2026/TT-BVHTTDL về từ ngữ "nhất", "duy nhất" và từ khẳng định "tính độc bản" |
| Nội dung do AI tạo | Luật Trí tuệ nhân tạo 134/2025/QH15 Điều 11: chỉ phải ghi chú khi dễ gây nhầm là thật. Vì vậy chữ trên web **không gọi tranh Studio là "vẽ tay"** |

**Đã làm trên web (đợt này):**

- **`chinh-sach.html`**: ai đứng sau trang, giá, đặt hàng và giữ chỗ, thanh toán, nhận hàng, góp ý và
  khiếu nại, thông tin cá nhân (thu gì, để làm gì, ai xem được, dữ liệu nằm ở máy chủ ngoài Việt Nam,
  lưu bao lâu, quyền của khách). Chữ là khoá `policy.*` trong `js/i18n.js`. **Mỗi câu nói đúng việc web
  và shop đang làm**; không viết điều chưa được chốt. Đổi cách làm thì sửa câu tương ứng và
  `policy.updated`.
- **Đường tới trang đó**: footer của 9 trang (`.footer-policy`, dưới câu tagline), form đặt hàng, form
  giữ chỗ, ba form bản tin, bảng "?" của Studio (Studio không có footer).
- **Dòng thông báo ở form** (Luật BVDLCN Điều 9, 19; Luật BVQLNTD Điều 17): `basket.legal` trên nút
  "Gửi đơn cho Gem", `ws.legal` trên nút "Giữ chỗ", `common.ml_note` dưới ba form bản tin,
  `studio.memo_note` ở Bảng lời nhắn. Thông tin cần để làm đúng việc khách nhờ thì không phải xin
  đồng ý riêng, nhưng vẫn phải nói rõ dùng để làm gì; bấm nút gửi sau khi đọc dòng đó là hành động
  đồng ý (luật không nhận im lặng hay ô đánh dấu sẵn).
- **Nội dung đơn trên màn cảm ơn** (Luật TMĐT Điều 12.3; Luật BVQLNTD Điều 38): khách không có tài
  khoản để xem lại đơn, nên màn cảm ơn giữ nguyên nội dung đơn (mã đơn, món, tổng, tên, số điện thoại,
  địa chỉ, cách trả tiền) kèm nút "Chép" (`orderBody` trong `js/basket.js`, lấy từ `orderText()` trước
  khi giỏ bị xoá; chữ khách gõ đi qua `esc()`).
- **Ưu đãi chia sẻ của Chạm Mùa**: bỏ "Google Maps" (Google cấm đổi quà lấy đánh giá).

**Thông tin người bán (18/11/2026, Anna):** HỘ KINH DOANH GEM CHẠM SẮC, mã số thuế, địa chỉ đăng ký
kinh doanh (khác địa chỉ studio ở Lê Gia Đỉnh) — trong mục `#ve-gem` của `chinh-sach.html` (`policy.who_*`)
và dòng `.footer-legal` (`footer.legal`: tên + mã số thuế, **không** có địa chỉ đăng ký — Anna muốn địa chỉ
đó chỉ ở trang Chính sách) ở footer 10 trang. Lưu ý: từ 01/7/2025 mã số thuế của hộ kinh
doanh là số định danh cá nhân của chủ hộ (Thông tư 86/2024/TT-BTC); chủ shop đã biết và chọn đăng. Đổi
địa chỉ đăng ký thì sửa cả hai chỗ.

**Chưa viết được vì chờ chủ shop chốt** (đừng tự điền): số / ngày / nơi cấp giấy đăng ký hộ kinh doanh
và người chịu trách nhiệm nội dung nếu luật mới bắt (chưa đối chiếu được Nghị định 248/2026); biểu phí,
khu vực và thời gian giao hàng (luật muốn số tiền phải trả hiện đủ **trước** khi gửi đơn, nên phí giao
cần hiện trong giỏ; món "Liên hệ" / khoảng giá cũng vướng điểm này); điều kiện, thời hạn đổi trả và
hoàn tiền; thời hạn trả lời khiếu nại; nội dung nhãn của từng sản phẩm (bên chịu trách nhiệm, xuất xứ,
thành phần, cách bảo quản: nhập ở ghi chú sản phẩm trong admin).

Các thủ tục với cơ quan nhà nước và các điểm cần hỏi luật sư nằm trong danh sách riêng của chủ shop,
**không ghi trong repo**: repo và GitHub Pages đều công khai.

Kiểm tra: `python3 tools/check-studio.py order` (trang chính sách đủ 7 mục, mọi khoá có hai ngôn ngữ,
footer 10 trang có link, dòng thông báo trên nút gửi, nội dung đơn ở màn cảm ơn) và `guide` (link trong
bảng "?").

### Studio hiện cảnh mặc định thay cho bố cục đã lắp (sửa 13/10/2026)

**Triệu chứng:** mở `studio.html` thấy mặt phố mặc định (monstera, bình tưới, ghế gỗ,
chuồn chuồn trên bậu cửa) thay cho mặt phố đã lắp; dữ liệu `studio_layout` vẫn nguyên.
**Nguyên nhân:** `loadLayout()` chờ bố cục tối đa 2,5 giây rồi dựng cảnh mặc định, và
không bao giờ đổi lại khi bố cục về muộn. Máy chủ trả lời ~60–130 ms, nhưng mạng điện
thoại (log: MobiFone, Hà Nội) + ngay sau một lần cập nhật web (mọi file tải lại) thì dễ quá
2,5 giây. **Sửa:**
- Bố cục khách vừa thấy được giữ trong `localStorage['gem-layout']` (dữ liệu công khai,
  đã qua `sanitize()` khi đọc lại); lần sau dựng cảnh ngay bằng bản đó, vẫn hỏi database,
  khác thì dựng lại (`lateLayout`).
- Chưa có bản giữ: chờ tới 8 giây (màn hình chờ `st-wait`); quá 8 giây thì cảnh mặc định,
  bố cục về lúc nào thì dựng lại lúc đó. Đang mở bảng thì đợi đóng bảng rồi mới dựng.
- Chế độ xem nháp (`?nhap=1`) không dùng bản giữ.
**Kiểm:** `tools/check-studio.py slow` (database trả lời chậm 4 / 10 giây); bản cũ trượt
cả ba trường hợp, ra đúng cảnh mặc định như ảnh chụp lỗi.

### Lắp studio: lưu / mở / phát hành (10/2026)

- **Lỗi cũ:** nút trong menu "Lưu" (Mở, Lưu vào…, Xoá) lọt xuống `barClick`, và
  nút nào không biết thì bị coi là "Xuất bản" → hỏi phát hành ở mọi nút. Giờ
  thanh công cụ chỉ xử lý nút của nó; đầu trình lắp dùng `data-hd`.
- **Thanh đầu:** "Đang sửa: <tên>" · trạng thái tự lưu · "Khách đang thấy: <tên>"
  + Bố cục / Xem thử / Lưu / Phát hành.
- **Tự lưu nháp** 2 giây sau mỗi thay đổi (dòng `draft`; cột `name` của nháp giữ
  id bố cục đang mở để mở lại đúng bố cục). Không còn "chưa lưu, rời đi?".
- **Bố cục:** tấm trượt (điện thoại) / bảng bên phải (máy tính), mỗi bố cục một
  thẻ có ảnh thu nhỏ, nhãn Đang chạy / Đang sửa, Mở / Phát hành / Đổi tên / Nhân
  bản / Xoá (xoá hỏi ngay trên thẻ). Mở khi có thay đổi chưa lưu → hỏi lưu / bỏ.
- **Phát hành:** hỏi một lần bằng khung trong trang; trước khi ghi `live`, bản
  khách đang thấy được chép sang dòng `prev` → nút "Hoàn tác phát hành" (toast) và
  "Trả lại bản trước" trong danh sách. Không cần migration (owner ghi được mọi id,
  `prev` khách không đọc được).
- **Thư viện:** giữ tab + vị trí cuộn sau mỗi lần thêm; tab "Vừa dùng" (8 ảnh,
  `localStorage['gem-se-recent']`); ô tìm theo tên ảnh / tên tab.
- Hộp thoại của trình duyệt (`confirm` / `prompt`) không còn dùng trong trình lắp.

### Lắp studio: chạm trên điện thoại (10/2026)

- **Lỗi cũ:** món nào cũng `touch-action: none` và bị chọn + kéo ngay khi chạm →
  vuốt để cuộn màn hình là kéo nhầm món; hai món chồng nhau thì món trên luôn
  thắng; tay cầm nhỏ.
- **Giờ (ngón tay / bút):** chạm 1 lần = chọn, chỉ món đang chọn mới kéo được.
  Vuốt chỗ khác = cuộn (`.se-el` để `pan-x pan-y`, chỉ `.is-sel` / `.se-grab`
  là `none`). Món đang chọn có "bản sao trong suốt" `.se-grab` nằm trên mọi món
  và mang tay cầm → ngón trong viền của nó luôn kéo đúng món đó. Chạm lại vào
  món đang chọn = chọn món ngay dưới (`pickAt`, vòng tròn). Hai ngón chỉ đổi
  cỡ / xoay khi ngón đầu đặt trên món đang chọn. Chuột vẫn bấm-kéo thẳng như cũ.
- **Khoá món:** `items[].lock` (giữ qua `sanitize`, studio.html bỏ qua). Món khoá
  `pointer-events: none`; mở lại ở dải "Món đã khoá" dưới sân khấu.
- Tay cầm vùng chạm ~44px (`::before`), món nhỏ hơn 72px trên màn hình chỉ còn
  góc dưới phải. Kiểm tra: `fingers()` trong `tools/check-studio.py`.

### Lắp studio: Loại của món (10/2026)

Mỗi món trong studio có một **Loại** (ô đầu tiên dưới dải công cụ khi chọn món):

| Loại | Khách | Lưu ở đâu |
|---|---|---|
| Trang trí (mặc định) | — | — |
| Sản phẩm | chạm xem thẻ, kéo vào giỏ | `items[].sku` (như cũ) |
| Câu chuyện | chạm đọc; kéo thả vào Udon → thẻ có dòng "Để Udon kể bạn nghe nhé." | **`studio_info`** theo ảnh |
| Khu vực | nhân vật đi tới `x` của món, chạy hành động (`ACTS`, giống khung bấm) | `items[].zone = { act, link?, vi?, en? }` |
| Lời thoại | bong bóng, mỗi chạm một câu | **`studio_info.lines`** theo ảnh |
| Bảng tin | chữ đè lên ảnh: buổi workshop gần nhất còn chỗ / bài Bản tin mới nhất; chạm mở trang | `items[].board = { feed }` |

- Thêm cho mọi loại: **Hiện từ / đến** (`items[].show`, 'YYYY-MM-DD', so theo ngày máy khách).
- Khung bấm rời (`hot`) **vẫn giữ** — một tủ có thể có hai khung (đồ trang trí + gối).
- Câu chuyện / lời thoại thuộc về **ảnh** (`src`): đặt ảnh ở bố cục nào cũng kể y vậy,
  sửa xong khách thấy ngay, không cần phát hành lại. Món mới thả vào mà ảnh đã có
  câu chuyện / lời thoại thì tự nhận loại đó.
- Bảo mật: mọi chữ của chủ đi qua `textContent` / `esc()`; link qua `linkOk`, ảnh qua
  `srcOk` (`GemLayout.info`). Giờ trên bảng tin theo múi giờ `Asia/Ho_Chi_Minh`.

**Bảng `studio_info`** (src PK, kind, title_vi/en, body_vi/en, image, link, lines jsonb,
updated_at): `si_read_all` cho anon + authenticated; insert / update / delete chỉ
`is_owner()`. GRANT select cho anon + authenticated, insert/update/delete cho
authenticated. SQL: `supabase/migrations/20261006_studio_info.sql`.
Migration `gem_studio_info` (đã chạy 06/10/2026). Đã kiểm ba vai: anon → đọc được, ghi
`permission denied`; đăng nhập không phải owner → `violates row-level security policy`
(update / delete sửa 0 dòng); owner → ghi được (insert, update, delete, upsert). Câu kiểm
GRANT-vs-policy không có dòng nào của `studio_info`.

Kiểm tra: `kinds()` trong `tools/check-studio.py`.

### Studio: góp ý đợt 4 (10/2026)

- **Phát hành báo `studio_layout_id_check`:** bảng chỉ nhận id `draft` / `live` /
  `p-…`; bản trước khi phát hành giờ nằm ở `p-ban-truoc` (ẩn khỏi danh sách). Lưu
  bản trước lỗi thì vẫn phát hành. FakeDB trong `check-studio.py` chặn id sai như thật.
  Đã kiểm trên database thật (06/10/2026): ràng buộc là
  `id in ('draft','live') or id ~ '^p-[a-z0-9-]{1,40}$'` — phần sau `p-` tối đa 40 ký
  tự, chỉ chữ thường / số / gạch nối. Dòng `p-ban-truoc` đã có trong bảng (một lần
  phát hành thật ghi ra); owner ghi đè được, `prev` bị từ chối đúng lỗi này (thử trong
  transaction rồi rollback). Id bố cục do `slug()` sinh dài nhất 35 ký tự nên luôn lọt.
- **Lên / Xuống:** món đang chọn không còn bị đẩy lên trên cùng (z-index) và mỗi lần
  bấm nhảy qua món kế tiếp **có chồng lên** nó.
- **Nhân vật không bước trên máy em gái:** máy bật "giảm chuyển động"
  (`prefers-reduced-motion`) → `walkTo` cho nhân vật tới thẳng, đứng một dáng.
  Giờ có nút **Hiệu ứng** trên thanh trên (`localStorage gem-motion` on/off; chưa chọn
  thì theo máy) và lần đầu Udon giải thích. Mọi hiệu ứng đi qua lớp `.st-calm`.
- **Bàn thiết kế:** nền giấy phủ lớp kem 80% (vải đúng màu hơn), bóng `.pt-ss` 0.6,
  bóng món `-bong` 0.8. Udon + lời + polaroid "Đồ thật" thành một hàng `.gv-row`
  dưới món (không đè lên món); chạm polaroid thì phóng to đè lên món, chạm lần nữa
  thu lại. Điện thoại: hàng gọn để rổ vải vẫn nằm trên thanh "May xong".
- **Chạm theo hình, không theo khung:** món có loại / sản phẩm trong studio chỉ nhận
  chạm ở phần có hình (`solidAt`: bản alpha nhỏ của ảnh, tính cả xoay / lật /
  object-fit contain). Chạm vào viền trong suốt thì rơi xuống khung bấm / tường.
  Ảnh tải lên (không xoá nền) tự cắt viền trong suốt (`GemImg.shrink` alpha → `trim`).
  Ảnh đã tải từ trước thì không tự cắt lại.
- **Tab "Khung bấm"** (chip đầu hàng tab thư viện): "+ Thêm khung" (`boxes[]` trong
  từng cảnh: `{ id 'k-…', box, stand, act, link?, vi?, en? }`), Chọn, Xoá; 7 khung có
  sẵn chỉ Ẩn / Hiện (thanh menu dưới của studio đi tới chúng theo id).
- **Món "Sau người" vẫn đè lên người** (món là Sản phẩm hoặc có Loại): các món đó ở
  `z-index: 3`, còn nhân vật thật ra chỉ ở 2 — luật `.st-player { z-index: 2 }` cũ nằm
  cuối `css/studio.css` đè lên luật `3` phía trên. Giờ thang lớp ghi một chỗ (khối
  `.st-item`) — **thang hiện tại ở "góp ý đợt 5" bên dưới** (bản đầu tách món nhận chạm
  lên lớp 3, làm đồ trang trí đặt trên "Khu vực" bị che). Chữ của Bảng tin đặt "Trước
  người" cũng lên cùng lớp với ảnh (trước đó nằm dưới ảnh). Kiểm tra: `layers()` trong
  `tools/check-studio.py`.
- **Thanh trên cùng tràn trên điện thoại** (từ khi thêm nút "Hiệu ứng"): chữ "Danh sách"
  đè lên tên trang, và nút EN bị cắt từ 390px trở xuống (360–375px thì gần như mất hẳn,
  không đổi được ngôn ngữ). Dưới 480px tên "Gem Studio 2D" nhường chỗ cho logo (chữ vẫn
  nằm trong link nên trình đọc màn hình vẫn đọc; vùng chạm quanh logo 44px); dưới 360px
  khoảng cách và lề hẹp lại cho vừa máy 320px. Từ 480px trở lên không đổi. Thêm nút nào
  vào thanh này thì chạy `topbar()` trong `tools/check-studio.py` (320 / 360 / 390 /
  480px, tiếng Việt + tiếng Anh).

### Studio: góp ý đợt 5 (10/2026)

Chủ studio giờ **ẩn gần hết khung bấm có sẵn** và giao việc cho món "Khu vực" (ảnh tự
tải lên, thường nằm trong một tấm trong suốt rộng hơn hình nhiều). Đợt này làm cho
studio đi theo **hình**, không theo khung.

- **Thang lớp trong `.st-world`** (khối `.st-item` trong `css/studio.css`, sửa số nào
  thì sửa cả khối): khung bấm **không có z-index** (nằm dưới mọi món, nên chạm trúng
  món trước) · **1** mọi món "Sau người", **theo đúng thứ tự chủ xếp, bất kể Loại** +
  giấy nhắn · **4** nhân vật · **5** món "Trước người" · **6** Udon và mọi nhãn tên
  (khung bấm, khu vực, sản phẩm) · **7** lời thoại. Lỗi đã gặp: món có Loại / sản phẩm
  từng ở lớp 3, đồ trang trí ở lớp 1 → túi treo trên bình phong (bình phong là "Khu
  vực") bị bình phong che mất ở trang khách, trong khi trình lắp vẫn vẽ đúng. Hệ quả
  cần biết: viền sáng của khung bấm giờ nằm **sau** đồ đạc; rê chuột vào khung thì thấy
  rõ nhất là nhãn tên đổi màu.
- **Sáng theo hình:** rê chuột chỉ làm sáng món khi chuột nằm trên phần có hình
  (`over()` → lớp `.is-over`, cùng phép thử `pickAt` với chạm). Không còn khung chữ
  nhật quanh món; đi bằng bàn phím (Tab) thì món có viền sáng ôm theo hình
  (`drop-shadow`). Sản phẩm hiện **tên** khi rê chuột (`nameTag`, `.st-prod-label`;
  màn cảm ứng không có rê chuột — chạm là mở thẻ).
- **Việc của khung đã ẩn đi theo món** (`placeFor(id)` → `ownPlace(id)`): nút trên
  thanh dưới, "Tự thiết kế theo mẫu này", giấy nhắn trên bảng đều tìm món "Khu vực"
  (hoặc khung tự thêm) có cùng hành động. Nhân vật dừng ở **giữa hình** (`standIn`,
  đo từ `ALPHA[src].box`), nên món "Khu vực" không cần đặt điểm dừng. Nút trên thanh
  dưới chỉ ẩn khi không còn gì làm việc đó (`hasPlace`). "Kệ hàng" nhận bất kỳ kệ nào
  (`SPOT_ACTS`).
- **Giấy nhắn:** khung "Bảng lời nhắn" ẩn mà có món "Khu vực" hành động Bảng lời nhắn
  thì giấy ghim lên chính món đó (`memoBoard` → `placePins`, đặt lại khi đọc xong ảnh).
- **Kéo món "Câu chuyện":** Udon ở xa thì không biết thả đâu → vừa nhấc món lên, bóng
  thoại của Udon hiện ở góc với viền nét đứt "Thả vào đây, Udon kể bạn nghe."
  (`storyDrop`); thả vào bóng thoại cũng như thả vào Udon.
- **Trình lắp:** khung đang ẩn không còn vẽ trên sân (bấm "Chọn" ở tab Khung bấm thì
  hiện lại để sửa); mỗi điểm dừng có tên khung của nó (`.se-stand-name`).
- **Bàn thiết kế — gối:** đường chia 3×3 và kiểu "sao" uốn theo đường may vẽ sẵn trên
  tranh gối (`ART.cushion.seams`, `onSeams` trong `js/patch.js`); trước đó chia đều
  33/67 nên hàng dưới lệch khỏi đường vẽ.
- **Dấu nháy khi bấm vào nội dung:** trang không có ô nhập nào ở đó — nhiều khả năng
  là chế độ "duyệt bằng con trỏ" của trình duyệt (phím **F7**). Vẫn chặn chọn chữ trên
  nút của Studio (`user-select: none`) để không còn chỗ cho dấu nháy bám.
- **Trang Sản phẩm:** danh mục không còn món nào (ẩn hết / xoá hết trong admin) thì ẩn
  cả khối và hai chỗ liệt kê danh mục (`tidy()` trong `js/catalog.js`). Kéo theo:
  database trả lời "không có món nào" giờ được coi là câu trả lời thật (`mergeFromDb`),
  không còn rơi về danh sách dự phòng — dự phòng chỉ dùng khi database **không trả lời**.
- **Ảnh trong giỏ là ảnh cắt nền, không phải ảnh chụp** (xe nhân vật đẩy, giỏ ở góc,
  dòng trong giỏ, hình bay vào giỏ — cùng một hàm `pic()` trong `js/basket.js`). Thứ tự:
  1. **chính món khách nhấc** trong Studio — kéo vào giỏ / xe, hoặc chạm món rồi "Thêm
     vào giỏ" (`pieceCut` → `GemBasket.add(sku, el, spec, cut)`). Một sản phẩm có thể
     treo nhiều hình (áo xanh, áo vàng cùng sku): kéo áo nào giỏ hiện áo đó. Lưu trong
     giỏ: `pics[]`, mỗi cái một hình, cùng `localStorage gem-basket` nên trang khác
     cũng thấy;
  2. "Ảnh cắt nền" của sản phẩm (admin → Sản phẩm → Sửa);
  3. hình của một món sản phẩm đó đang bày trong Studio (`shareCuts` →
     `GemBasket.cutouts`), cho món chưa điền "Ảnh cắt nền" — chỉ có ở `studio.html`;
  4. ảnh chụp sản phẩm; 5. hình vẽ nhỏ dự phòng.
  `pics` đọc lại từ localStorage nên qua `okPic` (cùng luật `srcOk`: ảnh trong repo hoặc
  kho `gem-media`), sai thì bỏ. **Đơn gửi đi vẫn chỉ có `sku` + `qty`** — cửa hàng chưa
  biết khách nhấc áo nào; việc đó thuộc đề xuất "lựa chọn của sản phẩm".
  Muốn ảnh cắt nền hiện ở mọi trang (không chỉ Studio) cho món thêm từ trang Sản phẩm:
  điền "Ảnh cắt nền" trong admin.

Kiểm tra: `layers`, `zones`, `cart`, `kinds`, `catalog`, `shop` trong
`tools/check-studio.py`.

### Studio: luật chạm (10/2026)

Góp ý: trên điện thoại, đứng gần một món "Khu vực" thì chạm hoặc không có phản ứng,
hoặc mở nhầm khu. Dựng lại bố cục đang chạy và chạm thử từng điểm trên màn 390px: đứng
ở một khu thì 21–43% màn hình mở lại chính khu đó, 13–28% không phản ứng (quanh nhân
vật; đẩy xe thì rộng gấp ba). Ở đoạn trống, 92% số lần chạm đi đúng chỗ.

Nguyên nhân:
1. Chạm gần nhân vật đang đứng trước Khu vực → `if (at.piece) return` → không đi, không mở.
2. Khung bấm có sẵn được vẽ phía trên dải sàn, để sàn dành cho việc đi. Hình Khu vực là
   đồ đứng trên sàn nên phủ kín dải ngang tầm nhân vật. Điện thoại thấy ~550px tranh,
   mỗi khu rộng 650–870px.
3. Khu không tên thì không có nhãn: bẫy vô hình (ở Bàn thiết kế, cửa sổ phía trên là "Tủ").
4. Nhãn Khu vực không nhận chạm (`pointer-events: none`) và nằm ở mép tấm trong suốt.
5. Chạm đúp: lần hai rơi vào nền mờ phía trên tấm vừa mở → đóng ngay.

Đợt 2 (sau khi chạy thật trên điện thoại): dấu ✕ phải bấm nhiều lần mới tắt (chặn chạm
đúp nuốt cả chạm ✕ trong 0,4 giây đầu); cuối sofa chạm sang 2hand thì mở luôn (luật "khu
khác một chạm là mở"); nhãn sofa nằm ngay trên mặt nhân vật (đỉnh sofa ngang đầu).

Luật chạm (điện thoại và máy tính như nhau; `tap()` trong `js/studio.js`):
- **Chạm vào hình = đi tới chỗ đó, chạm vào nhãn = mở.** Hình của Khu vực, khung bấm, tường,
  sàn, nhân vật: đều là đi (tới đúng chỗ chạm). Chạm hình một khu thì nhãn của nó gật nhẹ
  (chỉ chỗ mở). Riêng cửa mặt tiền (`enter`) mở bằng một chạm: ngoài đó chỉ có việc vào.
  Sản phẩm, câu chuyện, lời thoại, bảng tin: **trên điện thoại chạm hai lần** (10/2026) —
  chạm lần đầu thì nhân vật đi tới và hiện nhãn tên "Tên ›" trên món (`pickTap`), chạm
  nhãn hoặc chạm lại món thì mở; chạm chỗ khác thì nhãn tắt. Lý do: các món này trông y
  như phần tranh trang trí, điện thoại không có hover để báo bấm được, nên chạm định đi
  lại mở luôn món bên cạnh. **Chuột vẫn một cú bấm** (hover đã sáng món + hiện tên). Kéo
  món vào giỏ không đổi. Udon: chạm là ra. Bàn phím (Enter trên món / khung đang chọn) và
  thanh menu dưới vẫn mở thẳng.
- **Lời chào lần đầu** (`hello`): điện thoại có câu riêng nói luật hai lần chạm
  (`studio.intro_touch`, khoá `gem-studio-intro-touch` — khách đã thấy câu cũ cũng được
  thấy câu này một lần).
- **Nhãn:** Khu vực nào cũng có — tên chủ đặt, không thì tên theo hành động (`ACT_NAME`;
  "Không làm gì" thì không có). Nằm trên đỉnh hình (`tagAt`, đặt lại khi đọc xong ảnh),
  vùng chạm ~47px.
- **Khu đang đứng:** khu có hình chứa chỗ nhân vật vừa dừng (`restX`, kể cả khu treo phía
  trên như cửa sổ) → nhãn sáng "Tên ›" và luôn nằm trong màn hình. Không tính chỗ bắt đầu
  cảnh. **Chỉ đổi khi nhân vật dừng hẳn:** đang đi hay đang vuốt thì nhãn giữ nguyên, nên
  vuốt qua lại trong cùng một khu nhãn xanh suốt; sang khu khác thì đổi một lần lúc dừng,
  mờ dần 0,2 giây. (Trước đây vuốt là xoá trạng thái rồi bật lại → nhãn nháy trắng.)
- **Nhãn không đè nhân vật** (`placeTags`): khi nhân vật đứng yên, nhãn nào nằm trên nét vẽ
  nhân vật ở đúng độ cao của nhãn (`playerSpan`, theo alpha của khung: ngang đầu thì chỉ là
  cái đầu, không tính xe ở dưới) thì dịch ngang dọc theo đỉnh món, sang phía gần hơn. Lúc
  đang đi thì không dịch (nhãn không nhảy qua nhảy lại).
- **Nhân vật che món phía sau nó** (`onPlayer`, theo nét vẽ, cả xe đẩy). Không còn chỗ chết.
- **Vòng phản hồi** (`ring`, `.st-tap`) ở mỗi lần chạm làm nhân vật đi, kể cả khi không
  nhích; tắt Hiệu ứng thì là chấm mờ dần.
- **Chặn chạm đúp:** trong 0,4 giây sau khi mở tấm (và bảng giỏ hàng, `js/basket.js`), chỉ
  chạm rơi **đúng chỗ** chạm vừa mở nó (lệch ≤ 40px) mới bị bỏ qua; chạm chỗ khác (✕) có
  tác dụng ngay.
- **Món nhỏ** (sản phẩm, câu chuyện…): ngón tay cách hình ≤ 11px vẫn trúng, kể cả khi
  món nằm trên một Khu vực (túi treo trên bình phong): món nhỏ thắng khu phía sau
  (`nearSmall`, chỉ màn cảm ứng).
- **Nhấn giữ** không bật menu "Lưu ảnh" (`-webkit-touch-callout`; chặn `contextmenu`
  khi không phải chuột).
- **Máy tính:** rê chuột lên hình một khu thì nhãn của nó sáng (hình không sáng, con trỏ
  thường: bấm là đi); bàn tay chỉ hiện trên nhãn, sản phẩm, câu chuyện. Khung bấm không
  còn viền sáng khi rê chuột (viền chỉ cho bàn phím).
- **Điểm dừng lạc:** khung bấm có điểm dừng cách khung quá max(bề rộng khung, 400px)
  → dừng giữa khung (`standNear`). Bố cục đang chạy có một chỗ như vậy: khung "Gối, thảm
  & quà" (cabinet) trên tủ kệ x 3249–4054, điểm dừng ở x 6078. Nên kéo lại trong trình lắp.
  **Nguyên nhân (tìm ra 12/10/2026 trong PR #47, PR đó đã đóng; chưa sửa, kiểm lại 12/11 vẫn
  vậy):** kéo cả khung trong trình lắp chỉ dời `box`, không dời `stand` (`move()` trong
  `js/studio-editor.js`, nhánh `kind === 'hot'`). Khung này từng ở x 5487–6179 (bố cục
  vintage), bị kéo sang trái, điểm dừng ở lại. Bản `live`, `draft`, `p-202610-interior-kyo0`
  và `p-ban-truoc` đều mang 6078. Khách không bị ảnh hưởng (đã có `standNear`). Khi sửa: cộng
  `dx` vào `stand` lúc kéo cả khung, và đặt lại 6078 → giữa khung trong cả 4 dòng — **làm lúc
  không ai mở trình lắp** (trình lắp giữ bố cục trong bộ nhớ và tự lưu đè `draft` 2 giây sau
  mỗi thay đổi).
- Câu chào của Udon và dòng hướng dẫn cho trình đọc màn hình đổi theo: "Chạm vào nhãn tên
  để mở từng góc, chạm chỗ khác để đi dạo nhé."

Chưa làm: vuốt bắt đầu trên sản phẩm thì nhấc sản phẩm thay vì đi (đợi góp ý thử nghiệm).
Kiểm tra: `taps` trong `tools/check-studio.py`.

### Studio: Nhặt cúc — giai đoạn 1 (kế hoạch, chờ duyệt, 10/2026)

Khách đi quanh studio nhặt cúc áo rơi, gom cúc đổi **túi mù vải vụn** ở quầy, mỗi túi
một **mảnh vải hiếm** dùng được ở Bàn thiết kế. Mục đích: cho khách lý do đi dạo và nhìn
kỹ studio — nơi bày sản phẩm. Chưa có code. Prompt vẽ: `docs/prompts.md` → "Prompt vẽ —
Nhặt cúc".

**Đã chốt (10/2026):**
- Quà chỉ nằm trong studio (vải hiếm cho Bàn thiết kế). Không tiền thật, không mã giảm
  giá, không quà thật: bốc thăm có quà thật là "khuyến mại mang tính may rủi", phải đăng
  ký với Sở Công Thương trước (NĐ 81/2018, sửa bởi NĐ 128/2024); và dữ liệu nằm trong
  trình duyệt nên ai cũng sửa được.
- Cúc thay cho xu; túi mù ở quầy thay cho máy gacha.
- Cúc rơi lại mỗi ngày, ở các chỗ giấu owner đặt trong trình lắp (mỗi ngày chọn ngẫu
  nhiên vài chỗ).
- Không tài khoản, không gửi gì lên server, không theo dõi.

**Vòng chơi**
1. Ngày đầu, một chiếc cúc nằm gần chỗ bắt đầu ngoài phố, thỉnh thoảng lấp lánh.
2. Chạm → nhân vật đi tới, nhặt lên; cúc bay vào **ô đếm** ở góc trên bên trái sân khấu
   (ô này chỉ hiện từ lần nhặt đầu tiên). Lần đầu tiên: bóng nghĩ trên đầu nhân vật
   "Ồ, một chiếc cúc! Để làm gì nhỉ?", rồi Udon (bong bóng dưới) trả lời.
3. Mỗi ngày 5 chiếc ở 5 chỗ giấu (trong + ngoài studio). Chạm ô đếm → tấm nhỏ "Cúc của
   bạn": hôm nay nhặt được mấy/5, đổi ở đâu, nút "Đến quầy" và "Nhờ Udon tìm".
4. Đủ 5 cúc → rổ túi mù trên quầy → bốc → mảnh hiếm hiện trên thẻ sưu tầm → "Mang ra
   Bàn thiết kế".
5. Nhặt hết trong ngày thì Udon báo, mai có cúc mới. Không chuỗi ngày, không đếm ngược,
   không nhắc quay lại.

**Con số** (hằng số đầu `js/hunt.js`, chỉnh được)

| | |
|---|---|
| Cúc mỗi ngày | 5 (ít chỗ giấu hơn thì bằng số chỗ) |
| Cúc đồng | mỗi chiếc có 10% là cúc đồng, tính bằng 3 |
| Giá một túi | 5 cúc |
| Bộ mảnh hiếm | 12 mảnh: 6 Thường · 4 Hiếm · 2 Quý |
| Tỉ lệ | Thường 60% · Hiếm 30% · Quý 10%; bậc nào hết mảnh thì bốc ở bậc còn lại |
| Trùng | không bao giờ: túi nào cũng ra mảnh chưa có → đủ bộ sau đúng 12 túi (60 cúc, khoảng 10 ngày) |
| Udon tìm giúp | 1 lần mỗi ngày |
| "Ngày" | theo đồng hồ máy khách, sang ngày lúc 0 giờ |
| Chỗ giấu hôm nay | ngẫu nhiên theo từng máy (hạt giống = chuỗi ngẫu nhiên lưu trong trình duyệt + ngày), cố định trong ngày: tải lại trang không đổi chỗ, không "cày" được |

**Chạm & bấm** (theo "Studio: luật chạm")
- Cúc là món nhỏ: chạm lệch ≤ 11px vẫn trúng (`nearSmall`, chỉ màn cảm ứng); cúc thắng
  hình Khu vực phía sau nó; nhãn tên thắng cúc.
- **Một chạm là nhặt** — ngoại lệ của luật "chạm lần đầu chỉ hiện tên": nhặt không mở gì,
  chạm nhầm cũng không mất gì. Nhân vật đi tới rồi mới nhặt; đang đi mà có chạm / vuốt
  khác thì thôi nhặt.
- Vuốt bắt đầu trên cúc vẫn là vuốt để đi.
- Cúc "nấp sau đồ": chỉ phần ló ra mới bấm được.
- Máy tính: không đổi con trỏ, không sáng khi rê chuột (không thì quét chuột là thấy hết);
  bấm = đi tới + nhặt.
- Bàn phím: cúc không nằm trong thứ tự Tab (trò tìm đồ); Udon thì có, Enter trên Udon =
  tìm giúp.

**Udon tìm giúp**
- Chạm Udon ở quầy (hoặc nút "Nhờ Udon tìm") → Udon ngửi không khí → nhảy xuống, chạy dọc
  sàn tới chiếc cúc chưa nhặt trong studio **gần nhân vật nhất** → đứng chỉ vào nó (dáng
  chó săn); chiếc cúc lấp lánh liên tục.
- Udon ra khỏi màn hình thì mép màn hình hiện dấu chân chỉ hướng.
- Nhặt xong (hoặc sau 30 giây) Udon chạy về quầy. Kéo Udon giữa chừng = thôi tìm, rồi như
  kéo thả hiện nay.
- Hết lượt trong ngày, còn cúc ngoài phố mà trong studio hết, hay hết cúc: Udon nói một câu
  (bảng chữ bên dưới). Ngoài phố không có Udon nên không có tìm giúp.

**Túi mù vải vụn**
- Món mới trong thư viện ảnh của trình lắp: rổ túi mù (`tui-mu/`). Owner đặt lên quầy,
  Loại "Khu vực", hành động mới **Túi mù vải vụn** (`tuimu` trong `ACTS` của
  `js/studio-layout.js`). Đặt cách nhãn "Quầy thu ngân" để hai nhãn không chồng nhau.
- Tấm "Túi mù vải vụn": số cúc đang có; nút "Bốc một túi · 5 cúc" (thiếu thì "Còn thiếu
  n cúc"); lưới 12 mảnh — có rồi thì hiện vải, chưa có thì khung trống + tên bậc; dòng
  tỉ lệ + "Không bao giờ ra mảnh trùng".
- Bốc: túi rung nhẹ, mở ra, mảnh vải trồi lên thẻ sưu tầm (`ui/the-suu-tam`) có tên + dấu
  bậc (`ui/dau-xanh` Thường, `dau-nau` Hiếm, `dau-hong` Quý). Nút "Mang ra Bàn thiết kế"
  / "Để sau".
- Đủ 12 mảnh: nút tắt, có dòng báo mùa sau thêm mảnh. Cúc vẫn cộng dồn cho mùa sau.
- Nhặt cúc đang tắt thì rổ túi mù cũng ẩn.

**Mảnh hiếm ở Bàn thiết kế**
- Có ít nhất một mảnh thì hàng tâm trạng thêm ô **Mảnh hiếm** (hình túi mù mở). Chọn → rổ
  vải là các mảnh hiếm đang có (quá 8 thì "Lục rổ" xoay vòng); trộn với vải khác như mọi
  tâm trạng.
- Mã thiết kế: mảnh hiếm đi vào danh sách màu riêng (trường 12) dạng `r<số>`. Trường này
  hiện là `<kind><hex>`, nên mã cũ đọc như cũ; mảnh hiếm dùng chung 19 chỗ của màu riêng.
- Người mở link thiết kế có mảnh hiếm vẫn xem và đặt may được; chỉ người có mảnh mới lấy
  được nó vào rổ.
- Ghi chú đơn: "mảnh hiếm: <tên>". Như mọi vải: Gem chọn vải vụn thật gần nhất và nhắn
  ảnh duyệt trước khi may (câu `studio.pt_note` đang có).

**12 mảnh hiếm** (tên đề xuất — Anna duyệt; nên chọn mảnh Gem có vải thật gần giống,
nhất là Gấm, Nhung, Chăn con công — không thì đổi mảnh khác trước khi vẽ)

| # | id | VI | EN | Bậc |
|---|---|---|---|---|
| 1 | `hoa-do-bo` | Hoa đồ bộ | House-dress florals | Thường |
| 2 | `soc-pyjama` | Sọc pyjama | Pyjama stripes | Thường |
| 3 | `bao-bot` | Vải bao bột | Flour-sack cotton | Thường |
| 4 | `denim-bac` | Denim bạc màu | Faded denim | Thường |
| 5 | `caro-khan` | Caro khăn rằn | Scarf check | Thường |
| 6 | `lanh-khau` | Lanh khâu tay | Hand-stitched linen | Thường |
| 7 | `gam-cuc` | Gấm hoa cúc | Chrysanthemum brocade | Hiếm |
| 8 | `lua-van` | Lụa vân sóng | Wave-figured silk | Hiếm |
| 9 | `len-tartan` | Len kẻ ô | Wool tartan | Hiếm |
| 10 | `theu-bong` | Thêu bông nhí | Tiny embroidered blooms | Hiếm |
| 11 | `nhung-do` | Nhung đỏ đô | Burgundy velvet | Quý |
| 12 | `chan-cong` | Chăn con công | Peacock blanket | Quý |

Chỉ có tên; câu chuyện thật của từng mảnh để giai đoạn 2.

**Lưu ở đâu**
- `localStorage['gem-cuc']` (như Tủ sưu tầm): `{ v: 1, id, day, found: [<id chỗ giấu>],
  cuc, sniff, rare: [<id mảnh>], seen }`. `id` = chuỗi ngẫu nhiên làm hạt giống, không
  gửi đi đâu.
- Đọc lại thì kiểm từng trường (số nguyên 0–9999, id mảnh phải có trong bảng): khách tự
  sửa được dữ liệu này; chữ chỉ vào trang qua `textContent`.
- Chế độ riêng tư / chặn lưu: chơi được trong lượt đó rồi mất.
- **iPhone (Safari):** 7 ngày không ghé thì Safari xoá dữ liệu của trang → mất cúc và mảnh
  hiếm. Chấp nhận ở giai đoạn 1 (quà ảo, cúc rơi lại mỗi ngày). Nếu khách tiếc thì giai
  đoạn sau gắn mảnh hiếm vào mã đơn như Tủ sưu tầm.
- Ai sửa localStorage để có 999 cúc cũng chỉ được vải ảo: không cần chống gian lận.

**Trình lắp (owner)**
- Ô mới **Nhặt cúc** trong tab Lắp studio: bật / tắt; "Thêm chỗ giấu" (hiện giữa màn hình
  rồi kéo). Mỗi chỗ: cảnh (trong / ngoài); lớp **Nổi trên đồ** hoặc **Nấp sau đồ** (đồ lớp
  sau che một phần, cúc chỉ ló ra). Đánh dấu một chỗ là **Chỗ lần đầu** (gần chỗ bắt đầu
  ngoài phố, nhìn thấy ngay).
- Cảnh báo: chỗ bị che kín (không lộ điểm ảnh nào), nằm dưới nhãn, ngoài đoạn đi được
  (x < 120 hoặc > bề rộng − 120); dưới 8 chỗ thì nhắc "ngày nào cũng gần giống nhau".
- Lưu trong bố cục (`studio_layout`), trường mới `hunt: { on, spots: [{ id, scene, x, y, z,
  first }] }` → `sanitize()` trong `js/studio-layout.js` phải biết trường này (trường lạ
  bị bỏ). Không thêm bảng, không migration, không đụng GRANT / RLS.
- Bật trong nháp, xem thử, rồi phát hành như mọi thay đổi bố cục.

**Chuyển động** (tắt Hiệu ứng = bản tĩnh)
- Lấp lánh: mỗi 6–9 giây, một chiếc cúc đang trong màn hình lóe 0,6 giây (mỗi lần một
  chiếc). Tắt hiệu ứng: dấu lấp lánh vẽ tĩnh, mờ, cạnh mỗi chiếc.
- Nhặt: cúc bay vòng cung vào ô đếm (0,45 giây), số nhảy. Tắt: số đổi ngay.
- Túi mù: rung 2 nhịp → mở → mảnh trồi lên (dưới 1 giây). Tắt: hiện ngay.
- Udon chạy tối đa khoảng 2 giây cho cả quãng; tắt hiệu ứng thì Udon hiện luôn ở chỗ cúc.
- Không âm thanh, không rung máy, không pháo giấy.

**Chữ trên màn hình** — khoá `studio.cuc_*` / `studio.bag_*` trong `STRINGS` của
`js/studio.js`. EN là bản đầu, Anna duyệt.

| Khoá | VI | EN |
|---|---|---|
| `cuc_first` | Ồ, một chiếc cúc! Để làm gì nhỉ? | Oh, a button! What's it for? |
| `cuc_explain` | Gom đủ 5 chiếc, đổi một túi mù vải vụn ở quầy nhé. Mỗi ngày quanh studio lại rơi vài chiếc. | Collect 5 and swap them for a blind bag of scraps at the counter. A few more drop around the studio every day. |
| `cuc_brass` | Cúc đồng! Tính bằng 3 chiếc đấy. | A brass button! It counts as 3. |
| `cuc_done` | Hôm nay bạn nhặt hết cúc rồi. Mai ghé lại nhé. | That's all of today's buttons. Come back tomorrow. |
| `cuc_title` | Cúc của bạn | Your buttons |
| `cuc_today` | Hôm nay: {n}/{t} chiếc | Today: {n} of {t} |
| `cuc_go` | Đến quầy | Go to the counter |
| `cuc_ask` | Nhờ Udon tìm | Ask Udon |
| `cuc_sniff` | Để Udon đánh hơi… | Let Udon sniff it out… |
| `cuc_tired` | Udon mỏi mũi rồi. Mai Udon tìm giúp tiếp nhé. | Udon's nose is tired. Udon will help again tomorrow. |
| `cuc_outside` | Udon ngửi thấy mùi cúc ngoài cửa kìa. | Udon smells a button out by the door. |
| `cuc_sr` | Nhặt được một chiếc cúc. Bạn có {n} chiếc. | Picked up a button. You have {n}. |
| `bag_title` | Túi mù vải vụn | Blind bag of scraps |
| `bag_sub` | Mỗi túi một mảnh vải hiếm, may được ở Bàn thiết kế. | Each bag holds one rare scrap to sew with at the design table. |
| `bag_open` | Bốc một túi · 5 cúc | Open a bag · 5 buttons |
| `bag_short` | Còn thiếu {n} cúc. Tìm quanh studio nhé. | {n} more buttons to go. Have a look around the studio. |
| `bag_odds` | Thường 60% · Hiếm 30% · Quý 10%. Không bao giờ ra mảnh trùng. | Common 60% · Rare 30% · Treasured 10%. Never a repeat. |
| `bag_full` | Bạn đã có đủ 12 mảnh. Mùa sau Gem thêm mảnh mới nhé. | You have all 12. Gem adds new scraps next season. |
| `bag_take` | Mang ra Bàn thiết kế | Take it to the design table |
| `bag_later` | Để sau | Later |
| `pt_rare` | Mảnh hiếm | Rare scraps |

**Tranh cần vẽ** (tách bằng tool có sẵn; file nguồn để trên Drive như các bộ trước)

| File nguồn | Ra | Cách tách |
|---|---|---|
| `sheet-cuc.png` | `cuc/cuc-01..08`: 4 cúc có sợi chỉ, 2 cúc nằm nghiêng, 2 cúc đồng | `studio-assets.py --batch` |
| `sheet-lap-lanh.png` | `lap-lanh/lap-lanh-01..04`: 3 lấp lánh + dấu chân Udon | `--batch` |
| `sheet-tui-mu.png` | `tui-mu/tui-mu-01..03`: túi đóng, túi mở, rổ túi trên quầy | `--batch` |
| `sheet-ud-cuc.png` | `udon/ud-ngui-gio`, `ud-chay-1`, `ud-chay-2`, `ud-ngui`, `ud-chi` | `--batch` rồi đổi tên; `clean-white.py --ink 5` |
| `vai-hiem-1.png`, `vai-hiem-2.png` | `vai/hiem-01..12` (320 px, lặp liền) | `design-assets.py`, thêm kiểu tờ 2 × 3 |

Dùng lại tranh có sẵn: ô đếm = `cuc-01` trên nền `ui/cham-kem`; bóng nghĩ =
`ui/bong-bong-s`; thẻ + dấu bậc như trên. Cúc vẽ sẵn `may/may-31`, `may-32` là đồ trang
trí: cúc nhặt được có sợi chỉ để khách phân biệt; đừng bày hai món đó gần chỗ giấu.

**Làm gì trong code** (khi được duyệt)
- `js/hunt.js` mới: chọn chỗ theo ngày, vẽ cúc trong `#st-world`, nhặt, ô đếm, Udon tìm,
  tấm túi mù; `window.GemHunt` cho bàn thiết kế.
- `js/studio.js`: lớp cúc trong cảnh, thứ tự chạm (nhãn > cúc > hình), chạm Udon, hành
  động `tuimu`, bóng nghĩ trên đầu nhân vật.
- `js/patch.js`: 12 mảnh hiếm + khoá `r<số>` (mã cũ không đổi).
- `js/studio-layout.js`: `hunt` trong `sanitize()`, `tuimu` trong `ACTS`;
  `js/studio-editor.js`: ô Nhặt cúc.
- `css/studio.css`: mục `/* NHẶT CÚC */`; `studio.html` + `admin.html`: nhúng file, đổi `?v=`.
- `tools/studio-assets.py` (nhóm thư viện "Nhặt cúc"), `tools/design-assets.py` (tờ vải 2 × 3).

**Kiểm tra** — `hunt` trong `tools/check-studio.py` (ngày + chuỗi hạt giống cố định qua
init script):
- cùng ngày cùng chỗ, sang ngày đổi chỗ; Chỗ lần đầu có trong ngày đầu;
- điện thoại một chạm là nhặt, lệch 8px vẫn nhặt; máy tính bấm là nhặt, con trỏ không đổi;
  vuốt trên cúc không nhặt; nhãn đè cúc thì nhãn thắng; cúc nấp sau đồ chỉ bấm được phần ló;
- câu lần đầu chỉ một lần; cúc đồng +3; nhặt hết thì có câu báo;
- Udon tới đúng chiếc gần nhân vật nhất, một lần mỗi ngày, có dấu chân khi ra khỏi màn hình;
- túi mù trừ 5 cúc, 12 lần không trùng, đủ bộ thì tắt nút;
- ô Mảnh hiếm ở bàn thiết kế; mã có `r<số>` đi qua giỏ hàng + Tủ sưu tầm; mã cũ vẫn đọc được;
- `gem-cuc` bị sửa bậy không làm vỡ trang; tắt hiệu ứng; không lỗi script;
- trình lắp: thêm / kéo / xoá chỗ, cảnh báo, phát hành vẫn giữ `hunt`.

**Không làm ở giai đoạn 1:** đồ sưu tầm có câu chuyện + "Sổ nhặt nhạnh" (giai đoạn 2); cúc
giấu trong thẻ sản phẩm; quà ở cửa hàng; lưu lên server / đồng bộ giữa các máy; bảng xếp
hạng, chia sẻ; âm thanh.

**Cần biết**
- Trò tìm đồ dựa vào mắt nhìn: người dùng trình đọc màn hình không chơi được. Chấp nhận vì
  đây là phần thêm — không khoá thông tin, giá hay vải cơ bản nào sau nó.
- Chỉ bật khi đủ tranh và owner đã đặt ít nhất 8 chỗ giấu. Studio chưa lên menu nên thử
  trước với khách tại cửa hàng.
- Sau này nếu muốn quà thật: chỉ theo mốc cố định (đủ N cúc → một sticker), nhân viên nhìn
  màn hình xác nhận; không bốc thăm quà thật.

### Góp ý đợt 3 (10/2026)

- **Bàn thiết kế gọn lại:** trên cùng là các món + "Gợi ý ngẫu nhiên". Lần đầu chỉ
  thấy 3 lựa chọn (kiểu ghép, tông, họa tiết); chất vải / tự vẽ / ảnh / lời nhắn
  gập trong "Thêm chi tiết cho Gem (không bắt buộc)" — tự mở khi chọn "Theo hình
  mình vẽ". Bỏ hàng "Đồ thật Gem đã may" (bảng của Udon làm việc đó) và nút "Lưu
  ảnh"; "Chép link" thành "Chia sẻ thiết kế" (điện thoại: bảng chia sẻ của máy;
  máy tính: chép link — link mở lại đúng thiết kế ở bàn).
- **Vẽ:** khung vẽ to hơn (tới 440px), 3 cỡ nét + tẩy. Mã nét mới: ký tự đầu = chữ
  B64 của (màu + 5 × cỡ); mã cũ (số 0–3) vẫn đọc được.
- **"Tự thiết kế theo mẫu này"** trên thẻ sản phẩm có ở bàn thiết kế (gối, lót cốc,
  dây buộc tóc): mở bàn đúng món đó, ảnh món lên bảng của Udon. Món khác (túi
  Origami…) chưa có vì bàn chưa vẽ được dáng đó.
- Udon gợi ý món có sẵn gần màu → có link "Xem món này" ngay trong câu nói.
- Trình lắp: khung vùng bấm nằm **dưới** đồ vật (chọn món trong khung được), tên
  khung nằm trên cùng và là chỗ nắm để chọn / kéo khung.
- Giấy nhắn ghim lên chính bức tranh bảng (nếu bố cục có) thay vì khung vùng bấm,
  và nằm trên lớp đồ vật.
- Udon rời xe về quầy: đo vị trí trước rồi mới nhấc ra (trước đó Udon bay từ cửa vào).
- **Mail:** nút "Mở trang quản trị" vỡ chữ — denomailer cắt dòng giữa ký tự UTF-8.
  Phần HTML giờ gửi toàn ký tự ASCII (chữ Việt thành `&#…;`). Đã triển khai lại
  Edge Function `notify`.

### Phụ kiện trên nhân vật (đợt 1)

5 món "đồ mặc" đều là phụ kiện (túi Oxford, túi Denim, dây buộc tóc, dây đeo
cổ tay, Bloom Charm) nên dùng luôn sticker `wear/<sku>.webp`, không cần vẽ
lại nhân vật. `WEAR_AT` trong `js/studio.js`: mỗi khung (4 bạn × 10) có tỉ lệ
khung, điểm bàn tay gần (dò màu da, nắm tay / chỗ cầm tay xe) và gáy (dò mép
tóc ở 12% chiều cao). `WEAR`: túi treo ở tay (một túi một lúc), dây đeo và
charm hai bên túi, dây buộc tóc ở gáy. Góc thử đồ có nút "Đeo thử" / "Tháo
ra". Nắm tay gần (`char/pN-<khung>-tay.webp`, `--hands` cắt ra cùng `WEAR_AT`) được vẽ đè lại lên
quai túi / vòng dây nên món đồ trông như đang cầm, không dán bên ngoài. Đồ thử theo khách hết lượt (sessionStorage `gem-mac`); món đã mua (có
trong Tủ) thì nhớ luôn (localStorage `gem-mac`). Có tranh nhân vật mới → chạy
lại phần dò điểm và dán `WEAR_AT` mới. Áo (đổi dáng người) thuộc đợt 2: phải
vẽ lại khung, không dán đè được. (25/10: `WEAR_AT` / `WEAR` chuyển sang `js/wear.js`, món thử đọc từ database:
xem "Góc thử đồ từ database".)

### Dây đeo cổ tay: chỉ "Ghép ngang" (25/10/2026)

Anna: bỏ "Ghép dọc" ở Bàn thiết kế. `PRODUCTS.daydeo.layouts` còn `mot` / `ngang` / `tuve`; mã cũ có
`doc` mở thành `ngang`, giữ hai vải (`LEGACY.daydeo.doc`).

### Góc thử đồ từ database (25/10/2026)

Anna: thêm phụ kiện / túi để nhân vật đeo thử; không vẽ thêm tranh cho từng món.

- **`products.wear`** (jsonb, migration `20261025_thu_do.sql`, chạy **trước** khi merge): món đeo thử
  thế nào; null = không có ở Góc thử đồ. `{slot, h, dx, dy, ax, ay, img}`:
  - `slot`: `bag` cầm tay, `wrist` cổ tay, `charm` móc vào túi, `hair` trên tóc. Mỗi slot một món.
  - `h`: cao bằng bao nhiêu phần chiều cao nhân vật.
  - `dx`, `dy`: xê dịch từ điểm bàn tay / gáy, tính theo chiều cao nhân vật.
  - `ax`, `ay`: điểm cầm trên ảnh, quai túi ≈ (0.5, 0).
  - `img`: tranh riêng, chỉ 5 món đợt 1 dùng.
  - Kiểm bằng `product_wear_ok()`.
  - **Bảng `products` cấp quyền theo cột**: migration có `grant select (wear)` cho anon + authenticated, `insert/update (wear)` cho authenticated.
- **Ảnh để đeo**:
  - Món có Mẫu: ảnh của mẫu (`options.choices[].cut`, `product_options_ok` kiểm đường dẫn).
  - Món không có Mẫu: **"Ảnh cắt nền" của món (ảnh thật) trước**, `wear.img` (tranh vẽ) chỉ dùng khi chưa có ảnh cắt nền (Anna 25/10: ảnh thật làm khách muốn mua hơn).
  - Với 5 món cũ: Oxford, Bloom, Dây buộc tóc đã có ảnh cắt nền nên đeo bằng ảnh thật; Denim chưa có, vẫn là tranh.
  - **Dây đeo cổ tay giữ tranh vẽ cũ** (Anna 26/10), kể cả khi sau này có Ảnh cắt nền (cho kệ): `GemWear.DRAWN` (thêm sku vào đó nếu món khác cũng muốn giữ tranh). Ảnh cắt nền nằm ở gem-media, máy của Claude không mở được, nên cỡ / điểm cầm (chỉnh theo tranh cũ) cần xem lại ở admin.
  - Tách nền ảnh thật: Canva (Background Remover giữ nguyên ảnh). ChatGPT thường vẽ lại cả món.
  - Món có Mẫu mà vài mẫu đã có ảnh riêng: mẫu chưa có ảnh **không thử được** (chip mờ). Lý do: lấy ảnh chung sẽ hiện nhầm túi khác.
- **8 mẫu của Túi đi chơi / Túi đi chợ**: tách từ chính poster của mẫu bằng `tools/wear-cuts.py`, ra `images/studio/wear/<sku>-<mẫu>.webp`.
  - 25/10 (Anna: "cắt ảnh cắt luôn vào cái túi"): 4 mẫu dùng **tranh vẽ Anna gửi** (nền trong suốt, chỉ cắt sát + thu nhỏ): hoa-xanh, caro-hong, jeans-hong, jeans-vang. `wear-cuts.py` bỏ qua chúng (`DRAWN`). 4 mẫu còn lại vẫn là ảnh tách từ poster; có tranh thì thay file cùng tên + thêm vào `DRAWN`.
  - Cách tách: giữ khối lớn nhất không phải nền giấy, bỏ chữ, bóc viền kem quanh túi; chấm kem nhỏ trong hoạ tiết vẫn giữ.
  - Mẫu mới sau này: admin → mẫu đó → "Ảnh cắt nền của mẫu" (Xoá nền trắng / tải ảnh đã tách nền).
- **Xem trước = chính nhân vật khách chọn ở cửa** (dáng đứng thẳng) đeo đồ đang đeo + món đang chạm. Bỏ 4 tranh người mẫu `wear/*-mac.webp`; `tools/studio-assets.py` không xuất chúng nữa (tên có `-`).
  - **Trừ Dây buộc tóc, Dây đeo cổ tay, Bloom Charm** (Anna: "phải kiểu đeo như cũ"): khung xem trước vẫn là tranh cũ `wear/<sku>-mac.webp` (`GemWear.MAC`). Lý do: dây buộc tóc trên nhân vật nhìn thẳng thành một chấm cạnh tai, trông như cài hoa; dây đeo và charm trong tranh cũ treo trên túi đeo vai. Ngoài cảnh vẫn đeo như trước.
  - Cách đeo "Trên tóc" hợp với **cài hoa** (Gem sắp chụp và đăng sản phẩm này): admin chọn "Trên tóc (cài hoa)".
  - Dưới hình: chip Mẫu, "Đeo thử" / "Tháo ra", "Thêm vào giỏ" (đúng mẫu đang thử; mẫu hết hàng xem được, không mua được).
  - Món đang đeo lưu theo id: `<sku>`, `<sku>/<mẫu>` hoặc `d:<mã thiết kế>`. Mỗi lượt lưu ở sessionStorage `gem-mac`; món đã mua / thiết kế đã mua lưu ở localStorage `gem-mac`.
  - Món không còn được thử bị bỏ khi database trả lời.
- **Túi tự thiết kế**: chỉ khi khách **đã mua**, tức Tủ sưu tầm có `owned` kèm mã thiết kế. Chỉ **túi** (Oxford, các dáng Túi) và Origami; không túi laptop, không dây buộc tóc / dây đeo / Bloom (ba món này xem bằng tranh riêng).
  - Vẽ bằng `GemPatch.svg` của thiết kế, viewBox cắt sát món (`GemWear.DESIGN[món].box`, đo từ 12 món của Bàn thiết kế).
  - Món mua ở máy khác chỉ về dạng sản phẩm thường (mã thiết kế chỉ nằm trong ghi chú đơn), nên chỉ thử được trên máy đã đặt.
- **Admin → Sản phẩm → Sửa → "Đeo thử ở Góc thử đồ"**: bật / tắt, cách đeo, cỡ (thanh kéo), xem trước trên Bạn 1–4.
  - Kéo món trên hình để đặt vào tay.
  - Dòng dưới hình nói đang dùng ảnh nào. "Bỏ tranh vẽ dự phòng" bỏ `wear.img` (chỉ hiện khi món đã có ảnh cắt nền).
  - Chỉ gửi `wear` khi bản ghi đã có cột này (sau migration).
- **Cấu hình ban đầu** (migration): 5 món cũ như trước; Túi đi chơi 0.32, Túi đi chợ 0.36 (cầm tay); Origami là charm (móc khoá treo cạnh túi, cầm ở vòng). Túi laptop **không** thử (Anna 25/10, `20261025b_thu_do_bot.sql`).
  - Cỡ đã xem trên 4 nhân vật; chỉnh tiếp ở admin.
- **Database chưa có cột / không trả lời**: dùng lại 5 món cũ (`GemWear.LEGACY`).
- Ảnh cắt nền là ảnh chụp, nhân vật là tranh vẽ: chấp nhận lệch phong cách, như kệ hàng đang dùng.
- Kiểm tra: `python3 tools/check-studio.py thudo` (và `wear`).

### Báo mail cho nhân sự (đơn mới / đặt workshop / lời nhắn)

Migration `gem_notify_mail` + `gem_notify_payload`, Edge Function `notify`
(mã nguồn: `supabase/functions/notify/index.ts`).

- Trigger `notify_new()` sau mỗi insert vào `orders`, `bookings`, `notes` gọi
  Edge Function qua `pg_net` — **không đợi, không chặn**: gửi mail hỏng thì
  đơn / chỗ / lời nhắn vẫn lưu bình thường (lỗi chỉ thành `warning` trong log).
- Bảo vệ hàm (deploy với `verify_jwt = false`): header `x-notify-secret` phải
  khớp mã ngẫu nhiên cất trong **Vault** (`notify_secret`), không ai phải dán
  mã này ở đâu. Hàm đọc dữ liệu **chỉ** qua `notify_payload()` (service_role
  mới gọi được) — không grant bảng nào cho service_role. Mỗi bản ghi báo đúng
  một lần (`notify_log`), bản ghi cũ hơn 1 giờ thì bỏ qua.
- Người nhận: email đăng nhập của **mọi** tài khoản trong `staff` (hiện 3
  người). Muốn gửi danh sách khác thì đặt secret `NOTIFY_TO` (cách nhau bằng
  dấu phẩy). Lời nhắn: báo từng lời (chưa gom).
- Chữ khách gõ trong mail đều qua `esc()`.
- Đã kiểm: gọi sai mã → 403; đúng mã, chưa cấu hình Gmail → `not configured`;
  `notify_payload` lần hai cho cùng bản ghi → `dup`; `anon`/`authenticated`
  không gọi được `notify_secret` / `notify_payload` / `notify_unclaim`, không
  đọc được `notify_log`.

**Bật gửi mail thật (làm một lần, cần người giữ tài khoản Gmail):**

1. Chọn Gmail dùng để gửi — nên là Gmail riêng của Gem, không dùng Gmail cá
   nhân. Bật **Xác minh 2 bước** cho tài khoản đó.
2. Vào <https://myaccount.google.com/apppasswords>, tạo mật khẩu ứng dụng tên
   "Gem notify", chép 16 chữ cái (bỏ dấu cách).
3. Supabase → project `gem-cham-sac` → **Edge Functions → Secrets** → thêm:
   `GMAIL_USER` = địa chỉ Gmail, `GMAIL_APP_PASSWORD` = 16 chữ vừa chép.
4. Thử: gửi một lời nhắn ở `studio.html` → vài giây sau cả 3 người nhận mail.
   Không thấy thì xem **Edge Functions → notify → Logs**.

Mật khẩu ứng dụng chỉ nằm trong Secrets của Supabase — **không** dán vào chat,
repo hay trang web. Lộ thì vào trang ở bước 2 thu hồi và tạo cái mới.
Gmail giới hạn ~500 mail/ngày, dư cho lượng đơn hiện tại.

Trang quản trị cũng hiện **số việc tồn** trên tab, khớp với cái tab đó hiện
(sửa 16/12/2026, trước đó Đơn hàng chỉ đếm đơn `new` nên đơn đang gói không có
số, còn Đặt lịch đếm cả giữ chỗ của buổi đã qua mà tab không hiện):
đơn "Cần xử lý" (`new`, `confirmed`, `packing`, `shipped`), giữ chỗ `held` của
buổi từ hôm qua trở đi (cùng mốc `sessionsFrom()` với danh sách buổi),
lời nhắn `pending`.

### Việc: việc chung của nhân sự (15/12/2026, Anna duyệt)

Tab "Việc" trong `admin.html` (ngay sau "Hôm nay"), code ở `renderTasks()` /
`renderTaskForm()` trong `js/admin.js`. Bảng `tasks`, migration
`supabase/migrations/20261215_viec.sql`, **chạy trước khi merge** (chưa có
bảng thì tab báo "Không tải được dữ liệu", các tab khác vẫn chạy).

- Cột: `title`, `assignee` + `created_by` (khoá ngoại `staff.user_id`, mặc
  định `auth.uid()`, xoá người thì về trống), `due_on`, `status`
  (`todo` Chưa làm / `doing` Đang làm / `waiting` Chờ người khác / `done` Xong),
  `grp` (`event` Sự kiện / `product` Sản phẩm / `media` Truyền thông /
  `partner` Đối tác / `ops` Vận hành, trống = chưa chọn), `note`, `link`
  (chỉ `http(s)://`, database cũng chặn), `done_at` (trigger tự ghi khi chuyển
  sang Xong, xoá khi mở lại), `created_at`, `updated_at`. Giữ phẳng để Claude
  đọc / ghi bằng SQL.
- Quyền: bốn policy `is_staff()` cho `authenticated` + `GRANT select, insert,
  update, delete` cho `authenticated`, không gì cho `anon`. Đã thử trên
  Postgres 16 dựng giả (auth.uid() + staff + is_staff() như thật): câu kiểm
  GRANT-vs-policy không có dòng nào của `tasks`; nhân sự đọc / sửa / xoá được
  việc của nhau; đăng nhập không phải nhân sự → đọc 0 dòng, sửa / xoá 0 dòng,
  thêm → `violates row-level security policy`; `anon` → `permission denied`.
- Màn hình: mặc định "Việc của tôi" + "Chưa xong"; lọc người (Việc của tôi /
  Tất cả / từng người / Chưa giao) và trạng thái. Quá hạn lên đầu (viền đỏ),
  rồi theo hạn, việc không hạn xuống cuối; tab Xong xếp theo lúc xong, 50 việc
  gần nhất. Mỗi thẻ có nút đổi trạng thái một lần bấm + "Sửa". Việc mới mặc
  định giao cho người đang đăng nhập. Số trên tab = việc chưa xong của mình
  có hạn hôm nay hoặc đã quá hạn.
- Tên người làm lấy từ `staff.display_name`.

#### Mail Việc: giao việc + nhắc 8 giờ sáng (16/12/2026, Anna duyệt)

Migration `supabase/migrations/20261216c_viec_mail.sql`, Edge Function
`notify` (thêm kind `task`, `digest`). Đi chung đường mail đơn hàng (pg_net →
`notify` → `notify_payload()` → Gmail); mail đơn / workshop / lời nhắn giữ nguyên.

- **Mail giao việc:** trigger `tasks_notify_assign` (sau insert / đổi
  `assignee`). Mỗi lần giao là một dòng `task_mail_events` nên giao lại cùng
  người vẫn có mail. Không gửi khi tự giao cho mình, khi việc đã Xong, khi chỉ
  sửa chỗ khác. Người thao tác = `auth.uid()`; Claude ghi bằng SQL thì lúc tạo
  lấy `created_by`. Chỉ người được giao nhận (không theo `NOTIFY_TO`).
- **Mail nhắc:** pg_cron job `gem-task-digest` `0 1 * * *` (8:00 giờ Việt
  Nam) gọi `tasks_digest_kick()`, mỗi nhân sự một lượt. `staff.task_mail`:
  `own` (mặc định: việc của mình quá hạn / hạn hôm nay / ngày mai),
  `own_unassigned` (thêm việc chưa giao: tài khoản của Anna), `all` (mọi việc
  chưa xong, kể cả không hạn: tài khoản chung gemchamsac), `none`. Việc "Chờ
  người khác" quá hạn vẫn nhắc. Không có gì thì không gửi; mỗi người một mail
  một ngày (`notify_log` kind `digest`, ref = md5(người + ngày)).
- Link trong mail: `admin.html#viec` mở thẳng tab Việc.
- `task_mail_events`, `notify_post()`, `tasks_digest_kick()` chỉ hàm
  SECURITY DEFINER dùng; `anon` / `authenticated` không gọi / đọc được.
- Đã thử trên Postgres 16 dựng giả (27 kiểm tra: giao / tự giao / đổi người /
  việc Xong, SQL không có auth.uid(), chống trùng, 4 kiểu mail nhắc, quyền 3
  vai, nhánh lời nhắn cũ, câu GRANT-vs-policy). Nội dung mail dựng thử bằng Node.
- Lên thật: deploy `notify` trước, rồi chạy migration, rồi đặt
  `staff.task_mail` (câu mẫu ở cuối migration, không ghi email vào repo).
- Đã lên thật 16/12/2026: `notify` v7, migration `viec_mail`, lịch cron
  `gem-task-digest` (`0 1 * * *`). Anna `own_unassigned`, tài khoản chung `all`,
  Mai `own`. GRANT-vs-policy vẫn chỉ 3 dòng cũ.
- Tiêu đề mail: denomailer ngắt tiêu đề có dấu dài thành header hỏng (mail thử
  đầu tiên vỡ), nên `notify` tự mã hoá tiêu đề (`encodeSubject`, RFC 2047).

### Chủ tài khoản quản trị

Cả ba là `owner`. Chưa có ai là `staff` — thêm khi tuyển người.

- `gemchamsac@gmail.com` (email chính thức của shop)
- Hai email cá nhân của chủ shop: không ghi trong repo (repo công khai), xem
  trong Supabase → Authentication hoặc bảng `staff`.

Trigger `gem_auto_assign_owners` tự gán vai `owner` khi một trong ba email này
được tạo trong Authentication — **chưa tạo tài khoản thì chưa đăng nhập được**.
Thêm người sau: tạo user trong Supabase rồi thêm một dòng vào bảng `staff` với
`role = 'staff'`.

### Portfolio 2026 + Chạm Mùa (10/2026)

Nguồn: Portfolio_GemChamSac_2026_Update_T10 + "Thông tin Workshop Chạm Mùa"
(VI + EN). Ba file PDF/RAR **không** để trong repo: thư mục `docs/` được GitHub
Pages phát công khai, mà Portfolio có email riêng của Mai và mã số thuế.

**Chốt với Anna (12/10/2026):**
- Giữ khung **Season 02**. "CLB Nghệ Uyển" chỉ là tên hợp tác — web ghi
  "Gem Chạm Sắc × Cool Vietnam × Âm Nhạc Vân Long", không dùng tên CLB.
- Workshop trong **database**, đặt chỗ cả online (buổi thêm ở admin) lẫn
  ghé thẳng / nhóm Zalo. Không có buổi thì thẻ ghi "Chưa có lịch — nhắn để hẹn riêng".
- Không đưa tiểu sử / liên hệ riêng của founder lên web.
- Trải nghiệm âm nhạc + trang phục của Vân Long: **chỉ nhắc**, không ghi giá.
- TikTok: chưa có link, thêm sau.
- "Bìa sổ vải vụn" chính là "Sổ còng từ vải vụn" → sửa dòng cũ, giữ slug.
  "Giấy tái chế" không có trong bảng giá → để "Liên hệ".
- Không dùng: khung "4.9 ★ (999)" giả Google Maps trong bản in.
- Đối tác chính: Trung tâm VH-TT&TT phường Hai Bà Trưng, Âm Nhạc Vân Long,
  Cool Vietnam. **BUV là đối tác khác** (theo sự kiện), không phải đối tác
  thường xuyên — dù bản Portfolio xếp BUV vào "đối tác chính".

**Database** (migration `gem_workshop_cham_mua`, file
`supabase/migrations/20261012_workshop_cham_mua.sql`): 3 cột mới trên
`workshop_types` — `duration_max` (phút, trống = cố định), `age_min` (0 = mọi
lứa tuổi, trống = không ghi), `price_from` (ghi "Từ" trước giá). 15 loại
workshop, `sort_order` theo bản in. Nguyên liệu + dụng cụ nằm ở "Cần biết
trước". Không cần GRANT mới (cột thêm vào bảng đã GRANT); câu kiểm
GRANT-vs-policy vẫn 3 dòng cố ý như cũ. Đã kiểm 3 vai: `anon` ghi →
`permission denied`; đăng nhập không phải owner → sửa 0 dòng; owner → sửa được.

**Ảnh bìa workshop:** `supabase/migrations/20261012b_workshop_covers.sql` —
**chạy SAU khi PR lên `main`** (ảnh nằm trong repo, chạy trước là ảnh vỡ).
**Đã chạy 12/11/2026** (migration `workshop_covers`; chỉ sửa dữ liệu, câu kiểm
GRANT-vs-policy vẫn 3 dòng cố ý như cũ): `bia-so-vai-vun` có ảnh bìa + 2 ảnh,
`kinusaiga` có ảnh bìa. 13 loại còn lại chưa có ảnh — thêm ở Quản trị → Đặt lịch →
Loại workshop. Chưa sửa: ảnh bìa dọc hiện nguyên chiều cao ở trang giới thiệu
(`.ws-page-cover`), nên trên máy tính ảnh cao hơn màn hình và tên workshop nằm dưới mép.

**Ảnh bìa từ bản in (12/11/2026):** `supabase/migrations/20261112_workshop_covers_pdf.sql`
— cũng **chạy SAU khi PR lên `main`**. **Đã chạy 12/11/2026** (migration
`workshop_covers_pdf`, sau khi #96 deploy xong và 15 ảnh trả 200 trên gemchamsac.com;
chỉ sửa dữ liệu, không đụng GRANT / policy). Trang thật: 14/15 thẻ có ảnh. 12 loại còn trống lấy ảnh bìa từ trang 4–5 của
"Thông tin Workshop Chạm Mùa": mỗi thẻ trong bản in có một ảnh, khớp loại theo tên + giá +
nguyên liệu in cạnh ảnh (không đoán theo hình). Thêm 3 ảnh phụ: kinusaiga (cắt vải), tô mặt
nạ (ảnh trang 2), sổ còng (đục lỗ). "Giấy tái chế" không có trong bản in nên vẫn trống.
- Ảnh trong PDF đã bị Canva thu nhỏ (khoảng 384×512), không có bản lớn hơn. Ảnh bìa được
  **cắt sẵn 4:3** (chọn khung tay cho từng ảnh) nên thẻ và trang giới thiệu hiện đúng phần
  muốn khoe, và không còn ảnh dọc cao hơn màn hình. Ảnh phụ để nguyên khung.
- Ảnh hơi mờ ở trang giới thiệu (rộng 42rem). Có ảnh gốc thì thay ở Quản trị → Đặt lịch →
  Loại workshop; ảnh tải lên đó đè lên đường dẫn trong repo.
- Máy này không có thư viện PDF: ảnh được tách bằng cách đọc thẳng luồng JPEG
  (`/DCTDecode`) trong file, vị trí ảnh / chữ lấy từ content stream của từng trang.

**Xốp Kinusaiga là tái sử dụng, không phải tái chế (13/11/2026):** Gem chỉ dùng lại tấm xốp
EPS, không tái chế. Mọi chữ về bộ kit / tấm xốp ghi "xốp tái sử dụng" / "reused foam board",
**không** ghi "tái chế" / "recycled" (bản PDF hướng dẫn Kinusaiga cũ vẫn ghi sai, đừng chép).
Dòng `kinusaiga` trong `workshop_types` sửa bằng
`supabase/migrations/20261113_kinusaiga_xop_tai_su_dung.sql` (chỉ đổi đúng cụm chữ trong
`desc_vi/en`, `long_vi/en` bằng `replace()`). **Đã chạy 13/11/2026** (migration
`kinusaiga_xop_tai_su_dung`, chủ shop đã duyệt chữ; chỉ sửa dữ liệu, câu kiểm GRANT-vs-policy
vẫn 3 dòng cố ý như cũ). Đọc bằng vai `anon` qua REST: còn 0 chữ "tái chế" / "recycled".

**Trang:**
- `workshop.html`: dải Chạm Mùa đầu trang → thẻ workshop (thời lượng · tuổi ·
  giá) → lịch → hành trình Ra Đồng / Vào Hội / Du Uyển, ưu đãi, gửi xe. Chữ
  Chạm Mùa là khoá `cm.*` trong `js/workshop.js`. **Hết mùa (sau 27/12/2026)**:
  gỡ 2 khối Chạm Mùa trong `workshop.html` + câu Chạm Mùa trong `home.ws_desc`
  và mốc `model.ms6_*`.
- Ưu đãi −10% / −15% chỉ là chữ: giữ chỗ online **không** tự trừ, trừ khi
  khách trả tiền tại studio.
- `mo-hinh.html`: "Tại Gem" dưới 6 bước (còn 5 bước từ 15/12/2026, bỏ "Sửa chữa & Bảo dưỡng"), Hoạt động nổi bật, Mốc 2026 (+ ảnh
  sự kiện), Đối tác (logo do đối tác gửi), Các gói hợp tác (`#hop-tac`).
- `cau-chuyen.html`: ảnh bìa sổ "ghế nhựa đỏ"; "góc trao tặng đồ" đổi thành
  "tủ đồ cộng đồng" theo Portfolio. Trang chủ: ảnh studio ở hero, câu giới
  thiệu mới, câu dài dưới ba giá trị. `ghe-tham.html`: email + gửi xe. Email
  `gemchamsac@gmail.com` thêm vào footer 8 trang.
- Ảnh mới: `images/space/`, `images/workshop/`, `images/partners/` — WebP,
  ảnh ≤1280px. Bản gốc không vào repo.

### Kit DIY Kinusaiga (13/11/2026)

Chủ shop chốt: một thẻ, 4 Mẫu (ghế nhựa & cà phê · nón lá · hoa hồng · hướng dương),
giá **"Liên hệ"** đến khi nhân sự nhập giá trong admin → Sản phẩm; video lưu ngay trên
web; khối Kit đứng **đầu** `san-pham.html`.

- **Trang:** `section#kit-kinusaiga` trước "Phụ kiện vải vụn" (section riêng, để mục lục
  "Phụ kiện vải vụn" vẫn nhảy đúng chỗ): giới thiệu ("Kinusaiga tái chế là sáng tạo của
  Gem…"), `<video>` dọc + "Trong bộ kit" (6 món theo tờ hướng dẫn PDF) + lưu ý an toàn,
  rồi `.category-block#kit-mua` chứa lưới `data-cat="kit"`. Video và giới thiệu nằm
  **ngoài** `.category-block`: `catalog.js` ẩn khối khi thẻ không có trong database, mà
  video phải luôn hiện. Chữ: khoá `products.kit_*` trong `js/i18n.js`. Mục lục có thêm
  "Kit DIY Kinusaiga". Admin: danh mục `kit` trong `CATEGORIES`.
- **Video:** `video/kit-kinusaiga-huong-dan.mp4` — bản nén 720×1280, ~1.5 Mbps, 36 MB
  (bản gốc 1080×1920 161 MB vượt giới hạn 100 MB của GitHub, nằm ở Drive của Gem). Chữ
  VI/EN in sẵn trong hình nên không có track phụ đề. Poster:
  `images/products/kit-kinusaiga-video-poster.jpg`. Không nhúng YouTube: không cookie.
- **Không cho tải video** (chủ shop 18/11/2026): bỏ link "Tải video về máy"; `<video>` có
  `controlslist="nodownload"` (mất nút Tải xuống trong menu trình phát Chrome / Edge),
  `disablepictureinpicture`, và `data-no-save` (`js/main.js` chặn menu chuột phải / nhấn giữ).
  Chỉ chặn cách tải thông thường: file vẫn công khai ở đường dẫn của nó và trong repo GitHub.
  Chặn quay màn hình thì web không làm được (chỉ DRM qua dịch vụ video trả phí, mà vẫn quay
  được trên Chrome máy tính và bằng điện thoại khác) — chủ shop chọn không làm, không thêm
  dòng nhắc dưới video.
- **Video "7749 tips"** (23/12/2026): `video/kinusaiga-7749-tips.mp4`, khối `#kit-tips` ngay dưới
  video hướng dẫn: bản nén 720×1280, 38 MB, 3 phút 58 giây, poster
  `images/products/kinusaiga-7749-tips-poster.jpg`. Danh sách 9 tip bấm để nhảy tới đoạn đó
  (`data-seek` = giây, `js/main.js`): thay video thì sửa lại các mốc. Nhạc
  "Funshine" của Kevin MacLeod, bản CC0 (FreePD): không cần ghi nguồn.
- **Dữ liệu:** `supabase/migrations/20261113b_kit_kinusaiga.sql` — **chạy sau khi merge**
  (ảnh `images/products/kit-kinusaiga-*.jpg` phải có trên web trước). Chỉ thêm 1 dòng
  `products` (sku `kit-kinusaiga`, `price` null, `options` 4 Mẫu), không đổi bảng / quyền.
- **Mã QR** trên tờ hướng dẫn trỏ tới `https://gemchamsac.com/san-pham.html#kit-kinusaiga`:
  đừng đổi id `kit-kinusaiga` hay tên file video.
- Xốp EPS của Gem là **tái sử dụng**, không viết "tái chế" (câu "Kinusaiga tái chế" là tên
  sáng tạo của Gem, chủ shop duyệt).

### Kit Kinusaiga: 9 mẫu có độ khó, kit theo yêu cầu, đổi trả (18/11/2026)

Anna chốt 18/11: kit thiết kế sẵn **đồng giá 250.000đ**, 9 Mẫu; kit theo yêu cầu **từ 300.000đ**
tuỳ chi tiết và độ khó, làm 3–5 ngày, trả trước 30%; hàng đặt riêng không đổi trả.

**Viết "trả trước 30%", không viết "cọc"** (Anna 18/11). "Đặt cọc" theo Bộ luật Dân sự Điều 328:
bên nhận cọc không thực hiện thì trả lại cọc cộng một khoản bằng tiền cọc, trừ khi thoả thuận khác;
điều khoản lệch một chiều (khách huỷ mất cọc, Gem huỷ chỉ hoàn) dễ bị coi là bất lợi cho người tiêu
dùng (Luật BVQLNTD 19/2023 Điều 25). Gọi là khoản trả trước thì không vướng quy tắc phạt cọc. Áp cho
mọi chữ về khoản 30%, kể cả đợt sau (đơn trên 100.000đ, workshop cuối tuần).

- **Ảnh "nón lá" cũ là nón quai thao** (chụp lúc làm dở). Giờ `kit-kinusaiga-non-la.jpg` là
  nón lá thật (ghi đè cùng tên, nên vừa merge là đúng ảnh); nón quai thao có ảnh riêng. Ảnh mới
  cắt sát tranh, cạnh dài ≤1600px, q85; ảnh phụ `-2/-3/-4` (túi kit, góc khác) xếp sau 9 ảnh
  chính trong `gallery`. Ảnh thẻ: lưới 2×2 (rối nước cô tiên · ghế nhựa · hoa sen · mèo béo) và
  hai ô dọc cho kit theo yêu cầu (thiên thần · cô gái và trăng). Poster 20/10 có ảnh người thật:
  người trong ảnh đã đồng ý (Anna 18/11), chỉ là ảnh phụ.
- **Độ khó 1–5 sao, bước nửa sao** = `options.choices[].level`. Mẫu xếp từ dễ đến khó: nón lá 1 ·
  mèo béo 1 · hoa hồng 2 · hướng dương 2 · hoa sen 3 · rối nước cô tiên 3 · nón quai thao 3,5 ·
  ghế nhựa & cà phê 4 · mèo nằm ngửa 5. `js/gallery.js` vẽ 5 sao SVG dưới tên trên mỗi nút chọn
  (hàng sao đặc cắt theo `level/5` chiều rộng, nên 3,5 tô nửa sao thứ tư; trình đọc màn hình
  đọc "Độ khó 3,5 trên 5"), thêm dòng "Lần đầu làm? Bắt đầu với mẫu 1 sao." (`products.level_*`).
  Không dùng ký tự ★: phông của web không có, mỗi máy vẽ một kiểu.
- **Admin giữ `level`:** khi lưu, admin dựng lại `choices` từ các ô nó biết, nên thiếu ô độ khó
  là lần lưu đầu tiên (vd bấm "Hết" một Mẫu) xoá sạch sao. Mỗi lựa chọn có ô "Độ khó (sao)",
  để trống với sản phẩm khác. `product_options_ok()` nhận `level` là số 1–5 bước 0,5.
- **Kit theo yêu cầu** = thẻ riêng `kit-kinusaiga-theo-yeu-cau` (không phải Mẫu thứ 10: một thẻ
  một giá). Giá để trống → "Liên hệ", "Từ 300.000đ" nằm ở mô tả: cho `price = 300000` thì web coi
  là giá đã chốt và màn cảm ơn hiện QR đúng 300.000đ. Không có thẻ dựng sẵn trong HTML: thẻ đó
  không có giá khi database chưa trả lời, `catalog.js` dựng từ database. Ghi chú của thẻ là cách
  đặt, khoản trả trước, thời gian, huỷ, không đổi trả.
- **Dữ liệu:** `supabase/migrations/20261118_kit_kinusaiga_9_mau.sql` — **chạy ngay sau khi
  merge** (sửa `product_options_ok`, ghi đè `options`/`gallery`/`desc` của kit, thêm thẻ theo yêu
  cầu; không đụng giá, còn/hết, ghi chú).
- **Chính sách** (`chinh-sach.html`, ngày 18/11): mục mới `#doi-tra` "Đổi hàng, hàng lỗi và huỷ
  đơn" — hàng có sẵn đổi trong 7 ngày, không hoàn tiền, người nhận trả phí giao; không đổi hàng
  ký gửi, kit đã bóc, món đã dùng, hàng đặt riêng; hàng lỗi do Gem (kể cả ký gửi, đặt riêng) báo
  trong 7 ngày, Gem đổi hoặc hoàn tiền và trả phí giao. Thêm khoản trả trước của kit theo yêu cầu (`pay_5`,
  `order_5`, `ret_5`), cách hoàn tiền (`ret_6`) và số tài khoản nhận hoàn tiền (`data_w8`).
- **Workshop:** nhắn trước giờ học **ít nhất 3 tiếng** (Anna nói 2–3 tiếng; một con số dễ hiểu
  hơn), ngày lễ nhắn hỏi trước, Tết nghỉ (`ws.book_s2`, `ws.page_book_p`, `policy.order_4`).
  `ghe-tham.html` thêm "nghỉ Tết".
- **Trả trước 30%, ngưỡng 250.000đ, ảnh chuyển khoản:** xem mục ngay dưới.
- **Mã QR chuyển khoản trên web (rà 18/11):** shop tự sinh VietQR vào tài khoản của chính hộ kinh
  doanh không phải dịch vụ trung gian thanh toán, không cần giấy phép riêng: **giữ mã QR** (Anna
  18/11). Giá chuyển khoản và tiền mặt phải như nhau (không thu thêm phí), chỉ dùng tài khoản của
  hộ kinh doanh. Thủ tục và các điểm còn hỏi luật sư nằm trong danh sách riêng của chủ shop.

### Kit Kinusaiga: 5 mẫu Giáng Sinh, giá 280.000đ (16/12/2026)

Anna chốt 16/12: kit thường và kit Giáng Sinh **đồng giá 280.000đ**, 9 Mẫu cũ giữ nguyên. Không Mẫu nào hết
hàng lúc đưa lên.

**Cùng ngày, đổi sang thẻ riêng** (`20261216b_kit_giang_sinh_rieng.sql`): mục Kit có 3 thẻ — kit thường
(`kit-kinusaiga`, 9 Mẫu, sort 10), kit theo yêu cầu (sort 20), **kit Giáng Sinh** (`kit-kinusaiga-giang-sinh`,
5 Mẫu, sort 30, ảnh thẻ `kit-kinusaiga-giang-sinh-thumb.jpg` = lưới 2×2 bốn tranh thành phẩm). Lý do (Anna):
hết Giáng Sinh chỉ cần bỏ thẻ đó; dịp lễ khác thêm thẻ riêng. Thẻ theo mùa không có thẻ dựng sẵn trong
`san-pham.html`: `catalog.js` dựng từ database, nên **ẩn thẻ trong admin (Sản phẩm → Sửa → bỏ tích "Đăng lên web") là đủ**, không cần sửa
code. Chữ tĩnh của khối kit (`products.kit_card_p`, `products.kit_next3_p`) chỉ nói về 9 mẫu thường, không
nhắc mùa nào. Đoạn dưới đây là lần đầu (gộp vào thẻ thường), giữ lại để biết ảnh / tên dụng cụ:

- **Mẫu:** ông già Noel · mèo Noel · cây thông Noel · vịt Noel · xe tải Giáng Sinh, đứng **đầu** danh
  sách (mùa Giáng Sinh), chưa có `level`: chip hiện tên, không sao. Có độ khó thì điền ở admin →
  Sản phẩm → Sửa → "Độ khó (sao)"; hết mùa thì bấm Hết hoặc xoá Mẫu trong admin.
- **Ảnh** `images/products/kit-kinusaiga-{ong-gia-noel,meo-noel,cay-thong-noel,vit-noel,xe-tai-giang-sinh}.jpg`
  = poster gộp 1080×1350 (ảnh mở hộp có ghi tên món, dưới là hộp kit + thành phẩm; xe tải chưa có
  thành phẩm nên chỉ có ảnh mở hộp). Anna chọn **dùng nguyên poster, có in giá 280.000đ**: đổi giá thì
  phải làm lại 5 ảnh này. Ông già Noel chưa có ảnh mở hộp (bán hết): mẫu Noel ghép lên ảnh mở hộp của
  kit mèo. Tranh mèo trên kệ còn hai sọc trắng chưa nhét vải: đã phủ bằng vải dệt kim be như ảnh hoàn thiện.
- **Tên dụng cụ theo poster** (Anna 16/12): "Dụng cụ nhét vải" (thay "dụng cụ thùa khuyết"), "Kéo cắt"
  (thay "kéo cắt vải"); EN "Fabric-tucking tool", "Snips". Sửa ở `products.kit_i3/i4` (`js/i18n.js` +
  fallback HTML) và `notes_vi/en` của thẻ (migration).
- **Chữ:** lần đầu ghi "14 mẫu tranh, có 5 mẫu Giáng Sinh"; khi tách thẻ đã trả về "9 mẫu tranh, độ khó từ 1
  đến 5 sao" / "Chín mẫu…". Thẻ Giáng Sinh: "5 mẫu tranh Giáng Sinh" (`desc_*` trong database).
- **Dữ liệu:** `supabase/migrations/20261216_kit_kinusaiga_giang_sinh.sql` — **chạy sau khi merge** (ảnh
  phải có trên web trước). Thêm 5 Mẫu vào đầu `options.choices` và `gallery` (giữ nguyên phần admin đã
  sửa), giá 280000, đổi tên dụng cụ trong ghi chú. Chạy lại không sinh Mẫu trùng.
- Ngưỡng chuyển khoản trước 250.000đ (đơn giao tận nơi) không đổi: một kit 280.000đ giao tận nơi vẫn
  phải chuyển khoản trước như khi kit 250.000đ.

### Thanh toán: tự đến lấy, ngưỡng 250.000đ, ảnh chuyển khoản, trả trước 30% (18/11/2026)

Anna chốt 18/11 (bàn kỹ: hàng có sẵn **không** thu trả trước 30% — rủi ro thật là bom hàng khi giao,
mất phí giao hai chiều chứ không mất 30% giá trị; tự đến lấy thì món vẫn ở studio):

| | Giao tận nơi | Đặt trước, tự đến lấy |
|---|---|---|
| Hàng có sẵn < 250.000đ | trả khi nhận / chuyển khoản | trả khi đến lấy / chuyển khoản |
| Hàng có sẵn ≥ 250.000đ | **chuyển khoản toàn bộ trước** | trả khi đến lấy / chuyển khoản |
| Hàng đặt riêng (kit theo yêu cầu, món ở Bàn thiết kế) | trả trước 30% sau khi chốt giá / duyệt vải, Gem nhắn Zalo | như bên trái |
| Workshop Thứ Bảy, Chủ Nhật | trả trước 30% khi Gem xác nhận chỗ, nhắn Zalo | — |

Viết **"trả trước"**, không viết "cọc" (xem mục Kit Kinusaiga: 9 mẫu). Ngày lễ: khách nhắn hỏi trước;
Tết nghỉ.

- **Form đặt hàng:** "Cách nhận hàng" là hai lựa chọn ở đầu form (`name="recv"`: `ship` / `pickup`),
  thay ô tick cũ. Chọn tự đến lấy thì ẩn ô địa chỉ, dòng "Trả khi nhận" đổi thành "Trả tại cửa hàng".
  Giao tận nơi từ ngưỡng: "Trả khi nhận" khoá, kèm dòng `basket.prepay_note` (số tiền lấy từ cài đặt).
- **Database:** `create_order(…, p_pickup boolean default false)` —
  `supabase/migrations/20261118c_create_order_tu_den_lay.sql`, **đã chạy 18/11** (trước khi merge; web
  cũ vẫn gọi được). Ngưỡng chỉ chặn COD khi `not p_pickup`; đơn tự đến lấy ghi địa chỉ cố định "Tự đến
  lấy tại studio" (không lấy chữ trình duyệt gửi). Thêm tham số = hàm mới: đã DROP bản cũ và cấp lại
  EXECUTE cho anon + authenticated (PUBLIC không), kiểm bằng `has_function_privilege` và gọi thử qua
  API công khai bằng tên trống (dừng ở `no_name`, không tạo đơn). Chạy thử trước trong một khối DO
  tự huỷ: giao + COD ≥ ngưỡng → `prepay_required`; tự đến lấy + COD → được; lời gọi kiểu cũ → như giao.
- **Ngưỡng 250.000đ** = `settings.payment.prepay_threshold`. **Admin chưa có màn sửa cài đặt này**
  (khác điều §Sprint 5 tưởng): đổi bằng SQL, **sau khi merge**:
  `update public.settings set value = jsonb_set(value, '{prepay_threshold}', '250000') where key = 'payment';`
  Đổi số thì sửa cả `policy.pay_6` ở trang Chính sách.
- **Ảnh chuyển khoản:** màn cảm ơn có mã QR thì có khối "Chuyển xong, gửi ảnh chuyển khoản cho Gem"
  (`renderSendBill`): Zalo · Messenger · Instagram (tiếng Anh Instagram đầu, Zalo cuối), bấm là chép
  câu có mã đơn + số tiền (`basket.bill_msg`) rồi mở khung chat. Ảnh chỉ để khớp nhanh — biên lai sửa
  bằng app là chiêu lừa hay gặp: admin ghi rõ cạnh nút "Đã nhận tiền" là phải thấy tiền về trong app
  ngân hàng, có mã đơn ở nội dung, rồi mới bấm.
- **Hàng đặt riêng:** `CONFIG.madeToOrder` trong `js/basket.js` (hiện `kit-kinusaiga-theo-yeu-cau`)
  + món có mã thiết kế: không chọn cách trả lúc đặt, chữ nói trả trước 30% khi Gem nhắn duyệt. Admin
  (`MADE_TO_ORDER`, cùng danh sách) hiện "Làm riêng · trả trước 30% qua Zalo". Tiền đã nhận: xem
  "Admin: trả trước 30% / một phần / đủ tiền" ngay dưới. Thêm món làm riêng thì thêm sku vào **cả hai**
  danh sách.
- **Workshop cuối tuần:** khung Đặt lịch, trang từng workshop (`ws.book_wkend`), màn giữ chỗ xong
  cho buổi Thứ Bảy / Chủ Nhật theo giờ Việt Nam (`ws.done_wkend_p`). Cách huỷ đi kèm.
- **Chính sách, mục Thanh toán (17/12/2026, Anna duyệt):** thứ tự giao dưới 250.000đ (`pay_1`), từ
  250.000đ, tính trên tiền hàng chưa gồm phí giao (`pay_6`), phí giao trả cho người giao khi nhận
  (`pay_7`, `ship_2`), nhận tại studio (`pay_8`), hàng đặt riêng trả phần còn lại khi nhận kể cả từ
  250.000đ, đơn trộn tính 30% trên cả đơn (`pay_5`), rồi chuyển khoản (`pay_2`), workshop, thẻ.
- **Chính sách:** cách nhận hàng (`order_1`), Gem nhắn Zalo theo số điện thoại để hẹn giao (`order_2`),
  ngưỡng (`pay_6`), ảnh chuyển khoản (`pay_2`, `data_w9`), hàng đặt riêng (`pay_5`, `order_3`,
  `ret_5`), workshop cuối tuần (`pay_3`, `ret_8`), huỷ đơn đã chuyển khoản: 24 giờ hoàn đủ, sau đó
  xem lý do (`ret_7`, quy tắc Anna đặt cho khoản trả trước, áp cho đơn đã chuyển khoản).
- **Còn hở (luật):** đơn giao tận nơi chuyển khoản trước tiền hàng, phí giao Gem báo sau — luật muốn
  tổng số tiền hiện đủ trước khi gửi đơn (đã ghi ở mục Pháp lý: chờ biểu phí giao).
- Kiểm: `tools/check-studio.py order` (hai lựa chọn nhận hàng, khoá COD chỉ khi giao, `p_pickup`, khối
  gửi ảnh chuyển khoản, kit theo yêu cầu không có ô chọn cách trả).

### Admin: trả trước 30% / một phần / đủ tiền (16/12/2026)

Trước đây nút "Đã nhận trả trước" lưu `payment_status = 'paid'` luôn: đơn rời "Chờ tiền", mất dấu
70% còn lại. Anna chốt 16/12:

- **Lưu** (`supabase/migrations/20261216d_order_tien_da_nhan.sql`, **đã chạy 16/12**, chỉ thêm cột):
  `orders.amount_paid` = tổng đã nhận tới giờ (ghi đè, không cộng dồn), `agreed_total` = giá chốt
  (đơn có món Liên hệ, kit theo yêu cầu; trống thì so với `subtotal`), `paid_at` = lần ghi gần nhất,
  `payment_status` thêm `partial`. Admin tự đặt: 0 → `unpaid`, chưa tới tổng → `partial`, bằng hoặc
  hơn → `paid`.
- **Nút:** đơn làm riêng chưa nhận gì có "Đã nhận trả trước 30%" (30% làm tròn tới nghìn) và "Đã nhận
  đủ"; đơn khác chỉ "Đã nhận đủ". Khách trả đủ một lần thì bấm thẳng "Đã nhận đủ". "Số tiền khác ▾"
  gập sẵn (ít dùng): giá chốt + tổng đã nhận, sửa khi bấm nhầm, nhập 0 là về chưa nhận. Đơn có món Liên
  hệ chưa có giá chốt: bấm nút nào cũng mở ô giá chốt trước.
- **Hiển thị:** "chưa nhận tiền" / "đã nhận trả trước 30%" (đúng 30% giá, chỉ đơn làm riêng) / "đã
  nhận một phần" / "đã nhận đủ"; đơn chưa đủ có dòng "Đã nhận 90.000đ / 300.000đ · còn 210.000đ".
- **Bộ lọc:** "Chờ tiền" = đơn chuyển khoản / làm riêng chưa nhận đồng nào; "Còn thiếu" = đã nhận một
  phần. Bấm "Xong" khi đơn còn thiếu thì hỏi lại.
- Đặt lịch workshop (cả cuối tuần trả trước 30%) chưa có nút tiền: chưa làm.
- Kiểm: `tools/check-studio.py tien`.

### Admin: tin xác nhận đơn chép sẵn, mẫu sửa được (17/12/2026)

Anna 17/12: sau khi khách đặt, nhân sự nhắn Zalo xác nhận theo kịch bản đã duyệt (Claude Doc "Kịch
bản xác nhận đơn hàng Gem"). Trong admin:

- **Mỗi đơn** (trừ đơn huỷ) có nút "Tin xác nhận": mở ô tin nhắn đã ghép sẵn tên, mã đơn, món, tiền,
  địa chỉ. Web tự chọn mẫu: làm theo yêu cầu → mẫu 4; tự đến lấy → mẫu 3; giao tận nơi, tiền hàng từ
  ngưỡng `settings.payment.prepay_threshold` → mẫu 2, dưới ngưỡng → mẫu 1. Đổi mẫu được ở ô chọn (cả
  "Tin chốt"). Có ô phí giao (mẫu 1, 2); trống thì để `[phí giao]đ`. Câu thanh toán theo đơn (trả khi
  nhận / chuyển khoản / phải chuyển trước / nhận tại studio / đã nhận đủ); đơn có kit Kinusaiga thêm câu
  hỏi tông màu vải. Chữ trong [ ] nhân sự tự điền, sửa thẳng trong ô rồi bấm "Chép".
- **Mẫu tin** (chỉ owner, nút cạnh bộ lọc): sửa từng mẫu và từng câu ghép, lưu là áp dụng ngay cho
  "Tin xác nhận". Lưu ở `settings` khoá `order_messages` (chỉ các ô khác chữ gốc); ô để trống hoặc "Về
  chữ gốc" thì dùng `DEFAULTS` trong `js/order-msg.js`. Không cần migration: policy `st_write_staff`
  cho nhân sự đọc / ghi, `st_read_public` không mở khoá này cho khách.
- Không gửi gì cho khách: chỉ tạo chữ để chép.

### Khách nước ngoài: đặt lịch bằng tin nhắn, kênh liên hệ, giá tiếng Anh (14/11/2026)

Rà web theo góc nhìn khách nước ngoài quét QR (iPhone, trình duyệt tiếng Anh, bản live). Bản
dịch đủ (29/29 sản phẩm, 15/15 workshop có tên EN), nhưng không hành động được: trang Workshop
mời "chọn buổi" mà 0 buổi trên lịch (buổi cuối 03/10), 15 thẻ ghi "chưa có lịch", mọi lối
liên hệ dẫn về Zalo. Anna 14/11: khách **đặt lúc nào cũng được, chỉ cần nhắn trước**; mùa hội
chợ nên chưa có lịch cố định; **workshop hướng dẫn được bằng tiếng Anh**; **studio không nhận
thẻ**; khách nước ngoài liên hệ qua **email, Threads, Instagram, Facebook**.

- **Trang Workshop — đặt bằng tin nhắn là lối chính.** Khung "Đặt lịch" (`#dat-lich`) ngay
  dưới tiêu đề: 3 bước + nút kênh. Mỗi thẻ có nút "Đặt lịch" mở trang của workshop đó ở khung
  `#dat-mon` (link chia sẻ được: `workshop.html?loai=<slug>#dat-mon`). Lịch cố định và form giữ
  chỗ vẫn chạy y như cũ, chỉ hiện khi có buổi (tiêu đề "Buổi đã lên lịch" + dòng "Hoặc giữ chỗ…"
  trong khung). Không còn câu "chưa có lịch" nào.
- **Nút kênh** (`CHANNELS` / `CH_ORDER` trong `js/workshop.js`): tiếng Việt Zalo · Messenger ·
  Instagram · Email; tiếng Anh Instagram · Messenger · Email · Threads · Zalo. Bấm Zalo /
  Messenger / Instagram / Threads thì **lời nhắn soạn sẵn được chép** (món, ngày giờ, số người;
  bản Anh thêm "Language: English") — các app này không nhận lời nhắn qua link, giống giỏ hàng.
  Email thì điền sẵn tiêu đề + nội dung. Instagram dùng `ig.me/m/gemchamsac_studio` (mở thẳng
  khung nhắn); Threads không có link nhắn riêng nên trỏ về trang cá nhân.
- **Liên hệ dễ tìm:** hàng "Nhắn cho Gem" ở cột Liên hệ của footer (10 trang), cuối menu điện
  thoại, đầu khung Liên hệ ở `ghe-tham.html` (bản Anh thêm "We reply in English"). Thứ tự theo
  ngôn ngữ bằng CSS (`.msg-links`, `html[lang="en"]`). Giỏ hàng → "Hỏi thêm qua chat" thêm
  Instagram. Khi đổi tên tài khoản: sửa `CHANNELS` (workshop.js), `CONFIG` (basket.js) và các
  link `.msg-links` trong HTML.
- **Không nhận thẻ** ghi ở khung đặt lịch, trang từng workshop, màn giữ chỗ xong, Ghé thăm (dòng
  "Thanh toán"), lựa chọn tự đến lấy trong giỏ, và Chính sách (`policy.pay_3/4`, ngày cập nhật
  14/11). Chính sách cũng thêm cách đặt workshop mới (`policy.order_4`), các kênh nhắn
  (`policy.who_msg`, `policy.care_1`) và dòng "Tin nhắn cho Gem" (`policy.data_w7`).
- **Giá bản tiếng Anh: "39,000₫"** (bản Việt giữ "39.000đ"): "39.000" đọc theo kiểu Anh là
  ba mươi chín. Sửa ở `money()` của `workshop.js` / `basket.js`, `priceRange()` của `patch.js`.
- **Trang chủ:** thứ tự mới Hero → Season 02 → Workshop → Studio 2D → Ba điều → Sản phẩm → Bản tin
  (18/11: Studio 2D lên ngay dưới hero).
  Khối Workshop ảnh bên phải (`.ws-teaser.is-flip`), thêm hai dòng "Đặt lúc nào cũng được…" /
  "Hướng dẫn bằng tiếng Việt hoặc tiếng Anh". Khối Studio 2D (Anna 15/11) ảnh bên trái
  (`.studio-teaser.is-flip`) và có dòng "Studio 2D mô phỏng studio thật của Gem ở 114 Lê Gia Đỉnh…"
  (`home.studio_real`) để nối studio trên màn hình với chỗ khách ghé được.
- **Khối kit** (`san-pham.html`): thêm "Làm xong tranh rồi?" — tag Instagram, workshop
  Kinusaiga, tặng thêm một bộ. Giá kit 250.000đ (database).
- **Lỗi sửa kèm:**
  - Thanh mời tiếng Anh đè nút hero và bị giỏ hàng che nửa nút "View in English" (ở trang đích
    QR kit). Giờ nằm trong header dính (`.site-header .lang-hint`), chữ ngắn "Prefer English?".
    Trang không có `.site-header` (studio.html) giữ kiểu cũ.
  - Thanh mời chỉ hiện ở trang đầu tiên: `ban-tin.js`, `basket.js`, `gallery.js`, `workshop.js`
    gọi `setLang(getLang())` để dịch phần mới dựng, việc này **lưu "vi"** như thể khách đã chọn.
    Giờ gọi `GemI18n.refresh()` (dịch lại, không lưu).
  - Thanh mục lục điện thoại ở `san-pham.html` dính ở 72px trong khi header cao ~110px (dải
    Season 02 đã chuyển xuống dưới nav): chip bị header che. `js/main.js` đo header vào
    `--header-h`; mục lục, mục lục bên (máy tính) và `scroll-margin-top` của các mục dùng biến này
    (thêm `#kit-mua`, `#hang-ky-gui` vốn thiếu).
  - Menu điện thoại nằm trong header dính nên cuộn trang không tới được cuối menu (hàng "Nhắn cho
    Gem" khuất trên máy 640px): `main.js` giới hạn menu bằng chiều cao màn hình, menu tự cuộn; giỏ
    hàng nổi ẩn khi menu mở (`html.nav-open`).
  - Link thẳng `?loai=<slug>#dat-mon`: ảnh bìa / ảnh workshop tải xong sau cú nhảy và đẩy khung đặt
    xuống. `scrollToBook()` nhảy lại theo khung mỗi khi một ảnh tải xong, trừ khi khách đã tự cuộn.
  - Studio 2D (điện thoại dọc): viên "View in English" nằm đúng chỗ nút "?" (cùng góc trái, cùng độ
    cao), che mất nút. Trước chỉ gặp ở lượt ghé đầu; sau khi sửa lỗi lưu "vi" thì viên này hiện tới
    khi khách bấm, nên giờ nó nằm bên phải "?" và dưới 480px chỉ còn nút (`css/studio.css`).
  - `tools/check-studio.py workshop` kiểm theo cách mới: thẻ nào cũng có "Đặt lịch", không còn
    "Chưa có lịch", dòng buổi gần nhất chỉ ở loại có buổi, khung đặt có nút kênh (Zalo trước).
- **Giá workshop Kinusaiga theo cỡ tranh** (Anna 17/11/2026): nhỏ 59.000đ · vừa 99.000đ · to
  199.000đ. Database (đã chạy): `price = 59000`, `price_from = true` → thẻ ghi "Từ 59.000đ"; dòng
  giá theo cỡ là dòng đầu của "Cần biết trước" (`note_vi` / `note_en`). Đổi giá thì sửa cả hai chỗ
  trong admin → Đặt lịch → loại workshop.
  **18/11:** đổi tên thành "Làm tranh nhét vải Kinusaiga tái chế" (EN "Recycled Kinusaiga: no-sew
  fabric pictures"), ba mức theo mẫu tranh: 60.000đ (nhỏ hơn, đơn giản hơn, không khung bọc viền) ·
  99.000đ (không khung bọc viền) · 199.000đ (khung bọc viền vải / quần bò cũ như Kit DIY Kinusaiga,
  làm tại Gem). `supabase/migrations/20261118b_workshop_kinusaiga_3_muc.sql` (chỉ dữ liệu, chạy lúc
  nào cũng được); slug `kinusaiga` giữ nguyên.
- **Còn mở:** `?lang=en` trên link (Anna: chưa).

### Trang chủ: Studio 2D ngay dưới hero, có video xem trước (18/11/2026)

Anna 18/11: đưa Studio 2D lên đầu trang chủ, chọn **ngay dưới hero** (không thay hero). Thêm
video kiểu "preview game". Thứ tự mới: Hero → **Studio 2D** → Season 02 → Workshop → Ba điều →
Sản phẩm → Bản tin.

- **Video quay từ studio thật**, tự động, bằng `python3 tools/studio-trailer.py` (Chrome
  screencast; ngón tay vẽ trên màn hình bản điện thoại, con trỏ chuột bản máy tính). Không lời
  riêng, không tiếng (video tự chạy phải tắt tiếng). Ngoài phố rác rơi → nhặt
  (thẻ thông điệp) → Phân loại rác (màn 2, kéo túi bóng vào bao Nilon mềm) → vào cửa (lời chào) → Góc
  thử đồ (thử rồi "Đeo thử" túi Denim, nhân vật đeo luôn trong studio) → kệ nến ngay cạnh: Nến thơm
  hũ 120g (Tiny's Herbal), chọn một mùi (ảnh đổi theo hũ), "Thêm vào giỏ", nhân vật đẩy xe có món →
  Bàn thiết kế (Túi Origami, chọn tâm trạng, kéo một mảnh vải, May xong, thẻ chia sẻ, "Đặt Gem may")
  → đi dọc studio tới Quầy thu ngân → giỏ: nến + túi tự thiết kế, tổng tiền, "Đặt hàng" (**không bấm**: video
  không gửi đơn nào) → thẻ kết (Udon vẫy tay, logo, `gemchamsac.com/studio`). Khoảng 38 giây; đoạn
  đi bộ tua nhanh 1,2–2,4 lần.
  Anna 18/11 sau bản đầu: bỏ đàn tranh; thêm cho vào giỏ, "Đặt Gem may" và quầy thu ngân; Bàn thiết
  kế làm Túi Origami thay cho gối (bắt mắt hơn); Phân loại rác mở bằng túi nilon, không phải xương cá
  (công cụ giữ `Math.random` = 0 lúc mở màn: lượt chia thành phép xoay, món đầu là món nilon mềm đầu tiên
  trong `ITEMS`); món nào
  vào giỏ cũng phải **chốt được giá** (bản thử với Gối Chắp Sắc giá khoảng thì giỏ chỉ ghi "từ
  120.000đ"). Công cụ tự chọn nến nếu còn hàng (không thì món khác có lựa chọn và một giá đang ở trên
  màn hình), và dừng nếu thiết kế ở Bàn thiết kế ra giá "từ…" / phải báo giá.
- **Hai khổ × hai ngôn ngữ** (Anna: điện thoại giữ dọc, máy tính ngang cho giống màn hình khách
  sẽ thấy thật): `video/studio-2d-{doc,ngang}-{vi,en}.mp4` (720×1280 / 1280×720) + khung đầu
  `images/studio/studio-2d-*.webp`. Chữ trong studio theo ngôn ngữ nên mỗi ngôn ngữ một bản. Khách
  chỉ tải một bản: ~2 MB (dọc), ~1,5 MB (ngang). Nén CRF 31 + `tune animation`: so với CRF 28
  không thấy khác trên tranh màu nước mà nhẹ hơn ~35%.
- **Bản cho mạng xã hội** (1080×1920 / 1920×1080) nằm ở `tools/out/` (không commit, đã có trong
  `.gitignore`), đưa lên Drive.
- **`js/studio-teaser.js`:** tải khi khối còn cách màn hình 300px, chạy (tắt tiếng, lặp) khi thấy
  ≥ 1/3, dừng khi cuộn qua. Đang chạy: nút tạm dừng nhỏ ở góc (hình tự chuyển động quá 5 giây phải
  dừng được). Khách chọn giảm chuyển động hoặc bật tiết kiệm dữ liệu: chỉ hiện khung đầu + nút phát,
  không tải video. Đổi ngôn ngữ hoặc xoay máy qua mốc 800px thì đổi bản. Video nằm trong link
  `studio.html` (như ảnh cũ).
  **Nút phát to giữa khung** (Anna 18/11: nút ở góc quá bé, tìm mãi mới thấy): mỗi khi video đứng
  yên — giảm chuyển động, tiết kiệm dữ liệu, iPhone ở chế độ nguồn điện thấp (Safari tự chặn video
  tự chạy), hoặc khách bấm dừng — nút thành hình tròn 88px (điện thoại) / 104px (máy tính), màu nút
  chính (`--sage-deep`, viền kem). Bấm phát thì video chạy ngay, kể cả khi khung chưa hiện đủ 1/3.
  `check-studio.py homevideo` kiểm nút ≥ 80px và nằm giữa.
- **Bố cục:** điện thoại = tiêu đề → video dọc (rộng tối đa 340px, giữa thẻ) → dòng "mô phỏng
  studio thật" (giờ là chú thích dưới video) → mô tả + nút. Máy tính = tiêu đề | mô tả + nút một
  hàng, video ngang rộng hết thẻ (1008px ở 1440) để chữ trong studio đọc được.
- **Chạy lại video khi** tranh mới, bố cục phát hành ở Lắp studio, kệ / món đeo thử đổi. Mỗi lần
  chạy hơi khác (rác, món phân loại, tổ hợp vải là ngẫu nhiên): **xem lại cả bốn video trước khi
  commit**. Bước nào không làm được (nút bị che, thiếu món) thì công cụ dừng và lưu ảnh màn hình
  lỗi vào `tools/out/`.
- **Lúc vào cửa**, studio hiện tường ngay khi ảnh tường tải xong (`goScene` chỉ chờ `.st-bg`), kệ,
  giá treo, sofa hiện dần theo từng ảnh — trên video trông như đồ "nhảy ra". Công cụ quay đi một
  vòng trong studio ở tab khác trước (cho tranh vào bộ nhớ đệm) và giữ phòng ẩn tới khi tranh trong
  khung nhìn tải + giải mã xong rồi mới cho hiện dần. Chỉ ở video; studio thật vẫn như cũ (khách
  mạng chậm vẫn thấy đồ hiện dần) — muốn sửa thì `goScene` chờ các ảnh trong khung nhìn, có giới
  hạn thời gian.
- `tools/studio-preview.py` giờ chỉ chụp `og-studio.jpg`; ảnh tĩnh `xem-truoc-mat-tien.webp` đã bỏ.
- **Lỗi phát hiện khi quay:** bản tiếng Anh ghi "You've picked up 1 bits of litter" — thêm
  `rr.count1` cho trường hợp 1 món (`js/racroi.js`). Tên khu owner gõ ở Lắp studio có thể lưu dạng
  Unicode tách dấu (NFD, vd "Góc Phân Loại"): hiển thị bình thường, nhưng so chữ phải
  `normalize('NFC')` trước (công cụ quay đã làm).

---

## 14. Còn phải chốt

### Chặn Sprint 1–2

- [ ] **Đồng ý gộp nav “Về Gem”?** (§11)
- [ ] **Nội dung + ảnh** cho 2–3 bài Bản tin đầu (BUV, UN Youth Day)

### Chặn Sprint 3

- [x] **Ai là `owner`** — ba email, xem §13b ✓
- [x] **Email chính thức của shop** — `gemchamsac@gmail.com` ✓
- [x] Tạo tài khoản trong Supabase Authentication — đã tạo
      `gemchamsac@gmail.com` và một email cá nhân của chủ shop, cả hai đã có vai `owner` ✓
- [ ] Tài khoản thứ ba (email cá nhân, không ghi trong repo) — **chưa tạo**

### Chặn Sprint 4–5

- [x] Giá 11/16 sản phẩm — từ catalog ✓
- [ ] Giá 5 món còn lại (bìa sổ, dây đeo cổ tay, thảm, gốm, set quà) — không
      chặn, để “Liên hệ” cũng chạy được
- [x] Số tài khoản ngân hàng + tên chủ tài khoản — Techcombank 9607060038 ✓
- [ ] Có đặt ngưỡng bắt buộc chuyển khoản thay COD không, và bao nhiêu
- [ ] Dùng đối tác giao hàng nào cho COD (GHTK / GHN / Viettel Post / J&T)

### Không chặn, điền sau được

- [ ] Ba giờ cố định mỗi tuần — giữ đề xuất hay đổi
- [ ] Các loại workshop, thời lượng, giá
- [ ] Ảnh cho trang Câu chuyện (U6) và hero trang chủ (U1)

### Việc ngoài web

- [ ] **Máy POS** — chưa làm: 14/11/2026 studio không nhận thẻ (web đã ghi rõ). Mở máy thì sửa chữ “không nhận thẻ” ở `ws.book_s3`, `ws.page_book_p`, `ws.done_p`, `visit.pay_value`, `basket.pay_cod_pick_p`, `policy.pay_4`
- [ ] Có đăng lên Klook / Airbnb Experiences không
- [ ] Tranh vẽ 16 sprite sản phẩm (không chặn gì — hình tạm vẫn chạy)

---

## 15. Không làm

Ghi ra để khỏi bàn lại:

- **Cổng thẻ quốc tế trên web** — hoãn (§4). Studio cũng chưa nhận thẻ (14/11/2026):
  khách nước ngoài trả tiền mặt tại studio.
- **Casso / SePay đối soát chuyển khoản tự động** — Anna kiểm tra tay trước (§4)
- Email xác nhận & nhắc lịch **tự động** — Zalo tay trước (D13)
- Khách tự huỷ đặt lịch trên web — nhắn Zalo là đủ ở lượng này
- Danh sách chờ khi buổi đủ chỗ
- Tự động trừ tồn kho sản phẩm (D7)
- Tài khoản cho **khách** (chỉ có tài khoản nhân sự)
- Tự động sinh buổi học theo tuần (Anna đăng tay ~2 phút/tháng)
- Generator render bài Bản tin thành HTML tĩnh (§9)
- Đổi host sang Vercel / Netlify — **không cần** (§3.3)
- Framework, build step, Tailwind, React — vẫn KHÔNG (`CLAUDE.md`)

---

## 16. Cần cập nhật `CLAUDE.md`

Sau khi các sprint xong, những chỗ này trong `CLAUDE.md` đã lỗi thời:

- “KHÔNG hiện giá sản phẩm trên web” → đã đảo (D3)
- “KHÔNG có e-commerce, KHÔNG có cart” → đã có giỏ hàng
- “5 trang chính + `season-02.html`” → thêm `workshop.html`, `ban-tin.html`, `admin.html`
- Thêm Supabase vào phần Architecture & Tech
- Cập nhật lại phần “Active tasks”

## Tạm dừng dịch vụ làm mới đồ cũ (15/12/2026)

Anna tạm dừng nhận sửa / làm mới quần áo cũ của khách theo yêu cầu, nên web bỏ mọi chỗ mời khách mang đồ đến:
câu giới thiệu trang chủ (`home.hero_desc`), bước 05 "Sửa chữa & Bảo dưỡng" ở `mo-hinh.html` (còn 5 bước),
thẻ "Upcycle Station" (đổi thành Góc "Cũ người mới ta", chỉ giữ phần quần áo 2hand), dòng Upcycle Station ở
`season-02.html`, thẻ "Dịch vụ làm mới ký ức" ở `san-pham.html`, chữ "vải áo dài cũ" ở Bàn thiết kế, và dòng
"dịch vụ làm mới ký ức" trong `chinh-sach.html`. File `supabase/migrations/20261026_lam_moi.sql` (chưa từng
chạy) đã xoá. Gem vẫn là không gian tái chế sáng tạo: nhãn "upcycled" trên sản phẩm và việc Gem tự tân trang
vật liệu / quần áo 2hand giữ nguyên. Mở lại dịch vụ thì lấy lại các chỗ trên từ lịch sử git.

## Giá sale (23/12/2026)

Anna: kit Kinusaiga Giáng Sinh sale còn 250.000đ, sau này nhập giá sale trong admin.

- Cột `products.sale_price` (`supabase/migrations/20261223_gia_sale.sql`). Trống = không sale.
- Chỉ áp cho món một giá (`price_max` trống) và khi thấp hơn `price`. `js/basket.js` và `create_order()` theo cùng luật.
- Web gạch giá gốc (`.gb-was`), hiện giá sale ở thẻ, bảng chi tiết và Studio 2D; giỏ và đơn tính theo giá sale.
- Admin → Sản phẩm: ô "Sale" ở danh sách và "Giá sale" trong Sửa. Hết sale thì xoá trống. Không có hẹn ngày hết.
- 5 poster mẫu Giáng Sinh vẫn in giá gốc 280.000đ.
- Đơn giao tận nơi từ 250.000đ vẫn chuyển khoản trước (một kit sale 250.000đ cũng vậy).

## Gói quà khi đặt hàng (23/12/2026)

Anna: thêm chọn gói quà ở bước đặt hàng, giấy gói quà 20.000đ, vải 50.000đ.

- Một lựa chọn cho cả đơn, mặc định "Không gói quà" (`js/basket.js`, `WRAPS`).
- Là 2 món `goi-qua-giay`, `goi-qua-vai` trong `products` (`supabase/migrations/20261223b_goi_qua.sql`).
  Sửa giá hoặc ẩn trong admin → Sản phẩm → Gói quà.
- Phí nằm trong tiền hàng: có trong tổng, mã QR, đơn admin, tin xác nhận, mail báo đơn;
  tính cả vào ngưỡng 250.000đ phải chuyển khoản trước.

## Ghi chú đơn hàng (23/12/2026)

Anna: thêm chỗ ghi chú thông tin thêm cho đơn trong admin.

- Admin → Đơn hàng → "Thêm ghi chú" trên từng đơn. Cột `orders.staff_note`, chỉ nhân sự đọc / ghi
  (`supabase/migrations/20261223c_ghi_chu_don.sql`).
- Ghi chú không đổi số tiền. Cộng thêm tiền thì nhập "Giá chốt" ở "Số tiền khác".

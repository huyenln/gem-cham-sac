// Gem Chạm Sắc — giỏ hàng tương tác
//
// A floating basket in the corner. Clicking "thêm vào giỏ" on a product sends a
// hand-drawn sprite of that product flying into the basket, where it stacks up
// visibly. Opening the basket shows the items, quantities and a subtotal, then
// either sends the order to the shop email or hands it over to Zalo/Messenger.
//
// Self-contained: builds its own DOM, so a page only needs
//   <script src="js/basket.js" defer></script>
// plus data-sku="<id>" and an empty <div class="gb-slot"></div> inside each
// .product-card. Styles live in css/style.css under "GIỎ HÀNG".
//
// No backend yet — orders go out by email. Sprint 4 swaps that for Supabase.
// State lives in localStorage['gem-basket'].

(function () {
  'use strict';

  /* ======================================================================
     CONFIG — Anna: đây là phần cần sửa
     ====================================================================== */
  var CONFIG = {
    // Email chính thức của shop — đơn hàng gửi về đây.
    shopEmail: 'gemchamsac@gmail.com',

    zaloPhone: '84824964996',        // zalo.me/<số> — bỏ dấu +, giữ mã 84
    messengerHandle: 'gemchamsac',   // m.me/<handle>
    instagramHandle: 'gemchamsac_studio',   // ig.me/m/<handle> mở thẳng khung nhắn tin

    // Món làm riêng theo đơn (ngoài món có mã thiết kế từ Bàn thiết kế): khách
    // không chọn cách trả lúc đặt — Gem nhắn chốt giá, khách trả trước 30%.
    madeToOrder: ['kit-kinusaiga-theo-yeu-cau'],

    // Để trống = đơn hàng mở sẵn trong app email của khách (mailto), không cần
    // đăng ký gì. Muốn đơn tự chạy về hộp thư mà khách không phải bấm Gửi thì
    // điền endpoint của FormSubmit ('https://formsubmit.co/<email>') hoặc
    // Formspree ('https://formspree.io/f/<id>') vào đây.
    orderEndpoint: '',

    maxSpritesInBasket: 6            // hơn số này thì hiện "+N"
  };

  /* ======================================================================
     CATALOG

     `price: null` = chưa chốt giá → web hiện "Liên hệ".
     Điền giá thật vào cột `price` (đơn vị: đồng, không dấu chấm, ví dụ 150000)
     là con số hiện lên ngay, không phải sửa gì khác.

     KHÔNG điền số phỏng đoán vào đây. Giá đã đăng là một lời hứa — sai giá thì
     hoặc phải chịu, hoặc làm khách thất vọng ngay tại cửa hàng.

     `name`/`desc` trỏ sang key i18n có sẵn trong js/i18n.js nên tên sản phẩm
     tự động đúng theo ngôn ngữ đang chọn.
     Quần áo 2hand cố tình để ngoài — mỗi món là một cái riêng, cần dữ liệu
     từng món trước khi cho vào giỏ được.

     Sprint 4: bảng này chuyển vào Supabase, em gái sửa giá trong trang quản trị.
     ====================================================================== */
  var CATALOG = [
    { sku: 'origami',   name: 'products.origami_h',    desc: 'products.origami_p',    price: 66000, sprite: 'pouch' },
    { sku: 'oxford',    name: 'products.oxford_h',     desc: 'products.oxford_p',     price: 120000, sprite: 'shirt' },
    { sku: 'denim',     name: 'products.denim_h',      desc: 'products.denim_p',      price: 120000, priceMax: 200000, sprite: 'denim' },
    { sku: 'bloom',     name: 'products.bloom_h',      desc: 'products.bloom_p',      price: 20000, priceMax: 45000, sprite: 'bloom' },
    { sku: 'tuibut',    name: 'products.tuibut_h',     desc: 'products.tuibut_p',     price: 35000, sprite: 'pencase' },
    { sku: 'bookmark',  name: 'products.bookmark_h',   desc: 'products.bookmark_p',   price: 20000, sprite: 'bookmark' },
    { sku: 'biaso',     name: 'products.biaso_h',      desc: 'products.biaso_p',      price: null, sprite: 'journal' },   // chưa có trong catalog
    { sku: 'daydeo',    name: 'products.daydeo_h',     desc: 'products.daydeo_p',     price: null, sprite: 'strap' },   // chưa có trong catalog
    { sku: 'scrunchie', name: 'products.scrunchie_h',  desc: 'products.scrunchie_p',  price: 15000, sprite: 'scrunchie' },
    { sku: 'lotcoc',    name: 'products.lotcoc_h',     desc: 'products.lotcoc_p',     price: 25000, sprite: 'coaster' },
    { sku: 'goi',       name: 'products.goi_h',        desc: 'products.goi_p',        price: 120000, priceMax: 300000, sprite: 'pillow' },
    { sku: 'tham',      name: 'products.tham_h',       desc: 'products.tham_p',       price: null, sprite: 'rug' },   // hàng đặt theo yêu cầu
    { sku: 'so-kraft',  name: 'products.pv1_h',        desc: 'products.pv1_p',        price: 80000, priceMax: 200000, sprite: 'spiral' },
    { sku: 'so-khau',   name: 'products.sokhau_h',     desc: 'products.sokhau_p',     price: 100000, sprite: 'stitched' },
    { sku: 'gom',       name: 'products.cgom_h',       desc: 'products.cgom_p',       price: null, sprite: 'ceramic' },   // chưa có trong catalog
    { sku: 'set-qua',   name: 'products.setqua_h',     desc: 'products.setqua_p',     price: null, sprite: 'gift' },   // chưa có trong catalog
  ];

  /* ======================================================================
     SPRITES — placeholder line art, marker style, 48×48, dùng currentColor.
     Đây là bản tạm để test tương tác. Thay bằng tranh vẽ tay của em gái Anna:
     giữ nguyên key, thay nội dung <svg> (hoặc trả về <img src="...">).
     ====================================================================== */
  function svg(inner) {
    return '<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" ' +
      'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" ' +
      'aria-hidden="true" focusable="false">' + inner + '</svg>';
  }

  var SPRITES = {
    // Origami Pouch — ví lục giác
    pouch: svg('<path d="M24 8 38 16v16L24 40 10 32V16z"/><path d="M11 17h26"/><circle cx="24" cy="25" r="2.6"/>'),
    // Oxford Shirt — túi áo sơ mi
    shirt: svg('<path d="M17 10l7 4 7-4 6 4-2 6-2.5-1.2V38H15.5V18.8L13 20l-2-6z"/><path d="M21 10.5l3 5 3-5"/>'),
    // Reimagine the Denim
    denim: svg('<path d="M13 15h22l2.5 23h-27z"/><path d="M18 15a6 6 0 0 1 12 0"/><path d="M19 22h10l-1 7h-8z"/>'),
    // Bloom Charm — móc khóa hoa
    bloom: svg('<circle cx="24" cy="10" r="3.6"/><path d="M24 13.6v3.2"/>' +
      '<circle cx="24" cy="20.5" r="4"/><circle cx="30.2" cy="25" r="4"/>' +
      '<circle cx="27.8" cy="32.3" r="4"/><circle cx="20.2" cy="32.3" r="4"/>' +
      '<circle cx="17.8" cy="25" r="4"/><circle cx="24" cy="27" r="3"/>'),
    // Túi bút kẹp sổ
    pencase: svg('<rect x="10" y="17" width="28" height="18" rx="4"/><path d="M10 23h28"/>' +
      '<path d="M31 11v10"/><path d="M29 13.5h4"/>'),
    // Bookmark
    bookmark: svg('<path d="M15 9h18v31l-9-7.5L15 40z"/><path d="M20 17h8"/><path d="M20 23h8"/>' +
      '<path d="M24 9V5"/>'),
    // Bìa sổ vải ghép
    journal: svg('<path d="M12 9h24v30H12z"/><path d="M17.5 9v30"/>' +
      '<rect x="22" y="17" width="9" height="9"/><path d="M22 30h9"/>'),
    // Dây đeo cổ tay
    strap: svg('<circle cx="24" cy="13" r="3.6"/><ellipse cx="24" cy="28" rx="11" ry="8"/>' +
      '<path d="M13.6 24.6c6.4 4 14.4 4 20.8 0"/><path d="M24 16.6v3.5"/>'),
    // Dây buộc tóc — scrunchie
    scrunchie: svg('<circle cx="24" cy="24" r="13"/><circle cx="24" cy="24" r="6"/>' +
      '<path d="M24 11v7"/><path d="M35.3 17.5l-6 3.5"/><path d="M35.3 30.5l-6-3.5"/>' +
      '<path d="M24 37v-7"/><path d="M12.7 30.5l6-3.5"/><path d="M12.7 17.5l6 3.5"/>'),
    // Lót Cốc
    coaster: svg('<circle cx="24" cy="24" r="14"/><circle cx="24" cy="24" r="8.5"/>' +
      '<path d="M24 15.5v17"/><path d="M15.5 24h17"/>'),
    // Gối Chắp Sắc
    pillow: svg('<rect x="9" y="12" width="30" height="24" rx="5"/><path d="M24 12v24"/>' +
      '<path d="M9 24h30"/><circle cx="16" cy="18" r="1.4"/><circle cx="32" cy="30" r="1.4"/>'),
    // Thảm Chắp Sắc
    rug: svg('<rect x="11" y="16" width="26" height="17" rx="2"/><path d="M19.5 16v17"/>' +
      '<path d="M28.5 16v17"/><path d="M11 24.5h26"/>' +
      '<path d="M11 13.5v2.5M17 13.5v2.5M24 13.5v2.5M31 13.5v2.5M37 13.5v2.5"/>' +
      '<path d="M11 33v2.5M17 33v2.5M24 33v2.5M31 33v2.5M37 33v2.5"/>'),
    // Sổ kraft spiral
    spiral: svg('<path d="M17 10h19v28H17z"/><path d="M12 14h7M12 20h7M12 26h7M12 32h7"/>'),
    // Sổ khâu tay tái chế
    stitched: svg('<path d="M13 10h22v28H13z"/><path d="M18 12.5v3M18 19v3M18 25.5v3M18 32v3"/>' +
      '<path d="M24 19h7"/><path d="M24 25h7"/>'),
    // Gốm sứ Nhật
    ceramic: svg('<path d="M9 21h20a10 10 0 0 1-20 0z"/><path d="M9 21h20"/>' +
      '<path d="M33 18h8v7a4 4 0 0 1-8 0z"/><path d="M41 19.5a2.6 2.6 0 0 1 0 5"/>'),
    // Set quà tặng
    gift: svg('<rect x="10" y="21" width="28" height="17" rx="2"/>' +
      '<rect x="8" y="15.5" width="32" height="6" rx="1.5"/><path d="M24 15.5V38"/>' +
      '<path d="M24 15.5c-3.2-5-9.4-4-7.2 0"/><path d="M24 15.5c3.2-5 9.4-4 7.2 0"/>')
  };

  // The basket itself, split so items can sit between the back and the front rim
  var BASKET_BACK = '<svg viewBox="0 0 64 56" fill="none" stroke="currentColor" ' +
    'stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
    '<path d="M20 20a12 12 0 0 1 24 0" stroke-width="2.2"/>' +
    '<path d="M8 22h48l-5 27a4 4 0 0 1-4 3H17a4 4 0 0 1-4-3z" fill="var(--gb-basket-fill)"/>' +
    '</svg>';

  var BASKET_FRONT = '<svg viewBox="0 0 64 56" fill="none" stroke="currentColor" ' +
    'stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
    '<path d="M11 32h42M12.5 41h39" stroke-width="1.6" opacity=".4"/>' +
    '<path d="M22 23v28M32 23v29M42 23v28" stroke-width="1.6" opacity=".3"/>' +
    '<rect x="6" y="17" width="52" height="7" rx="3.5" fill="var(--gb-rim-fill)"/>' +
    '</svg>';

  /* ======================================================================
     STRINGS — merged into the shared i18n dictionary
     ====================================================================== */
  var STRINGS = {
    /* prototype page chrome */
    'title.basket':          { vi: `Giỏ hàng (thử nghiệm) · Gem Chạm Sắc`, en: `Basket (prototype) · Gem Chạm Sắc` },
    'basketpage.eyebrow':    { vi: `Thử nghiệm`, en: `Prototype` },
    'basketpage.hero_title': { vi: `Chọn đồ, gom vào giỏ.`, en: `Pick what you love, gather it in the basket.` },
    'basketpage.hero_sub':   { vi: `Bấm <em>Thêm vào giỏ</em> — món đồ sẽ bay vào chiếc giỏ ở góc phải. Mở giỏ ra để xem mình đã chọn những gì, rồi đặt hàng hoặc nhắn cho chúng mình qua Zalo, Messenger, email.`, en: `Tap <em>Add to basket</em> — the piece flies into the little basket in the corner. Open it to see what you've gathered, then place an order or message us on Zalo, Messenger or email.` },

    'basket.title':         { vi: `Giỏ của bạn`, en: `Your basket` },
    'basket.open_aria':     { vi: `Mở giỏ hàng`, en: `Open basket` },
    'basket.close_aria':    { vi: `Đóng giỏ hàng`, en: `Close basket` },
    'basket.add':           { vi: `Thêm vào giỏ`, en: `Add to basket` },
    'basket.added':         { vi: `Đã thêm`, en: `Added` },
    'basket.empty_h':       { vi: `Giỏ còn trống.`, en: `Your basket is empty.` },
    'basket.empty_p':       { vi: `Chọn vài món bạn thương, chúng mình gói lại cho bạn.`, en: `Pick a few pieces you love — we'll wrap them up for you.` },
    'basket.remove_aria':   { vi: `Bỏ khỏi giỏ`, en: `Remove from basket` },
    'basket.minus_aria':    { vi: `Giảm một`, en: `Decrease by one` },
    'basket.plus_aria':     { vi: `Thêm một`, en: `Increase by one` },
    'basket.price_tbd':     { vi: `Liên hệ`, en: `Ask us` },
    'basket.price_quote':   { vi: `Báo giá sau`, en: `Quoted later` },
    'basket.design_gone':   { vi: `Một thiết kế trong giỏ không còn đọc được. Bạn mở lại Bàn thiết kế giúp chúng mình nhé.`, en: `One design in the basket can no longer be read. Please open it again at the design table.` },
    'basket.from':          { vi: `từ`, en: `from` },
    'basket.has_range':     { vi: `Vài món có giá theo khoảng (tuỳ mẫu vải, tuỳ cỡ nơ…) — chúng mình báo giá đúng khi nhắn lại nhé.`, en: `Some pieces have a price range (it depends on the fabric, or the size of the bow…) — we'll confirm the exact price when we reply.` },
    'basket.all_unpriced':  { vi: `Chúng mình sẽ báo giá cho bạn khi nhắn lại nhé.`, en: `We'll quote you when we reply.` },
    'basket.some_unpriced': { vi: `Vài món chưa có giá trên web — chúng mình báo bạn khi nhắn lại nhé.`, en: `Some pieces aren't priced online yet — we'll let you know when we reply.` },
    'basket.subtotal':      { vi: `Tổng`, en: `Subtotal` },
    'basket.ship_note':     { vi: `Chưa gồm phí giao hàng — chúng mình báo bạn sau khi biết địa chỉ.`, en: `Shipping not included — we'll let you know once we have your address.` },
    'basket.order_btn':     { vi: `Đặt hàng`, en: `Place order` },
    'basket.chat_btn':      { vi: `Hỏi thêm qua chat`, en: `Ask us on chat` },
    'basket.back':          { vi: `Quay lại giỏ`, en: `Back to basket` },
    'basket.clear':         { vi: `Xoá hết`, en: `Clear all` },

    'basket.form_h':        { vi: `Để chúng mình gói và gửi cho bạn`, en: `So we can wrap it and send it to you` },
    'basket.f_name':        { vi: `Tên của bạn`, en: `Your name` },
    'basket.f_phone':       { vi: `Số điện thoại`, en: `Phone number` },
    'basket.f_addr':        { vi: `Địa chỉ nhận hàng`, en: `Delivery address` },
    'basket.f_note':        { vi: `Ghi chú (không bắt buộc)`, en: `Note (optional)` },
    'basket.f_note_ph':     { vi: `Màu bạn thích, gói quà, ngày cần nhận…`, en: `Colours you like, gift wrap, when you need it…` },
    // How the order reaches the customer (Anna 18/11/2026): two plain choices at the top of the form
    'basket.recv_h':        { vi: `Cách nhận hàng`, en: `How you'll get it` },
    // Hai lựa chọn nhận hàng, câu chữ Anna chốt 16/12/2026
    'basket.recv_ship':     { vi: `Giao tận nơi · Phí ship tùy địa chỉ`, en: `Delivery · Shipping fee depends on your address` },
    'basket.recv_ship_p':   { vi: `Gem giao qua app xe công nghệ (Grab, Xanh SM). Cách giao và phí ship, Gem sẽ nhắn bạn qua Zalo để thống nhất. Bạn đồng ý rồi Gem mới gửi hàng.`, en: `Gem delivers through a ride-hailing app (Grab, Xanh SM). Gem will message you on Zalo to agree the delivery method and shipping fee. Gem only sends your order once you agree.` },
    'basket.recv_pick':     { vi: `Nhận tại studio · Miễn phí`, en: `Collect at the studio · Free` },
    'basket.recv_pick_p':   { vi: `Ghé Gem ở tầng 3, 114 Lê Gia Đỉnh, từ 9:00 đến 19:00. Gem giữ hàng và nhắn hẹn ngày với bạn.`, en: `Visit Gem on the 3rd floor, 114 Lê Gia Đỉnh, from 9:00 to 19:00. Gem holds your order and messages you to arrange a day.` },
    'basket.fabric_note':   { vi: `Sản phẩm làm từ vải vụn nên họa tiết có thể khác ảnh. Muốn xem vải thật trước, bạn ghi vào ghi chú, Gem gửi ảnh qua Zalo khi xác nhận đơn.`, en: `Our pieces are made from scrap fabric, so the pattern may differ from the photos. To see the real fabric first, say so in the note and Gem will send you photos on Zalo when confirming your order.` },
    'basket.send':          { vi: `Gửi đơn cho Gem`, en: `Send order to Gem` },
    'basket.sending':       { vi: `Đang gửi...`, en: `Sending...` },
    'basket.err_name':      { vi: `Bạn cho chúng mình xin tên nhé.`, en: `Please tell us your name.` },
    'basket.err_phone':     { vi: `Số điện thoại chưa đúng. Bạn xem lại giúp chúng mình nhé.`, en: `That phone number doesn't look right. Please check it.` },
    'basket.err_addr':      { vi: `Vui lòng điền địa chỉ nhận hàng, hoặc chọn “Nhận tại studio”.`, en: `Please enter a delivery address, or choose to collect at the studio.` },

    'basket.chat_h':        { vi: `Bạn muốn nhắn qua đâu?`, en: `Where would you like to message us?` },
    'basket.chat_p':        { vi: `Chúng mình đã copy nội dung giỏ hàng — bạn chỉ cần dán vào cửa sổ chat là xong.`, en: `We've copied your basket — just paste it into the chat window.` },
    'basket.chat_email':    { vi: `Email`, en: `Email` },
    'basket.copied_all':    { vi: `Đã copy nội dung giỏ hàng.`, en: `Basket contents copied.` },   // own key: 'basket.copied' is the copy buttons' "Đã chép"

    'basket.done_h':        { vi: `Chúng mình nhận được rồi.`, en: `We've got it.` },
    'basket.custom':        { vi: `Thiết kế riêng`, en: `Your own design` },
    'basket.custom_view':   { vi: `xem`, en: `view` },
    'basket.custom_pay':    { vi: `Đơn có sản phẩm làm theo yêu cầu: Gem sẽ liên hệ qua Zalo để bạn duyệt mẫu vải (hoặc chốt giá với kit theo yêu cầu). Sau khi duyệt, bạn trả trước 30% để Gem bắt đầu thực hiện; phần còn lại thanh toán khi nhận hàng.`, en: `Your order includes a made-to-order piece: Gem will contact you to approve the fabrics (or agree the price of a custom kit). Once approved, you pay 30% in advance and Gem begins the work; the balance is paid on receipt.` },
    'basket.done_custom_p': { vi: `Gem sẽ liên hệ qua Zalo để bạn duyệt mẫu vải hoặc chốt giá trước khi thực hiện. Sau khi duyệt, bạn trả trước 30%; phần còn lại thanh toán khi nhận hàng. Cảm ơn bạn đã đặt sản phẩm làm theo yêu cầu.`, en: `Gem will contact you to approve the fabrics or agree the price before the work begins. Once approved, you pay 30% in advance; the balance is paid on receipt. Thank you for your made-to-order request.` },
    'basket.done_p':        { vi: `Trong hôm nay, Gem sẽ liên hệ qua Zalo để xác nhận đơn hàng và phí giao. Cảm ơn bạn đã chọn đồ của chúng mình.`, en: `Gem will contact you today to confirm your order and the shipping fee. Thank you for choosing our pieces.` },
    'basket.done_pick_p':   { vi: `Gem đã giữ hàng cho bạn và sẽ liên hệ qua Zalo trong hôm nay để hẹn ngày nhận. Cảm ơn bạn đã chọn đồ của chúng mình.`, en: `Gem is holding your order and will contact you today to arrange a collection day. Thank you for choosing our pieces.` },
    'basket.code_label':    { vi: `MÃ ĐƠN`, en: `ORDER CODE` },
    'basket.out_of_stock':  { vi: `Tạm hết hàng`, en: `Out of stock` },
    // {x}: what is chosen, from the product ("mùi hương", "cỡ")
    'basket.choose':        { vi: `Chọn {x}`, en: `Choose {x}` },
    'basket.option_gone':   { vi: `Một lựa chọn trong giỏ (mùi, cỡ…) vừa hết hàng. Bạn xem lại giỏ giúp chúng mình nhé.`, en: `Something you picked (a scent, a size…) has just sold out. Please check your basket.` },

    'basket.pay_h':         { vi: `Cách trả tiền`, en: `How you'll pay` },
    'basket.wrap_h':        { vi: `Gói quà`, en: `Gift wrap` },
    'basket.wrap_none':     { vi: `Không gói quà`, en: `No gift wrap` },
    'basket.pay_cod':       { vi: `Trả khi nhận hàng`, en: `Pay on delivery` },
    'basket.pay_cod_p':     { vi: `Đưa tiền cho người giao.`, en: `Hand the cash to the courier.` },
    'basket.pay_cod_pick_p': { vi: `Trả tại cửa hàng khi bạn đến lấy: tiền mặt hoặc chuyển khoản, không nhận thẻ.`, en: `Pay at the shop when you pick it up: cash or bank transfer, no cards.` },
    'basket.pay_qr':        { vi: `Chuyển khoản QR`, en: `Bank transfer (QR)` },
    'basket.pay_qr_p':      { vi: `Quét mã, số tiền và mã đơn điền sẵn.`, en: `Scan the code — amount and order code are filled in.` },
    'basket.pay_qr_open_p': { vi: `Gem nhắn bạn tổng tiền kèm mã QR sau khi chốt giá.`, en: `Gem will message you the total and a QR code once the price is settled.` },
    'basket.prepay_required': { vi: `Đơn giao tận nơi này cần chuyển khoản trước. Vui lòng chọn “Chuyển khoản QR”, hoặc chọn “Nhận tại studio”.`, en: `This delivery order must be paid by transfer in advance. Please choose “Bank transfer (QR)”, or collect at the studio.` },
    // {x}: the threshold (settings.payment.prepay_threshold), shown when "Trả khi nhận" is locked
    'basket.prepay_note':   { vi: `Đơn giao tận nơi từ {x} cần chuyển khoản trước. Đơn nhận tại studio có thể thanh toán khi đến nhận.`, en: `Delivery orders from {x} are paid by transfer in advance. Orders collected at the studio can be paid on collection.` },
    'basket.copy':          { vi: `Chép`, en: `Copy` },
    'basket.copied':        { vi: `Đã chép`, en: `Copied` },
    'basket.qr_bank':       { vi: `Ngân hàng`, en: `Bank` },
    'basket.qr_acc':        { vi: `Số tài khoản`, en: `Account number` },
    'basket.qr_name':       { vi: `Chủ tài khoản`, en: `Account name` },
    'basket.qr_amount':     { vi: `Số tiền`, en: `Amount` },
    'basket.qr_ref':        { vi: `Nội dung`, en: `Transfer note` },
    'basket.qr_save':       { vi: `Lưu ảnh QR`, en: `Save QR image` },
    'basket.qr_saving':     { vi: `Đang tạo ảnh…`, en: `Making the image…` },
    'basket.qr_save_failed':{ vi: `Chưa lưu được ảnh. Bạn chụp màn hình cũng được nhé.`, en: `Could not save the image — a screenshot works too.` },
    'basket.qr_hint':       { vi: `Đang xem trên chính điện thoại này? Bấm “Lưu ảnh QR” rồi mở app ngân hàng, chọn quét từ ảnh — hoặc bấm “Chép” rồi nhập tay.`, en: `Reading this on the same phone? Tap “Save QR image”, then open your banking app and scan from your photos — or tap “Copy” and type it in.` },
    'basket.done_qr_p':     { vi: `Sau khi xác nhận đã nhận được tiền, Gem sẽ liên hệ qua Zalo để báo phí giao và hẹn ngày giao. Cảm ơn bạn đã chọn đồ của chúng mình.`, en: `Once the payment is confirmed, Gem will contact you about the shipping fee and delivery date. Thank you for choosing our pieces.` },
    'basket.done_qr_pick_p': { vi: `Sau khi xác nhận đã nhận được tiền, Gem sẽ liên hệ qua Zalo để hẹn ngày bạn đến nhận. Cảm ơn bạn đã chọn đồ của chúng mình.`, en: `Once the payment is confirmed, Gem will contact you to arrange a collection day. Thank you for choosing our pieces.` },
    // the receipt (Anna 18/11/2026): one tap copies a line with the order code, then opens the chat
    'basket.bill_h':        { vi: `Gửi ảnh chụp giao dịch cho Gem`, en: `Send Gem your transfer receipt` },
    'basket.bill_p':        { vi: `Sau khi chuyển khoản, bạn chọn một kênh dưới đây. Mã đơn đã được sao chép sẵn; bạn dán vào tin nhắn và gửi kèm ảnh chụp giao dịch.`, en: `After the transfer, choose a channel below. Your order code has been copied; paste it into the message and attach a screenshot of the transaction.` },
    'basket.bill_copied':   { vi: `Đã sao chép mã đơn. Bạn dán vào tin nhắn và gửi kèm ảnh chụp giao dịch.`, en: `Order code copied. Paste it into the message and attach the screenshot.` },
    // {code}, {sum}: the line copied for the chat
    'basket.bill_msg':      { vi: `Đơn {code}: đã chuyển khoản {sum}. Ảnh chụp giao dịch gửi kèm.`, en: `Order {code}: transfer of {sum} completed. Receipt attached.` },
    'basket.done_qr_open_p': { vi: `Đơn có sản phẩm giá theo từng chiếc nên chưa có mã QR. Trong hôm nay, Gem sẽ gửi tổng tiền kèm mã QR qua Zalo; sau khi chuyển khoản, bạn gửi ảnh chụp giao dịch trong cùng cuộc trò chuyện. Cảm ơn bạn đã chọn đồ của chúng mình.`, en: `Some pieces in this order are priced individually, so there is no QR code yet. Gem will send you the total and a QR code today; after the transfer, please send the receipt in the same conversation. Thank you for choosing our pieces.` },
    // over the send button. What the law asks: docs/design.md, "Pháp lý"
    'basket.legal':         { vi: `Gem dùng thông tin này chỉ để xử lý đơn và liên lạc với bạn về đơn. Bấm “Gửi đơn cho Gem” là bạn đồng ý với <a href="chinh-sach.html" target="_blank" rel="noopener">điều kiện mua hàng và cách Gem dùng thông tin của bạn</a>.`, en: `Gem uses these details only to handle your order and to contact you about it. By pressing “Send order to Gem” you agree to <a href="chinh-sach.html" target="_blank" rel="noopener">the terms of purchase and how Gem uses your information</a>.` },
    'basket.done_order':    { vi: `Nội dung đơn`, en: `Your order` },
    'basket.txt_code':      { vi: `Mã đơn`, en: `Order code` },
    'basket.txt_pay':       { vi: `Cách trả tiền`, en: `Payment` },
    'basket.qr_ship':       { vi: `Số tiền trên chưa gồm phí giao hàng. Gem báo phí giao khi nhắn lại cho bạn.`, en: `The amount above does not include shipping. Gem will tell you the shipping fee when we message you.` },
    'basket.order_failed':  { vi: `Chưa gửi được đơn. Bạn nhắn Zalo cho chúng mình nhé.`, en: `We could not send the order. Please message us on Zalo.` },
    'basket.done_mail_p':   { vi: `Chúng mình vừa mở sẵn email cho bạn — bạn bấm Gửi trong app email là đơn về tới Gem nhé.`, en: `We've opened a pre-filled email for you — hit Send in your mail app and the order reaches Gem.` },
    'basket.done_btn':      { vi: `Xem tiếp sản phẩm`, en: `Keep browsing` },

    'basket.order_subject': { vi: `Đơn hàng mới từ website`, en: `New order from the website` },
    'basket.txt_order':     { vi: `ĐƠN HÀNG GEM CHẠM SẮC`, en: `GEM CHẠM SẮC ORDER` },
    'basket.txt_enquiry':   { vi: `Mình muốn hỏi về những món này:`, en: `I'd like to ask about these pieces:` },
    'basket.txt_total':     { vi: `Tổng`, en: `Total` },
    'basket.txt_name':      { vi: `Tên`, en: `Name` },
    'basket.txt_phone':     { vi: `SĐT`, en: `Phone` },
    'basket.txt_addr':      { vi: `Địa chỉ`, en: `Address` },
    'basket.txt_pickup':    { vi: `Nhận tại studio`, en: `Collect at the studio` },
    'basket.txt_prepay':    { vi: `Trả trước 30% sau khi Gem xác nhận`, en: `30% in advance once Gem confirms` },
    'basket.txt_note':      { vi: `Ghi chú`, en: `Note` }
  };

  if (window.GemI18n && window.GemI18n.add) window.GemI18n.add(STRINGS);

  function t(key, fallback) {
    if (window.GemI18n && typeof window.GemI18n.t === 'function') {
      var v = window.GemI18n.t(key);
      if (v != null) return v;
    }
    return fallback != null ? fallback : key;
  }

  /* ======================================================================
     STATE
     ====================================================================== */
  var STORAGE_KEY = 'gem-basket';
  var items = [];   // [{ sku, qty, spec?, opt?, pics? }]  spec = design code from js/patch.js,
                    // opt = key of the scent / size picked (products.options)
  var liveSkus = null;   // skus the database sells, in its order; null until it answers

  // Where this visit came from, when the link says so: studio.html?src=fb in a
  // Facebook post, ?src=qr on a card at the counter. Kept for this tab's
  // visit and written into the order note as [nguồn: …], the one word Gem
  // already reads there. Nothing is counted or sent anywhere else. Only a
  // short lowercase tag gets in: the note is free text.
  try {
    var srcTag = new URLSearchParams(location.search).get('src');
    if (srcTag && /^[a-z0-9-]{1,24}$/.test(srcTag)) sessionStorage.setItem('gem-src', srcTag);
  } catch (e) { /* old browser / private mode */ }
  // Lines read back for products only the database knows (added in admin:
  // consignment, the bags a design is ordered as). Held, not dropped, until
  // it answers; still written back meanwhile so nothing is lost.
  var waiting = [];

  // A custom design is its own line even when the product is the same, and
  // so is each scent / size of one product.
  function keyOf(it) { return it.sku + (it.spec ? '|' + it.spec : '') + (it.opt ? '#' + it.opt : ''); }

  /* ---------- the very piece picked up ----------
     In the Studio one product can hang as several pictures (a green shirt, a
     yellow one). pics keeps the cut-out of each piece taken, one per unit, so
     the basket shows what was picked, not the catalogue photo. Only pictures:
     the order still says sku + qty. Read back from storage, so checked like
     anything else that comes from there — one of our own pictures or nothing
     (the same rule as srcOk in js/studio-layout.js). */
  var PIC_BUCKET = 'https://dxdovvqsfjeizsoprrfn.supabase.co/storage/v1/object/public/gem-media/';
  function okPic(u) {
    if (typeof u !== 'string' || u.length > 400) return false;
    if (/^images\/(studio|products)\/[a-z0-9_\/.-]+\.(webp|png|jpe?g)$/.test(u) && u.indexOf('..') < 0) return true;
    return u.indexOf(PIC_BUCKET) === 0 && /^[A-Za-z0-9%._-]+$/.test(u.slice(PIC_BUCKET.length));
  }
  // Cut-outs the page itself knows (studio.js: the pieces standing in the
  // Studio), for a product whose "Ảnh cắt nền" is still empty in admin.
  var pageCuts = Object.create(null);   // no inherited names: a sku is any text

  function validSpec(spec) {
    return !!(spec && window.GemPatch && window.GemPatch.isComplete(window.GemPatch.parse(spec)));
  }

  // Made to order: a design from the Bàn thiết kế, or a product Gem makes for
  // this order (CONFIG.madeToOrder). Nothing is paid at checkout: Gem messages
  // to approve the fabrics / agree the price, then takes 30% up front.
  function hasCustom() {
    return items.some(function (it) { return !!it.spec || CONFIG.madeToOrder.indexOf(it.sku) >= 0; });
  }

  function bySku(sku) {
    for (var i = 0; i < CATALOG.length; i++) {
      if (CATALOG[i].sku === sku) return CATALOG[i];
    }
    return null;
  }

  /* ---------- tên sản phẩm ----------
     16 món có sẵn dùng khoá i18n (`p.name` trỏ sang js/i18n.js). Món do em
     gái thêm qua trang quản trị thì không có khoá, chỉ có chữ thẳng trong
     database — nên hai chỗ hiện tên phải chịu được cả hai kiểu. */
  function isKey(p) { return !!(p.name && p.name.indexOf('.') > 0); }

  function pName(p) {
    if (isKey(p)) return t(p.name, p.sku);
    var en = (window.GemI18n && window.GemI18n.getLang && window.GemI18n.getLang()) === 'en';
    return (en && p.nameEn) || p.nameVi || p.sku;
  }

  // Thuộc tính đánh dấu cho i18n, rỗng nếu tên là chữ thẳng.
  function nameAttr(p) {
    return isKey(p) ? ' data-i18n="' + p.name + '"' : '';
  }

  /* ---------- lựa chọn: mùi, cỡ, mẫu… ----------
     products.options = { label_vi, label_en, choices: [{ key, vi, en, note_vi,
     note_en, image, out }] }, cùng một giá cho mọi lựa chọn. Món có lựa chọn
     không bỏ thẳng vào giỏ từ thẻ được: khách chọn trong bảng chi tiết
     (js/gallery.js), dòng trong giỏ giữ key (opt), và create_order() đòi đúng
     key đó, còn hàng. */
  var OPT_KEY = /^[a-z0-9-]{1,40}$/;

  function choices(p) {
    var o = p && p.options;
    return o && Array.isArray(o.choices) && o.choices.length ? o.choices : null;
  }

  function choiceOf(p, key) {
    var cs = choices(p);
    if (!cs || !key) return null;
    for (var i = 0; i < cs.length; i++) if (cs[i] && cs[i].key === key) return cs[i];
    return null;
  }

  function isEn() {
    return (window.GemI18n && window.GemI18n.getLang && window.GemI18n.getLang()) === 'en';
  }

  function choiceName(c) { return (isEn() && c.en) || c.vi || c.key; }

  // "Mùi hương", "Cỡ" — what is being chosen
  function optLabel(p) {
    var o = p.options || {};
    return (isEn() && o.label_en) || o.label_vi || '';
  }

  // The card button of a product with choices: "Chọn mùi hương"
  function chooseText(p) {
    return t('basket.choose', 'Chọn {x}').replace('{x}', optLabel(p).toLowerCase());
  }

  function esc(s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  /* ---------- giá từ Supabase ----------
     CATALOG ở trên là bản dự phòng: nếu Supabase không trả lời (mất mạng,
     dịch vụ trục trặc) thì trang sản phẩm vẫn chạy với giá đã biết, thay vì
     trắng trơn. Khi database trả lời thì giá trong đó thắng — đó mới là chỗ
     em gái sửa giá. Database trả lời "không có món nào" (ẩn hết / xoá hết)
     cũng là một câu trả lời: trang không còn bán món nào. */
  function mergeFromDb(rows) {
    if (!Array.isArray(rows)) return false;
    var changed = rows.length === 0;
    rows.forEach(function (r) {
      var p = bySku(r.sku);
      if (!p) {
        // Món mới thêm qua trang quản trị: chưa có thẻ trên san-pham.html
        // nên chưa hiện được, nhưng vẫn nạp vào để không vỡ giỏ nếu có link.
        p = { sku: r.sku, name: null, sprite: r.sprite };
        CATALOG.push(p);
        changed = true;
      }
      p.price    = r.price;
      p.priceMax = r.price_max;
      p.salePrice = r.sale_price;
      p.nameVi   = r.name_vi;
      p.nameEn   = r.name_en;
      p.inStock  = r.in_stock !== false;
      p.image    = r.image || null;
      p.cutout   = r.cutout || null;
      p.shelf    = r.shelf || null;
      p.options  = r.options && Array.isArray(r.options.choices) && r.options.choices.length ? r.options : null;
      p.consignor = r.consignor || null;
      p.notesVi  = r.notes_vi || null;
      p.category = r.category || null;
      p.descVi   = r.desc_vi || null;
      p.descEn   = r.desc_en || null;
      p.notesEn  = r.notes_en || null;
      p.gallery  = Array.isArray(r.gallery) && r.gallery.length ? r.gallery.slice() : null;
      if (r.sprite) p.sprite = r.sprite;
      changed = true;
    });
    liveSkus = rows.map(function (r) { return r.sku; });
    return changed;
  }

  function load() {
    try {
      var raw = JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]');
      var all = raw.filter(function (it) {
        // A design that no longer parses (or patch.js missing) is dropped,
        // never sent as a plain product the customer didn't choose.
        return it && typeof it.sku === 'string' && it.sku.length <= 80 && it.qty > 0 && (!it.spec || validSpec(it.spec));
      }).map(function (it) {
        var out = { sku: it.sku, qty: Math.min(99, Math.round(it.qty)) };
        if (it.spec) out.spec = it.spec;
        // checked against the product's choices once the database answers
        if (typeof it.opt === 'string' && OPT_KEY.test(it.opt)) out.opt = it.opt;
        if (Array.isArray(it.pics)) {
          var pics = it.pics.slice(0, out.qty).map(function (u) { return okPic(u) ? u : null; });
          if (pics.some(Boolean)) out.pics = pics;
        }
        return out;
      });
      items = all.filter(function (it) { return bySku(it.sku); });
      waiting = all.filter(function (it) { return !bySku(it.sku); });
    } catch (e) { items = []; waiting = []; }
  }

  function save() {
    try { localStorage.setItem(STORAGE_KEY, JSON.stringify(items.concat(waiting))); } catch (e) { /* ignore */ }
    // Studio 2D listens for this to fill the character's cart.
    try {
      document.dispatchEvent(new CustomEvent('gem:basket', { detail: { count: count() } }));
    } catch (e) { /* old browsers: no live update, nothing breaks */ }
  }

  function count() {
    return items.reduce(function (n, it) { return n + it.qty; }, 0);
  }

  // A design is priced by its own code (GemPatch.price: layout, fabrics,
  // size, bag options — the same sum the database does when the order
  // comes in). undefined: not a design; null: own size, Gem quotes it;
  // else { a, b }: b above a when a part is priced as a range (the bow on
  // the tie bag, by its size).
  function designPrice(it) {
    if (!it.spec || !window.GemPatch || !window.GemPatch.price) return undefined;
    var pr = window.GemPatch.price(it.spec);
    return pr ? (pr.quote ? null : { a: pr.total, b: pr.max }) : undefined;
  }
  function lineLabel(it, qty) {
    var dp = designPrice(it), q = qty || 1;
    if (dp === undefined) return priceLabel(bySku(it.sku), qty);
    if (dp === null) return t('basket.price_quote', 'Báo giá sau');
    return dp.b > dp.a ? num(dp.a * q) + '–' + money(dp.b * q) : money(dp.a * q);
  }

  // Chỉ cộng những món đã có giá — món chưa chốt giá không được đoán thành 0đ
  function subtotal() {
    return items.reduce(function (sum, it) {
      var dp = designPrice(it);
      if (dp !== undefined) return sum + (dp ? dp.a : 0) * it.qty;
      var p = bySku(it.sku);
      return sum + (p && p.price != null ? unitPrice(p) * it.qty : 0);
    }, 0);
  }

  function hasUnpriced() {
    return items.some(function (it) {
      var dp = designPrice(it);
      if (dp !== undefined) return dp === null;
      var p = bySku(it.sku);
      return p && p.price == null;
    });
  }

  // English: "39,000₫" — "39.000đ" reads as thirty-nine to an English reader
  // (14/11/2026). num() is the bare number, for the first half of a range.
  function num(n) { return n.toLocaleString(isEn() ? 'en-US' : 'vi-VN'); }
  function money(n) {
    return num(n) + (isEn() ? '₫' : 'đ');
  }

  // Nhiều món có giá theo khoảng (vd túi tái chế 120.000–200.000đ tuỳ mẫu),
  // vì mỗi cái làm từ vải khác nhau. priceMax có nghĩa là "từ price đến priceMax".
  function isRange(p) { return !!(p && p.price != null && p.priceMax != null); }

  function hasRange() {
    return items.some(function (it) {
      var dp = designPrice(it);
      return dp === undefined ? isRange(bySku(it.sku)) : !!dp && dp.b > dp.a;
    });
  }

  // Giá sale (cột sale_price) chỉ áp cho món một giá: có giá, không theo khoảng,
  // và giá sale thấp hơn giá gốc. create_order() tính đúng như vậy.
  function onSale(p) {
    return !!(p && p.price != null && p.priceMax == null && p.salePrice != null && p.salePrice < p.price);
  }
  function unitPrice(p) { return onSale(p) ? p.salePrice : p.price; }
  // Giá gốc để gạch đi bên cạnh giá sale; '' khi món không sale.
  function wasLabel(p) { return onSale(p) ? money(p.price) : ''; }
  // Ô giá trên thẻ: giá gốc gạch ngang (nếu sale) rồi tới giá đang bán.
  function paintPrice(el, p) {
    el.textContent = '';
    var was = wasLabel(p);
    if (was) {
      var del = document.createElement('del');
      del.className = 'gb-was';
      del.textContent = was;
      el.appendChild(del);
      el.appendChild(document.createTextNode(' '));
    }
    el.appendChild(document.createTextNode(priceLabel(p)));
  }

  // price == null nghĩa là chưa chốt giá → hiện "Liên hệ", không bịa ra con số.
  // Một cái giá đã đăng là một lời hứa; sai giá là phải chịu hoặc làm khách thất vọng.
  function priceLabel(p, qty) {
    if (!p || p.price == null) return t('basket.price_tbd', 'Liên hệ');
    var q = qty || 1;
    if (isRange(p)) {
      // một ký hiệu đ ở cuối, không phải hai: "120.000–200.000đ"
      return num(p.price * q) + '–' + money(p.priceMax * q);
    }
    return money(unitPrice(p) * q);
  }

  // Tổng: món có khoảng giá thì cộng mức thấp nhất và ghi rõ là "từ".
  // Không được cộng mức cao nhất — sẽ doạ khách bằng một con số không có thật.
  function subtotalLabel(extra) {
    var sum = subtotal() + (extra || 0);
    if (sum === 0 && hasUnpriced()) return t('basket.price_tbd', 'Liên hệ');
    if (hasRange() || hasUnpriced()) return t('basket.from', 'từ') + ' ' + money(sum);
    return money(sum);
  }

  // Chú thích dưới phần tổng, tuỳ theo còn món nào chưa có giá / có khoảng giá
  function unpricedNoteKey() {
    if (hasUnpriced()) {
      return subtotal() === 0 ? 'basket.all_unpriced' : 'basket.some_unpriced';
    }
    if (hasRange()) return 'basket.has_range';
    return null;
  }

  // cut: the picture of the very piece picked up (Studio), kept for this unit
  // opt: the key of the scent / size picked, for a product with choices
  function addItem(sku, spec, cut, opt) {
    var key = keyOf({ sku: sku, spec: spec, opt: opt }), line = null;
    for (var i = 0; i < items.length; i++) {
      if (keyOf(items[i]) === key) { line = items[i]; break; }
    }
    if (line) {
      line.qty = Math.min(99, line.qty + 1);
    } else {
      line = { sku: sku, qty: 1 };
      if (spec) line.spec = spec;
      if (opt) line.opt = opt;
      items.push(line);
    }
    if (cut) {
      if (!line.pics) line.pics = [];
      while (line.pics.length < line.qty - 1) line.pics.push(null);   // the units before it keep the product's own picture
      line.pics[line.qty - 1] = cut;
    }
    save();
  }

  function setQty(key, qty) {
    items = items.filter(function (it) {
      if (keyOf(it) !== key) return true;
      it.qty = qty;
      if (it.pics) {
        it.pics = it.pics.slice(0, qty);
        if (!it.pics.some(Boolean)) delete it.pics;
      }
      return qty > 0;
    });
    save();
  }

  // Flat list of what is in the basket, one entry per unit, each with the
  // picture of the piece that was picked (when one was).
  function spriteQueue() {
    var out = [];
    items.forEach(function (it) {
      for (var i = 0; i < it.qty; i++) out.push({ sku: it.sku, spec: it.spec, opt: it.opt, cut: (it.pics && it.pics[i]) || null });
    });
    return out;
  }

  // One line of the basket as a single picture: the first piece picked.
  function lineView(it) {
    return { sku: it.sku, spec: it.spec, opt: it.opt, cut: (it.pics && it.pics.filter(Boolean)[0]) || null };
  }

  // A picture of what is in the basket: the customer's own design, else the
  // piece picked up in the Studio, else the photo of the scent / size picked,
  // else a cut-out (the product's own, one the page knows), else the
  // product's photo, else the little drawn sprite.
  function pic(it) {
    var p = bySku(it.sku);
    if (it.spec && window.GemPatch) {
      var svg = window.GemPatch.svg(it.spec, {});
      if (svg) return svg;
    }
    var c = choiceOf(p, it.opt);
    var own = c && okPic(c.image) ? c.image : null;
    var cut = it.cut || (own ? null : (p && p.cutout) || pageCuts[it.sku] || null);
    var src = cut || own || (p && p.image);
    if (src) {
      return '<img src="' + esc(src) + '" alt="" draggable="false" class="' + (cut ? 'is-cut' : 'is-photo') + '">';
    }
    return (p && SPRITES[p.sprite]) || '';
  }

  var reduceMotion = window.matchMedia &&
    window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ======================================================================
     DOM
     ====================================================================== */
  var widget, pile, badge, panel, panelBody, overlay, basketArt;
  var openedAt = 0, openedFrom = null, lastDown = null;   // when the panel last opened, where the tap that opened it was

  // The second tap of a double tap on what opened the panel (the basket
  // button, the studio's counter) lands in it: on the overlay, closing it at
  // once, or on a button ("remove"). Such a tap is let go; one anywhere else
  // (the ✕) counts at once.
  function secondTap(e) {
    return !!e.detail && Date.now() - openedAt < 400 && !!openedFrom &&
      Math.abs(e.clientX - openedFrom.x) < 40 && Math.abs(e.clientY - openedFrom.y) < 40;
  }
  var view = 'basket';   // basket | form | chat | done
  var doneMode = 'sent'; // sent | mailto
  var orderCode = null;  // mã đơn database trả về, hiện ở màn cảm ơn
  var orderPay = null;   // 'cod' | 'qr' — quyết định màn cảm ơn hiện gì
  var orderSum = 0;      // tổng đã chốt, để sinh QR đúng số tiền
  var orderCustom = false; // đơn có món thiết kế riêng: chưa thu tiền, chờ duyệt ảnh vải
  var orderOpen = false;   // giá chưa chốt (món "Liên hệ" / khoảng giá): chưa đưa mã QR, Gem nhắn tổng tiền sau
  var orderShip = false;   // giao tận nơi: số tiền trên mã QR chưa gồm phí giao
  var orderBody = '';      // what was ordered, as text: the thank-you screen keeps it to read again and to copy
                           // (the basket is empty by then). A buyer has no account here to find the order in.
  var PAY = null;        // cấu hình thanh toán đọc từ Supabase

  /* ---------- chọn cách trả tiền ----------
     Chỉ hiện khi đọc được cấu hình. Không đọc được thì bỏ qua phần này và
     đơn vẫn gửi được — em gái hỏi lại cách trả tiền qua Zalo như trước. */
  // Is what the customer owes still open? Yes when a piece is "Liên hệ" or
  // priced as a range (each one of a kind, "giá tuỳ từng chiếc"): Gem settles
  // the price when it messages back. Until 11/2026 the QR screen filled in the
  // sum of the lowest prices anyway (a 80.000–300.000đ bag: 80.000đ) and said
  // "no need to tell us once you've sent it".
  function priceOpen() { return hasRange() || hasUnpriced(); }

  /* ---------- gói quà ----------
     Hai cách gói là hai món trong bảng `products` (danh mục goi-qua, không có
     thẻ trên trang Sản phẩm): giá sửa / ẩn được trong admin, và create_order()
     tính tiền như mọi món khác. Chọn một lần cho cả đơn, ở màn đặt hàng. */
  var WRAPS = ['goi-qua-giay', 'goi-qua-vai'];
  var wrapPick = '';   // sku chosen in the form; '' = no wrapping
  function wrapsOnSale() {
    if (!liveSkus) return [];
    return WRAPS.filter(function (sku) {
      var p = bySku(sku);
      return liveSkus.indexOf(sku) >= 0 && p && p.price != null && p.inStock !== false;
    });
  }
  function wrapProduct() { return wrapsOnSale().indexOf(wrapPick) >= 0 ? bySku(wrapPick) : null; }
  function wrapFee() { var p = wrapProduct(); return p ? unitPrice(p) : 0; }

  function wrapChoiceHTML() {
    var list = wrapsOnSale();
    if (!list.length) return '';
    var chosen = wrapProduct() ? wrapPick : '';
    function opt(val, label, price) {
      return '<label class="gb-pay-opt">' +
        '<input type="radio" name="wrap" value="' + esc(val) + '"' + (val === chosen ? ' checked' : '') + '>' +
        '<span class="gb-pay-text"><b' + (val ? '' : ' data-i18n="basket.wrap_none"') + '>' + esc(label) + '</b>' +
        (price ? '<small>+' + esc(price) + '</small>' : '') +
        '</span></label>';
    }
    return '<fieldset class="gb-pay gb-wrap">' +
      '<legend data-i18n="basket.wrap_h">Gói quà</legend>' +
      opt('', t('basket.wrap_none', 'Không gói quà')) +
      list.map(function (sku) {
        var p = bySku(sku);
        return opt(sku, pName(p), money(unitPrice(p)));
      }).join('') +
    '</fieldset>';
  }

  function payChoiceHTML() {
    // Custom pieces are confirmed by photo first, so nobody pays up front for
    // fabric they haven't seen. The order goes in with no payment method.
    if (hasCustom()) return '<p class="gb-fine" data-i18n="basket.custom_pay"></p>';
    if (!PAY) return '';
    var cod = PAY.cod_enabled !== false;
    var qr  = PAY.qr_enabled  !== false;
    if (!cod && !qr) return '';

    function opt(val, key, fallback, hintKey, hintFallback, checked) {
      return '<label class="gb-pay-opt">' +
        '<input type="radio" name="pay" value="' + val + '"' + (checked ? ' checked' : '') + '>' +
        '<span class="gb-pay-text">' +
          '<b data-i18n="' + key + '">' + fallback + '</b>' +
          '<small data-i18n="' + hintKey + '">' + hintFallback + '</small>' +
        '</span>' +
      '</label>';
    }

    return '<fieldset class="gb-pay">' +
      '<legend data-i18n="basket.pay_h">Cách trả tiền</legend>' +
      (cod ? opt('cod', 'basket.pay_cod', 'Trả khi nhận hàng',
                 'basket.pay_cod_p', 'Đưa tiền cho người giao.', qr ? true : true) : '') +
      (qr  ? (priceOpen()
                ? opt('qr', 'basket.pay_qr', 'Chuyển khoản QR',
                      'basket.pay_qr_open_p', 'Gem nhắn bạn tổng tiền kèm mã QR sau khi chốt giá.', !cod)
                : opt('qr', 'basket.pay_qr', 'Chuyển khoản QR',
                      'basket.pay_qr_p', 'Quét mã, số tiền và mã đơn điền sẵn.', !cod)) : '') +
    '</fieldset>';
  }

  function buildWidget() {
    widget = document.createElement('button');
    widget.type = 'button';
    widget.className = 'gb-widget';
    widget.setAttribute('data-i18n-attr', 'aria-label:basket.open_aria');
    widget.setAttribute('aria-label', t('basket.open_aria', 'Mở giỏ hàng'));
    widget.innerHTML =
      '<span class="gb-basket-art">' +
        '<span class="gb-layer gb-layer-back">' + BASKET_BACK + '</span>' +
        '<span class="gb-pile"></span>' +
        '<span class="gb-layer gb-layer-front">' + BASKET_FRONT + '</span>' +
      '</span>' +
      '<span class="gb-badge" aria-hidden="true">0</span>';
    document.body.appendChild(widget);

    pile = widget.querySelector('.gb-pile');
    badge = widget.querySelector('.gb-badge');
    basketArt = widget.querySelector('.gb-basket-art');

    widget.addEventListener('click', openPanel);
  }

  function buildPanel() {
    overlay = document.createElement('div');
    overlay.className = 'gb-overlay';
    overlay.addEventListener('click', function (e) {
      if (!secondTap(e)) closePanel();
    });
    document.body.appendChild(overlay);

    panel = document.createElement('div');
    panel.className = 'gb-panel';
    panel.setAttribute('role', 'dialog');
    panel.setAttribute('aria-modal', 'true');
    panel.setAttribute('aria-hidden', 'true');
    panel.setAttribute('data-i18n-attr', 'aria-label:basket.title');
    panel.innerHTML =
      '<div class="gb-panel-head">' +
        '<h2 class="gb-panel-title" data-i18n="basket.title">Giỏ của bạn</h2>' +
        '<button type="button" class="gb-close" data-i18n-attr="aria-label:basket.close_aria" ' +
          'aria-label="Đóng giỏ hàng">&times;</button>' +
      '</div>' +
      '<div class="gb-panel-body"></div>';
    document.body.appendChild(panel);

    panelBody = panel.querySelector('.gb-panel-body');
    panel.addEventListener('click', function (e) {
      if (secondTap(e)) { e.preventDefault(); e.stopImmediatePropagation(); }
    }, true);
    document.addEventListener('pointerdown', function (e) { lastDown = { x: e.clientX, y: e.clientY }; }, true);
    panel.querySelector('.gb-close').addEventListener('click', closePanel);

    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && panel.classList.contains('open')) closePanel();
    });
  }

  /* ---------- basket widget rendering ---------- */

  // Deterministic pseudo-random in [0,1) so the pile doesn't reshuffle on every render
  function jitter(i, seed) {
    var x = Math.sin((i + 1) * seed) * 10000;
    return x - Math.floor(x);
  }

  var prevCount = 0;

  function renderPile() {
    var queue = spriteQueue();
    var shown = queue.slice(-CONFIG.maxSpritesInBasket);
    var hidden = queue.length - shown.length;
    // The pile is rebuilt wholesale, so only the item that just arrived should
    // animate — otherwise the whole pile re-drops on every add.
    var grew = queue.length > prevCount;
    prevCount = queue.length;

    pile.innerHTML = '';
    shown.forEach(function (p, i) {
      var s = document.createElement('span');
      s.className = 'gb-pile-item' +
        (grew && i === shown.length - 1 ? ' is-new' : '');
      s.innerHTML = pic(p);
      // 3 across, stacking upward, nudged off-grid so the pile looks hand-tossed
      var col = i % 3, row = Math.floor(i / 3);
      s.style.left = (col * 29 + jitter(i, 12.9898) * 4) + '%';
      s.style.bottom = (row * 18 + jitter(i, 78.233) * 5) + '%';
      s.style.transform = 'rotate(' + ((jitter(i, 43.7585) - 0.5) * 34).toFixed(1) + 'deg)';
      s.style.zIndex = String(10 + i);
      pile.appendChild(s);
    });

    // "+N" goes on the basket art, not in the pile: .gb-pile is its own stacking
    // context sitting below the front rim, so anything inside it would be hidden.
    var oldMore = basketArt.querySelector('.gb-pile-more');
    if (oldMore) basketArt.removeChild(oldMore);
    if (hidden > 0) {
      var more = document.createElement('span');
      more.className = 'gb-pile-more';
      more.textContent = '+' + hidden;
      basketArt.appendChild(more);
    }
  }

  function renderWidget() {
    var n = count();
    badge.textContent = String(n);
    widget.classList.toggle('has-items', n > 0);
    renderPile();
  }

  function wiggle() {
    if (reduceMotion) return;
    basketArt.classList.remove('gb-wiggle');
    void basketArt.offsetWidth;   // restart the animation
    basketArt.classList.add('gb-wiggle');
  }

  /* ---------- fly-to-basket ---------- */
  function fly(sourceEl, it, done) {
    if (reduceMotion || !sourceEl || typeof Element.prototype.animate !== 'function') {
      done();
      return;
    }

    var from = sourceEl.getBoundingClientRect();
    var to = basketArt.getBoundingClientRect();
    var size = 56;

    var ghost = document.createElement('span');
    ghost.className = 'gb-ghost';
    ghost.innerHTML = pic(it);
    ghost.style.width = ghost.style.height = size + 'px';
    ghost.style.left = (from.left + from.width / 2 - size / 2) + 'px';
    ghost.style.top = (from.top + from.height / 2 - size / 2) + 'px';
    document.body.appendChild(ghost);

    var dx = (to.left + to.width / 2) - (from.left + from.width / 2);
    var dy = (to.top + to.height * 0.62) - (from.top + from.height / 2);
    var lift = Math.min(150, Math.abs(dx) * 0.3 + 70);

    var anim = ghost.animate([
      { transform: 'translate(0,0) scale(1) rotate(0deg)', opacity: 1 },
      { transform: 'translate(' + (dx * 0.55) + 'px,' + (dy * 0.55 - lift) + 'px) scale(.8) rotate(-14deg)',
        opacity: 1, offset: 0.55 },
      { transform: 'translate(' + dx + 'px,' + dy + 'px) scale(.3) rotate(12deg)', opacity: 0.85 }
    ], { duration: 640, easing: 'cubic-bezier(.36,.62,.28,1)' });

    var finished = false;
    function finish() {
      if (finished) return;
      finished = true;
      if (ghost.parentNode) ghost.parentNode.removeChild(ghost);
      done();
    }
    anim.addEventListener('finish', finish);
    setTimeout(finish, 900);   // safety net if the animation never fires
  }

  /* ---------- panel views ---------- */

  function openPanel() {
    openedAt = Date.now();
    openedFrom = lastDown;
    if (view === 'done') view = 'basket';
    renderPanel();
    panel.classList.add('open');
    overlay.classList.add('open');
    panel.setAttribute('aria-hidden', 'false');
    document.body.classList.add('gb-lock');
    panel.querySelector('.gb-close').focus();
  }

  function closePanel() {
    panel.classList.remove('open');
    overlay.classList.remove('open');
    panel.setAttribute('aria-hidden', 'true');
    document.body.classList.remove('gb-lock');
    widget.focus();
  }

  function renderPanel() {
    if (view === 'form') return renderForm();
    if (view === 'chat') return renderChat();
    if (view === 'done') return renderDone();
    renderBasketView();
  }

  function renderBasketView() {
    if (!items.length) {
      panelBody.innerHTML =
        '<div class="gb-empty">' +
          '<img src="images/mascot/udon_sit_stare.png" alt="Udon" class="gb-empty-udon">' +
          '<p class="gb-empty-h" data-i18n="basket.empty_h">Giỏ còn trống.</p>' +
          '<p class="gb-empty-p" data-i18n="basket.empty_p">Chọn vài món bạn thương, chúng mình gói lại cho bạn.</p>' +
        '</div>';
      translate();
      return;
    }

    var rows = items.map(function (it) {
      var p = bySku(it.sku);
      var custom = it.spec && window.GemPatch;
      var choice = choiceOf(p, it.opt);
      return '<li class="gb-row" data-key="' + esc(keyOf(it)) + '">' +
        '<span class="gb-row-sprite">' + pic(lineView(it)) + '</span>' +
        '<span class="gb-row-text">' +
          '<span class="gb-row-name"' + nameAttr(p) + '>' +
            (isKey(p) ? '' : esc(pName(p))) + '</span>' +
          (choice ? '<span class="gb-row-opt">' + esc(choiceName(choice)) + '</span>' : '') +
          (custom
            ? '<span class="gb-row-price"><span data-i18n="basket.custom">Thiết kế riêng</span> · ' +
                '<a href="' + esc(window.GemPatch.url(it.spec)) + '" data-i18n="basket.custom_view">xem</a></span>'
            : '') +
          // unit price only earns its line once there's more than one
          '<span class="gb-row-price">' +
            (it.qty > 1 ? lineLabel(it) + ' × ' + it.qty : '') +
          '</span>' +
        '</span>' +
        '<span class="gb-stepper">' +
          '<button type="button" class="gb-step" data-act="minus" ' +
            'data-i18n-attr="aria-label:basket.minus_aria">&minus;</button>' +
          '<span class="gb-qty">' + it.qty + '</span>' +
          '<button type="button" class="gb-step" data-act="plus" ' +
            'data-i18n-attr="aria-label:basket.plus_aria">+</button>' +
        '</span>' +
        '<span class="gb-row-total">' + lineLabel(it, it.qty) + '</span>' +
        '<button type="button" class="gb-row-remove" data-act="remove" ' +
          'data-i18n-attr="aria-label:basket.remove_aria">&times;</button>' +
      '</li>';
    }).join('');

    panelBody.innerHTML =
      '<ul class="gb-rows">' + rows + '</ul>' +
      '<div class="gb-sum">' +
        '<span data-i18n="basket.subtotal">Tổng</span>' +
        '<strong>' + subtotalLabel() + '</strong>' +
      '</div>' +
      (unpricedNoteKey()
        ? '<p class="gb-fine" data-i18n="' + unpricedNoteKey() + '"></p>'
        : '') +
      '<p class="gb-fine" data-i18n="basket.ship_note"></p>' +
      '<div class="gb-actions">' +
        '<button type="button" class="btn btn-primary gb-go-form" data-i18n="basket.order_btn">Đặt hàng</button>' +
        '<button type="button" class="btn btn-ghost gb-go-chat" data-i18n="basket.chat_btn">Hỏi thêm qua chat</button>' +
      '</div>' +
      '<button type="button" class="gb-clear" data-i18n="basket.clear">Xoá hết</button>';

    panelBody.querySelectorAll('.gb-row').forEach(function (row) {
      var key = row.getAttribute('data-key');
      row.addEventListener('click', function (e) {
        var btn = e.target.closest('[data-act]');
        if (!btn) return;
        var act = btn.getAttribute('data-act');
        var cur = 0;
        items.forEach(function (it) { if (keyOf(it) === key) cur = it.qty; });
        if (act === 'plus') setQty(key, Math.min(99, cur + 1));
        else if (act === 'minus') setQty(key, cur - 1);
        else if (act === 'remove') setQty(key, 0);
        renderWidget();
        renderBasketView();
      });
    });

    panelBody.querySelector('.gb-go-form').addEventListener('click', function () {
      view = 'form'; renderPanel();
    });
    panelBody.querySelector('.gb-go-chat').addEventListener('click', function () {
      view = 'chat'; renderPanel();
    });
    panelBody.querySelector('.gb-clear').addEventListener('click', function () {
      items = []; waiting = []; wrapPick = ''; save(); renderWidget(); renderBasketView();
    });

    translate();
  }

  function renderForm() {
    panelBody.innerHTML =
      '<button type="button" class="gb-back" data-i18n="basket.back">Quay lại giỏ</button>' +
      '<p class="gb-form-h" data-i18n="basket.form_h"></p>' +
      '<form class="gb-form" novalidate>' +
        // How it reaches them, first: it decides whether an address is needed
        // and, over the threshold, whether "Trả khi nhận" is open (Anna 18/11/2026)
        '<fieldset class="gb-pay gb-recv">' +
          '<legend data-i18n="basket.recv_h">Cách nhận hàng</legend>' +
          '<label class="gb-pay-opt"><input type="radio" name="recv" value="ship" checked>' +
            '<span class="gb-pay-text"><b data-i18n="basket.recv_ship">Giao tận nơi · Phí ship tùy địa chỉ</b>' +
            '<small data-i18n="basket.recv_ship_p"></small></span></label>' +
          '<label class="gb-pay-opt"><input type="radio" name="recv" value="pickup">' +
            '<span class="gb-pay-text"><b data-i18n="basket.recv_pick">Nhận tại studio · Miễn phí</b>' +
            '<small data-i18n="basket.recv_pick_p"></small></span></label>' +
        '</fieldset>' +
        '<label class="gb-field">' +
          '<span data-i18n="basket.f_name">Tên của bạn</span>' +
          '<input type="text" name="name" autocomplete="name" required>' +
        '</label>' +
        '<label class="gb-field">' +
          '<span data-i18n="basket.f_phone">Số điện thoại</span>' +
          '<input type="tel" name="phone" autocomplete="tel" required>' +
        '</label>' +
        '<label class="gb-field gb-addr">' +
          '<span data-i18n="basket.f_addr">Địa chỉ nhận hàng</span>' +
          '<input type="text" name="address" autocomplete="street-address">' +
        '</label>' +
        '<label class="gb-field">' +
          '<span data-i18n="basket.f_note">Ghi chú (không bắt buộc)</span>' +
          '<textarea name="note" rows="2" data-i18n-attr="placeholder:basket.f_note_ph"></textarea>' +
        '</label>' +
        wrapChoiceHTML() +
        payChoiceHTML() +
        '<div class="gb-sum gb-sum-tight">' +
          '<span data-i18n="basket.subtotal">Tổng</span>' +
          '<strong>' + subtotalLabel(wrapFee()) + '</strong>' +
        '</div>' +
        // what the details are for, and what sending the order agrees to
        '<p class="gb-legal" data-i18n-html="basket.legal">Gem dùng thông tin này chỉ để xử lý đơn và liên lạc với bạn về đơn. ' +
          'Bấm “Gửi đơn cho Gem” là bạn đồng ý với <a href="chinh-sach.html" target="_blank" rel="noopener">điều kiện mua hàng và cách Gem dùng thông tin của bạn</a>.</p>' +
        // scrap fabric may not match the photos (Anna 16/12/2026)
        '<p class="gb-fine" data-i18n="basket.fabric_note">Sản phẩm làm từ vải vụn nên họa tiết có thể khác ảnh. Muốn xem vải thật trước, bạn ghi vào ghi chú, Gem gửi ảnh qua Zalo khi xác nhận đơn.</p>' +
        // above the button: under it the line sat below the fold on a phone
        '<p class="gb-err" role="alert" hidden></p>' +
        '<button type="submit" class="btn btn-primary gb-submit" data-i18n="basket.send">Gửi đơn cho Gem</button>' +
      '</form>';

    var form = panelBody.querySelector('.gb-form');
    var addrField = form.querySelector('.gb-addr');
    var codInput = form.querySelector('[name="pay"][value="cod"]');
    var codHint = codInput && codInput.closest('.gb-pay-opt').querySelector('small');
    var payNote = null;
    if (codInput) {
      payNote = document.createElement('p');
      payNote.className = 'gb-fine gb-pay-note';
      payNote.hidden = true;
      codInput.closest('.gb-pay').appendChild(payNote);
    }

    // Picked up at the studio: no address to give, nobody to hand the cash to,
    // and no transfer needed up front — the piece stays in the shop until they
    // come. A delivery order from the threshold up must be paid by transfer:
    // "Trả khi nhận" is locked here so nobody picks it and is turned away on
    // sending (the database refuses it too: create_order, p_pickup).
    function syncRecv() {
      var pick = isPickup(form);
      addrField.hidden = pick;
      if (pick) fieldError(form, 'address', null);
      if (!codInput) return;
      var key = pick ? 'basket.pay_cod_pick_p' : 'basket.pay_cod_p';
      codHint.setAttribute('data-i18n', key);
      codHint.textContent = t(key, pick ? 'Trả tại cửa hàng khi bạn đến lấy.' : 'Đưa tiền cho người giao.');
      var thresh = (PAY && PAY.prepay_threshold) || 0;
      var over = thresh > 0 && !pick && subtotal() + wrapFee() >= thresh;
      codInput.disabled = over;
      codInput.closest('.gb-pay-opt').classList.toggle('is-off', over);
      if (over && codInput.checked) {
        var qrInput = form.querySelector('[name="pay"][value="qr"]');
        if (qrInput) qrInput.checked = true;
      }
      payNote.hidden = !over;
      payNote.textContent = over ? t('basket.prepay_note', '').replace('{x}', money(thresh)) : '';
    }
    // a field's complaint goes as soon as it is typed in again
    form.addEventListener('input', function (e) {
      if (e.target && e.target.name) fieldError(form, e.target.name, null);
    });
    form.querySelectorAll('[name="recv"]').forEach(function (r) { r.addEventListener('change', syncRecv); });
    // the wrap changes the total, and with it whether "Trả khi nhận" is open
    form.querySelectorAll('[name="wrap"]').forEach(function (r) {
      r.addEventListener('change', function () {
        wrapPick = r.value;
        form.querySelector('.gb-sum strong').textContent = subtotalLabel(wrapFee());
        syncRecv();
      });
    });
    syncRecv();
    // The note is built text (the threshold filled in), not a data-i18n key: redo
    // it on a language switch. syncRecv never calls translate(), so no loop; the
    // listener goes once this form is no longer on the page.
    document.addEventListener('gem:langchange', function relang() {
      if (!form.isConnected) { document.removeEventListener('gem:langchange', relang); return; }
      syncRecv();
    });

    panelBody.querySelector('.gb-back').addEventListener('click', function () {
      view = 'basket'; renderPanel();
    });
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      submitOrder(form);
    });

    translate();
  }

  // Kênh chat: tiếng Việt Zalo · Messenger · Instagram · Email; tiếng Anh
  // Instagram đứng đầu, Zalo cuối (thứ tự bằng CSS order, html[lang="en"]):
  // khách nước ngoài nhắn qua Instagram / Messenger / email (14/11/2026).
  function renderChat() {
    var zalo = 'https://zalo.me/' + CONFIG.zaloPhone;
    var mess = 'https://m.me/' + CONFIG.messengerHandle;
    var insta = 'https://ig.me/m/' + CONFIG.instagramHandle;

    panelBody.innerHTML =
      '<button type="button" class="gb-back" data-i18n="basket.back">Quay lại giỏ</button>' +
      '<p class="gb-form-h" data-i18n="basket.chat_h"></p>' +
      '<p class="gb-fine" data-i18n="basket.chat_p"></p>' +
      '<div class="gb-channels">' +
        '<a class="gb-channel gb-ch-zalo" href="' + zalo + '" target="_blank" rel="noopener" data-copy="1">' +
          '<span class="gb-channel-mark">Zalo</span><span>Zalo</span></a>' +
        '<a class="gb-channel" href="' + mess + '" target="_blank" rel="noopener" data-copy="1">' +
          '<span class="gb-channel-mark">' +
            '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">' +
            '<path d="M18 2h-3a5 5 0 00-5 5v3H7v4h3v8h4v-8h3l1-4h-4V7a1 1 0 011-1h3z"/></svg>' +
          '</span><span>Messenger</span></a>' +
        '<a class="gb-channel gb-ch-ig" href="' + insta + '" target="_blank" rel="noopener" data-copy="1">' +
          '<span class="gb-channel-mark">' +
            '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">' +
            '<rect x="2" y="2" width="20" height="20" rx="5"/><path d="M16 11.4a4 4 0 11-8 0 4 4 0 018 0zM17.5 6.5h.01"/></svg>' +
          '</span><span>Instagram</span></a>' +
        '<a class="gb-channel gb-channel-mail" href="#">' +
          '<span class="gb-channel-mark">' +
            '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">' +
            '<path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/>' +
            '<path d="M22 6l-10 7L2 6"/></svg>' +
          '</span><span data-i18n="basket.chat_email">Email</span></a>' +
      '</div>' +
      '<p class="gb-copied" hidden data-i18n="basket.copied_all"></p>';

    panelBody.querySelector('.gb-back').addEventListener('click', function () {
      view = 'basket'; renderPanel();
    });

    // Zalo, Messenger and Instagram can't take a pre-filled message via URL, so the basket
    // goes to the clipboard and the customer pastes it into the chat.
    panelBody.querySelectorAll('.gb-channel[data-copy]').forEach(function (a) {
      a.addEventListener('click', function () {
        copyText(orderText({ enquiry: true }));
        var note = panelBody.querySelector('.gb-copied');
        if (note) note.hidden = false;
      });
    });

    // Built on click so the body picks up the language selected right now
    panelBody.querySelector('.gb-channel-mail').addEventListener('click', function (e) {
      e.preventDefault();
      window.location.href = 'mailto:' + CONFIG.shopEmail +
        '?subject=' + encodeURIComponent(t('basket.order_subject', 'Đơn hàng mới từ website')) +
        '&body=' + encodeURIComponent(orderText({ enquiry: true }));
    });

    translate();
  }

  /* ---------- màn chuyển khoản ----------
     Khách thường mở web trên chính điện thoại của mình, nên không quét được
     mã hiện trên màn hình đó. Vì vậy luôn kèm số tài khoản + số tiền + mã đơn
     ở dạng bấm-là-chép, và nhắc họ có thể chụp màn hình rồi quét từ ảnh. */
  // shown = chữ cho người đọc, copied = chữ chép vào app ngân hàng.
  // Số tiền hiện "185.000đ" cho dễ đọc nhưng chép ra "185000" — app ngân hàng
  // không nhận dấu chấm và chữ đ.
  function copyRow(label, shown, copied, big) {
    return '<div class="gb-pay-row">' +
      '<span class="gb-pay-k">' + esc(label) + '</span>' +
      '<span class="gb-pay-v' + (big ? ' big' : '') + '">' + esc(shown) + '</span>' +
      '<button type="button" class="gb-copy" data-copy="' + esc(copied == null ? shown : copied) + '" ' +
        'data-i18n="basket.copy">Chép</button>' +
    '</div>';
  }

  function renderQrPay() {
    var qrSvg = '';
    try {
      qrSvg = window.GemVietQR.svg(window.GemVietQR.payload({
        bin: PAY.bank_bin,
        account: PAY.account_no,
        amount: orderSum > 0 ? orderSum : null,
        ref: orderCode
      }), { ecl: 'M' });
    } catch (e) { qrSvg = ''; }

    return '<div class="gb-qr-wrap">' +
      (qrSvg ? '<div class="gb-qr">' + qrSvg + '</div>' : '') +
      (qrSvg ? '<button type="button" class="btn btn-ghost gb-save-qr" ' +
               'data-i18n="basket.qr_save">Lưu ảnh QR</button>' : '') +
      '<div class="gb-pay-rows">' +
        copyRow(t('basket.qr_bank', 'Ngân hàng'), PAY.bank_name) +
        copyRow(t('basket.qr_acc', 'Số tài khoản'), PAY.account_no) +
        copyRow(t('basket.qr_name', 'Chủ tài khoản'), PAY.account_name) +
        (orderSum > 0
          ? copyRow(t('basket.qr_amount', 'Số tiền'), money(orderSum), String(orderSum), true)
          : '') +
        copyRow(t('basket.qr_ref', 'Nội dung'), orderCode, orderCode, true) +
      '</div>' +
      (orderShip ? '<p class="gb-qr-hint gb-qr-ship" data-i18n="basket.qr_ship"></p>' : '') +
      '<p class="gb-qr-hint" data-i18n="basket.qr_hint"></p>' +
    '</div>';
  }

  /* Sau khi chuyển khoản: khách gửi ảnh chuyển khoản cho Gem (Anna 18/11/2026),
     để nhân sự khớp đơn nhanh, rồi hẹn giao trong cùng khung chat. Zalo,
     Messenger, Instagram không nhận lời nhắn điền sẵn qua link, nên bấm kênh là
     chép một câu có mã đơn + số tiền rồi mở khung chat. Tiếng Anh: Instagram
     lên đầu, Zalo cuối (CSS, như "Hỏi thêm qua chat"). Ảnh chỉ giúp khớp nhanh:
     nhân sự vẫn kiểm tiền về trong app ngân hàng rồi mới bấm "Đã nhận tiền". */
  function renderSendBill() {
    var ch = function (cls, href, mark, label) {
      return '<a class="gb-channel ' + cls + '" href="' + href + '" target="_blank" rel="noopener" data-bill="1">' +
        '<span class="gb-channel-mark">' + mark + '</span><span>' + label + '</span></a>';
    };
    return '<div class="gb-bill">' +
      '<p class="gb-bill-h" data-i18n="basket.bill_h">Chuyển xong, gửi ảnh chuyển khoản cho Gem</p>' +
      '<p class="gb-fine" data-i18n="basket.bill_p"></p>' +
      '<div class="gb-channels">' +
        ch('gb-ch-zalo', 'https://zalo.me/' + CONFIG.zaloPhone, 'Zalo', 'Zalo') +
        ch('', 'https://m.me/' + CONFIG.messengerHandle,
          '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">' +
          '<path d="M18 2h-3a5 5 0 00-5 5v3H7v4h3v8h4v-8h3l1-4h-4V7a1 1 0 011-1h3z"/></svg>', 'Messenger') +
        ch('gb-ch-ig', 'https://ig.me/m/' + CONFIG.instagramHandle,
          '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">' +
          '<rect x="2" y="2" width="20" height="20" rx="5"/><path d="M16 11.4a4 4 0 11-8 0 4 4 0 018 0zM17.5 6.5h.01"/></svg>', 'Instagram') +
      '</div>' +
      '<p class="gb-copied" hidden data-i18n="basket.bill_copied"></p>' +
    '</div>';
  }

  function billMessage() {
    return t('basket.bill_msg', 'Đơn {code}: mình đã chuyển khoản {sum}. Mình gửi Gem ảnh chuyển khoản.')
      .replace('{code}', orderCode || '').replace('{sum}', orderSum > 0 ? money(orderSum) : '');
  }

  function renderDone() {
    panelBody.innerHTML =
      '<div class="gb-empty">' +
        '<img src="images/mascot/udon_sit_happy.png" alt="Udon" class="gb-empty-udon">' +
        '<p class="gb-empty-h" data-i18n="basket.done_h"></p>' +
        // Mã đơn để khách nhắn Zalo hỏi cho nhanh — cùng cách dùng như mã
        // giữ chỗ workshop. Chỉ có khi đơn vào được database.
        (orderCode
          ? '<p class="gb-code-label" data-i18n="basket.code_label"></p>' +
            '<p class="gb-code">' + esc(orderCode) + '</p>'
          : '') +
        // a price still open: no code and no amount yet, Gem sends both once it is settled
        (orderPay === 'qr' && PAY && orderCode && !orderOpen ? renderQrPay() + renderSendBill() : '') +
        '<p class="gb-empty-p" data-i18n="' +
          (doneMode === 'mailto' ? 'basket.done_mail_p'
            : orderCustom ? 'basket.done_custom_p'
            : orderPay === 'qr' ? (orderOpen ? 'basket.done_qr_open_p' : orderShip ? 'basket.done_qr_p' : 'basket.done_qr_pick_p')
            : orderShip ? 'basket.done_p' : 'basket.done_pick_p') + '"></p>' +
        // what was ordered: the customer's own words go through esc()
        (orderBody
          ? '<div class="gb-order">' +
              '<div class="gb-order-head"><span data-i18n="basket.done_order">Nội dung đơn</span>' +
                '<button type="button" class="gb-copy" data-copy="' + esc(orderBody) + '" data-i18n="basket.copy">Chép</button></div>' +
              '<pre class="gb-order-text">' + esc(orderBody) + '</pre>' +
            '</div>'
          : '') +
        '<button type="button" class="btn btn-primary gb-done-btn" data-i18n="basket.done_btn"></button>' +
      '</div>';

    /* Lưu ảnh QR về máy để đưa thẳng vào app ngân hàng.
       Trên iPhone, nút tải xuống thường lưu vào Tệp chứ không vào Ảnh, mà app
       ngân hàng lại đọc từ Ảnh — nên nếu máy có sẵn bảng chia sẻ thì dùng nó,
       vì bảng đó có "Lưu vào Ảnh". Máy nào không có thì tải xuống như thường. */
    var saveBtn = panelBody.querySelector('.gb-save-qr');
    if (saveBtn) saveBtn.addEventListener('click', function () {
      var was = saveBtn.textContent;
      saveBtn.disabled = true;
      saveBtn.textContent = t('basket.qr_saving', 'Đang tạo ảnh…');

      window.GemVietQR.png(window.GemVietQR.payload({
        bin: PAY.bank_bin,
        account: PAY.account_no,
        amount: orderSum > 0 ? orderSum : null,
        ref: orderCode
      }), { ecl: 'M', scale: 12 }).then(function (blob) {
        var name = 'gem-' + (orderCode || 'qr') + '.png';
        var file = null;
        try { file = new File([blob], name, { type: 'image/png' }); } catch (e) { /* trình duyệt cũ */ }

        if (file && navigator.canShare && navigator.canShare({ files: [file] })) {
          return navigator.share({ files: [file] }).catch(function () { /* khách bấm huỷ */ });
        }
        var url = window.URL.createObjectURL(blob);
        var a = document.createElement('a');
        a.href = url; a.download = name;
        document.body.appendChild(a); a.click(); document.body.removeChild(a);
        setTimeout(function () { window.URL.revokeObjectURL(url); }, 2000);
      }).catch(function () {
        err(t('basket.qr_save_failed', 'Chưa lưu được ảnh. Bạn chụp màn hình cũng được nhé.'));
      }).then(function () {
        saveBtn.disabled = false;
        saveBtn.textContent = was;
      });

      function err(msg) {
        var p = panelBody.querySelector('.gb-qr-hint');
        if (p) { p.textContent = msg; p.removeAttribute('data-i18n'); }
      }
    });

    panelBody.querySelectorAll('.gb-copy').forEach(function (b) {
      b.addEventListener('click', function () {
        var v = b.getAttribute('data-copy');
        var done = function () {
          b.classList.add('is-copied');
          b.textContent = t('basket.copied', 'Đã chép');
          setTimeout(function () {
            b.classList.remove('is-copied');
            b.textContent = t('basket.copy', 'Chép');
          }, 1400);
        };
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(v).then(done, function () { /* im lặng */ });
        } else {
          // Safari cũ và WebView trong app không có clipboard API
          var ta = document.createElement('textarea');
          ta.value = v; ta.setAttribute('readonly', '');
          ta.style.position = 'absolute'; ta.style.left = '-9999px';
          document.body.appendChild(ta); ta.select();
          try { document.execCommand('copy'); done(); } catch (e) { /* im lặng */ }
          document.body.removeChild(ta);
        }
      });
    });

    panelBody.querySelectorAll('.gb-channel[data-bill]').forEach(function (a) {
      a.addEventListener('click', function () {
        copyText(billMessage());   // built on click: the language picked right now
        var note = panelBody.querySelector('.gb-bill .gb-copied');
        if (note) note.hidden = false;
      });
    });

    panelBody.querySelector('.gb-done-btn').addEventListener('click', closePanel);
    translate();
  }

  /* ---------- order composition & sending ---------- */

  function orderText(opts) {
    opts = opts || {};
    var lines = [];
    lines.push(opts.enquiry ? t('basket.txt_enquiry', '') : t('basket.txt_order', ''));
    if (opts.code) lines.push(t('basket.txt_code', 'Mã đơn') + ': ' + opts.code);
    lines.push('———');
    items.forEach(function (it, i) {
      var p = bySku(it.sku);
      lines.push((i + 1) + '. ' + pName(p) + ' × ' + it.qty +
        ' — ' + lineLabel(it, it.qty));
      var choice = choiceOf(p, it.opt);
      if (choice) lines.push('   ' + optLabel(p) + ': ' + choiceName(choice));
      if (it.spec && window.GemPatch) {
        lines.push('   ' + window.GemPatch.describe(it.spec, 'vi'));
        lines.push('   ' + window.GemPatch.url(it.spec));
      }
    });
    // gift wrap is chosen on the order form, so an enquiry has none
    var wrap = opts.customer ? wrapProduct() : null;
    if (wrap) lines.push((items.length + 1) + '. ' + pName(wrap) + ' × 1 — ' + money(unitPrice(wrap)));
    lines.push('———');
    lines.push(t('basket.txt_total', 'Tổng') + ': ' + subtotalLabel(opts.customer ? wrapFee() : 0));

    if (opts.customer) {
      var c = opts.customer;
      lines.push('');
      lines.push(t('basket.txt_name', 'Tên') + ': ' + c.name);
      lines.push(t('basket.txt_phone', 'SĐT') + ': ' + c.phone);
      lines.push(c.pickup
        ? t('basket.txt_pickup', '')
        : t('basket.txt_addr', 'Địa chỉ') + ': ' + (c.address || '—'));
      if (c.note) lines.push(t('basket.txt_note', 'Ghi chú') + ': ' + c.note);
      if (opts.pay) lines.push(t('basket.txt_pay', 'Cách trả tiền') + ': ' + opts.pay);
    }

    lines.push('');
    lines.push('— gemchamsac.com');
    return lines.join('\n');
  }

  function copyText(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).catch(function () { /* ignore */ });
      return;
    }
    var ta = document.createElement('textarea');
    ta.value = text;
    ta.style.position = 'fixed';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    try { document.execCommand('copy'); } catch (e) { /* ignore */ }
    document.body.removeChild(ta);
  }

  // One field's complaint, under the field itself (a phone shows one field at
  // a time: a line at the end of the form was not seen). key null: clear it.
  function fieldError(form, name, key, fallback) {
    var input = form.elements[name];
    // the two "pay" radios come back as a list, a checkbox has no .gb-field: neither has a complaint to show
    var box = input && input.closest ? input.closest('.gb-field') : null;
    if (!box) return;
    var old = box.querySelector('.gb-field-err');
    if (old) old.remove();
    input.removeAttribute('aria-invalid');
    if (!key) return;
    input.setAttribute('aria-invalid', 'true');
    var msg = document.createElement('small');
    msg.className = 'gb-field-err';
    msg.setAttribute('data-i18n', key);
    msg.textContent = t(key, fallback);
    box.appendChild(msg);
  }

  // "Đặt trước, tự đến lấy tại studio" picked in the form
  function isPickup(form) {
    var r = form.querySelector('[name="recv"]:checked');
    return !!r && r.value === 'pickup';
  }

  function submitOrder(form) {
    // form.elements[...] rather than form[...] — HTMLFormElement has its own
    // `name` property, which would shadow the input named "name".
    var f = form.elements;
    var customer = {
      name: f['name'].value.trim(),
      phone: f['phone'].value.trim(),
      address: f['address'].value.trim(),
      note: f['note'].value.trim(),
      pickup: isPickup(form)
    };
    var err = panelBody.querySelector('.gb-err');
    err.hidden = true;

    // A number someone can call: spaces, dots, dashes and brackets are how
    // people write one; what is left is 9–15 digits (a Vietnamese mobile is 10,
    // +84… is 11, a foreign one up to 15). "abc" used to go through, and the
    // phone is the only way Gem reaches the customer.
    var phone = customer.phone.replace(/[\s.\-()]/g, '');
    var bad = [];
    if (!customer.name) bad.push(['name', 'basket.err_name', 'Bạn cho chúng mình xin tên nhé.']);
    if (!/^\+?\d{9,15}$/.test(phone)) bad.push(['phone', 'basket.err_phone', 'Số điện thoại chưa đúng. Bạn xem lại giúp chúng mình nhé.']);
    if (!customer.pickup && !customer.address) bad.push(['address', 'basket.err_addr', 'Bạn điền địa chỉ nhận hàng, hoặc chọn tự đến cửa hàng lấy nhé.']);
    ['name', 'phone', 'address'].forEach(function (n) { fieldError(form, n, null); });
    bad.forEach(function (b) { fieldError(form, b[0], b[1], b[2]); });
    if (bad.length) {
      var first = form.elements[bad[0][0]];
      first.focus({ preventScroll: true });
      first.closest('.gb-field').scrollIntoView({ block: 'center' });
      return;
    }
    customer.phone = phone;
    var open = priceOpen();   // asked now: the basket is emptied once the order is in

    var body = orderText({ customer: customer });
    orderBody = body;   // the thank-you screen shows it; with the order code once the database has given one
    var subject = t('basket.order_subject', 'Đơn hàng mới từ website') +
      ' — ' + count() + ' món';
    var submitBtn = form.querySelector('.gb-submit');

    var custom = hasCustom();
    orderShip = !customer.pickup;   // whichever way the order goes, the thank-you text follows it

    function finish(mode) {
      doneMode = mode;
      orderCustom = custom;
      items = []; waiting = []; wrapPick = ''; save(); renderWidget();
      view = 'done'; renderPanel();
    }

    function fail(msg) {
      submitBtn.disabled = false;
      submitBtn.textContent = t('basket.send', 'Gửi đơn cho Gem');
      err.textContent = msg || t('common.ml_error',
        'Có lỗi xảy ra. Bạn thử lại sau giúp chúng mình nhé.');
      err.hidden = false;
    }

    submitBtn.disabled = true;
    submitBtn.textContent = t('basket.sending', 'Đang gửi...');

    // Đơn vào thẳng database để nhân sự xem trong trang quản trị. Chỉ gửi sku,
    // số lượng (và mã thiết kế) — giá do database tự tra / tự tính, không gửi
    // giá từ trình duyệt lên.
    if (window.GemDB && window.GemDB.createOrder) {
      var picked = custom ? null : form.querySelector('[name="pay"]:checked');
      // Designs ride in the order note (Anna sees it in admin): what each
      // patch is, plus a link that redraws the design. The price still comes
      // from the product's sku in the database.
      var designs = [];
      items.forEach(function (it) {
        if (!it.spec || !window.GemPatch) return;
        designs.push(t('basket.custom', 'Thiết kế riêng') + ' × ' + it.qty + ' — ' +
          window.GemPatch.describe(it.spec, 'vi') + '\n' + window.GemPatch.url(it.spec));
      });
      // Where the order came from, so Gem can tell whether the Studio sells
      // (no analytics: just one tag in the note Anna already reads).
      var src = null;
      try { src = sessionStorage.getItem('gem-src'); } catch (e) { /* private mode */ }
      src = src || document.body.getAttribute('data-order-source') || 'web';
      var note = [customer.note].concat(designs).filter(Boolean)
        .concat(['[nguồn: ' + src + ']']).join('\n\n');
      window.GemDB.createOrder({
        name: customer.name,
        phone: customer.phone,
        address: customer.pickup ? t('basket.txt_pickup', 'Nhận tại cửa hàng') : customer.address,
        // the database lets a picked-up order pay at the studio whatever its size
        pickup: customer.pickup,
        note: note,
        payment: picked ? picked.value : null,
        // option: the key of the scent / size picked — the database checks it
        items: items.map(function (it) {
          var line = { sku: it.sku, qty: it.qty };
          if (it.opt) line.option = it.opt;
          if (it.spec) line.spec = it.spec;   // a design: priced from its code
          return line;
        }).concat(wrapProduct() ? [{ sku: wrapPick, qty: 1 }] : [])
      }).then(function (res) {
        if (res && res.ok) {
          // Tủ sưu tầm (js/collection.js) listens: what was bought, before the
          // basket is emptied. Only the order code + items, never the phone.
          try {
            document.dispatchEvent(new CustomEvent('gem:ordered', { detail: {
              code: res.code,
              items: items.map(function (it) { return { sku: it.sku, spec: it.spec || null }; })
            } }));
          } catch (e) { /* old browsers: the cabinet just misses this order */ }
          orderCode = res.code;
          orderPay = res.payment_method;
          orderSum = res.subtotal || 0;
          orderOpen = open || !!res.has_unpriced;
          orderShip = !customer.pickup;
          orderBody = orderText({ customer: customer, code: res.code,
            pay: res.payment_method === 'qr' ? t('basket.pay_qr', 'Chuyển khoản QR')
               : res.payment_method === 'cod' ? t('basket.pay_cod', 'Trả khi nhận hàng')
               : custom ? t('basket.txt_prepay', 'Trả trước 30% khi Gem nhắn duyệt') : '' });
          finish('sent');
          return;
        }
        if (res && res.error === 'prepay_required') {
          return fail(t('basket.prepay_required',
            'Đơn này cần chuyển khoản trước. Bạn chọn “Chuyển khoản QR” giúp chúng mình nhé.'));
        }
        // A scent / size sold out (or vanished) after the page loaded
        if (res && res.error === 'bad_design') {
          return fail(t('basket.design_gone',
            'Một thiết kế trong giỏ không còn đọc được. Bạn mở lại Bàn thiết kế giúp chúng mình nhé.'));
        }
        if (res && (res.error === 'option_out' || res.error === 'need_option')) {
          return fail(t('basket.option_gone',
            'Một lựa chọn trong giỏ (mùi, cỡ…) vừa hết hàng. Bạn xem lại giỏ giúp chúng mình nhé.'));
        }
        fail(t('basket.order_failed', 'Chưa gửi được đơn. Bạn nhắn Zalo cho chúng mình nhé.'));
      }).catch(function () {
        // Mất mạng giữa chừng: không nuốt đơn của khách, đưa sang app email
        // để họ vẫn gửi được. Giỏ hàng giữ nguyên nếu họ đổi ý.
        window.location.href = 'mailto:' + CONFIG.shopEmail +
          '?subject=' + encodeURIComponent(subject) +
          '&body=' + encodeURIComponent(body);
        finish('mailto');
      });
      return;
    }

    // Không nạp được gem-db.js: vẫn gửi được đơn qua app email.
    window.location.href = 'mailto:' + CONFIG.shopEmail +
      '?subject=' + encodeURIComponent(subject) +
      '&body=' + encodeURIComponent(body);
    finish('mailto');
  }

  /* ---------- helpers ---------- */

  // Re-run the shared i18n pass over freshly injected markup
  function translate() {
    if (window.GemI18n) {
      // refresh() re-translates without saving a language choice (see i18n.js)
      if (window.GemI18n.refresh) window.GemI18n.refresh();
      else window.GemI18n.setLang(window.GemI18n.getLang());
    }
  }

  /* ======================================================================
     INIT
     ====================================================================== */
  document.addEventListener('DOMContentLoaded', function () {
    var cards = Array.prototype.slice.call(document.querySelectorAll('[data-sku]'));
    // <body data-basket>: a page with no product cards that still sells
    // (studio.html adds items through window.GemBasket below).
    if (!cards.length && !document.body.hasAttribute('data-basket')) return;

    load();
    buildWidget();
    buildPanel();
    renderWidget();

    // Also called by catalog.js for cards it builds from the database.
    function bindCard(card) {
      var sku = card.getAttribute('data-sku');
      var product = bySku(sku);
      if (!product) return;
      if (cards.indexOf(card) < 0) cards.push(card);

      // Price line + add button, so the page markup stays free of prototype bits
      var slot = card.querySelector('.gb-slot');
      if (!slot) return;
      // the text in the current language: cards catalog.js builds after the
      // page's i18n pass would otherwise stay Vietnamese until the next one
      slot.innerHTML =
        '<span class="gb-price"></span>' +
        '<button type="button" class="gb-add" data-i18n="basket.add">' + esc(t('basket.add', 'Thêm vào giỏ')) + '</button>';

      paintPrice(slot.querySelector('.gb-price'), product);

      var btn = slot.querySelector('.gb-add');
      btn.addEventListener('click', function (e) {
        e.preventDefault();
        e.stopPropagation();   // don't trigger the product lightbox behind it

        // A scent / size to pick first: that happens in the product sheet
        if (choices(bySku(sku))) {
          if (window.GemGallery && window.GemGallery.open) window.GemGallery.open(card);
          return;
        }

        var source = card.querySelector('.product-card-image') || card;
        fly(source, { sku: sku }, function () {
          addItem(sku);
          renderWidget();
          wiggle();
          if (panel.classList.contains('open') && view === 'basket') renderBasketView();
        });

        btn.classList.add('is-added');
        btn.textContent = t('basket.added', 'Đã thêm');
        setTimeout(function () {
          btn.classList.remove('is-added');
          btn.textContent = t('basket.add', 'Thêm vào giỏ');
        }, 1100);
      });
      if (liveSkus) refreshCard(card);
    }

    // Price and stock from the database; hide a card the shop no longer sells.
    function refreshCard(card) {
      var sku = card.getAttribute('data-sku');
      var p = bySku(sku);
      var slot = card.querySelector('.gb-slot');
      if (!p || !slot) return;

      // A card written in the page for a product only the database knows
      // (kit-kinusaiga is not in CATALOG): bindCard skipped it at load, so its
      // price line and button go in now. bindCard calls back here once filled.
      if (!slot.querySelector('.gb-add')) { bindCard(card); return; }

      // Món bị gỡ khỏi bảng, hoặc bị ẩn đi: giấu luôn thẻ, đừng để khách
      // đặt thứ cửa hàng không còn bán.
      if (liveSkus.indexOf(sku) < 0) { card.hidden = true; return; }

      var priceEl = slot.querySelector('.gb-price');
      if (priceEl) paintPrice(priceEl, p);

      var addBtn = slot.querySelector('.gb-add');
      if (addBtn) {
        var out = p.inStock === false;
        addBtn.disabled = out;
        addBtn.classList.toggle('is-out', out);
        if (out) {
          addBtn.removeAttribute('data-i18n');
          addBtn.textContent = t('basket.out_of_stock', 'Tạm hết hàng');
        } else if (choices(p)) {
          addBtn.removeAttribute('data-i18n');
          addBtn.textContent = chooseText(p);
        }
      }
    }

    cards.slice().forEach(bindCard);

    /* ---------- for other scripts (studio.js) ----------
       Same basket, same checkout: the studio never keeps a cart of its own. */
    window.GemBasket = {
      count: count,
      info: function (sku) {
        var p = bySku(sku);
        if (!p) return null;
        return { sku: sku, name: pName(p), price: priceLabel(p), was: wasLabel(p), inStock: p.inStock !== false,
                 image: p.image || null, cutout: p.cutout || null, shelf: p.shelf || null,
                 // the product sheet (js/gallery.js, the Studio's): choices, whose it is, notes, photos
                 options: p.options || null, consignor: p.consignor || null,
                 notes: (isEn() && p.notesEn) || p.notesVi || null,
                 // the Studio's kit tabs: which kits go together, and the line under the price
                 category: p.category || null, desc: (isEn() && p.descEn) || p.descVi || null,
                 gallery: p.gallery ? p.gallery.slice() : null };
      },
      // Skus on sale, in the shop's order — null until the database answers.
      skus: function () { return liveSkus ? liveSkus.slice() : null; },
      bindCard: bindCard,
      // what is in the basket, one entry per piece, with its picture (studio:
      // the things riding in the character's cart)
      pieces: function () { return spriteQueue().map(function (it) { return { sku: it.sku, spec: it.spec || null, html: pic(it) }; }); },
      // cut (optional): the picture of the very piece picked up in the Studio
      // opt: the key of the scent / size picked — required, and still in
      // stock, for a product with choices
      add: function (sku, sourceEl, spec, cut, opt) {
        var p = bySku(sku);
        // a design is made to order: the ready-made ones being sold out, or
        // the bag "Mẫu" to pick, don't apply to it
        if (!p || (p.inStock === false && !spec)) return false;
        if (spec && !validSpec(spec)) return false;
        if (choices(p) && !spec) {
          var c = choiceOf(p, opt);
          if (!c || c.out) return false;
        } else {
          opt = null;
        }
        if (spec || !okPic(cut)) cut = null;   // a design is its own picture
        fly(sourceEl, { sku: sku, spec: spec, opt: opt, cut: cut }, function () {
          addItem(sku, spec, cut, opt);
          renderWidget();
          wiggle();
          if (panel.classList.contains('open') && view === 'basket') renderBasketView();
        });
        return true;
      },
      // { sku: picture }: cut-outs this page has for products without one of
      // their own (the Studio: its pieces). The basket is drawn again with them.
      cutouts: function (map) {
        pageCuts = Object.create(null);
        Object.keys(map || {}).forEach(function (sku) { if (okPic(map[sku])) pageCuts[sku] = map[sku]; });
        renderWidget();
        if (panel.classList.contains('open') && view === 'basket') renderBasketView();
      },
      open: openPanel
    };

    translate();
    // No gem:langchange listener for the panel on purpose: every injected string
    // carries a data-i18n attribute, so the shared i18n pass retranslates the
    // panel in place. Re-rendering from that event would loop, since render
    // calls translate() which fires the event again.
    // The card buttons written here without a key ("Chọn mùi hương", "Tạm hết
    // hàng") are only set again — refreshCard never calls translate().
    document.addEventListener('gem:langchange', function () {
      if (liveSkus) cards.forEach(refreshCard);
    });

    // the owner's design prices (settings "design_pricing"): designs in the
    // basket are priced by them once they arrive
    if (window.GemPatch && window.GemPatch.loadPricing) {
      document.addEventListener('gem:pricing', function () {
        if (panel.classList.contains('open') && view === 'basket') renderBasketView();
        renderWidget();
      });
      window.GemPatch.loadPricing();
    }

    /* ---------- giá thật từ Supabase ----------
       Vẽ ngay bằng CATALOG trước cho trang hiện tức thì, rồi cập nhật khi
       database trả lời. Giá hiếm khi đổi nên thường không thấy nhấp nháy gì;
       còn nếu Supabase không trả lời thì trang vẫn đủ dùng, không trắng. */
    if (window.GemDB && window.GemDB.products) {
      window.GemDB.products().then(function (rows) {
        if (!mergeFromDb(rows)) return;

        var live = {};
        (rows || []).forEach(function (r) { live[r.sku] = r; });

        cards.forEach(refreshCard);
        document.dispatchEvent(new CustomEvent('gem:products', { detail: { rows: rows } }));

        // Dòng giữ lại lúc mở trang (món chỉ database biết) quay về giỏ; trùng
        // dòng vừa thêm thì cộng số lượng.
        var held = waiting.length;
        waiting.forEach(function (w) {
          var same = items.filter(function (it) { return keyOf(it) === keyOf(w); })[0];
          if (same) same.qty = Math.min(99, same.qty + w.qty); else items.push(w);
        });
        waiting = [];
        // Giỏ đang có món vừa bị gỡ/ẩn thì bỏ ra, kẻo đặt đơn sẽ lỗi sku. Món có
        // lựa chọn cũng vậy: mùi / cỡ đã hết hay không còn thì bỏ dòng đó.
        var before = items.length;
        items = items.filter(function (it) {
          if (!live[it.sku]) return false;
          var p = bySku(it.sku);
          // a design is its own "Mẫu": the bag's choices don't apply
          if (it.spec || !choices(p)) return true;
          var c = choiceOf(p, it.opt);
          return !!(c && !c.out);
        });
        if (items.length !== before || held) { save(); }
        renderWidget();
        if (panel.classList.contains('open') && view === 'basket') renderBasketView();
      }).catch(function () { /* giữ nguyên giá dự phòng */ });

      // Cấu hình thanh toán. Không đọc được thì form bỏ phần chọn cách trả
      // tiền, đơn vẫn gửi bình thường — em gái hỏi lại qua Zalo như trước.
      if (window.GemDB.paymentSettings) {
        window.GemDB.paymentSettings().then(function (cfg) {
          PAY = cfg;
          if (panel.classList.contains('open') && view === 'form') renderPanel();
        }).catch(function () { /* không có thì thôi */ });
      }
    }
  });
})();

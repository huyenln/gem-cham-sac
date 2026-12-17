/* Tin xác nhận đơn (admin → Đơn hàng), Anna 17/12/2026.
   Mẫu tin nằm ở settings 'order_messages' (nhân sự đọc / ghi, khách không
   đọc được); thiếu khoá nào thì lấy chữ gốc ở DEFAULTS. Owner sửa mẫu trong
   admin → Đơn hàng → Mẫu tin; mỗi đơn có nút "Tin xác nhận" ghép mẫu với
   thông tin đơn để chép gửi khách qua Zalo.

   Chỗ điền trong mẫu: {ten} {ma_don} {san_pham} {tien_hang} {dia_chi}
   {phi_giao} {tra_truoc} {nguong} {cach_nhan} {hen} {thanh_toan} {kit}.
   {thanh_toan} và {kit} là câu ghép sẵn (các khoá pay_* / kit*), chọn theo
   đơn. Dòng chỉ có một chỗ điền mà chỗ đó trống thì bỏ cả dòng. Chữ trong
   [ ] để nguyên: nhân sự tự điền trước khi chép. */
(function () {
  'use strict';

  var PICKUP_ADDR = 'Tự đến lấy tại studio';      // create_order ghi vào address khi p_pickup
  var MADE_TO_ORDER = ['kit-kinusaiga-theo-yeu-cau']; // = CONFIG.madeToOrder trong js/basket.js
  var KIT = /^kit-kinusaiga/;                        // mọi thẻ kit Kinusaiga (thường, Giáng Sinh, theo yêu cầu)

  // Chữ gốc = kịch bản Anna duyệt 17/12/2026 (Claude Doc "Kịch bản xác nhận đơn hàng Gem")
  var DEFAULTS = {
    ship_small:
      'Chào bạn {ten}, Gem Chạm Sắc đây. Gem đã nhận đơn {ma_don} của bạn:\n' +
      '{san_pham}\n' +
      'Tiền hàng: {tien_hang}\n' +
      'Giao tới: {dia_chi}, qua Grab/Xanh SM\n' +
      'Phí giao: khoảng {phi_giao}, bạn trả cho tài xế khi nhận\n' +
      '{thanh_toan}\n' +
      '{kit}\n' +
      'Bạn xem giúp Gem thông tin đã đúng chưa và muốn nhận vào khoảng giờ nào nhé. Bạn đồng ý là Gem gửi hàng luôn.',
    ship_big:
      'Chào bạn {ten}, Gem Chạm Sắc đây. Gem đã nhận đơn {ma_don} của bạn:\n' +
      '{san_pham}\n' +
      'Tiền hàng: {tien_hang}\n' +
      'Giao tới: {dia_chi}, qua Grab/Xanh SM\n' +
      'Phí giao: khoảng {phi_giao}, bạn trả cho tài xế khi nhận\n' +
      '{thanh_toan}\n' +
      '{kit}\n' +
      'Bạn muốn nhận vào khoảng giờ nào? Bạn đồng ý là Gem gửi hàng luôn.',
    pickup:
      'Chào bạn {ten}, Gem Chạm Sắc đây. Gem đã nhận và đang giữ đơn {ma_don} cho bạn:\n' +
      '{san_pham}\n' +
      'Tổng: {tien_hang}\n' +
      'Nhận tại: tầng 3, 114 Lê Gia Đỉnh, từ 9:00 đến 19:00 hằng ngày\n' +
      '{thanh_toan}\n' +
      '{kit}\n' +
      'Bạn định ghé ngày nào để Gem chuẩn bị sẵn nhé?',
    custom:
      'Chào bạn {ten}, Gem Chạm Sắc đây. Gem đã nhận yêu cầu {ma_don} của bạn:\n' +
      '{san_pham}\n' +
      '[Gem gửi bạn ảnh mẫu vải để duyệt / Giá Gem đề xuất: ...đ]\n' +
      '{kit}\n' +
      'Bạn duyệt xong thì chuyển trước 30% ({tra_truoc}), nội dung {ma_don}, để Gem bắt đầu làm. Phần còn lại bạn thanh toán khi nhận hàng.\n' +
      'Dự kiến xong: [dd/mm/yyyy]. Cách nhận: {cach_nhan}.',
    close:
      'Cảm ơn bạn {ten}. Đơn {ma_don} đã chốt, Gem sẽ {hen}. Có gì cần đổi, bạn nhắn Gem nhé.',

    pay_cod:     'Thanh toán: trả tiền mặt khi nhận hàng',
    pay_qr:      'Thanh toán: chuyển khoản theo mã QR, nội dung {ma_don}',
    pay_prepay:  'Đơn từ {nguong} cần chuyển khoản toàn bộ tiền hàng trước khi giao. Bạn chuyển {tien_hang} theo mã QR (trên trang đặt hàng hoặc Gem gửi kèm), nội dung {ma_don}, rồi gửi Gem ảnh chụp giao dịch nhé.',
    pay_pickup:  'Thanh toán: trả khi đến lấy, tiền mặt hoặc chuyển khoản, Gem không nhận thẻ',
    pay_paid:    'Gem đã nhận đủ {tien_hang}, cảm ơn bạn.',

    kit:         'Vải trong kit là vải vụn Gem cắt sẵn nên họa tiết có thể khác ảnh. Bạn có yêu cầu gì về tông màu vải không (ví dụ tông ấm, tông lạnh, pastel, hoặc màu muốn tránh)? Nếu không, Gem sẽ phối màu theo mẫu tranh. Bạn muốn xem ảnh vải trước khi Gem đóng kit thì nhắn Gem nhé.',
    kit_custom:  'Ngoài phần vải đã chọn, bạn có yêu cầu gì thêm về tông màu cho từng phần của tranh không?'
  };

  // Thứ tự + tên trong màn sửa mẫu và ô chọn mẫu
  var TEMPLATES = [
    ['ship_small', 'Mẫu 1. Giao tận nơi, tiền hàng dưới ngưỡng'],
    ['ship_big',   'Mẫu 2. Giao tận nơi, tiền hàng từ ngưỡng'],
    ['pickup',     'Mẫu 3. Nhận tại studio'],
    ['custom',     'Mẫu 4. Làm theo yêu cầu'],
    ['close',      'Tin chốt sau khi khách đồng ý']
  ];
  var SNIPPETS = [
    ['pay_cod',    'Câu thanh toán: trả khi nhận (mẫu 1)'],
    ['pay_qr',     'Câu thanh toán: chuyển khoản, chưa nhận tiền (mẫu 1)'],
    ['pay_prepay', 'Câu thanh toán: phải chuyển trước, chưa nhận tiền (mẫu 2)'],
    ['pay_pickup', 'Câu thanh toán: nhận tại studio (mẫu 3)'],
    ['pay_paid',   'Câu thanh toán: đã nhận đủ tiền (mẫu 1, 2, 3)'],
    ['kit',        'Câu hỏi tông màu, đơn có kit Kinusaiga (mẫu 1, 2, 3)'],
    ['kit_custom', 'Câu hỏi tông màu, kit Kinusaiga theo yêu cầu (mẫu 4)']
  ];

  function merged(saved) {
    var out = {};
    Object.keys(DEFAULTS).forEach(function (k) {
      var v = saved && typeof saved[k] === 'string' && saved[k].trim() ? saved[k] : DEFAULTS[k];
      out[k] = v;
    });
    return out;
  }

  function money(n) { return n.toLocaleString('vi-VN') + 'đ'; }

  function lineMoney(it) {
    if (it.price == null) return 'Liên hệ';
    if (it.price_max != null) return (it.price * it.qty).toLocaleString('vi-VN') + '–' + money(it.price_max * it.qty);
    return money(it.price * it.qty);
  }

  function items(o) { return o.order_items || []; }
  function isPickup(o) { return (o.address || '').trim() === PICKUP_ADDR; }
  function isMadeToOrder(o) {
    return items(o).some(function (it) {
      return /^Thiết kế riêng/.test(it.option_vi || '') || MADE_TO_ORDER.indexOf(it.sku) >= 0;
    });
  }
  function hasKit(o) { return items(o).some(function (it) { return KIT.test(it.sku || ''); }); }
  function hasCustomKit(o) { return items(o).some(function (it) { return MADE_TO_ORDER.indexOf(it.sku) >= 0; }); }
  function total(o) {
    if (o.agreed_total != null) return o.agreed_total;
    return o.has_unpriced ? null : (o.subtotal || 0);
  }
  function paid(o) {
    var t = total(o);
    return o.payment_status === 'paid' || (t != null && t > 0 && (o.amount_paid || 0) >= t);
  }

  // Mẫu hợp với đơn. threshold = settings.payment.prepay_threshold (0 = tắt)
  function pick(o, threshold) {
    if (isMadeToOrder(o)) return 'custom';
    if (isPickup(o)) return 'pickup';
    return threshold > 0 && (o.subtotal || 0) >= threshold ? 'ship_big' : 'ship_small';
  }

  function payKey(o, key) {
    if (key === 'custom' || key === 'close') return null;
    if (paid(o)) return 'pay_paid';
    if (key === 'pickup') return 'pay_pickup';
    if (key === 'ship_big') return 'pay_prepay';
    return o.payment_method === 'qr' ? 'pay_qr' : 'pay_cod';
  }

  function fill(text, vals) {
    return text.replace(/\{(\w+)\}/g, function (m, k) {
      return Object.prototype.hasOwnProperty.call(vals, k) ? vals[k] : m;
    });
  }

  /* build(order, key, tpl, opts) → chữ tin nhắn.
     opts: { threshold, fee } (fee = phí giao nhân sự gõ, số đồng; trống = [phí giao]) */
  function build(o, key, tpl, opts) {
    opts = opts || {};
    var t = total(o);
    var pickup = isPickup(o);
    var fee = opts.fee;
    var vals = {
      ten: o.name || '',
      ma_don: o.code || '',
      san_pham: items(o).map(function (it) {
        return '- ' + (it.name_vi || '') + (it.option_vi ? ' · ' + it.option_vi : '') +
               ' x ' + it.qty + ': ' + lineMoney(it);
      }).join('\n'),
      tien_hang: t != null ? money(t) : '[tổng]đ',
      dia_chi: pickup ? 'studio' : (o.address || '[địa chỉ]'),
      phi_giao: fee != null ? money(fee) : '[phí giao]đ',
      tra_truoc: t ? money(Math.round(t * 0.3 / 1000) * 1000) : '[số tiền]đ',
      nguong: money(opts.threshold || 250000),
      cach_nhan: pickup ? 'nhận tại studio, tầng 3, 114 Lê Gia Đỉnh'
                        : 'giao tận nơi tới ' + (o.address || '[địa chỉ]') + ', phí giao bạn trả cho tài xế',
      hen: pickup ? 'chờ bạn ghé vào [dd/mm/yyyy]' : 'giao vào khoảng [giờ, dd/mm/yyyy]'
    };
    var pk = payKey(o, key);
    vals.thanh_toan = pk ? fill(tpl[pk], vals) : '';
    var kitKey = key === 'custom' ? (hasCustomKit(o) ? 'kit_custom' : null)
               : key === 'close' ? null : (hasKit(o) ? 'kit' : null);
    vals.kit = kitKey ? fill(tpl[kitKey], vals) : '';

    return (tpl[key] || '').split('\n').filter(function (line) {
      var m = line.trim().match(/^\{(\w+)\}$/);
      return !(m && Object.prototype.hasOwnProperty.call(vals, m[1]) && !vals[m[1]]);
    }).map(function (line) { return fill(line, vals); }).join('\n');
  }

  window.GemOrderMsg = {
    DEFAULTS: DEFAULTS,
    TEMPLATES: TEMPLATES,
    SNIPPETS: SNIPPETS,
    merged: merged,
    pick: pick,
    build: build,
    isPickup: isPickup
  };
})();

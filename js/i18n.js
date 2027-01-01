// Gem Chạm Sắc — tiny i18n engine (VI default, EN secondary)
// No framework. Translatable text lives in the STRINGS map below, keyed by
// data-i18n attributes in the HTML:
//   data-i18n="key"        -> sets element.textContent
//   data-i18n-html="key"   -> sets element.innerHTML (use for <br>/<em>/<strong>)
//   data-i18n-attr="attr:key|attr2:key2" -> sets attributes (placeholder, alt, aria-label…)
// Language choice persists in localStorage and applies across pages.

(function () {
  'use strict';

  var STORAGE_KEY = 'gem-lang';
  var SUPPORTED = ['vi', 'en'];
  var DEFAULT = 'vi';

  var STRINGS = {
    /* ---------- SHARED: NAV ---------- */
    'nav.aria':       { vi: `Điều hướng chính`, en: `Main navigation` },
    'nav.home':       { vi: `Trang chủ`, en: `Home` },
    'nav.about':      { vi: `Về Gem`, en: `About Gem` },
    'nav.about_aria': { vi: `Mở mục Về Gem`, en: `Open the About Gem menu` },
    'nav.story':      { vi: `Câu chuyện`, en: `Our Story` },
    'nav.model':      { vi: `Mô hình`, en: `Our Model` },
    'nav.partners':   { vi: `Đối tác`, en: `Partners` },
    'nav.products':   { vi: `Sản phẩm`, en: `Products` },
    'nav.studio':     { vi: `Studio 2D`, en: `Studio 2D` },
    'nav.workshop':   { vi: `Workshop`, en: `Workshops` },
    'nav.visit':      { vi: `Ghé thăm`, en: `Visit` },
    'nav.news':       { vi: `Bản tin`, en: `Newsletter` },   /* trước chỉ có trong ban-tin.js nên trang khác không dịch */
    'nav.season':     { vi: `Season 02 đang diễn ra`, en: `Season 02 now on` },
    'nav.menu_aria':  { vi: `Mở menu`, en: `Open menu` },
    'lang.aria':      { vi: `Ngôn ngữ`, en: `Language` },

    /* ---------- SHARED: MESSAGE US (footer, mobile menu, Ghé thăm) ----------
       Kênh nhắn tin xếp theo ngôn ngữ bằng CSS (html[lang="en"]): khách Việt
       dùng Zalo trước, khách nước ngoài dùng Instagram / Messenger / email. */
    'msg.label':        { vi: `Nhắn cho Gem`, en: `Message us` },
    'msg.reply_en':     { vi: ``, en: `We reply in English.` },

    /* ---------- SHARED: FOOTER ---------- */
    'footer.contact':   { vi: `Liên hệ`, en: `Contact` },
    'footer.follow':    { vi: `Theo dõi`, en: `Follow` },
    'footer.tagline':   { vi: `Mỗi một nỗ lực dù là nhỏ bé nhất, đều đáng được trân quý.`, en: `Every effort, however small, deserves to be cherished.` },
    'footer.address':   { vi: `Tầng 3, Trung tâm Văn hóa - Thông tin và Thể thao Phường Hai Bà Trưng, 114 Lê Gia Đỉnh, Hà Nội`, en: `3rd Floor, Hai Ba Trung Ward Culture, Information & Sports Center, 114 Le Gia Dinh, Hanoi` },
    'footer.copyright': { vi: `© 2026 Gem Chạm Sắc · Hướng về NetZero 2050`, en: `© 2026 Gem Chạm Sắc · Toward NetZero 2050` },

    /* ---------- SHARED: COMMON / EMAIL FORM ---------- */
    'common.email_ph':     { vi: `email của bạn`, en: `your email` },
    'common.ml_success_h': { vi: `Cảm ơn bạn đã ghé qua.`, en: `Thank you for stopping by.` },
    'common.ml_success_p': { vi: `Chúng mình vừa gửi một email xác nhận đến hộp thư của bạn. Mở email và xác nhận để bắt đầu đồng hành cùng Gem nhé. Nếu chưa thấy, kiểm tra cả mục Spam/Promotions giúp chúng mình.`, en: `We've just sent a confirmation email to your inbox. Open it and confirm to start walking alongside Gem. If you don't see it, please check your Spam/Promotions folder too.` },
    'common.fine_print':   { vi: `Chúng mình không spam. Chỉ gửi khi thực sự có điều đáng kể.`, en: `We don't spam. We only write when there's truly something worth sharing.` },
    'common.ml_sending':   { vi: `Đang gửi...`, en: `Sending...` },
    'common.ml_error':     { vi: `Có lỗi xảy ra. Bạn thử lại sau giúp chúng mình nhé.`, en: `Something went wrong. Please try again later.` },

    /* ---------- SHARED: VALUE CARDS (home + story) ---------- */
    'values.sustainable_h': { vi: `Bền vững`, en: `Sustainable` },
    'values.sustainable_p': { vi: `Mỗi nỗ lực nhỏ, đều đáng được giữ lại.`, en: `Every small effort is worth keeping.` },
    'values.convenient_h':  { vi: `Sự tiện lợi`, en: `Convenience` },
    'values.convenient_p':  { vi: `Sống xanh dễ tiếp cận cho nhiều đối tượng.`, en: `Green living, made accessible to many.` },
    'values.creative_h':    { vi: `Sáng tạo`, en: `Creativity` },
    'values.creative_p':    { vi: `Mỗi món đồ là một cách kể chuyện riêng.`, en: `Each item tells its own story.` },
    /* ba trục trong Portfolio 2026: Văn hóa → Sáng tạo, Phát triển → Tiện lợi, Bền vững → Bền vững */
    'values.sustainable_d': { vi: `Giữ vật liệu trong vòng tuần hoàn lâu nhất có thể, và cùng các đối tác giữ không gian này ở lại lâu dài.`, en: `Keeping materials in use for as long as possible, and keeping this space going for the long run with our partners.` },
    'values.convenient_d':  { vi: `Tự tay làm, trải nghiệm văn hóa và mua sắm xanh ở cùng một nơi; thêm giáo dục và sinh kế cho cộng đồng.`, en: `Making by hand, Vietnamese culture and green shopping in one place, plus education and livelihoods for the community.` },
    'values.creative_d':    { vi: `Tái chế sáng tạo, kết hợp chất liệu truyền thống với cách làm mới, giữ nghề thủ công và nếp sống Việt qua trải nghiệm.`, en: `Creative upcycling that pairs traditional materials with new ways of making, keeping Vietnamese crafts and ways of living alive through hands-on experience.` },

    /* ---------- PAGE TITLES ---------- */
    'title.home':     { vi: `Gem Chạm Sắc · Chạm Xanh · Gửi Sắc`, en: `Gem Chạm Sắc · Chạm Xanh · Gửi Sắc` },
    'title.story':    { vi: `Câu chuyện · Gem Chạm Sắc`, en: `Our Story · Gem Chạm Sắc` },
    'title.model':    { vi: `Mô hình · Gem Chạm Sắc`, en: `Our Model · Gem Chạm Sắc` },
    'title.partners': { vi: `Đối tác · Gem Chạm Sắc`, en: `Partners · Gem Chạm Sắc` },
    'title.products': { vi: `Sản phẩm · Gem Chạm Sắc`, en: `Products · Gem Chạm Sắc` },
    'title.visit':    { vi: `Ghé thăm · Gem Chạm Sắc`, en: `Visit · Gem Chạm Sắc` },
    'title.s2':       { vi: `Season 02: A Space To Stay · Gem Chạm Sắc`, en: `Season 02: A Space To Stay · Gem Chạm Sắc` },
    'title.nf':       { vi: `Không tìm thấy trang · Gem Chạm Sắc`, en: `Page not found · Gem Chạm Sắc` },

    /* ---------- HOME ---------- */
    'home.hero_title':     { vi: `Hành trình của<br>những điều<br><span class="accent">tử tế và bền vững.</span>`, en: `A journey of<br>kind and<br><span class="accent">sustainable things.</span>` },
    'home.hero_desc':      { vi: `Một không gian tái chế sáng tạo giữa Hà Nội. Không chỉ để mua đồ: ở Gem, bạn tự tay làm và trải nghiệm văn hóa Việt.`, en: `A creative upcycling space in Hanoi. More than a shop: at Gem you make things by hand and experience Vietnamese culture.` },
    'home.hero_cta1':      { vi: `Ghé thăm Season 02`, en: `Visit Season 02` },
    'home.hero_cta2':      { vi: `Đọc câu chuyện`, en: `Read our story` },
    'home.udon_aria':      { vi: `Xem câu chuyện về Udon`, en: `See Udon's story` },
    'home.udon_alt':       { vi: `Udon - mascot của Gem Chạm Sắc`, en: `Udon — the Gem Chạm Sắc mascot` },
    'home.udon_note':      { vi: `~ đây là Udon ~`, en: `~ this is Udon ~` },
    'home.season_label':   { vi: `Season 02 · đang mở cửa`, en: `Season 02 · now open` },
    'home.season_img_alt': { vi: `Khách đang làm workshop trong studio Gem Chạm Sắc`, en: `Guests at a workshop in the Gem Chạm Sắc studio` },
    'home.season_desc':    { vi: `Một không gian để bạn ở lại lâu hơn — xem quy trình làm đồ thủ công tái chế, thử vài hoạt động nhỏ, và ngồi lại trò chuyện giữa lòng Hà Nội.`, en: `A space for you to stay a little longer — watch how recycled handmade things come to life, try a few small activities, and sit down for a chat in the heart of Hanoi.` },
    'home.season_addr':    { vi: `Tầng 3, Trung tâm Văn hóa - Thông tin và Thể thao Phường Hai Bà Trưng<br>114 Lê Gia Đỉnh, Hà Nội`, en: `3rd Floor, Hai Ba Trung Ward Culture, Information & Sports Center<br>114 Le Gia Dinh, Hanoi` },
    'home.season_until':   { vi: `Open Studio · 09:00–19:00 hàng ngày`, en: `Open Studio · 09:00–19:00 daily` },
    'home.season_cta':     { vi: `Xem chi tiết & ghé thăm`, en: `See details & visit` },
    'home.values_eyebrow': { vi: `Điều chúng mình giữ,`, en: `What we hold on to,` },
    'home.values_title':   { vi: `Ba điều làm nên Gem.`, en: `Three things that make Gem.` },
    'home.hero_where':     { vi: `Hà Nội · Open Studio 09:00–19:00 mỗi ngày`, en: `Hanoi · Open Studio 09:00–19:00 daily` },
    'home.hero_img_alt':   { vi: `Góc studio Gem Chạm Sắc: máy may, bàn làm việc và chữ Chạm Sắc trên tường`, en: `A corner of the Gem Chạm Sắc studio: sewing machine, worktable and the Chạm Sắc letters on the wall` },

    /* HOME: workshop teaser — câu Chạm Mùa hết hạn sau 27/12/2026 */
    'home.ws_eyebrow': { vi: `Workshop,`, en: `Workshops,` },
    'home.ws_title':   { vi: `Tự tay làm một món đồ.`, en: `Make something with your own hands.` },
    'home.ws_desc':    { vi: `Thiệp và sổ từ vải vụn, tranh kinusaiga, khắc gỗ, tô mặt nạ giấy bồi… Mỗi cuối tuần đến 27/12 còn có Chạm Mùa: ghé thử một workshop, chụp ảnh với mặt nạ giấy bồi, rồi ngồi lại uống trà.`, en: `Fabric-scrap cards and notebooks, kinusaiga, woodblock carving, papier-mâché masks… And every weekend until 27 Dec it's Chạm Mùa: drop in, make something, take photos with the masks and stay for tea.` },
    'home.ws_fact1':   { vi: `Đặt lúc nào cũng được, chỉ cần nhắn trước`, en: `Book any time — just message us ahead` },
    'home.ws_fact2':   { vi: `Hướng dẫn bằng tiếng Việt hoặc tiếng Anh`, en: `Taught in English or Vietnamese` },
    'home.ws_cta':     { vi: `Xem workshop & đặt lịch`, en: `See workshops & book` },
    'home.ws_img_alt': { vi: `Tranh kinusaiga đầu ngựa ghép từ vải vụn`, en: `A kinusaiga horse's head pieced from fabric scraps` },

    /* HOME: Studio 2D, ngay dưới hero (video từ tools/studio-trailer.py, js/studio-teaser.js) */
    'home.studio_eyebrow': { vi: `Studio 2D,`, en: `Studio 2D,` },
    'home.studio_title':   { vi: `Dạo một vòng studio, ngay trên màn hình.`, en: `Walk around the studio, right on your screen.` },
    'home.studio_desc':    { vi: `Chọn một nhân vật rồi đi dạo: thử phụ kiện, ghép vải vụn thành món của riêng bạn ở Bàn thiết kế, chơi phân loại rác cùng Udon và chọn quà ngay trên kệ.`, en: `Pick a character and wander: try on accessories, piece fabric scraps into something of your own at the Design table, play the waste-sorting game with Udon, and choose gifts straight off the shelves.` },
    'home.studio_real':  { vi: `Studio 2D mô phỏng studio thật của Gem ở 114 Lê Gia Đỉnh. Dạo một vòng trên màn hình, rồi ghé chơi tận nơi nhé.`, en: `Studio 2D is modelled on our real studio at 114 Le Gia Dinh, Hanoi. Look around on screen, then come and see it for real.` },
    'home.studio_cta':     { vi: `Vào Studio 2D`, en: `Enter Studio 2D` },
    'home.studio_pause':   { vi: `Tạm dừng video`, en: `Pause the video` },
    'home.studio_play':    { vi: `Phát video`, en: `Play the video` },

    'home.products_eyebrow': { vi: `Sản phẩm,`, en: `Products,` },
    'home.products_title':   { vi: `Đa dạng các sắc màu từ Gem.`, en: `A spectrum of colors from Gem.` },
    'home.products_desc':    { vi: `Mỗi sản phẩm độc bản, không cái nào giống cái nào — bởi vải vụn và đồ secondhand đều có câu chuyện riêng.`, en: `Every product is one-of-a-kind — because every fabric scrap and secondhand piece has its own story.` },
    'home.products_more':    { vi: `Khám phá tất cả sản phẩm`, en: `Explore all products` },
    'home.email_eyebrow':    { vi: `Đồng hành,`, en: `Walk with us,` },
    'home.email_title':      { vi: `Cùng nhau, một vòng đời nữa.`, en: `Together, one more life cycle.` },
    'home.email_desc':       { vi: `Để chúng mình báo bạn khi có workshop mới, khi có hoạt động ở studio, hay khi có một dự án nho nhỏ vì môi trường cần thêm bạn đồng hành.`, en: `So we can let you know about new workshops, studio happenings, or a small project for the planet that needs another companion.` },
    'home.email_mascot_alt': { vi: `Udon cười`, en: `Udon smiling` },
    'home.email_btn':        { vi: `Đăng ký`, en: `Subscribe` },
    'home.popup_close':  { vi: `Đóng`, en: `Close` },
    'home.popup_title':  { vi: `Udon`, en: `Udon` },
    'home.popup_body':   { vi: `Udon là chú chó tam thể của chủ tiệm.<br><br>Udon chưa đến cửa hàng được (chúng mình còn đang thuyết phục chủ nhà), nhưng Udon ở đây — trông website, chào mỗi ai ghé qua.`, en: `Udon is the shop owner's calico dog.<br><br>Udon can't come to the store yet (we're still convincing the landlord), but Udon is here — watching over the website, greeting everyone who drops by.` },
    'home.popup_footer': { vi: `❤ Hẹn gặp Udon ở Season 03?`, en: `❤ See Udon in Season 03?` },

    /* ---------- STORY (cau-chuyen) ---------- */
    'story.eyebrow':      { vi: `Câu chuyện`, en: `Our Story` },
    'story.hero_title':   { vi: `Từ những điều<br>không hoàn hảo.`, en: `From imperfect<br>things.` },
    'story.hero_sub':     { vi: `Gem bắt đầu từ những suy ngẫm giản dị về những điều không hoàn hảo trong cuộc sống của mỗi người.`, en: `Gem began with simple reflections on the imperfect things in everyone's life.` },
    'story.p_dear':       { vi: `Bạn đồng hành thân mến,`, en: `Dear fellow companion,` },
    'story.p1':           { vi: `Với thông điệp <strong>mọi thứ đều có thể trở thành tài nguyên quý báu</strong>, Gem Chạm Sắc gửi đến bạn những gì chân chất nhất từ việc tái chế, làm mới và tạo nên các sản phẩm bền vững.`, en: `With the message that <strong>everything can become a precious resource</strong>, Gem Chạm Sắc brings you the most honest things made from recycling, renewing, and creating sustainable products.` },
    'story.p2':           { vi: `Những phụ kiện tái chế nhỏ để bạn làm mới bản thân,<br>Những cuốn sổ đồng hành cùng bạn trên hành trình xanh,<br>Những gì đem đến cho bạn cuộc sống tiện nghi theo cách bền vững hơn…`, en: `Small recycled accessories to renew yourself,<br>Notebooks to accompany you on your green journey,<br>Things that bring you comfort in a more sustainable way…` },
    'story.quote':        { vi: `Mỗi một nỗ lực dù là nhỏ bé nhất,<br>đều đáng được trân quý.`, en: `Every effort, however small,<br>deserves to be cherished.` },
    'story.signature':    { vi: `— Gem Chạm Sắc`, en: `— Gem Chạm Sắc` },
    'story.origin_h':     { vi: `Câu chuyện bắt đầu, từ những điều không hoàn hảo.`, en: `Our story begins with imperfect things.` },
    'story.origin_p1':    { vi: `Ở Việt Nam, như một lẽ thường, người ta thường chọn những gì <em>tiện</em>.`, en: `In Vietnam, as a matter of course, people tend to choose what is <em>convenient</em>.` },
    'story.origin_p2':    { vi: `Một quán trà đá vỉa hè dễ tỉ tê đôi ba câu chuyện phiếm.<br>Một khu chợ cóc nhỏ dễ bề mua bán.<br>Một gánh hàng rong chẳng cần kệ cao, quầy rộng nhưng vừa đủ cho ngày vội vã.`, en: `A sidewalk iced-tea stall, easy for sharing a few idle stories.<br>A small street market, easy for buying and selling.<br>A street vendor's cart that needs no tall shelves or wide counters, yet is just enough for a hurried day.` },
    'story.fig_stool':     { vi: `Chiếc ghế nhựa đỏ của quán trà đá vỉa hè, trên bìa sổ vải vụn làm ở workshop Gem × BUV.`, en: `A red plastic stool from a pavement tea stall, on a fabric-scrap notebook cover made at the Gem × BUV workshop.` },
    'story.fig_stool_alt': { vi: `Hai bìa sổ vải vụn: ghế nhựa đỏ với hai phin cà phê, và cô gái áo dài ghép từ vải hoa`, en: `Two fabric-scrap notebook covers: a red plastic stool with two coffee filters, and a woman in an áo dài pieced from floral fabric` },
    'story.origin_p3':    { vi: `Không hoàn hảo, nhưng đủ gần, đủ dễ để ghé vào, đủ để ở lại, để người nhớ người thương.`, en: `Imperfect, yet close enough, easy enough to drop by, enough to linger — enough for people to remember and care for one another.` },
    'story.origin_p4':    { vi: `Có lẽ chính những điều không hoàn hảo ấy lại khiến mọi thứ trở nên nhẹ nhàng hơn, dễ dàng hơn, tiện lợi hơn.`, en: `Perhaps it is precisely these imperfect things that make everything gentler, easier, more convenient.` },
    'story.origin_callout': { vi: `<strong>Sự bền vững cũng có thể tiện lợi như vậy.</strong><br>Bắt đầu từ những gì nhỏ nhất, không cần chi phí lớn, không cần sự chuẩn bị.`, en: `<strong>Sustainability can be just as convenient.</strong><br>Starting from the smallest things — no big costs, no preparation needed.` },
    'story.dir_eyebrow':  { vi: `Định hướng,`, en: `Our direction,` },
    'story.dir_title':    { vi: `Chúng mình đi đến đâu, và bằng cách nào.`, en: `Where we're going, and how.` },
    'story.mission_h':    { vi: `Cho mọi thứ một vòng đời mới.`, en: `Give everything a new life cycle.` },
    'story.mission_p':    { vi: `Chúng mình thu gom, làm sạch, sửa chữa và tái chế những gì tưởng đã cũ: vải vụn, quần áo secondhand, giấy tái chế, đồ qua sử dụng — để chúng tiếp tục sống thêm nhiều vòng đời mới, theo những cách rất riêng.`, en: `We collect, clean, repair, and recycle what seems old: fabric scraps, secondhand clothes, recycled paper, used items — so they can keep living many new life cycles, in their own special ways.` },
    'story.vision_h':     { vi: `Định hướng doanh nghiệp xanh.`, en: `Toward a green enterprise.` },
    'story.vision_p':     { vi: `Gem Chạm Sắc là một cửa hàng nhỏ theo mô hình kinh tế tuần hoàn, có định hướng phát triển thành doanh nghiệp xã hội trong tương lai. Dù ở bất kỳ mô hình nào, chúng mình vẫn duy trì các hoạt động dạy nghề miễn phí, tủ đồ cộng đồng, và các dự án vì phát triển bền vững.`, en: `Gem Chạm Sắc is a small shop built on the circular economy model, with the aim of growing into a social enterprise in the future. Whatever the model, we keep running free craft classes, the community wardrobe, and projects for sustainable development.` },
    'story.values_h':     { vi: `Ba điều chúng mình giữ.`, en: `Three things we hold on to.` },
    'story.commit_eyebrow': { vi: `Cam kết của chúng mình,`, en: `Our commitments,` },
    'story.commit_title': { vi: `Có những điều chúng mình làm mỗi ngày.`, en: `There are things we do every day.` },
    'story.commit_sub':   { vi: `Bắt đầu từ những gì nhỏ nhất, không cần chi phí lớn, không cần sự chuẩn bị.`, en: `Starting from the smallest things — no big costs, no preparation needed.` },
    'story.c1_h':   { vi: `Đồng hành cùng 17 SDGs`, en: `Walking alongside the 17 SDGs` },
    'story.c1_p':   { vi: `Chúng mình đồng thuận với 17 Mục tiêu Phát triển Bền vững do Liên Hợp Quốc đưa ra. Mô hình của Gem Chạm Sắc đặc biệt gắn với:`, en: `We embrace the 17 Sustainable Development Goals set out by the United Nations. Gem Chạm Sắc's model is especially tied to:` },
    'story.c1_li1': { vi: `SDG 12 — Tiêu thụ và sản xuất có trách nhiệm`, en: `SDG 12 — Responsible consumption and production` },
    'story.c1_li2': { vi: `SDG 13 — Hành động vì khí hậu`, en: `SDG 13 — Climate action` },
    'story.c1_li3': { vi: `SDG 5 — Bình đẳng giới`, en: `SDG 5 — Gender equality` },
    'story.c1_li4': { vi: `SDG 8 — Việc làm bền vững`, en: `SDG 8 — Decent work and economic growth` },
    'story.c2_h':   { vi: `Hướng về NetZero 2050`, en: `Toward NetZero 2050` },
    'story.c2_p':   { vi: `Việt Nam đặt mục tiêu phát thải ròng bằng không vào năm 2050. Chúng mình ủng hộ và phấn đấu cho mục tiêu này, với định hướng phát triển Gem Chạm Sắc thành một doanh nghiệp xã hội — nơi mỗi quyết định nhỏ về nguyên liệu, công nghệ in, bao bì đều hướng đến giảm phát thải.`, en: `Vietnam aims for net-zero emissions by 2050. We support and strive toward this goal, working to grow Gem Chạm Sắc into a social enterprise — where every small decision about materials, printing technology, and packaging is made to reduce emissions.` },
    'story.c3_h':   { vi: `5% lợi nhuận quay về cộng đồng`, en: `5% of profit goes back to the community` },
    'story.c3_p':   { vi: `Mỗi món đồ tái chế bán đi, chúng mình giữ lại 5% lợi nhuận. Một phần dành cho lớp dạy nghề miễn phí. Một phần cho những dự án vì môi trường. Một phần cho tủ đồ cộng đồng, nơi ai cần có thể ghé lấy. Không nhiều, nhưng đều đặn, mỗi ngày.`, en: `For every upcycled piece sold, we set aside 5% of the profit. Part goes to free craft classes, part to environmental projects, and part to the community wardrobe, where anyone in need can drop by and take something. Not much, but steady, every day.` },
    'story.c4_h':   { vi: `Một vòng đời, rồi một vòng đời nữa`, en: `One life cycle, then another` },
    'story.c4_p':   { vi: `Gem Chạm Sắc bắt đầu từ những điều đã cũ: mảnh vải vụn còn sót lại, quần áo secondhand, giấy tái chế, những món đồ đã qua sử dụng. Chúng mình nhặt nhạnh, làm sạch, sửa chữa, tái chế — rồi gửi chúng đi tiếp, bằng sự thủ công và những cách rất riêng.`, en: `Gem Chạm Sắc begins with old things: leftover fabric scraps, secondhand clothes, recycled paper, used items. We gather, clean, repair, and recycle them — then send them onward, by hand and in our own special ways.` },
    'story.quote_inline': { vi: `Mỗi một nỗ lực dù là nhỏ bé nhất, đều đáng được trân quý.`, en: `Every effort, however small, deserves to be cherished.` },
    'story.cta_h':  { vi: `Đến và bắt đầu hành trình.`, en: `Come and begin the journey.` },
    'story.cta_p':  { vi: `Season 02 đang mở cửa — một không gian để bạn ở lại lâu hơn, chờ bạn ghé thăm.`, en: `Season 02 is open — a space for you to stay a little longer, waiting for your visit.` },
    'story.cta_btn':{ vi: `Ghé thăm Gem Chạm Sắc`, en: `Visit Gem Chạm Sắc` },

    /* ---------- MODEL (mo-hinh) ---------- */
    'model.eyebrow':   { vi: `Mô hình`, en: `Our Model` },
    'model.hero_title':{ vi: `Sản phẩm tuần hoàn.`, en: `Circular products.` },
    'model.hero_sub':  { vi: `Mô hình kinh tế tuần hoàn tại Gem Chạm Sắc — 5 bước, một vòng đời mới.`, en: `The circular economy model at Gem Chạm Sắc — 5 steps, one new life cycle.` },
    'model.s1_h': { vi: `Thu gom`, en: `Collect` },
    'model.s1_p': { vi: `Vải vụn từ các nhà may địa phương ở Hà Nội, quần áo 2hand, giấy cũ và đồ cũ còn giá trị sử dụng.`, en: `Fabric scraps from local tailors in Hanoi, secondhand clothes, old paper and used things that still have life in them.` },
    'model.s2_h': { vi: `Chọn lọc & Xử lý`, en: `Sort & Process` },
    'model.s2_p': { vi: `Phân loại, làm sạch, cắt, xử lý và chuẩn bị nguyên liệu.`, en: `Sorting, cleaning, cutting, treating, and preparing materials.` },
    'model.s3_h': { vi: `Tái chế & Tái sinh`, en: `Recycle & Renew` },
    'model.s3_p': { vi: `Tái chế thành sản phẩm mới, tân trang, sửa chữa.`, en: `Recycling into new products, refurbishing, repairing.` },
    'model.s4_h': { vi: `Bán ra`, en: `Sell` },
    'model.s4_p': { vi: `Đưa sản phẩm đến tay người dùng.`, en: `Bringing products into people's hands.` },
    'model.s5_h': { vi: `Tái sinh lần nữa`, en: `Renew once more` },
    'model.s5_p': { vi: `Biến thành sản phẩm mới hoặc gửi đến người khác.`, en: `Turned into new products or passed on to someone else.` },
    'model.s1_at':   { vi: `Tại Gem: không gian phân loại vải vụn`, en: `At Gem: the fabric sorting space` },
    'model.s2_at':   { vi: `Tại Gem: không gian phân loại vải vụn`, en: `At Gem: the fabric sorting space` },
    'model.s3_at':   { vi: `Tại Gem: workshop tái chế`, en: `At Gem: upcycling workshops` },
    'model.s4_at':   { vi: `Tại Gem: quà tặng xanh & giải pháp xanh`, en: `At Gem: green gifts & green solutions` },
    'model.s5_at':   { vi: `Tại Gem: tủ đồ cộng đồng · Cũ người mới ta`, en: `At Gem: the community wardrobe · pre-loved clothes` },
    'model.loop_note': { vi: `Cả vòng tuần hoàn diễn ra ngay tại studio của Gem. Bạn có thể ghé xem quy trình hoặc tự tay làm.`, en: `The whole loop happens right in Gem's studio. Come and watch the process or make something by hand.` },

    /* MODEL: hoạt động nổi bật (Portfolio 2026, trang 05) */
    'model.act_eyebrow':   { vi: `Điểm tin,`, en: `In brief,` },
    'model.act_title':     { vi: `Hoạt động nổi bật.`, en: `What's going on at Gem.` },
    'model.act1_h':        { vi: `Workshop tái chế`, en: `Upcycling workshops` },
    'model.act1_p':        { vi: `Cho trường học, tổ chức và cá nhân: khâu tái chế, sổ vải vụn, kinusaiga, thiệp vải vụn…`, en: `For schools, organisations and individuals: upcycled sewing, fabric-scrap notebooks, kinusaiga, fabric-scrap cards…` },
    'model.act1_link':     { vi: `Xem các workshop`, en: `See the workshops` },
    'model.act1_alt':      { vi: `Sinh viên BUV chọn vải vụn trong buổi workshop tái chế`, en: `BUV students picking fabric scraps at an upcycling workshop` },
    'model.act2_h':        { vi: `Quà tặng xanh & giải pháp xanh`, en: `Green gifts & green solutions` },
    'model.act2_p':        { vi: `Quà tặng từ vải vụn và giấy tái chế cho cá nhân, sự kiện và doanh nghiệp. Nhận đặt làm theo yêu cầu.`, en: `Gifts made from fabric scraps and recycled paper for individuals, events and companies. Made to order.` },
    'model.act2_alt':      { vi: `Túi vải xanh đính hoa sen và chuồn chuồn bằng vải vụn`, en: `A green fabric bag with a lotus and a dragonfly made from scraps` },
    'model.act3_h':        { vi: `Góc “Cũ người mới ta”`, en: `The “Cũ người mới ta” corner` },
    'model.act3_p':        { vi: `Quần áo 2hand chọn lọc kỹ, được tân trang trước khi lên kệ.`, en: `Carefully chosen secondhand clothes, refreshed before they reach the rack.` },
    'model.act3_alt':      { vi: `Bàn may trong studio Gem Chạm Sắc`, en: `The sewing table in the Gem Chạm Sắc studio` },
    'model.act4_h':        { vi: `Không gian phân loại vải vụn`, en: `The fabric sorting space` },
    'model.act4_p':        { vi: `Vải vụn lấy từ các nhà may địa phương ở Hà Nội, được phân loại và làm sạch trước khi thành sản phẩm hoặc nguyên liệu cho workshop.`, en: `Scraps from local tailors in Hanoi are sorted and cleaned before they become products or workshop materials.` },
    'model.act4_alt':      { vi: `Kệ gỗ với những rổ vải vụn đã phân loại theo màu`, en: `Wooden shelves with baskets of fabric scraps sorted by colour` },
    'model.act5_h':        { vi: `Văn hóa · nghệ thuật · tái chế sáng tạo`, en: `Culture, art & creative upcycling` },
    'model.act5_p':        { vi: `Gem cùng Cool Vietnam và Âm Nhạc Vân Long chia sẻ một không gian: thủ công Việt, âm nhạc truyền thống và tái chế sáng tạo ở cùng một nơi.`, en: `Gem shares the space with Cool Vietnam and Âm Nhạc Vân Long: Vietnamese crafts, traditional music and creative upcycling under one roof.` },
    'model.act5_alt':      { vi: `Mọi người mặc áo dài ngồi quanh mâm cỗ trong đêm Đón Trăng ở studio`, en: `Guests in áo dài around a Mid-Autumn tray at the Moon Festival night in the studio` },
    'model.comm_eyebrow': { vi: `Định hướng cộng đồng,`, en: `For the community,` },
    'model.comm_title':   { vi: `Đang làm, và đang hướng đến.`, en: `What we do, and where we're headed.` },
    'model.doing_label':  { vi: `ĐANG LÀM`, en: `WHAT WE DO` },
    'model.doing_h':      { vi: `Những gì chúng mình vận hành mỗi ngày.`, en: `What we run every day.` },
    'model.doing_li1':    { vi: `<strong style="color: var(--ink-dark);">Tủ đồ cộng đồng</strong> — Nếu bạn cần, bạn lấy. Nếu chưa cần, bạn để lại cho người khác.`, en: `<strong style="color: var(--ink-dark);">Community wardrobe</strong> — If you need something, take it. If you don't, leave something for someone else.` },
    'model.doing_li2':    { vi: `<strong style="color: var(--ink-dark);">Hỗ trợ ký gửi thủ công</strong> — Nhận sản phẩm thủ công, tái chế, độc bản từ những người làm thủ công nhỏ lẻ/bền vững. Phí ký gửi 15%.`, en: `<strong style="color: var(--ink-dark);">Handmade consignment support</strong> — We take in handmade, recycled, one-of-a-kind products from small, sustainable makers. 15% consignment fee.` },
    'model.doing_li3':    { vi: `<strong style="color: var(--ink-dark);">Nhận ký gửi sản phẩm Gem cũ</strong> — Nhận lại các món đồ bạn đã mua tại Gem mà muốn trao cho nó một vòng đời mới. Phí ký gửi 5–10%.`, en: `<strong style="color: var(--ink-dark);">Consignment of old Gem items</strong> — We take back items you bought at Gem that you'd like to give a new life cycle. 5–10% consignment fee.` },
    'model.doing_li4':    { vi: `<strong style="color: var(--ink-dark);">5% lợi nhuận trích lại</strong> — Cho các dự án vì môi trường và các hoạt động cộng đồng nhỏ.`, en: `<strong style="color: var(--ink-dark);">5% of profit set aside</strong> — For environmental projects and small community activities.` },
    'model.doing_li5':     { vi: `<strong style="color: var(--ink-dark);">Lớp khâu vá tái chế miễn phí</strong> — 4 buổi khâu vá tái chế căn bản (29/07 – 19/08/2026), cùng Trung tâm Văn hóa – Thông tin và Thể thao phường Hai Bà Trưng.`, en: `<strong style="color: var(--ink-dark);">Free upcycled sewing class</strong> — 4 sessions of basic upcycled sewing (29 Jul – 19 Aug 2026), with the Hai Bà Trưng Ward Culture, Information & Sports Centre.` },
    'model.toward_label': { vi: `ĐANG HƯỚNG ĐẾN`, en: `WHERE WE'RE HEADED` },
    'model.toward_h':     { vi: `Những gì chúng mình đang chuẩn bị.`, en: `What we're preparing.` },
    'model.toward_li1':   { vi: `<strong style="color: var(--ink-dark);">Lớp dạy nghề miễn phí</strong> — Cho phụ nữ trung niên, người trẻ, người khuyết tật — mở ra cơ hội tiếp cận công việc làm thủ công.`, en: `<strong style="color: var(--ink-dark);">Free vocational classes</strong> — For middle-aged women, young people, and people with disabilities — opening access to handmade work.` },
    'model.toward_li2':   { vi: `<strong style="color: var(--ink-dark);">Duy trì không gian văn hóa sáng tạo mở</strong> — Một không gian mở cửa hằng ngày, nơi ai tới cũng có thể cho đồ cũ một vòng đời mới, trải nghiệm văn hóa Việt và sống xanh theo cách gần gũi nhất.`, en: `<strong style="color: var(--ink-dark);">An open space for culture and creativity</strong> — A space open every day, where anyone can give old things a new life, experience Vietnamese culture and live green in the most everyday way.` },
    'model.toward_li3':   { vi: `<strong style="color: var(--ink-dark);">Doanh nghiệp xã hội</strong> — Phát triển Gem thành một doanh nghiệp xã hội với tác động đo lường được trong 2–5 năm tới.`, en: `<strong style="color: var(--ink-dark);">Social enterprise</strong> — Growing Gem into a social enterprise with measurable impact over the next 2–5 years.` },
    'model.road_eyebrow': { vi: `Hành trình,`, en: `The journey,` },
    'model.road_title':   { vi: `Bốn season của Gem.`, en: `Gem's four seasons.` },
    'model.road_sub':     { vi: `Mỗi season là một chương mới trong hành trình chúng mình cùng nhau tạo nên.`, en: `Each season is a new chapter in the journey we create together.` },
    'model.s1_dur': { vi: `5 tháng`, en: `5 months` },
    'model.s1_l1': { vi: `Trải nghiệm sống bền vững`, en: `Experience sustainable living` },
    'model.s1_l2': { vi: `Tham gia workshop miễn phí`, en: `Join free workshops` },
    'model.s1_l3': { vi: `Kết nối cộng đồng đầu tiên`, en: `Connect with the first community` },
    'model.s1_l4': { vi: `Thử nghiệm & học hỏi`, en: `Experiment & learn` },
    'model.s2_dur': { vi: `không gian dài hạn`, en: `a long-term space` },
    'model.s2_l1': { vi: `Workshop & lớp học định kỳ`, en: `Regular workshops & classes` },
    'model.s2_l2': { vi: `Góc đọc, viết & làm thủ công`, en: `A corner to read, write & make` },
    'model.s2_l3': { vi: `Ký gửi & tái chế`, en: `Consignment & recycling` },
    'model.s2_l4': { vi: `Gặp gỡ & giao lưu thường xuyên`, en: `Regular meetups & exchanges` },
    'model.s3_dur': { vi: `mở rộng cộng đồng`, en: `expanding the community` },
    'model.s3_l1': { vi: `Swap market & flea market`, en: `Swap market & flea market` },
    'model.s3_l2': { vi: `Kết nối maker & artist local`, en: `Connecting local makers & artists` },
    'model.s3_l3': { vi: `Dự án cộng đồng & môi trường`, en: `Community & environmental projects` },
    'model.s3_l4': { vi: `Sống tuần hoàn mỗi ngày`, en: `Circular living, every day` },
    'model.s4_dur': { vi: `tác động bền vững`, en: `lasting impact` },
    'model.s4_l1': { vi: `Đào tạo kỹ năng & nghề thủ công`, en: `Skills & craft training` },
    'model.s4_l2': { vi: `Hợp tác cùng tổ chức, doanh nghiệp`, en: `Partnering with organizations & businesses` },
    'model.s4_l3': { vi: `Product & material innovation`, en: `Product & material innovation` },
    'model.s4_l4': { vi: `Lan tỏa lối sống bền vững`, en: `Spreading sustainable living` },
    'model.road_callout': { vi: `<strong>Season nào cũng cần bạn.</strong><br>Chúng mình đang ở Season 02 — một không gian để ở lại. Dù bạn ghé qua ở season nào, bạn cũng là một phần quan trọng của hành trình này.`, en: `<strong>Every season needs you.</strong><br>We're now in Season 02 — a space to stay. Whichever season you drop by, you are an important part of this journey.` },

    /* MODEL: mốc 2026, đối tác, hợp tác (Portfolio 2026, trang 05, 07, 08) */
    'model.ms_eyebrow':    { vi: `Mốc 2026,`, en: `2026 milestones,` },
    'model.ms_title':      { vi: `Những gì đã diễn ra.`, en: `What's happened so far.` },
    'model.ms1_d':         { vi: `29/07 – 19/08`, en: `29 Jul – 19 Aug` },
    'model.ms1_p':         { vi: `Lớp khâu vá tái chế căn bản: 4 buổi miễn phí, cùng Trung tâm Văn hóa – Thông tin và Thể thao phường Hai Bà Trưng.`, en: `Basic upcycled sewing class: 4 free sessions with the ward's Culture, Information & Sports Centre.` },
    'model.ms2_d':         { vi: `03/08`, en: `3 Aug` },
    'model.ms2_p':         { vi: `Gian hàng tại BUV Sustainability Fair 2026.`, en: `A stall at the BUV Sustainability Fair 2026.` },
    'model.ms3_d':         { vi: `07/08`, en: `7 Aug` },
    'model.ms3_p':         { vi: `Gem × BUV: workshop tái chế cho 40 sinh viên.`, en: `Gem × BUV: an upcycling workshop for 40 students.` },
    'model.ms4_d':         { vi: `09/08`, en: `9 Aug` },
    'model.ms4_p':         { vi: `Gian hàng Ngày Quốc tế Thanh niên 2026 tại Lotte Mall Westlake, chương trình do Liên Hợp Quốc tổ chức.`, en: `A stall at International Youth Day 2026 at Lotte Mall Westlake, a United Nations programme.` },
    'model.ms5_d':         { vi: `28/08`, en: `28 Aug` },
    'model.ms5_p':         { vi: `Tham gia sự kiện mừng 81 năm Ngày Truyền thống ngành Văn hóa.`, en: `At the event marking 81 years of the Culture Sector's Traditional Day.` },
    'model.ms6_d':         { vi: `25/09 – 27/12`, en: `25 Sep – 27 Dec` },
    'model.ms6_p':         { vi: `Chạm Mùa: workshop cuối tuần, mở màn bằng workshop Đón Trăng miễn phí.`, en: `Chạm Mùa: weekend workshops, opened by a free Moon Festival workshop.` },
    'model.ph1':           { vi: `BUV Sustainability Fair · 03/08`, en: `BUV Sustainability Fair · 3 Aug` },
    'model.ph1_alt':       { vi: `Gian hàng Gem Chạm Sắc đông khách tại BUV Sustainability Fair 2026`, en: `Visitors crowding the Gem Chạm Sắc stall at the BUV Sustainability Fair 2026` },
    'model.ph2':           { vi: `Gem × BUV · 07/08`, en: `Gem × BUV · 7 Aug` },
    'model.ph2_alt':       { vi: `Bốn bạn sinh viên BUV khoe những tấm ghép vải vụn vừa làm`, en: `Four BUV students showing the fabric-scrap collages they made` },
    'model.ph3':           { vi: `Ngày Quốc tế Thanh niên · 09/08`, en: `International Youth Day · 9 Aug` },
    'model.ph3_alt':       { vi: `Gian hàng Gem Chạm Sắc tại Lotte Mall Westlake với túi, sổ và mặt nạ giấy bồi`, en: `The Gem Chạm Sắc stall at Lotte Mall Westlake with bags, notebooks and papier-mâché masks` },
    'model.ph4':           { vi: `Đón Trăng, mở màn Chạm Mùa · 25/09`, en: `Moon Festival night, Chạm Mùa opening · 25 Sep` },
    'model.ph4_alt':       { vi: `Hai bạn mặc áo truyền thống, một bạn cầm quạt, một bạn đội nón lá, trong đêm Đón Trăng ở studio`, en: `Two guests in traditional dress, one with a palm-leaf fan and one in a conical hat, at the Moon Festival night in the studio` },
    /* ---------- ĐỐI TÁC (doi-tac.html; the lists below keep their model.* keys) ---------- */
    'partners.eyebrow':    { vi: `Đối tác`, en: `Partners` },
    'partners.hero_title': { vi: `Những người đi cùng Gem.`, en: `The people walking with Gem.` },
    'partners.hero_sub':   { vi: `Các đơn vị, thương hiệu và người làm nghề đang cùng chúng mình làm Season 02, và những cách để bạn cùng tham gia.`, en: `The organisations, brands and makers building Season 02 with us, and the ways you can join in.` },
    'model.pt1_name':      { vi: `Trung tâm Văn hóa – Thông tin và Thể thao phường Hai Bà Trưng`, en: `Hai Bà Trưng Ward Culture, Information & Sports Centre` },
    'model.pt1_p':         { vi: `Nơi đặt không gian của Gem. Đơn vị tổ chức lớp khâu vá tái chế căn bản (Gem là đối tác tổ chức) và sự kiện Ngày Truyền thống ngành Văn hóa 28/08.`, en: `Home of Gem's space. Organiser of the basic upcycled sewing class, with Gem as co-organiser, and of the Culture Sector Traditional Day event on 28 Aug.` },
    'model.pt2_p':         { vi: `Âm nhạc truyền thống: giữ gìn tinh hoa, kết nối đam mê. Cùng Gem kiến tạo Season 02 và Chạm Mùa.`, en: `Traditional Vietnamese music and the people who keep it alive. Co-creator of Season 02 and Chạm Mùa with Gem.` },
    'model.pt3_p':         { vi: `Thủ công Việt Nam, kỹ năng sáng tạo, giao lưu văn hóa. Cùng Gem kiến tạo Season 02 và Chạm Mùa.`, en: `Vietnamese crafts, creative skills and cultural exchange. Co-creator of Season 02 and Chạm Mùa with Gem.` },
    'model.pt_other':      { vi: `Đối tác khác`, en: `Other partners` },
    'model.pt_consign':    { vi: `Ký gửi sản phẩm`, en: `Consignment` },
    'model.pt_buv_r':        { vi: `Workshop & gian hàng, 08/2026`, en: `Workshop & stall, Aug 2026` },
    'model.pt_tailors':    { vi: `Các nhà may địa phương`, en: `Local tailors` },
    'model.pt_tailors_r':  { vi: `Nguồn vải vụn`, en: `Our fabric scraps` },
    'model.pt_makers':     { vi: `Các nhà sáng tạo địa phương`, en: `Local makers` },
    'model.pt_makers_r':   { vi: `Ký gửi sản phẩm thủ công`, en: `Handmade consignment` },
    'model.co_eyebrow':    { vi: `Hợp tác,`, en: `Work with us,` },
    'model.co_title':      { vi: `Các gói hợp tác.`, en: `Ways to work together.` },
    'model.co_sub':        { vi: `Gem Chạm Sắc mở cửa với cá nhân, nhóm và tổ chức cùng mong muốn về lối sống bền vững, sáng tạo và tiêu dùng có trách nhiệm.`, en: `Gem Chạm Sắc is open to individuals, groups and organisations who care about sustainable living, creativity and responsible consumption.` },
    'model.co_for':        { vi: `Dành cho`, en: `For` },
    'model.co_gives':      { vi: `Gem cung cấp`, en: `Gem provides` },
    'model.co1_h':         { vi: `Workshop cho trường học & tổ chức`, en: `Workshops for schools & organisations` },
    'model.co1_for':       { vi: `Trường học, đại học, doanh nghiệp và tổ chức có chương trình về bền vững.`, en: `Schools, universities, companies and organisations running sustainability programmes.` },
    'model.co1_gives':     { vi: `Nội dung theo chủ đề, vật liệu tái chế, người hướng dẫn, dụng cụ và trạm làm việc chung.`, en: `Theme-based content, upcycled materials, instructors, tools and shared workstations.` },
    'model.co2_h':         { vi: `Quà tặng xanh & giải pháp xanh`, en: `Green gifts & green solutions` },
    'model.co2_for':       { vi: `Doanh nghiệp, sự kiện và cá nhân.`, en: `Companies, events and individuals.` },
    'model.co2_gives':     { vi: `Quà tặng từ vải vụn và giấy tái chế, đặt làm theo yêu cầu.`, en: `Gifts made from fabric scraps and recycled paper, made to order.` },
    'model.co3_h':         { vi: `Dự án cộng đồng & môi trường`, en: `Community & environmental projects` },
    'model.co3_for':       { vi: `Tổ chức phi chính phủ, dự án phát triển, nhóm cộng đồng.`, en: `NGOs, development projects and community groups.` },
    'model.co3_gives':     { vi: `Workshop, vật liệu tái chế và người hướng dẫn cho các chương trình giáo dục bền vững, sinh kế và sự kiện cộng đồng.`, en: `Workshops, upcycled materials and instructors for sustainability education, livelihood and community-event programmes.` },
    'model.co4_h':         { vi: `Không gian, trưng bày & ký gửi`, en: `Space, display & consignment` },
    'model.co4_for':       { vi: `Nhóm, dự án và thương hiệu nhỏ cùng hướng.`, en: `Groups, projects and small brands with shared values.` },
    'model.co4_gives':     { vi: `Góc trưng bày tại studio; nhận ký gửi sản phẩm thủ công, tái chế, độc bản; tủ đồ cộng đồng.`, en: `A display corner in the studio; consignment for handmade, upcycled, one-of-a-kind pieces; the community wardrobe.` },
    'model.co_cta':        { vi: `Muốn cùng làm điều gì đó? Nhắn cho chúng mình.`, en: `Want to do something together? Get in touch.` },
    'model.co_zalo':       { vi: `Nhắn Zalo`, en: `Message on Zalo` },

    /* ---------- PRODUCTS (san-pham) ---------- */
    'products.eyebrow':   { vi: `Sản phẩm`, en: `Products` },
    'products.hero_title':{ vi: `Đa dạng các sắc màu từ Gem.`, en: `A spectrum of colors from Gem.` },
    'products.hero_sub':  { vi: `Các sản phẩm tại Gem có tính chất <em>độc bản</em> — mẫu mã, họa tiết, chất liệu không giống nhau, tùy thuộc vào vải vụn và đồ secondhand. Mời bạn ghé cửa hàng để xem & chọn trực tiếp.`, en: `Products at Gem are <em>one-of-a-kind</em> — designs, patterns, and materials all differ, depending on the fabric scraps and secondhand pieces. Come to the store to see & choose in person.` },
    'products.toc_title': { vi: `Danh mục`, en: `Categories` },
    'products.toc_kit':     { vi: `Kit DIY Kinusaiga`, en: `DIY Kinusaiga kit` },
    'products.toc_fabric':  { vi: `Phụ kiện vải vụn`, en: `Fabric-scrap accessories` },
    'products.toc_vpp':     { vi: `Văn phòng phẩm`, en: `Stationery` },
    'products.toc_2hand':   { vi: `Quần áo 2hand`, en: `2hand clothing` },
    'products.toc_gom':     { vi: `Gốm sứ Nhật`, en: `Japanese ceramics` },
    'products.toc_setqua':  { vi: `Set quà`, en: `Gift sets` },
    'products.toc_consign': { vi: `Hàng ký gửi`, en: `On consignment` },
    'products.toc_service': { vi: `Dịch vụ`, en: `Services` },
    'products.toc_service_full': { vi: `Dịch vụ đặc biệt`, en: `Special services` },
    // Kit DIY Kinusaiga (13/11/2026): intro, tutorial video, what's in the box, the kit card.
    // The EPS foam is "tái sử dụng" / "reused", never "tái chế" / "recycled".
    'products.kit_h':        { vi: `Kit DIY Kinusaiga`, en: `DIY Kinusaiga kit` },
    'products.kit_tag':      { vi: `— tự tay làm tranh từ vải vụn`, en: `— make a picture from fabric scraps` },
    'products.kit_lead':     { vi: `Kinusaiga tái chế là sáng tạo của Gem từ nghệ thuật làm tranh nhét vải, không cần khâu, nguyên bản của Nhật Bản. Bộ kit có sẵn nền xốp tái sử dụng đã tạo rãnh, phủ keo, vải vụn cắt sẵn và dụng cụ: bạn chọn màu, dán vải rồi nhét mép vải vào rãnh.`, en: `Recycled Kinusaiga is Gem's own take on the original Japanese art of no-sew fabric pictures. The kit comes with a reused foam board, already grooved and coated with adhesive, pre-cut fabric scraps and the tools: pick your colours, stick the fabric on and tuck the edges into the grooves.` },
    'products.kit_video_cap':{ vi: `Video hướng dẫn · 3 phút · chữ Việt và Anh`, en: `Video guide · 3 min · Vietnamese and English text` },
    'products.kit_video_aria':{ vi: `Video hướng dẫn làm tranh Kinusaiga với bộ kit của Gem`, en: `Video guide: making a Kinusaiga picture with Gem's kit` },
    'products.kit_video_fallback':{ vi: `Trình duyệt chưa phát được video.`, en: `Your browser can't play this video.` },
    // "7749 tips" (23/12/2026): tucking tips video, same names as in the video
    'products.tips_h':      { vi: `7749 tips làm tranh nhét vải`, en: `7749 tips for tucked-fabric art` },
    'products.tips_lead':   { vi: `Bắt đầu với 9 tips đầu tiên. Chọn một tip để xem ngay đoạn đó.`, en: `Starting with the first 9. Pick a tip to jump to it.` },
    'products.tips_cap':    { vi: `Video tips · 4 phút · chữ Việt và Anh`, en: `Tips video · 4 min · Vietnamese and English text` },
    'products.tips_aria':   { vi: `Video 7749 tips làm tranh nhét vải của Gem`, en: `Gem's video: 7749 tips for tucked-fabric art` },
    'products.tips_1':      { vi: `Dùng giấy làm rập`, en: `Use the paper as a pattern` },
    'products.tips_2':      { vi: `Nhét góc nhọn`, en: `Tucking sharp corners` },
    'products.tips_3':      { vi: `Làm diềm vải nổi`, en: `Making a raised ruffle` },
    'products.tips_4':      { vi: `Khoét vải quanh cốc`, en: `Cutting around a cup` },
    'products.tips_5':      { vi: `Thay vải không cần gỡ`, en: `Replace fabric without removing it` },
    'products.tips_6':      { vi: `Gỡ vải cũ, thay vải mới`, en: `Swapping out the old fabric` },
    'products.tips_7':      { vi: `Gập đôi vải mỏng`, en: `Doubling up thin fabric` },
    'products.tips_8':      { vi: `Dùng hai mặt vải tạo lớp`, en: `Layering with both sides of the fabric` },
    'products.tips_9':      { vi: `Vải dễ nhăn, bị cộm`, en: `Fabric that creases or bunches` },
    'products.kit_box_h':    { vi: `Trong bộ kit`, en: `What's in the kit` },
    'products.kit_i1':       { vi: `<strong>Nền xốp tái sử dụng</strong> đã bọc viền vải bò, tạo rãnh, phủ keo`, en: `<strong>Reused foam board</strong>, denim-edged, grooved and coated with adhesive` },
    'products.kit_i2':       { vi: `<strong>Vải vụn nhiều màu</strong> Gem cắt sẵn`, en: `<strong>Pre-cut fabric scraps</strong> in many colours` },
    'products.kit_i3':       { vi: `<strong>Dụng cụ nhét vải</strong> để đưa mép vải vào rãnh`, en: `<strong>Fabric-tucking tool</strong> to tuck the fabric edges into the grooves` },
    'products.kit_i4':       { vi: `<strong>Kéo cắt</strong> để cắt, tỉa vải`, en: `<strong>Snips</strong> to cut and trim the fabric` },
    'products.kit_i5':       { vi: `<strong>Miếng dán dự phòng</strong> gia cố chỗ xốp bở, thay keo`, en: `<strong>Spare adhesive patches</strong> for crumbly foam or worn-out adhesive` },
    'products.kit_i6':       { vi: `<strong>Băng urgo</strong> phòng khi lỡ tay`, en: `<strong>Plasters</strong>, just in case` },
    'products.kit_safety':   { vi: `Dụng cụ có đầu nhọn, lưỡi sắc. Trẻ em làm tranh cần có người lớn đồng hành.`, en: `The tools are sharp. Children should craft with an adult.` },
    'products.fabric_note':  { vi: `Vải trong kit là vải vụn, nên họa tiết và màu có thể khác ảnh. Gem chọn vải gần với mẫu nhất.`, en: `The fabric in the kit is scrap fabric, so its pattern and colour may differ from the photos. Gem picks the fabric closest to the design.` },
    'products.setqua_fabric_note': { vi: `Vải trong set là vải vụn, nên họa tiết và màu có thể khác ảnh. Gem chọn vải gần với mẫu nhất.`, en: `The fabric in the set is scrap fabric, so its pattern and colour may differ from the photos. Gem picks the fabric closest to the design.` },
    'products.kit_buy_h':    { vi: `Chọn mẫu tranh`, en: `Choose a design` },
    'products.kit_next_h':   { vi: `Làm xong tranh rồi?`, en: `Finished your picture?` },
    'products.kit_next1_h':  { vi: `Khoe với Gem`, en: `Show us` },
    'products.kit_next1_p':  { vi: `Đăng ảnh tranh lên Instagram và gắn thẻ <strong>@gemchamsac_studio</strong>. Gem rất muốn được xem.`, en: `Post it on Instagram and tag <strong>@gemchamsac_studio</strong>. We'd love to see it.` },
    'products.kit_next1_btn':{ vi: `Mở Instagram`, en: `Open Instagram` },
    'products.kit_next2_h':  { vi: `Làm cùng Gem`, en: `Make one with us` },
    'products.kit_next2_p':  { vi: `Workshop Kinusaiga tại studio, có người hướng dẫn tận tay bằng tiếng Việt hoặc tiếng Anh.`, en: `A Kinusaiga workshop at the studio, taught hands-on in English or Vietnamese.` },
    'products.kit_next2_btn':{ vi: `Xem workshop & đặt lịch`, en: `See the workshop & book` },
    'products.kit_next3_h':  { vi: `Tặng thêm một bộ`, en: `Give one as a gift` },
    'products.kit_next3_p':  { vi: `Chín mẫu, độ khó từ 1 sao (nón lá) đến 5 sao (mèo nằm ngửa). Ngoài ra, Gem nhận làm kit theo ảnh hoặc ý tưởng riêng của bạn, giá từ 300.000đ.`, en: `Nine designs, from 1 star (conical hat) to 5 stars (belly-up cat). Gem also makes kits from your own photo or idea, from 300,000₫.` },
    'products.kit_next3_btn':{ vi: `Chọn mẫu`, en: `Choose a design` },
    'products.kit_card_h':   { vi: `Kit DIY Kinusaiga`, en: `DIY Kinusaiga kit` },
    'products.kit_card_p':   { vi: `9 mẫu tranh, độ khó từ 1 đến 5 sao`, en: `9 designs, difficulty from 1 to 5 stars` },
    // difficulty stars on a choice (js/gallery.js): {x} = 1 … 5, half steps
    'products.level_aria':   { vi: `Độ khó {x} trên 5`, en: `Difficulty {x} out of 5` },
    'products.level_hint':   { vi: `Độ khó từ 1 đến 5 sao. Nếu bạn làm lần đầu, nên chọn mẫu 1 sao.`, en: `Difficulty from 1 to 5 stars. If this is your first time, a 1-star design is recommended.` },
    'products.cat1_h':   { vi: `Phụ kiện vải vụn`, en: `Fabric-scrap accessories` },
    'products.cat1_tag': { vi: `— handmade · upcycled`, en: `— handmade · upcycled` },
    'products.cat1_lead':{ vi: `Túi, ví, móc khóa, dây buộc tóc, bookmark, gối, thảm... được làm từ vải vụn thu gom từ các nhà may địa phương và quần áo secondhand. Mỗi sản phẩm là một câu chuyện vải riêng.`, en: `Bags, wallets, keychains, scrunchies, bookmarks, cushions, rugs... made from fabric scraps collected from local tailors and secondhand clothes. Each piece is its own fabric story.` },
    'products.cat1_more':{ vi: `+ Còn nhiều mẫu khác đang chờ bạn tại cửa hàng.`, en: `+ Many more designs are waiting for you at the store.` },
    'products.cat2_h':   { vi: `Văn phòng phẩm bền vững`, en: `Sustainable stationery` },
    'products.cat2_tag': { vi: `— giấy tái chế · handmade`, en: `— recycled paper · handmade` },
    'products.cat2_lead':{ vi: `Sổ, bookmark, giấy kraft, bút bi... sử dụng giấy tái chế và công nghệ in thân thiện môi trường. Các mẫu sổ Gem độc đáo: Sổ lên ý tưởng, Sổ quản lý công việc & quản lý stress.`, en: `Notebooks, bookmarks, kraft paper, pens... made with recycled paper and eco-friendly printing. Gem's signature notebooks: idea journals, work & stress management planners.` },
    'products.cat2_more':{ vi: `+ Sổ lên ý tưởng Gem, sổ quản lý stress, giấy kraft theo bảng giá, bookmark nam châm — xem trực tiếp tại cửa hàng.`, en: `+ Gem idea journals, stress-management planners, kraft paper (priced per the in-store list), magnetic bookmarks — see them in person at the store.` },
    'products.cat3_h':   { vi: `Quần áo 2hand`, en: `2hand clothing` },
    'products.cat3_tag': { vi: `— chọn lọc · tân trang`, en: `— curated · refurbished` },
    'products.coming_h': { vi: `Đang cập nhật ảnh.`, en: `Photos coming soon.` },
    'products.cat3_empty_p': { vi: `Quần áo 2hand tại Gem được chọn lọc kỹ lưỡng, có thể tân trang hoặc tái chế thành đồ mới. Mỗi món có câu chuyện riêng. Mời bạn ghé cửa hàng để xem & thử trực tiếp.`, en: `2hand clothing at Gem is carefully curated, and can be refurbished or recycled into something new. Each piece has its own story. Come to the store to see & try them on.` },
    'products.cat4_h':   { vi: `Gốm sứ Nhật`, en: `Japanese ceramics` },
    'products.cat4_tag': { vi: `— sắc màu của thời gian`, en: `— colors of time` },
    'products.cat4_empty_p': { vi: `Gốm sứ Nhật được chọn lọc, làm sạch, mang sắc màu của thời gian. Mỗi món gốm là một mảnh ký ức.`, en: `Japanese ceramics, carefully selected and cleaned, carrying the colors of time. Each piece is a fragment of memory.` },
    'products.serv_eyebrow': { vi: `Dịch vụ đặc biệt,`, en: `Special services,` },
    'products.serv_title':   { vi: `Khi bạn cần thêm một chút.`, en: `When you need a little more.` },
    'products.serv1_h':  { vi: `Workshop trải nghiệm`, en: `Experience workshops` },
    'products.serv1_p':  { vi: `Thử làm các phụ kiện như bìa sổ từ vải vụn/quần áo 2hand, làm giấy tái chế... Đặt lúc nào cũng được, chỉ cần nhắn Gem trước; hướng dẫn bằng tiếng Việt hoặc tiếng Anh.`, en: `Try making accessories like notebook covers from fabric scraps or 2hand clothes, making recycled paper... Book any time, just message us ahead; taught in English or Vietnamese.` },
    'products.serv1_cta':{ vi: `Xem workshop & đặt lịch`, en: `See workshops & book` },
    'products.cta_h':    { vi: `Ghé thăm để xem trực tiếp.`, en: `Visit to see them in person.` },
    'products.cta_p':    { vi: `Mỗi sản phẩm là độc bản — ảnh chỉ là một phần của câu chuyện.`, en: `Every product is one-of-a-kind — photos are only part of the story.` },
    'products.cta_btn':  { vi: `Địa chỉ & cách ghé`, en: `Address & how to visit` },
    'products.modal_cta':   { vi: `Mời các bạn qua cửa hàng hoặc liên hệ với chúng mình qua các trang mạng xã hội nhé!`, en: `Come visit our store, or reach out to us on social media!` },
    'products.modal_contact': { vi: `Liên hệ với chúng mình`, en: `Get in touch` },
    'products.modal_close': { vi: `Đóng`, en: `Close` },
    'products.modal_prev':  { vi: `Ảnh trước`, en: `Previous photo` },
    'products.modal_next':  { vi: `Ảnh tiếp theo`, en: `Next photo` },

    /* product cards — vải vụn (branded names from the photos) */
    'products.origami_h':   { vi: `Origami Pouch`, en: `Origami Pouch` },
    'products.origami_p':   { vi: `Gấp ghép · Ví lục giác`, en: `Folded patchwork · hexagon pouch` },
    'products.oxford_h':     { vi: `Oxford Shirt`, en: `Oxford Shirt` },
    'products.oxford_p':     { vi: `Túi áo sơ mi`, en: `Shirt-shaped bag` },
    'products.denim_h':      { vi: `Reimagine the Denim`, en: `Reimagine the Denim` },
    'products.denim_p':      { vi: `Túi từ quần bò cũ`, en: `Bag from upcycled jeans` },
    'products.bloom_h':      { vi: `Bloom Charm`, en: `Bloom Charm` },
    'products.bloom_p':      { vi: `Móc khóa hoa · hoa rối sẽ nở`, en: `Flower charm keychain` },
    'products.tuibut_h':     { vi: `Túi bút kẹp sổ`, en: `Pen pouch` },
    'products.tuibut_p':     { vi: `Kẹp vào sổ tay`, en: `Clips onto your notebook` },
    'products.bookmark_h':   { vi: `Bookmark`, en: `Bookmark` },
    'products.bookmark_p':   { vi: `Cho người yêu sách`, en: `For book lovers` },
    'products.biaso_h':      { vi: `Bìa sổ vải ghép`, en: `Patchwork notebook cover` },
    'products.biaso_p':      { vi: `Handmade journal`, en: `Handmade journal` },
    'products.daydeo_h':     { vi: `Dây đeo cổ tay`, en: `Wrist strap` },
    'products.daydeo_p':     { vi: `Phụ kiện · móc khóa`, en: `Accessory · keychain` },
    'products.scrunchie_h':  { vi: `Dây buộc tóc`, en: `Hair scrunchie` },
    'products.scrunchie_p':  { vi: `Scrunchie vải mềm`, en: `Soft fabric scrunchie` },
    'products.lotcoc_h':     { vi: `Lót Cốc`, en: `Coaster` },
    'products.lotcoc_p':     { vi: `Lót ly vải · upcycled`, en: `Upcycled fabric coaster` },
    'products.goi_h':        { vi: `Gối Chắp Sắc`, en: `Patchwork cushion` },
    'products.goi_p':        { vi: `Họa tiết patchwork`, en: `Patchwork patterns` },
    'products.tham_h':       { vi: `Thảm Chắp Sắc`, en: `Patchwork rug` },
    'products.tham_p':       { vi: `Vuông · tròn · table runner`, en: `Square · round · table runner` },

    /* product cards — VPP */
    'products.pv1_h':    { vi: `Sổ kraft spiral`, en: `Kraft spiral notebook` },
    'products.pv1_p':    { vi: `Bìa kraft · A6/A5`, en: `Kraft cover · A6/A5` },
    'products.sokhau_h': { vi: `Sổ khâu tay tái chế`, en: `Hand-stitched recycled notebook` },
    'products.sokhau_p': { vi: `Ký gửi · Tiệm sổ Cún Con`, en: `Consignment · Tiệm sổ Cún Con` },

    /* 2hand + gốm gallery cards */
    'products.cat3_lead': { vi: `Quần áo 2hand được chọn lọc kỹ, có thể tân trang hoặc tái chế thành đồ mới. Bấm vào ảnh để xem cả bộ sưu tập.`, en: `Carefully curated 2hand clothing, ready to be refurbished or recycled into something new. Tap a photo to browse the whole collection.` },
    'products.c2hand_h':  { vi: `Bộ sưu tập 2hand`, en: `2hand collection` },
    'products.c2hand_p':  { vi: `Mỗi món một câu chuyện`, en: `Each piece, its own story` },
    'products.cat4_lead': { vi: `Gốm sứ Nhật được chọn lọc, làm sạch, mang sắc màu của thời gian. Bấm vào ảnh để xem thêm.`, en: `Curated Japanese ceramics, cleaned and carrying the colors of time. Tap a photo to see more.` },
    'products.cgom_h':    { vi: `Gốm sứ Nhật chọn lọc`, en: `Curated Japanese ceramics` },
    'products.cgom_p':    { vi: `Sắc màu của thời gian`, en: `Colors of time` },

    /* Set quà category */
    'products.cat5_h':   { vi: `Set quà tặng`, en: `Gift sets` },
    'products.cat5_tag': { vi: `— trao gửi yêu thương`, en: `— give with love` },
    'products.cat5_lead':{ vi: `Những set quà nhỏ gói ghém từ đồ Gem — cho dịp tốt nghiệp, sinh nhật, hay chỉ để tặng nhau. Mỗi set là một combo riêng, bấm vào ảnh để xem thêm.`, en: `Little gift sets wrapped from Gem pieces — for graduations, birthdays, or just because. Each set is its own combo; tap a photo to see more.` },
    'products.setqua_h': { vi: `Set quà tặng`, en: `Gift set` },
    'products.setqua_p': { vi: `Gói ghém cho dịp đặc biệt`, en: `Wrapped for special occasions` },

    /* Hàng ký gửi category — cards come from the database (js/catalog.js) */
    'products.cat6_h':   { vi: `Hàng ký gửi`, en: `On consignment` },
    'products.cat6_tag': { vi: `— từ những người bạn`, en: `— from our friends` },
    'products.cat6_lead':{ vi: `Đồ của những người bạn làm nghề cùng chí hướng, chúng mình nhận bán giúp tại Gem. Mỗi món đều ghi rõ là của ai.`, en: `Pieces by friends who care about the same things — we sell them on their behalf at Gem. Each one says whose it is.` },
    'products.consign':  { vi: `Ký gửi`, en: `Consignment` },

    /* product sheet (js/gallery.js): choices, notes */
    'products.sheet_notes':       { vi: `Ghi chú`, en: `Notes` },
    'products.sheet_out':         { vi: `hết`, en: `sold out` },
    'products.sheet_pick':        { vi: `Bạn chọn {x} trước nhé.`, en: `Please choose a {x} first.` },
    'products.sheet_added':       { vi: `Đã thêm vào giỏ`, en: `Added to basket` },
    'products.sheet_view_basket': { vi: `Xem giỏ hàng`, en: `View basket` },

    /* ---------- VISIT (ghe-tham) ---------- */
    'visit.eyebrow':    { vi: `Ghé thăm`, en: `Visit` },
    'visit.hero_title': { vi: `Một nơi để bắt đầu.`, en: `A place to begin.` },
    'visit.hero_sub':   { vi: `Season 02 đang mở cửa — một không gian để bạn ở lại lâu hơn.`, en: `Season 02 is open — a space for you to stay a little longer.` },
    'visit.season_desc':{ vi: `Một không gian để trải nghiệm sống bền vững, xem quy trình làm đồ thủ công tái chế, và ngồi lại trò chuyện cùng nhau.`, en: `A space to experience sustainable living, watch how recycled handmade pieces are made, and sit down for a chat together.` },
    'visit.season_until': { vi: `Open Studio · 09:00–19:00 · mở cửa hàng ngày`, en: `Open Studio · 09:00–19:00 · open every day` },
    'visit.maps_btn':   { vi: `Chỉ đường Google Maps`, en: `Get directions on Google Maps` },
    'visit.map_title':  { vi: `Vị trí Gem Chạm Sắc trên Google Maps`, en: `Gem Chạm Sắc location on Google Maps` },
    'visit.contact_h1': { vi: `Địa chỉ & giờ mở cửa`, en: `Address & opening hours` },
    'visit.addr_label': { vi: `Địa chỉ`, en: `Address` },
    'visit.addr_value': { vi: `Tầng 3, Trung tâm Văn hóa - Thông tin<br>và Thể thao Phường Hai Bà Trưng<br>114 Lê Gia Đỉnh, Hà Nội`, en: `3rd Floor, Hai Ba Trung Ward<br>Culture, Information & Sports Center<br>114 Le Gia Dinh, Hanoi` },
    'visit.hours_label':{ vi: `Giờ mở cửa`, en: `Opening hours` },
    'visit.hours_value':{ vi: `Open Studio: 09:00 – 19:00<br>Mở cửa tất cả các ngày trong tuần, nghỉ Tết.`, en: `Open Studio: 09:00 – 19:00<br>Open every day of the week, closed over Tết (Lunar New Year).` },
    'visit.contact_h2': { vi: `Liên hệ trực tiếp`, en: `Get in touch` },
    'visit.phone_label':{ vi: `Điện thoại`, en: `Phone` },
    'visit.web_label':  { vi: `Website`, en: `Website` },
    'visit.social_label': { vi: `Mạng xã hội`, en: `Social media` },
    'visit.email_label':   { vi: `Email`, en: `Email` },
    'visit.pay_label':     { vi: `Thanh toán`, en: `Payment` },
    'visit.pay_value':     { vi: `Tiền mặt hoặc chuyển khoản. Studio không nhận thẻ.`, en: `Cash (VND) or Vietnamese bank transfer. We don't take cards.` },
    'visit.park_label':    { vi: `Gửi xe`, en: `Parking` },
    'visit.park_value':    { vi: `Xe máy: gửi tại Trung tâm Văn hóa, 114 Lê Gia Đỉnh<br>Ô tô: gửi vào Trường Tiểu học &amp; THCS Đoàn Kết`, en: `Motorbikes: at the Culture Centre, 114 Lê Gia Đỉnh<br>Cars: at Đoàn Kết Primary &amp; Secondary School` },
    'visit.email_eyebrow': { vi: `Mùa nào cũng cần bạn,`, en: `Every season needs you,` },
    'visit.email_h':    { vi: `Đồng hành cùng Gem.`, en: `Walk alongside Gem.` },
    'visit.email_p':    { vi: `Gem đang mở cửa mỗi ngày — đây là lúc để bạn ghé qua, ở lại một chút, và đồng hành cùng những điều tuy nhỏ bé nhưng đầy ý nghĩa.`, en: `Gem is open every day — now's the time to drop by, stay a while, and walk alongside things that are small yet full of meaning.` },
    'visit.email_list': { vi: `Chúng mình sẽ báo bạn khi:<br>· Có workshop mới<br>· Có hoạt động & sự kiện ở studio<br>· Có dự án vì môi trường cần thêm bạn đồng hành`, en: `We'll let you know when:<br>· There's a new workshop<br>· There are studio activities & events<br>· There's an environmental project that needs another companion` },
    'visit.email_btn':  { vi: `Đồng hành cùng Gem`, en: `Walk alongside Gem` },

    /* ---------- SEASON 02 STORY (season-02) ---------- */
    's2.eyebrow':     { vi: `Season 02`, en: `Season 02` },
    's2.hero_sub':    { vi: `Một không gian để bạn ở lại lâu hơn.`, en: `A space for you to stay a little longer.` },
    's2.lede':        { vi: `Gem Chạm Sắc Studio tại Lê Gia Đỉnh — nơi những ý tưởng về thủ công, tái chế và sáng tạo được nuôi dưỡng mỗi ngày.`, en: `Gem Chạm Sắc Studio on Lê Gia Đỉnh — where ideas about craft, recycling, and creativity are nurtured every day.` },
    's2.can_h':       { vi: `Nơi bạn có thể`, en: `A place where you can` },
    's2.can1':        { vi: `Xem quy trình tạo nên những sản phẩm handmade từ vật liệu tái chế.`, en: `Watch how handmade products come to life from recycled materials.` },
    's2.can2':        { vi: `Tự tay làm thiệp, sổ, tranh từ vải vụn và nhiều thứ khác ở <a href="workshop.html">workshop</a>.`, en: `Make something yourself at a <a href="workshop.html">workshop</a>: cards, notebooks, fabric-scrap pictures and more.` },
    's2.can3':        { vi: `Tìm hiểu về hành trình từ "cũ" sang "mới".`, en: `Learn about the journey from "old" to "new".` },
    's2.can4':        { vi: `Ngồi lại một chút, trò chuyện và tận hưởng một góc nhỏ sáng tạo giữa Hà Nội.`, en: `Sit down a while, chat, and enjoy a small creative corner in the heart of Hanoi.` },
    's2.stories_p':   { vi: `Mỗi lần ghé, có thể bạn sẽ gặp một câu chuyện khác, được kể bằng nhiều chất liệu khác nhau.`, en: `Each time you drop by, you might meet a different story, told through many different materials.` },
    's2.stories_lines': { vi: `Một buổi học đàn tranh.<br>Một hoạt động về văn hóa Việt Nam.<br>Hay một người đang tìm cách bắt đầu sống bền vững từ những điều rất nhỏ.`, en: `A đàn tranh (zither) lesson.<br>An activity about Vietnamese culture.<br>Or someone finding a way to start living sustainably from the smallest things.` },
    's2.made_by_label': { vi: `Một không gian được kiến tạo bởi`, en: `A space created by` },
    's2.addr_label':  { vi: `Địa chỉ`, en: `Address` },
    's2.addr_value':  { vi: `Tầng 3, Trung tâm Văn hóa - Thông tin và Thể thao Phường Hai Bà Trưng<br>114 Lê Gia Đỉnh, Hà Nội`, en: `3rd Floor, Hai Ba Trung Ward Culture, Information & Sports Center<br>114 Le Gia Dinh, Hanoi` },
    's2.hours_label': { vi: `Giờ mở cửa`, en: `Opening hours` },
    's2.hours_value': { vi: `Open Studio: 09:00 – 19:00 · mở cửa hàng ngày`, en: `Open Studio: 09:00 – 19:00 · open every day` },
    's2.fb_btn':      { vi: `Xem video Season 02 trên Facebook`, en: `Watch the Season 02 video on Facebook` },
    's2.visit_btn':   { vi: `Địa chỉ & cách ghé thăm`, en: `Address & how to visit` },
    's2.back_model':  { vi: `Xem hành trình 4 season`, en: `See the 4-season journey` },
    's2.card_more':   { vi: `Đọc câu chuyện Season 02 →`, en: `Read the Season 02 story →` },
    's2.done_badge':  { vi: `đã qua`, en: `wrapped` },

    /* ---------- CHÍNH SÁCH (chinh-sach.html) ----------
       What a sales site has to publish (Luật Thương mại điện tử 2025 Điều 11,
       Nghị định 248/2026 Điều 4–14; Luật Bảo vệ dữ liệu cá nhân 2025): see
       docs/design.md, "Pháp lý". Each sentence says what the site and the
       shop really do: change the practice and the sentence together, and
       policy.updated. */
    'title.policy':         { vi: `Chính sách mua hàng & bảo mật · Gem Chạm Sắc`, en: `Shopping & privacy policy · Gem Chạm Sắc` },
    'footer.policy':        { vi: `Chính sách mua hàng & bảo mật`, en: `Shopping & privacy policy` },
    // Who sells (the law wants it on the site): the registered household business and its tax
    // code (Anna 18/11/2026). Its registered address is on the policy page only ("Ai đứng sau
    // trang này", one tap from every footer); the footer's address is the studio's.
    'footer.legal':         { vi: `HỘ KINH DOANH GEM CHẠM SẮC<br>Mã số thuế: 001300019990`, en: `HỘ KINH DOANH GEM CHẠM SẮC (household business)<br>Tax code: 001300019990` },
    'common.ml_note':       { vi: `Gem chỉ dùng email này để gửi bản tin. Bạn huỷ đăng ký lúc nào cũng được, bằng đường link cuối mỗi email. <a href="chinh-sach.html#thong-tin-ca-nhan">Cách Gem dùng thông tin của bạn</a>`, en: `Gem uses this email only to send the newsletter. You can unsubscribe at any time with the link at the end of each email. <a href="chinh-sach.html#thong-tin-ca-nhan">How Gem uses your information</a>` },
    'policy.eyebrow':       { vi: `Chính sách`, en: `Policies` },
    'policy.h1':            { vi: `Mua hàng ở Gem, và thông tin của bạn.`, en: `Buying from Gem, and your information.` },
    'policy.sub':           { vi: `Những điều chúng mình làm khi bạn đặt hàng, giữ chỗ workshop hay để lại thông tin trên trang này.`, en: `What we do when you order, reserve a workshop seat or leave your details on this site.` },
    'policy.updated':       { vi: `Cập nhật ngày 01/01/2027.`, en: `Updated 1 January 2027.` },
    // the policy page's table of contents (pills on a phone, sidebar on a computer)
    'policy.toc_title':     { vi: `Mục lục`, en: `Contents` },
    'policy.toc_who':       { vi: `Người bán`, en: `Who we are` },
    'policy.toc_price':     { vi: `Giá`, en: `Prices` },
    'policy.toc_order':     { vi: `Đặt hàng`, en: `Ordering` },
    'policy.toc_pay':       { vi: `Thanh toán`, en: `Payment` },
    'policy.toc_ship':      { vi: `Nhận hàng`, en: `Getting it` },
    'policy.toc_ret':       { vi: `Đổi trả, huỷ đơn`, en: `Exchanges` },
    'policy.toc_care':      { vi: `Khiếu nại`, en: `Complaints` },
    'policy.toc_data':      { vi: `Thông tin cá nhân`, en: `Your data` },
    'policy.who_h':         { vi: `Ai đứng sau trang này`, en: `Who runs this site` },
    'policy.who_p':         { vi: `Trang gemchamsac.com do HỘ KINH DOANH GEM CHẠM SẮC (tên thương hiệu Gem Chạm Sắc) vận hành.`, en: `gemchamsac.com is run by HỘ KINH DOANH GEM CHẠM SẮC, a registered household business trading as Gem Chạm Sắc.` },
    'policy.who_tax':       { vi: `Mã số thuế`, en: `Tax code` },
    'policy.who_reg':       { vi: `Địa chỉ đăng ký kinh doanh`, en: `Registered business address` },
    'policy.who_studio':    { vi: `Studio (ghé thăm, nhận hàng, workshop)`, en: `Studio (visits, pick-ups, workshops)` },
    'policy.who_phone':     { vi: `Điện thoại, Zalo`, en: `Phone, Zalo` },
    'policy.who_msg':       { vi: `Nhắn tin`, en: `Messages` },
    'policy.price_h':       { vi: `Giá`, en: `Prices` },
    'policy.price_1':       { vi: `Giá ghi trên trang tính bằng đồng Việt Nam. Đó là giá bạn trả cho món hàng, đã gồm thuế, chưa gồm phí giao hàng.`, en: `Prices on the site are in Vietnamese đồng. That is what you pay for the piece, tax included, shipping not included.` },
    'policy.price_2':       { vi: `Vài món có giá theo khoảng (mỗi chiếc một cỡ, một kiểu vải) hoặc ghi “Liên hệ”. Với những món này, Gem báo giá đúng cho bạn trước khi bạn trả tiền.`, en: `Some pieces show a price range (each one differs in size and fabric) or say “Ask us”. For those, Gem tells you the exact price before you pay.` },
    'policy.price_3':       { vi: `Món bạn tự thiết kế ở Bàn thiết kế: giá hiện ngay khi bạn chọn. Phần nào cần báo giá riêng, Gem báo trước khi may.`, en: `A piece you design at the Design table: the price shows as you choose. Where a separate quote is needed, Gem gives it before sewing.` },
    'policy.price_4':       { vi: `Sản phẩm và kit làm từ vải vụn, mỗi món một khác, nên họa tiết và màu vải có thể không giống hệt ảnh trên trang.`, en: `Our products and kits are made from scrap fabric and each one is different, so the fabric pattern and colour may not match the photos on the site exactly.` },
    'policy.order_h':       { vi: `Đặt hàng và giữ chỗ`, en: `Ordering and reserving` },
    'policy.order_1':       { vi: `Bạn chọn sản phẩm vào giỏ, chọn cách nhận hàng (giao tận nơi, hoặc đặt trước và nhận tại studio), rồi gửi đơn kèm họ tên, số điện thoại và địa chỉ nhận hàng nếu cần giao.`, en: `You add pieces to the basket, choose how to receive them (delivery, or reserve and collect at the studio), then send the order with your name, phone number and, for delivery, your address.` },
    'policy.order_2':       { vi: `Sau khi gửi đơn, trang hiển thị mã đơn và nội dung đơn để bạn lưu lại. Trong ngày, Gem liên hệ qua Zalo theo số điện thoại bạn cung cấp để xác nhận sản phẩm, giá, phí giao và thời gian giao hoặc ngày nhận tại studio. Nếu bạn không dùng Zalo, vui lòng ghi rõ trong phần ghi chú; Gem sẽ gọi điện hoặc liên hệ qua kênh khác.`, en: `Once sent, the site shows your order code and order details for your records. The same day, Gem contacts you on Zalo at the phone number you gave to confirm the pieces, the price, the shipping fee and the delivery or collection date. If you do not use Zalo, please say so in the note; Gem will call you or use another channel.` },
    'policy.order_3':       { vi: `Sản phẩm thiết kế riêng: Gem chọn vải vụn gần nhất với thiết kế và gửi ảnh vải để bạn duyệt. Sau khi duyệt, bạn trả trước 30% để Gem bắt đầu may.`, en: `Custom pieces: Gem selects the fabric scraps closest to your design and sends you a photo for approval. Once approved, you pay 30% in advance and Gem begins sewing.` },
    'policy.order_5':       { vi: `Kit Kinusaiga theo yêu cầu: bạn gửi ảnh hoặc ý tưởng, Gem báo giá theo độ chi tiết và độ khó của thiết kế (từ 300.000đ). Sau khi chốt giá và nhận khoản trả trước, Gem hoàn thiện kit trong 3–5 ngày; ngày cụ thể được thống nhất khi trao đổi.`, en: `Custom Kinusaiga kit: you send a photo or an idea, and Gem quotes a price according to the detail and difficulty of the design (from 300,000₫). Once the price is agreed and the advance payment received, Gem completes the kit in 3–5 days; the exact date is agreed with you.` },
    'policy.order_4':       { vi: `Workshop: bạn nhắn tin cho Gem (Zalo, Messenger, Instagram, Threads hoặc email) tên workshop, ngày giờ và số người, trước giờ học ít nhất 3 tiếng, hoặc giữ chỗ tại một buổi đã có lịch trên trang. Vào ngày lễ, vui lòng liên hệ trước để hỏi lịch; Gem nghỉ trong dịp Tết. Gem xác nhận qua Zalo hoặc email.`, en: `Workshops: message Gem (Zalo, Messenger, Instagram, Threads or email) with the workshop, the date and time and the number of people, at least 3 hours before the session, or reserve a seat in a scheduled session on the site. On public holidays, please ask about availability first; Gem is closed during Tết (Lunar New Year). Gem confirms by Zalo or email.` },
    'policy.pay_h':         { vi: `Thanh toán`, en: `Payment` },
    'policy.pay_1':         { vi: `Đơn giao tận nơi dưới 250.000đ: trả khi nhận hàng cho người giao, hoặc chuyển khoản trước, tuỳ bạn chọn.`, en: `Delivery orders under 250,000₫: pay the courier on delivery, or transfer in advance, as you prefer.` },
    'policy.pay_2':         { vi: `Chuyển khoản: quét mã QR hiển thị sau khi đặt hàng, hoặc mã QR Gem gửi cho bạn. Tài khoản nhận tiền đứng tên HO KINH DOANH GEM CHAM SAC. Sau khi chuyển khoản, bạn gửi ảnh chụp giao dịch cho Gem qua Zalo (hoặc kênh bạn đã liên hệ) để Gem đối chiếu; Gem xác nhận khi tiền đã về tài khoản.`, en: `Bank transfer: scan the QR code shown after you order, or the one Gem sends you. The receiving account is in the name HO KINH DOANH GEM CHAM SAC. After the transfer, please send Gem a screenshot of the transaction by Zalo (or the channel you used) for matching; Gem confirms once the funds have arrived.` },
    'policy.pay_6':         { vi: `Đơn giao tận nơi từ 250.000đ: chuyển khoản toàn bộ tiền hàng trước khi Gem gửi hàng. Mức 250.000đ tính trên tiền hàng, chưa gồm phí giao.`, en: `Delivery orders of 250,000₫ or more: the full value of the goods is paid by transfer before Gem ships. The 250,000₫ is counted on the goods, not the shipping fee.` },
    'policy.pay_7':         { vi: `Phí giao: Gem báo phí qua Zalo khi xác nhận đơn. Bạn trả phí giao cho người giao khi nhận hàng.`, en: `Shipping fee: Gem tells you the fee when confirming the order. You pay it to the courier on delivery.` },
    'policy.pay_8':         { vi: `Đơn nhận tại studio: thanh toán khi đến nhận (tiền mặt hoặc chuyển khoản) hoặc chuyển khoản trước, tuỳ bạn chọn.`, en: `Orders collected at the studio: pay on collection (cash or bank transfer) or transfer in advance, as you prefer.` },
    'policy.pay_5':         { vi: `Hàng đặt riêng (kit Kinusaiga theo yêu cầu, sản phẩm thiết kế tại Bàn thiết kế): trả trước 30% sau khi chốt giá hoặc duyệt mẫu vải; Gem gửi thông tin chuyển khoản qua Zalo. Phần còn lại thanh toán khi nhận hàng, kể cả đơn giao tận nơi từ 250.000đ. Đơn có cả hàng đặt riêng và hàng có sẵn: khoản trả trước 30% tính trên toàn bộ đơn.`, en: `Made-to-order pieces (custom Kinusaiga kits, pieces from the Design table): 30% is paid in advance once the price or the fabrics are approved; Gem sends the bank details by message. The balance is paid on receipt, including delivery orders of 250,000₫ or more. If an order has both made-to-order and ready-made pieces, the 30% is counted on the whole order.` },
    'policy.pay_3':         { vi: `Workshop ngày thường và mua hàng tại studio: thanh toán bằng tiền mặt hoặc chuyển khoản khi bạn đến. Workshop Thứ Bảy, Chủ Nhật: trả trước 30% khi Gem xác nhận chỗ (Gem gửi thông tin qua Zalo), phần còn lại thanh toán khi đến. Workshop làm tranh nhét vải ở Hội chợ Mùa Đông (26-27/12/2026): thanh toán tại gian workshop khi làm, không cần trả trước.`, en: `Weekday workshops and purchases at the studio: pay in cash or by bank transfer when you come. Saturday and Sunday workshops: 30% in advance when Gem confirms your seat (Gem sends the details by message), the balance when you come. The fabric-picture workshops at the Winter Fair (26-27 December 2026): pay at the workshop stall when you make your picture, no advance payment.` },
    'policy.pay_4':         { vi: `Cả trang lẫn studio đều không nhận thẻ. Trang không lưu thông tin thẻ hay tài khoản ngân hàng của bạn.`, en: `Neither the site nor the studio takes cards. The site stores no card or bank details of yours.` },
    'policy.ship_h':        { vi: `Nhận hàng`, en: `Getting your order` },
    'policy.ship_1':        { vi: `Đặt trước và nhận tại studio trong giờ mở cửa (Gem nghỉ trong dịp Tết). Gem giữ hàng cho bạn và liên hệ để hẹn ngày nhận.`, en: `Reserve and collect at the studio during opening hours (closed during Tết). Gem holds your order and contacts you to arrange the collection day.` },
    'policy.ship_2':       { vi: `Giao tận nơi: bạn thanh toán phí giao hàng cho người giao khi nhận hàng. Gem báo phí giao qua Zalo khi xác nhận đơn.`, en: `Delivery: you pay the shipping fee to the courier on delivery. Gem informs you of the fee when confirming the order.` },
    // Exchanges, faulty pieces, cancelling (Anna 18/11/2026): exchange only, no
    // refund, except a fault of Gem's; made-to-order and consignment never exchanged.
    'policy.ret_h':         { vi: `Đổi hàng, hàng lỗi và huỷ đơn`, en: `Exchanges, faulty pieces and cancelling` },
    'policy.ret_1':         { vi: `Hàng có sẵn của Gem: được đổi trong vòng 7 ngày kể từ khi nhận, không hoàn tiền. Sản phẩm cần còn nguyên vẹn, chưa qua sử dụng, còn bao bì và nhãn; bạn liên hệ Gem kèm mã đơn.`, en: `Gem’s ready-made pieces: may be exchanged within 7 days of receipt; no refunds. The piece must be intact and unused, with its packaging and label; please contact Gem with your order code.` },
    'policy.ret_2':         { vi: `Bạn có thể đổi sang sản phẩm cùng giá, hoặc sản phẩm có giá cao hơn và thanh toán phần chênh lệch. Phí giao hàng khi đổi do bạn chi trả.`, en: `You may exchange for a piece of the same price, or a higher-priced piece and pay the difference. Shipping for an exchange is paid by you.` },
    'policy.ret_3':         { vi: `Không áp dụng đổi hàng với: hàng ký gửi, kit đã mở bao bì, túi và các sản phẩm đã qua sử dụng, hàng đặt riêng (kit Kinusaiga theo yêu cầu, sản phẩm thiết kế tại Bàn thiết kế).`, en: `Exchanges do not apply to: consignment pieces, opened kits, bags and pieces that have been used, and made-to-order pieces (custom Kinusaiga kits, pieces from the Design table).` },
    'policy.ret_4':         { vi: `Hàng lỗi do Gem (thiếu vải, nền xốp bị gãy, giao sai sản phẩm, sai thiết kế đã chốt, hư hỏng khi vận chuyển), bao gồm cả hàng ký gửi và hàng đặt riêng: bạn báo cho Gem trong vòng 7 ngày kể từ khi nhận, kèm ảnh chụp. Gem đổi sản phẩm mới hoặc hoàn tiền, và chịu phí giao hàng.`, en: `Faults on Gem’s side (missing fabric, a broken foam board, the wrong piece, not the agreed design, damage in transit), including consignment and made-to-order pieces: please notify Gem within 7 days of receipt, with a photo. Gem replaces the piece or refunds you, and pays the shipping.` },
    'policy.ret_5':         { vi: `Huỷ hàng đặt riêng (kit Kinusaiga theo yêu cầu, sản phẩm thiết kế tại Bàn thiết kế) sau khi đã trả trước: Gem giữ khoản trả trước. Gem hoàn lại khoản này nếu Gem không hoàn thành đúng ngày đã hẹn hoặc không thực hiện được thiết kế đã chốt; các trường hợp khác, Gem xem xét theo lý do bạn đưa ra.`, en: `Cancelling a made-to-order piece (a custom Kinusaiga kit, a piece from the Design table) after the advance payment: Gem retains the advance payment. Gem refunds it if Gem does not complete the work by the agreed date or cannot produce the agreed design; in other cases, Gem considers the reason you give.` },
    'policy.ret_7':         { vi: `Huỷ đơn hàng có sẵn đã chuyển khoản, trước khi Gem gửi hàng: trong vòng 24 giờ kể từ khi chuyển khoản, Gem hoàn lại toàn bộ, không cần nêu lý do. Sau 24 giờ, bạn vui lòng cho Gem biết lý do; Gem xem xét từng trường hợp.`, en: `Cancelling a paid order of ready-made pieces before Gem ships it: within 24 hours of your transfer, Gem refunds it in full, with no reason required. After 24 hours, please tell Gem your reason; Gem considers each case.` },
    'policy.ret_8':         { vi: `Workshop Thứ Bảy, Chủ Nhật đã trả trước: nếu báo huỷ hoặc đổi lịch trước giờ học ít nhất 24 tiếng, Gem hoàn lại khoản trả trước hoặc chuyển sang buổi khác; nếu báo muộn hơn hoặc không đến, Gem giữ khoản trả trước; nếu Gem huỷ buổi học, Gem hoàn lại toàn bộ.`, en: `Saturday and Sunday workshops paid in advance: if you cancel or reschedule at least 24 hours before the session, Gem refunds the advance payment or moves you to another session; if you notify later or do not attend, Gem retains the advance payment; if Gem cancels the session, you receive a full refund.` },
    'policy.ret_6':         { vi: `Gem hoàn tiền bằng chuyển khoản vào tài khoản bạn cung cấp.`, en: `Gem makes refunds by bank transfer to the account you provide.` },
    'policy.care_h':        { vi: `Góp ý và khiếu nại`, en: `Feedback and complaints` },
    'policy.care_1':        { vi: `Món nhận được chưa đúng, hay có điều gì chưa ổn, bạn nhắn Gem qua điện thoại, Zalo, Messenger, Instagram, Threads hoặc email ở đầu trang, hoặc nói trực tiếp tại studio. Kèm mã đơn thì Gem tra nhanh hơn.`, en: `If a piece is not what you expected, or anything is not right, reach Gem by phone, Zalo, Messenger, Instagram, Threads or email (above), or in person at the studio. With your order code, Gem can look it up faster.` },
    'policy.care_2':        { vi: `Người phụ trách đơn của Gem đọc từng phản ánh và trả lời bạn qua đúng kênh bạn đã nhắn.`, en: `The person handling orders at Gem reads every message and answers you on the channel you used.` },
    'policy.data_h':        { vi: `Thông tin cá nhân của bạn`, en: `Your personal information` },
    'policy.data_lead':     { vi: `Gem chỉ xin những thông tin cần cho đúng việc bạn nhờ, và chỉ dùng cho việc đó.`, en: `Gem asks only for what the thing you asked for needs, and uses it only for that.` },
    'policy.data_what_h':   { vi: `Gem thu gì, để làm gì`, en: `What Gem collects, and why` },
    'policy.data_w1':       { vi: `<strong>Đặt hàng:</strong> tên, số điện thoại, địa chỉ nhận, ghi chú. Để xử lý đơn, giao hàng và liên lạc với bạn về đơn.`, en: `<strong>Orders:</strong> name, phone number, delivery address, note. To handle the order, deliver it and contact you about it.` },
    'policy.data_w2':       { vi: `<strong>Giữ chỗ workshop:</strong> tên, số điện thoại, số người, email và ghi chú nếu bạn điền. Để giữ chỗ và nhắn xác nhận.`, en: `<strong>Workshop reservations:</strong> name, phone number, number of people, plus email and a note if you give them. To hold your seat and confirm it.` },
    'policy.data_w3':       { vi: `<strong>Bản tin:</strong> địa chỉ email. Để báo bạn khi có workshop mới, hoạt động ở studio hay dự án vì môi trường. Mỗi email đều có đường link huỷ đăng ký.`, en: `<strong>Newsletter:</strong> your email address. To tell you about new workshops, studio happenings and projects for the planet. Every email carries an unsubscribe link.` },
    'policy.data_w4':       { vi: `<strong>Bảng lời nhắn trong Studio 2D:</strong> lời nhắn và tên nếu bạn ghi. Lời nhắn hiện công khai sau khi Gem đọc; muốn gỡ, bạn nhắn Gem.`, en: `<strong>The message board in the Studio 2D:</strong> your note and a name if you give one. Notes appear publicly once Gem has read them; to have one taken down, message Gem.` },
    'policy.data_w5':       { vi: `<strong>Thiết kế riêng:</strong> hình bạn vẽ và ảnh tham khảo bạn tải lên. Chỉ nhân sự Gem xem, để may đúng món đó.`, en: `<strong>Custom designs:</strong> what you draw and any reference photo you upload. Seen only by Gem’s staff, to make that piece.` },
    'policy.data_w7':       { vi: `<strong>Tin nhắn cho Gem</strong> (Zalo, Messenger, Instagram, Threads, email), kể cả lời nhắn soạn sẵn ở trang Workshop: tên tài khoản và nội dung bạn gửi. Chúng nằm trên dịch vụ nhắn tin đó; Gem chỉ dùng để trả lời và xếp lịch cho bạn.`, en: `<strong>Messages to Gem</strong> (Zalo, Messenger, Instagram, Threads, email), including the ready-made message on the Workshops page: your account name and what you write. They stay on that messaging service; Gem uses them only to reply and to arrange your booking.` },
    'policy.data_w8':       { vi: `<strong>Hoàn tiền:</strong> số tài khoản ngân hàng bạn cung cấp cho Gem. Chỉ dùng để hoàn tiền cho bạn.`, en: `<strong>Refunds:</strong> the bank account number you provide to Gem. Used only to refund you.` },
    'policy.data_w9':       { vi: `<strong>Ảnh chụp giao dịch chuyển khoản</strong> bạn gửi qua tin nhắn: có họ tên và số tài khoản của bạn. Gem chỉ dùng để đối chiếu khoản tiền với đơn hàng.`, en: `<strong>Transfer screenshots</strong> you send by message: they show your name and account number. Gem uses them only to match the payment with your order.` },
    'policy.data_w6':       { vi: `<strong>Trên máy của bạn:</strong> giỏ hàng, thiết kế đã lưu, Tủ sưu tầm và lựa chọn ngôn ngữ nằm trong trình duyệt của bạn, không gửi về Gem. Trang không dùng cookie theo dõi, không theo dõi hành vi từng người, không chạy quảng cáo. Riêng không gian mô phỏng Quán trà đá đếm tổng số lượt ghé mỗi ngày (mở trang, uống trà, trông quán, chụp ảnh): chỉ là con số cộng dồn, không kèm thông tin nào về bạn.`, en: `<strong>On your own device:</strong> the basket, saved designs, your Collection and your language choice stay in your browser and are not sent to Gem. The site uses no tracking cookies, does not follow what individual visitors do, and runs no advertising. The iced tea stall, a make-believe space, alone counts total visits per day (page opened, tea finished, shift done, photo taken): running totals only, with nothing about you attached.` },
    'policy.data_who_h':    { vi: `Ai xem được`, en: `Who can see it` },
    'policy.data_who1':     { vi: `Nhân sự của Gem phụ trách đơn hàng và workshop.`, en: `Gem’s staff who handle orders and workshops.` },
    'policy.data_who2':     { vi: `Đơn vị giao hàng: tên, số điện thoại và địa chỉ, để giao đúng người.`, en: `The courier: your name, phone number and address, to deliver to the right person.` },
    'policy.data_who3':     { vi: `Các dịch vụ kỹ thuật Gem dùng để chạy trang: Supabase (cơ sở dữ liệu, máy chủ đặt tại Singapore), MailerLite (gửi bản tin) và Google (hộp thư nhận thông báo đơn, phông chữ, bản đồ ở trang Ghé thăm). Vì vậy thông tin của bạn được lưu và xử lý trên máy chủ ở ngoài Việt Nam.`, en: `The technical services Gem uses to run the site: Supabase (the database, on servers in Singapore), MailerLite (sending the newsletter) and Google (the mailbox that receives order notices, the fonts, the map on the Visit page). So your information is stored and processed on servers outside Vietnam.` },
    'policy.data_who4':     { vi: `Gem không bán và không đưa thông tin của bạn cho bên nào khác để quảng cáo.`, en: `Gem does not sell your information or pass it to anyone else for advertising.` },
    'policy.data_keep_h':   { vi: `Lưu bao lâu, giữ thế nào`, en: `How long it is kept, and how` },
    'policy.data_keep1':    { vi: `Đơn hàng và giữ chỗ: Gem giữ trong thời gian cần để xử lý đơn, giải quyết khiếu nại và theo thời hạn lưu chứng từ mà pháp luật yêu cầu.`, en: `Orders and reservations: kept for as long as it takes to handle them and any complaint, and for the record-keeping period the law requires.` },
    'policy.data_keep2':    { vi: `Email bản tin: tới khi bạn huỷ đăng ký. Lời nhắn: tới khi bạn nhờ gỡ.`, en: `Newsletter email: until you unsubscribe. Notes on the board: until you ask for them to be taken down.` },
    'policy.data_keep3':    { vi: `Thông tin nằm trong cơ sở dữ liệu có phân quyền: người ghé trang không đọc được đơn của người khác, chỉ nhân sự Gem đã đăng nhập mới xem được. Mọi kết nối tới trang đều được mã hoá.`, en: `The information sits in a database with access rules: visitors cannot read anyone else’s order, only signed-in Gem staff can. Every connection to the site is encrypted.` },
    'policy.data_right_h':  { vi: `Quyền của bạn`, en: `Your rights` },
    'policy.data_right1':   { vi: `Bạn có quyền biết Gem đang giữ thông tin gì về mình, nhờ sửa, nhờ xoá, rút lại sự đồng ý, yêu cầu ngừng dùng, và khiếu nại nếu thấy chưa đúng.`, en: `You may ask what Gem holds about you, have it corrected or deleted, withdraw your consent, ask Gem to stop using it, and complain if something seems wrong.` },
    'policy.data_right2':   { vi: `Cách làm: nhắn Gem qua email hoặc điện thoại ở đầu trang, kèm mã đơn hoặc số điện thoại bạn đã dùng. Gem trả lời và thực hiện trong thời hạn pháp luật quy định.`, en: `How: message Gem by the email or phone above, with your order code or the phone number you used. Gem replies and acts within the time the law sets.` },
    'policy.data_right3':   { vi: `Trẻ em: người giữ chỗ cho trẻ là người lớn đi cùng. Trang không hỏi tên hay tuổi của trẻ.`, en: `Children: a child’s seat is reserved by the adult who comes along. The site does not ask for a child’s name or age.` },
    'policy.change':        { vi: `Khi cách làm thay đổi, Gem sửa trang này và ghi lại ngày cập nhật.`, en: `When the way we work changes, Gem updates this page and the date above.` },

    /* ---------- 404 ---------- */
    'nf.udon_alt': { vi: `Udon đang nhìn ngơ ngác`, en: `Udon looking puzzled` },
    'nf.eyebrow':  { vi: `404`, en: `404` },
    'nf.h1':       { vi: `Hình như Udon lạc đường rồi.`, en: `Looks like Udon got lost.` },
    'nf.lead':     { vi: `Trang bạn đang tìm không có ở đây.<br>Có thể link đã cũ, hoặc Udon vừa chôn xương ở đâu đó. Mời bạn quay lại.`, en: `The page you're looking for isn't here.<br>Maybe the link is old, or Udon just buried a bone somewhere. Please head back.` },
    'nf.btn':      { vi: `Về trang chủ`, en: `Back to home` }
  };

  function t(key, lang) {
    var entry = STRINGS[key];
    if (!entry) return null;
    return entry[lang] != null ? entry[lang] : entry[DEFAULT];
  }

  function getLang() {
    try {
      var saved = localStorage.getItem(STORAGE_KEY);
      if (SUPPORTED.indexOf(saved) !== -1) return saved;
    } catch (e) { /* ignore */ }
    return DEFAULT;
  }

  function apply(lang) {
    document.documentElement.lang = lang;

    document.querySelectorAll('[data-i18n]').forEach(function (el) {
      var v = t(el.getAttribute('data-i18n'), lang);
      if (v != null) el.textContent = v;
    });

    document.querySelectorAll('[data-i18n-html]').forEach(function (el) {
      var v = t(el.getAttribute('data-i18n-html'), lang);
      if (v != null) el.innerHTML = v;
    });

    document.querySelectorAll('[data-i18n-attr]').forEach(function (el) {
      el.getAttribute('data-i18n-attr').split('|').forEach(function (pair) {
        var idx = pair.indexOf(':');
        if (idx < 0) return;
        var attr = pair.slice(0, idx).trim();
        var key = pair.slice(idx + 1).trim();
        var v = t(key, lang);
        if (v != null) el.setAttribute(attr, v);
      });
    });

    document.querySelectorAll('.lang-btn').forEach(function (b) {
      var active = b.getAttribute('data-lang') === lang;
      b.classList.toggle('active', active);
      b.setAttribute('aria-pressed', active ? 'true' : 'false');
    });

    document.dispatchEvent(new CustomEvent('gem:langchange', { detail: { lang: lang } }));
  }

  function setLang(lang) {
    if (SUPPORTED.indexOf(lang) === -1) return;
    try { localStorage.setItem(STORAGE_KEY, lang); } catch (e) { /* ignore */ }
    apply(lang);
  }

  // Re-translate text a script has just built, WITHOUT recording a choice.
  // Scripts used to call setLang(getLang()) for this, which saved "vi" for
  // every first-time visitor: the English hint below then never came back
  // after the first page (found 14/11/2026 on the live site).
  function refresh() {
    apply(getLang());
  }

  // Offer English to visitors whose browser isn't Vietnamese — a hint, never an
  // automatic switch. Plenty of Vietnamese people run English-language phones,
  // and silently serving them English would be worse than the problem it solves.
  // Text is English on purpose: it is only ever shown to non-Vietnamese browsers.
  var HINT_KEY = 'gem-lang-hint';

  function maybeOfferEnglish() {
    var saved = null;
    try {
      saved = localStorage.getItem(STORAGE_KEY);
      if (localStorage.getItem(HINT_KEY) === 'dismissed') return;
    } catch (e) { return; }

    if (saved) return;                       // already chose a language
    if (getLang() !== DEFAULT) return;       // already viewing English

    var nav = (navigator.languages && navigator.languages[0]) || navigator.language || '';
    if (!nav || nav.toLowerCase().indexOf('vi') === 0) return;

    var bar = document.createElement('div');
    bar.className = 'lang-hint';
    bar.setAttribute('role', 'region');
    bar.setAttribute('aria-label', 'Language');
    bar.innerHTML =
      '<span>Prefer English?</span>' +
      '<button type="button" class="lang-hint-go">View in English</button>' +
      '<button type="button" class="lang-hint-x" aria-label="Dismiss">&times;</button>';
    // Inside the sticky header: seen on the first screen even when a QR code
    // lands mid-page (san-pham.html#kit-kinusaiga), and it covers nothing. As a
    // floating pill at the bottom it sat on the hero buttons and under the
    // basket. Pages without the site header (studio.html) keep the pill.
    var header = document.querySelector('.site-header');
    if (header) header.appendChild(bar);
    else document.body.appendChild(bar);

    function dismiss() {
      try { localStorage.setItem(HINT_KEY, 'dismissed'); } catch (e) { /* ignore */ }
      if (bar.parentNode) bar.parentNode.removeChild(bar);
    }

    bar.querySelector('.lang-hint-go').addEventListener('click', function () {
      setLang('en');
      dismiss();
    });
    bar.querySelector('.lang-hint-x').addEventListener('click', dismiss);
  }

  function init() {
    apply(getLang());
    document.querySelectorAll('.lang-btn').forEach(function (b) {
      b.addEventListener('click', function () { setLang(b.getAttribute('data-lang')); });
    });
    maybeOfferEnglish();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }

  // Merge extra strings in from another script. Call at top level (before
  // DOMContentLoaded) so the first apply() already sees them.
  function add(map) {
    Object.keys(map || {}).forEach(function (k) { STRINGS[k] = map[k]; });
  }

  // Expose for other scripts (e.g. mailerlite.js dynamic button text)
  window.GemI18n = {
    setLang: setLang,
    getLang: getLang,
    refresh: refresh,
    add: add,
    t: function (k) { return t(k, getLang()); }
  };
})();

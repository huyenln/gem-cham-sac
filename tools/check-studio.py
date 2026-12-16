#!/usr/bin/env python3
"""Check Studio Gem and the layout editor in a real browser (Playwright).

Starts its own local server, fakes Supabase (no network, nothing written),
and walks through what broke before:

  street   studio.html opens on the facade, the door leads in, the character
           picker leads back out
  wear     try-on accessories stay on the character, on all 4 x 10 frames
  shop     shelf products: tap opens the card, drag into the basket adds it;
           Udon dragged into the cart rides and comes home
  spots    (owner) a spot turned off / renamed / linked shows so in the studio;
           "Đặt vào Studio" on the Sản phẩm tab places the product
  editor   (owner) add a piece, Dài thêm, publish, studio.html shows it, Xoá hết,
           backgrounds offered per scene, the street scene saves too
  library  (owner) upload into a new tab with "Xoá nền trắng", rename / move /
           remove it; product cut-outs show under "Sản phẩm thật"; several files
           at once, one dropped before saving, one refused by storage
  product  (owner) product form: photo -> shrunk + 600px thumb, gallery,
           "Xoá nền trắng" cut-out, Kệ; all saved in one PATCH
  prodlib  (owner) "Sản phẩm thật" lists every product: a cut-out, or the photo
           marked "chưa cắt nền" (placed framed, linked to its sku); the product
           form's "Chọn từ thư viện" makes an uploaded picture the cut-out;
           "Thay ảnh trên kệ" (Sửa thư viện → a product, or a selected piece):
           a library picture or an uploaded file becomes the cut-out, and the
           framed photo of it in the layout turns into it; a drawing of it stays
  design   the design table: a mood dresses the piece, tap a scrap then a patch,
           drag a scrap onto a patch, "May xong" sews and makes the 9:16 card,
           the share link (with a name) opens the same design for a friend
  thudo    Góc thử đồ from the database: the character picked wears the piece,
           each Mẫu its own cut-out, a bought design of one's own; admin sets it
  mau      Màu cơ bản: 27 colours in Kho vải, over the basket and in Màu riêng;
           moods of 5 colours + 3 real prints (a sold-out print: the nearest);
           "Tâm trạng ngẫu nhiên" brings the 5 pool palettes in turn
  catalog  san-pham.html builds a card for a product only the database knows,
           in its category and order, and the lightbox opens on it
  kinds    (owner) a piece's "Loại": story, zone, talk, board, dates to show
           it, own tap boxes — set in the editor, played in the studio
  layers   "Sau người" / "Trước người": a piece stays on its side of the
           character whatever its kind; on one side the pieces are painted in
           the owner's order (a decoration set on a "Khu vực" stays on it)
  zones    built-in boxes hidden, their jobs given to pieces: lit by the
           picture (not its see-through sheet), no frame, the nav and the
           memo notes follow the piece, a story in hand has a place to go
  cart     what rides in the cart / the basket: the cut-out of the very piece
           picked up, never the catalogue photo when the Studio has a cut-out
  choices  a product with choices (scent / size / design) on a shelf: its sheet
           shows the real photos, picking a chip shows that one, "Thêm vào giỏ"
           asks for a pick first, a drag opens the sheet instead of adding; a
           consignment product shows "Ký gửi · …" and its notes
  zither   a "Khu vực" piece or a "Khung bấm" on the street set to "Chơi đàn
           tranh": its tag opens it right there (not inside): 16 named strings
           (19 at a tap) filling the screen; a tap plucks one, a finger wobbling
           on a string or moving between two plucks nothing more, a sweep plucks
           each string once, holding Mi reads Fa (+1/2 tone), La reads Si (+1),
           Enter plucks, "Rải dây" runs them all with the rung on (counted on the
           Web Audio calls, nothing is heard)
  slow     the published layout on a slow connection: waited for (no built-in
           scene first), kept for the next visit and shown at once, a newer one
           swapped in when it comes, a very late one swapped in too
  launch   what the public launch added: while the layout is still coming Udon
           says the door is opening (in "slow"); a place named in Vietnamese
           only goes by its built-in English name in English; ?src= in the
           link is kept for the order note; a shared link has its picture
  plphone  Phân loại rác on a phone's own screen (390 x 664, 360 x 640, held
           sideways): the tools and the bags stay on screen in every level, the
           basket steps out, a thing is dragged into its bag without scrolling
  order    the order form: each field's complaint under the field, a phone
           number that can be called, an address unless picked up; the QR code
           and its amount only when the price is settled
  tien     (admin) Đơn hàng: "Đã nhận trả trước 30%" only on made-to-order,
           "Đã nhận đủ" straight from nothing, "Còn thiếu" lists part-paid
           orders with what is left, "Số tiền khác ▾" sets the total received
           and the agreed price (asked for first when the order has a "Liên
           hệ" piece), "Xong" on a part-paid order asks first
  topbar   the top bar fits a phone (320px up), in Vietnamese and English
  motion   a device asking for less motion: no walking, "Hiệu ứng" turns it on
  phone    held sideways the studio fits (one bar, the scene to the bottom);
           far pictures wait until near; a dropped fabric shows at once (its
           swatch while the big photo comes); the Oxford collar traced, the
           strap over it; the origami's light layer
  taps     taps on a phone (clicks on a desktop) near "Khu vực" pieces standing on
           the floor: a piece's picture walks there, its tag opens it; a tap on
           the character is never dead; every piece has a tag on its picture, out
           of the character's way; a double tap keeps the sheet, its ✕ works at
           once; small products forgive a finger; a stop point dragged far off
           its box is ignored

Screenshots go to /tmp/gem-check/ — look at them, a pass only means nothing
crashed and the counts add up.

    python3 tools/check-studio.py            all checks
    python3 tools/check-studio.py wear       one check (street | wear | shop | spots | editor |
                                             library | product | prodlib | design | catalog | kinds |
                                             layers | zones | cart | choices | zither | slow | topbar | motion | taps)

Needs: pip install playwright. Chromium: PLAYWRIGHT_BROWSERS_PATH or
CHROMIUM=/path/to/chrome (the cloud sessions have /opt/pw-browsers/chromium).
"""
import asyncio
import functools
import io
import re
import http.server
import json
import os
import sys
import threading
from pathlib import Path

from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = Path('/tmp/gem-check')
PORT = 8765
BASE = f'http://localhost:{PORT}'
WEAR = ['denim', 'scrunchie', 'daydeo', 'bloom']
failures = []


def check(ok, what):
    print(('  ok    ' if ok else '  FAIL  ') + what)
    if not ok:
        failures.append(what)


def wears(fill, key):
    """A patch's fill is that fabric: a painted one "…-f<n>)", a colour
    (Màu cơ bản / Màu riêng) "…-c<kind><hex>)", a real one "…-r<id>p<n>)"."""
    key = str(key)
    if key.startswith('r'):
        return bool(re.search(r'-%sp\d+\)$' % key, fill or ''))
    return (fill or '').endswith(('-' if key.startswith('c') else '-f') + key + ')')


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


class QuietServer(http.server.ThreadingHTTPServer):
    # a page closed while a picture was still coming (the slow-photo check):
    # the browser hung up, nothing to report
    def handle_error(self, request, client_address):
        if not isinstance(sys.exc_info()[1], (BrokenPipeError, ConnectionResetError)):
            super().handle_error(request, client_address)


def serve():
    handler = functools.partial(Quiet, directory=str(ROOT))
    srv = QuietServer(('localhost', PORT), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


# The shop as the database has it (names / shelves as on the live site),
# plus one product only the database knows: catalog.js must build its card.
SHELF = {'pegboard': 'scrunchie bookmark bloom daydeo', 'display': 'origami oxford denim tuibut biaso so-kraft so-khau',
         'cabinet': 'goi tham lotcoc set-qua'}
SHELF = {sku: k for k, v in SHELF.items() for sku in v.split()}
PRODUCTS = [
    ('origami', 'vai-vun', 'Origami Pouch', 'vai-vun-tui-1-thumb.jpg', ['vai-vun-tui-1.png', 'vai-vun-tui-2.png']),
    ('oxford', 'vai-vun', 'Oxford Shirt', 'vai-vun-tui-3-thumb.jpg', ['vai-vun-tui-3.png']),
    ('denim', 'vai-vun', 'Reimagine the Denim', 'vai-vun-tui-7-thumb.jpg', ['vai-vun-tui-7.png']),
    ('bloom', 'vai-vun', 'Bloom Charm', 'vai-vun-bloom-charm-thumb.jpg', ['vai-vun-bloom-charm-1.png']),
    ('tuibut', 'vai-vun', 'Túi bút kẹp sổ', 'vai-vun-tui-but-thumb.jpg', ['vai-vun-tui-but.png']),
    ('bookmark', 'vai-vun', 'Bookmark', 'vai-vun-bookmark-vai-thumb.jpg', ['vai-vun-bookmark-1.png']),
    ('biaso', 'vai-vun', 'Bìa sổ vải ghép', 'vai-vun-bia-so-thumb.jpg', ['vai-vun-bia-so.jpg']),
    ('daydeo', 'vai-vun', 'Dây đeo cổ tay', 'vai-vun-day-deo-hong-thumb.jpg', ['vai-vun-day-deo-hong.jpg']),
    ('scrunchie', 'vai-vun', 'Dây buộc tóc', 'vai-vun-scrunchie-thumb.jpg', ['vai-vun-scrunchie.jpg']),
    ('lotcoc', 'vai-vun', 'Lót Cốc', 'vai-vun-lot-ly-hoa-thumb.jpg', ['vai-vun-lot-ly.png']),
    ('goi', 'vai-vun', 'Gối Chắp Sắc', 'vai-vun-goi-patchwork-thumb.jpg', ['vai-vun-goi-patchwork.png']),
    ('tham', 'vai-vun', 'Thảm Chắp Sắc', 'vai-vun-tham-tron-thumb.jpg', ['vai-vun-tham-1.png']),
    ('tui-moi', 'vai-vun', 'Túi mới thử', 'vai-vun-tui-9.jpg', ['vai-vun-tui-9.jpg', 'vai-vun-tui-8.jpg']),
    ('so-kraft', 'vpp', 'Sổ kraft spiral', 'vpp-so-kraft-thumb.jpg', ['vpp-so-kraft']),
    ('so-khau', 'vpp', 'Sổ khâu tay tái chế', 'vpp-so-khau-thumb.jpg', ['vpp-so-khau.png']),
    ('gom', 'gom', 'Gốm sứ Nhật chọn lọc', 'gom-thumb.jpg', ['gom-1.jpg']),
    ('set-qua', 'set-qua', 'Set quà tặng', 'set-qua-tang-thumb.jpg', ['set-qua-tang-1.png']),
]


def product_rows():
    return [{'id': f'p{i}', 'sku': sku, 'category': cat, 'name_vi': name, 'name_en': name, 'desc_vi': 'Mô tả ' + name,
             'desc_en': None, 'price': 50000, 'price_max': None, 'in_stock': True, 'is_published': True,
             'image': 'images/products/' + img, 'gallery': gal, 'sort_order': i * 10, 'shelf': SHELF.get(sku),
             'cutout': 'images/studio/sp/origami.webp' if sku == 'origami' else None, 'sprite': None}
            for i, (sku, cat, name, img, gal) in enumerate(PRODUCTS)]


def fabric_rows():
    """Kho vải as seeded (supabase/migrations/20261014b_kho_vai_seed.sql),
    each with its place (fabric_private)."""
    sql = (ROOT / 'supabase/migrations/20261014b_kho_vai_seed.sql').read_text(encoding='utf-8')
    rows = [{'id': int(m[1]), 'name_vi': m[2], 'name_en': m[3], 'tone': m[4], 'kind': m[5], 'material': m[6], 'img': m[7],
             'in_stock': True, 'is_visible': True, 'sort_order': int(m[8])}
            for m in re.finditer(r"\((\d+), '((?:[^']|'')*)', '((?:[^']|'')*)', '(\w+)', '(\w+)', '((?:[^']|'')*)', '([^']+)', (\d+)\)", sql)]
    places = {int(a): b for a, b in re.findall(r"\((\d+), '(Phòng[^']*)'\)", sql)}
    big = (ROOT / 'supabase/migrations/20261015_kho_vai_photo.sql').read_text(encoding='utf-8')
    photos = {a: (b, float(k)) for a, b, k in re.findall(r"\('(images/[^']+)', '(images/[^']+)', ([\d.]+)\)", big)}
    for r in rows:
        r['place'] = places.get(r['id'])
        if r['img'] in photos:
            r['photo'], r['photo_k'] = photos[r['img']]
    # 20261015c: the checks / stripes drawn again show 3 swatch widths
    drawn = (ROOT / 'supabase/migrations/20261015c_ke_ve_lai_xoay_vai.sql').read_text(encoding='utf-8')
    m = re.search(r"set photo_k = ([\d.]+) where photo in \(([^)]*)\)", drawn)
    for r in rows:
        if r.get('photo') and "'%s'" % r['photo'] in m[2]:
            r['photo_k'] = float(m[1])
    # 20261014d: second photos of the same cloth removed, a few renamed
    gop = (ROOT / 'supabase/migrations/20261014d_kho_vai_gop.sql').read_text(encoding='utf-8')
    gone = {int(x) for x in re.search(r'where id in \(([\d, ]+)\)', gop)[1].split(',')}
    rows = [r for r in rows if r['id'] not in gone]
    for m in re.finditer(r"set name_vi = '([^']*)', name_en = '([^']*)' where id = (\d+)", gop):
        for r in rows:
            if r['id'] == int(m[3]):
                r['name_vi'], r['name_en'] = m[1], m[2]
    # 20261022: the room "sau cửa treo đồ", next ids, photo and place in the rows
    sau = (ROOT / 'supabase/migrations/20261022_kho_vai_sau_cua.sql').read_text(encoding='utf-8')
    place = re.search(r"select id, '([^']+)' from added", sau)[1]
    # the live table gave them 73 on (its sequence had passed 72): the moods
    # name real prints by id (js/patch.js MOODS), so the same ids here
    nid = max(max(r['id'] for r in rows), 72)
    for m in re.finditer(r"\('((?:[^']|'')*)', '((?:[^']|'')*)', '(\w+)', '(\w+)', '((?:[^']|'')*)', '([^']+)', '([^']+)', ([\d.]+), (\d+)\)", sau):
        nid += 1
        rows.append({'id': nid, 'name_vi': m[1], 'name_en': m[2], 'tone': m[3], 'kind': m[4], 'material': m[5], 'img': m[6],
                     'photo': m[7], 'photo_k': float(m[8]), 'in_stock': True, 'is_visible': True, 'sort_order': int(m[9]), 'place': place})
    return rows


class FakeDB:
    """Just enough of Supabase: the owner's profile, studio_layout + studio_assets
    rows, products, and a storage bucket that keeps what is uploaded."""

    def __init__(self):
        self.rows = {}
        self.names = {}
        self.assets = []
        self.files = {}
        self.patches = []
        self.info = {}       # studio_info by src
        self.sessions = []   # sessions_public
        self.posts = []
        self.notes = []      # approved notes (the memo board)
        self.gone = set()    # categories whose products are all hidden / deleted
        self.wtypes = []     # workshop_types
        self.wt_patches = []
        self.extra = []      # more products rows (the choices check)
        self.wear = None     # products.wear by sku (the thudo check); None: no such column yet
        self.cuts = {}       # Ảnh cắt nền by sku, over product_rows()
        self.layout_delay = 0   # seconds the live layout takes to come (a slow phone)
        self.fabrics = []    # Kho vải rows, each with its place (fabric_private)
        self.fab_log = []    # writes to fabrics / fabric_private
        self.fab_urls = []   # every fabrics request (customers must never ask for places)
        self.orders = []
        self.pricing = None       # settings 'design_pricing' (None: no row)
        self.pricing_saved = []   # what admin wrote there
        self.order_calls = []     # create_order bodies
        self.order_patches = []   # admin writes to orders: (id, body) (the tien check)
        self.order_reply = None   # over the default answer of create_order (the order check)
        self.payment = None       # settings 'payment' (None: no row, so no payment choice in the form)

    async def route(self, r):
        u, m = r.request.url, r.request.method
        if '/rpc/me' in u:
            return await r.fulfill(status=200, content_type='application/json',
                                   body='[{"user_id":"x","role":"owner","display_name":"Anna"}]')
        if '/rest/v1/studio_layout' in u:
            if m == 'POST':
                b = json.loads(r.request.post_data)
                # the real table: check constraint studio_layout_id_check
                if not re.fullmatch(r'draft|live|p-[a-z0-9-]{1,40}', b['id']):
                    return await r.fulfill(status=400, content_type='application/json',
                                           body=json.dumps({'message': 'new row for relation "studio_layout" violates check constraint "studio_layout_id_check"'}))
                self.rows[b['id']] = b['data']
                self.names[b['id']] = b.get('name')
                return await r.fulfill(status=201, body='')
            if m == 'DELETE':
                i = re.search(r'id=eq\.([^&]+)', u).group(1)
                self.rows.pop(i, None)
                return await r.fulfill(status=204, body='')
            if 'or=(' in u:   # the saved layouts list
                rows = [{'id': k, 'name': self.names.get(k), 'updated_at': '2026-10-06T00:00:00Z', 'data': v} for k, v in self.rows.items()]
                return await r.fulfill(status=200, content_type='application/json', body=json.dumps(rows))
            mm = re.search(r'id=eq\.([^&]+)', u)
            i = mm.group(1) if mm else None
            if self.layout_delay:
                await asyncio.sleep(self.layout_delay)
            rows = [{'data': self.rows[i]}] if i in self.rows else []
            return await r.fulfill(status=200, content_type='application/json', body=json.dumps(rows))
        if '/rest/v1/fabric_private' in u:
            self.fab_urls.append(u)
            b = json.loads(r.request.post_data or '{}')
            self.fab_log.append(('place', b))
            for f in self.fabrics:
                if f['id'] == b.get('fabric_id'):
                    f['place'] = b.get('place')
            return await r.fulfill(status=201, body='')
        if '/rest/v1/fabrics' in u:
            self.fab_urls.append(u)
            mm = re.search(r'id=eq\.(\d+)', u)
            fid = int(mm.group(1)) if mm else None
            if m == 'POST':
                b = json.loads(r.request.post_data)
                b['id'] = max([f['id'] for f in self.fabrics] + [0]) + 1
                b.setdefault('in_stock', True); b.setdefault('is_visible', True); b.setdefault('sort_order', 0)
                self.fabrics.append(b)
                self.fab_log.append(('new', b))
                return await r.fulfill(status=201, content_type='application/json', body=json.dumps([b]))
            if m == 'PATCH':
                b = json.loads(r.request.post_data)
                self.fab_log.append(('patch', fid, b))
                hit = [f for f in self.fabrics if f['id'] == fid]
                for f in hit:
                    f.update(b)
                return await r.fulfill(status=200, content_type='application/json', body=json.dumps(hit))
            if m == 'DELETE':
                self.fab_log.append(('delete', fid))
                self.fabrics = [f for f in self.fabrics if f['id'] != fid]
                return await r.fulfill(status=204, body='')
            staff = 'fabric_private' in u
            rows = [dict({k: v for k, v in f.items() if k != 'place'}, **({'fabric_private': {'place': f.get('place')}} if staff else {}))
                    for f in self.fabrics]
            return await r.fulfill(status=200, content_type='application/json', body=json.dumps(rows))
        if '/rest/v1/settings' in u:
            if m == 'POST':
                self.pricing_saved.append(json.loads(r.request.post_data))
                return await r.fulfill(status=201, body='')
            if 'design_pricing' in u:
                rows = [{'value': self.pricing}] if self.pricing else []
                return await r.fulfill(status=200, content_type='application/json', body=json.dumps(rows))
            if 'eq.payment' in u and self.payment:
                return await r.fulfill(status=200, content_type='application/json', body=json.dumps([{'value': self.payment}]))
        if '/rpc/create_order' in u:
            self.order_calls.append(json.loads(r.request.post_data))
            reply = dict({'ok': True, 'code': 'GEM-TEST1', 'subtotal': 0, 'has_unpriced': False, 'payment_method': 'cod'}, **(self.order_reply or {}))
            return await r.fulfill(status=200, content_type='application/json', body=json.dumps(reply))
        if '/rest/v1/orders' in u and m == 'PATCH':
            b = json.loads(r.request.post_data)
            i = re.search(r'id=eq\.([^&]+)', u).group(1)
            self.order_patches.append((i, b))
            hit = [o for o in self.orders if str(o['id']) == i]
            for o in hit:
                o.update(b)
            return await r.fulfill(status=200, content_type='application/json', body=json.dumps(hit))
        if '/rest/v1/orders' in u and m == 'GET':
            return await r.fulfill(status=200, content_type='application/json', body=json.dumps(self.orders))
        if '/rest/v1/studio_info' in u:
            if m == 'POST':
                b = json.loads(r.request.post_data)
                self.info[b['src']] = b
                return await r.fulfill(status=201, body='')
            return await r.fulfill(status=200, content_type='application/json', body=json.dumps(list(self.info.values())))
        if '/rest/v1/workshop_types' in u:
            if m == 'PATCH':
                b = json.loads(r.request.post_data)
                self.wt_patches.append(b)
                i = re.search(r'id=eq\.([^&]+)', u).group(1)
                for t in self.wtypes:
                    if t['id'] == i:
                        t.update(b)
                return await r.fulfill(status=200, content_type='application/json', body='[{}]')
            return await r.fulfill(status=200, content_type='application/json', body=json.dumps(self.wtypes))
        if '/rest/v1/sessions_public' in u:
            return await r.fulfill(status=200, content_type='application/json', body=json.dumps(self.sessions))
        if '/rest/v1/posts' in u:
            return await r.fulfill(status=200, content_type='application/json', body=json.dumps(self.posts))
        if '/rest/v1/notes' in u:
            return await r.fulfill(status=200, content_type='application/json', body=json.dumps(self.notes))
        if '/rest/v1/products' in u:
            if m == 'PATCH':
                self.patches.append(json.loads(r.request.post_data))
                return await r.fulfill(status=200, content_type='application/json', body='[{}]')
            rows = [p for p in product_rows() + self.extra if p['category'] not in self.gone]
            if self.wear is not None:
                rows = [p if 'wear' in p else dict(p, wear=self.wear.get(p['sku'])) for p in rows]
            rows = [dict(p, cutout=self.cuts[p['sku']]) if p['sku'] in self.cuts else p for p in rows]
            return await r.fulfill(status=200, content_type='application/json', body=json.dumps(rows))
        if '/rest/v1/studio_assets' in u:
            i = (re.search(r'id=eq\.([^&]+)', u) or [None, None])[1]
            if m == 'POST':
                b = json.loads(r.request.post_data)
                b['id'] = f'a{len(self.assets) + 1}'
                self.assets.append(b)
                return await r.fulfill(status=201, content_type='application/json', body=json.dumps([b]))
            if m == 'PATCH':
                for a in self.assets:
                    if a['id'] == i:
                        a.update(json.loads(r.request.post_data))
                return await r.fulfill(status=204, body='')
            if m == 'DELETE':
                self.assets = [a for a in self.assets if a['id'] != i]
                return await r.fulfill(status=204, body='')
            return await r.fulfill(status=200, content_type='application/json', body=json.dumps(self.assets))
        if '/storage/v1/object/public/gem-media/' in u:
            f = self.files.get(u.split('/gem-media/')[1])
            if f:
                return await r.fulfill(status=200, content_type=f[0], body=f[1],
                                       headers={'Access-Control-Allow-Origin': '*'})
            return await r.fulfill(status=404, body='')
        if '/storage/v1/object/gem-media/' in u and m == 'POST':
            if 'hong' in u:   # a file the storage refuses: the batch upload must carry on
                return await r.fulfill(status=400, content_type='application/json', body='{"message":"giả lập lỗi"}')
            self.files[u.split('/gem-media/')[1]] = (r.request.headers.get('content-type'), r.request.post_data_buffer)
            return await r.fulfill(status=200, content_type='application/json', body='{}')
        if '/rest/v1/' in u or '/rpc/' in u:
            return await r.fulfill(status=200, content_type='application/json', body='[]')
        await r.abort()


async def launch(p):
    exe = os.environ.get('CHROMIUM') or ('/opt/pw-browsers/chromium' if Path('/opt/pw-browsers/chromium').exists() else None)
    return await p.chromium.launch(executable_path=exe) if exe else await p.chromium.launch()


# The first-visit tips would sit over what the other checks tap: off, except
# where a check names gem-guide itself.
GUIDE_OFF = "localStorage.setItem('gem-guide', JSON.stringify({seen: {}, off: true}));"
# Litter falling on the street (Bất ngờ ngoài phố) would land on what the
# other checks tap: off, except where a check names gem-batngo itself.
BN_OFF = "localStorage.setItem('gem-batngo', '0');"


async def page(browser, db, w, h, init=''):
    ctx = await browser.new_context(viewport={'width': w, 'height': h}, is_mobile=w < 768, has_touch=w < 768)
    await ctx.route('**/*.supabase.co/**', db.route)
    init = init if 'gem-batngo' in init else BN_OFF + init
    await ctx.add_init_script(init if 'gem-guide' in init else GUIDE_OFF + init)
    pg = await ctx.new_page()
    pg.errors = []
    pg.on('pageerror', lambda e: pg.errors.append(str(e)))
    pg.on('dialog', lambda d: asyncio.ensure_future(d.accept()))
    return pg


async def js_click(pg, sel):
    # the sticky header can sit over the target; a DOM click is what we test
    await pg.evaluate('s => document.querySelector(s).click()', sel)


async def bg(pg):
    return await pg.evaluate("document.querySelector('.st-bg').getAttribute('src')")


async def street(browser, db):
    print('street')
    for name, w, h in (('mobile', 390, 844), ('desktop', 1440, 900)):
        pg = await page(browser, db, w, h)
        await pg.goto(f'{BASE}/studio.html')
        await pg.wait_for_timeout(1500)
        check('ngoai' in (await bg(pg)), f'{name}: opens on the street')
        await pg.screenshot(path=OUT / f'street-{name}-1.png')
        await js_click(pg, '.st-hot[data-hot="enter"]')
        await pg.wait_for_timeout(3000)
        check('ngoai' not in (await bg(pg)), f'{name}: the door leads in')
        await pg.screenshot(path=OUT / f'street-{name}-2.png')
        await js_click(pg, '.st-hot[data-hot="door"]')
        await pg.wait_for_timeout(800)
        await js_click(pg, '[data-out]')
        await pg.wait_for_timeout(1500)
        check('ngoai' in (await bg(pg)), f'{name}: "Ra ngoài cửa" goes back out')
        check(not pg.errors, f'{name}: no script errors {pg.errors}')
        await pg.context.close()


async def wear(browser, db):
    print('wear')
    for who in ('p1', 'p2', 'p3', 'p4'):
        init = (f"sessionStorage.setItem('gem-scene','in');sessionStorage.setItem('gem-mac',{json.dumps(json.dumps(WEAR))});"
                f"localStorage.setItem('gem-char','{who}');localStorage.setItem('gem-studio-intro','1');localStorage.setItem('gem-studio-intro-touch','1')")
        pg = await page(browser, db, 1600, 1100, init)
        await pg.goto(f'{BASE}/studio.html')
        await pg.wait_for_timeout(1500)
        n = await pg.evaluate("[...document.querySelectorAll('.st-fr')].map(f => f.querySelectorAll('.st-acc').length)")
        check(len(n) == 10 and all(c == len(WEAR) + 1 for c in n), f'{who}: {len(WEAR)} accessories + the fist on each of 10 frames ({n})')
        await pg.add_style_tag(content='.lang-hint,.st-bubble{display:none!important}')
        for i in (0, 4, 8):   # standing, walking, pushing the cart
            await pg.evaluate(f"document.querySelectorAll('.st-fr').forEach((f, k) => f.hidden = k !== {i})")
            box = await pg.evaluate(f"(() => {{ const r = document.querySelectorAll('.st-fr')[{i}].getBoundingClientRect();"
                                    " return [r.left - 60, r.top - 20, r.width + 120, r.height + 40]; })()")
            await pg.screenshot(path=OUT / f'wear-{who}-{i}.png',
                                clip={'x': max(0, box[0]), 'y': max(0, box[1]), 'width': box[2], 'height': box[3]})
        check(not pg.errors, f'{who}: no script errors {pg.errors}')
        await pg.context.close()


async def editor(browser, db):
    print('editor')
    for name, w, h in (('mobile', 412, 900), ('desktop', 1440, 900)):
        db.rows.clear()
        pg = await page(browser, db, w, h)
        await pg.goto(f'{BASE}/admin.html')
        await pg.evaluate("sessionStorage.setItem('gem-admin-token','fake')")
        await pg.goto(f'{BASE}/admin.html')
        await pg.wait_for_timeout(800)
        await js_click(pg, '[data-tab="studio"]')
        await pg.wait_for_timeout(1500)
        await pg.screenshot(path=OUT / f'editor-{name}-1.png')
        opts = await pg.evaluate("[...document.querySelectorAll('.se-bgsel option')].map(o => o.textContent)")
        check('Mặt tiền' not in opts and len(opts) >= 2, f'{name}: studio backgrounds only inside ({opts})')
        r = await pg.evaluate("(() => { const r = document.querySelector('.se-head').getBoundingClientRect(); return [r.left, r.right, document.documentElement.clientWidth]; })()")
        check(r[0] >= 0 and r[1] <= r[2], f'{name}: the header (Bố cục / Lưu / Phát hành) fits the screen ({[round(x) for x in r]})')
        # the library stays where it was after a pick
        await js_click(pg, '[data-group="cay"]')
        await pg.evaluate("(() => { const g = document.querySelector('.se-grid'); g.scrollLeft = 300; g.scrollTop = 120; })()")
        before = await pg.evaluate("(() => { const g = document.querySelector('.se-grid'); return [g.scrollLeft, g.scrollTop]; })()")
        await js_click(pg, '.se-asset[data-asset="9"]')
        await pg.wait_for_timeout(200)
        after = await pg.evaluate("(() => { const g = document.querySelector('.se-grid'); return [g.scrollLeft, g.scrollTop]; })()")
        check(before == after and before != [0, 0], f'{name}: picking a piece keeps the library scrolled ({before} → {after})')
        check(await pg.evaluate("!!document.querySelector('[data-group=__recent]')"), f'{name}: "Vừa dùng" tab appears')
        await pg.fill('.se-find', 'cay')
        await pg.wait_for_timeout(200)
        check(await pg.evaluate("document.querySelectorAll('.se-grid .se-asset').length") > 5, f'{name}: search finds pieces by tab name')
        await pg.fill('.se-find', '')
        await js_click(pg, '[data-act="del"]')
        await js_click(pg, '[data-group="cua"]')
        await js_click(pg, '.se-asset[data-asset="0"]')
        await pg.wait_for_timeout(300)
        await js_click(pg, '[data-se="w+"]')
        await js_click(pg, '[data-se="w+"]')
        await pg.wait_for_timeout(300)
        await pg.screenshot(path=OUT / f'editor-{name}-3long.png')
        check(await pg.evaluate("document.querySelectorAll('.se-bgx').length") == 3, f'{name}: Dài thêm paints wall + loop + corner')
        await pg.screenshot(path=OUT / f'editor-{name}-2.png')
        await js_click(pg, '[data-se="sc-out"]')
        await pg.wait_for_timeout(400)
        opts = await pg.evaluate("[...document.querySelectorAll('.se-bgsel option')].map(o => o.textContent)")
        check(opts == ['Mặt tiền'], f'{name}: street background only outside ({opts})')
        # the old bug: any button in the save area asked "Xuất bản?"
        await js_click(pg, '[data-hd="layouts"]')
        await pg.wait_for_timeout(300)
        check(await pg.evaluate("document.querySelector('.se-dlg').hidden && !document.querySelector('.se-sheet').hidden"),
              f'{name}: "Bố cục" opens the list, no publish question')
        await js_click(pg, '[data-sh="close"]')
        await pg.wait_for_timeout(2600)
        check('draft' in db.rows, f'{name}: changes are saved on their own (draft)')
        await js_click(pg, '[data-hd="publish"]')
        await pg.wait_for_timeout(200)
        await js_click(pg, '.se-dlg .ad-btn.on')
        # publishing is three round trips (read live, keep it as prev, save):
        # wait for the row, not a fixed time (600 ms lost the race once)
        for _ in range(25):
            await pg.wait_for_timeout(200)
            if (db.rows.get('live') or {}).get('items'):
                break
        live = db.rows.get('live') or {}
        check(len(live.get('items', [])) == 1, f'{name}: publish saves the studio piece')
        check(live.get('bg', {}).get('w') == 5792 + 2 * 1040, f'{name}: publish saves the longer wall ({live.get("bg")})')
        check(len((live.get('outside') or {}).get('items', [])) > 0, f'{name}: publish saves the street too')
        check(not pg.errors, f'{name}: no script errors {pg.errors}')

        st = await page(browser, db, w, h, "sessionStorage.setItem('gem-scene','in')")
        await st.goto(f'{BASE}/studio.html')
        await st.wait_for_timeout(1500)
        check(await st.evaluate("document.querySelectorAll('.st-item').length") == 1, f'{name}: studio.html shows the published piece')
        check(await st.evaluate("document.querySelectorAll('.st-bgx').length") == 3, f'{name}: studio.html paints the longer wall')
        await st.context.close()

        # save as a named layout, publish it from the list, undo the publish
        await js_click(pg, '[data-se="sc-in"]')
        await js_click(pg, '[data-hd="save"]')
        await pg.wait_for_timeout(200)
        await pg.fill('.se-dlg-in', 'Mùa thu')
        await js_click(pg, '.se-dlg .ad-btn.on')
        await pg.wait_for_timeout(600)
        pid = [k for k in db.rows if k.startswith('p-')]
        check(len(pid) == 1 and db.names[pid[0]] == 'Mùa thu', f'{name}: "Lưu thành…" names a new layout ({pid})')
        check('Mùa thu' in await pg.evaluate("document.querySelector('.se-docname').textContent"), f'{name}: header says which layout is being edited')
        await js_click(pg, '[data-hd="layouts"]')
        await pg.wait_for_timeout(500)
        check(await pg.evaluate("document.querySelectorAll('.se-card').length") == 1, f'{name}: the list shows the saved layout')
        old_live = json.dumps(db.rows.get('live'))
        db.rows['live']['items'] = []   # make "before" differ from the layout
        await js_click(pg, '.se-card [data-sh="live"]')
        await pg.wait_for_timeout(200)
        await js_click(pg, '.se-dlg .ad-btn.on')
        await pg.wait_for_timeout(700)
        check(db.names.get('live') == 'Mùa thu' and 'p-ban-truoc' in db.rows, f'{name}: publishing keeps the previous live copy')
        await js_click(pg, '.se-toast .ad-btn')
        await pg.wait_for_timeout(600)
        check(db.rows['live'].get('items') == [], f'{name}: "Hoàn tác phát hành" brings back what customers saw')
        await pg.screenshot(path=OUT / f'editor-{name}-layouts.png')
        await js_click(pg, '[data-sh="close"]')
        await js_click(pg, '[data-se="clear"]')
        await pg.wait_for_timeout(200)
        await js_click(pg, '.se-dlg .ad-btn.danger')
        await pg.wait_for_timeout(300)
        check(await pg.evaluate("document.querySelectorAll('.se-item').length") == 0, f'{name}: Xoá hết empties the scene')
        await fingers(pg, name)
        await pg.context.close()


# Fingers on the editor stage (pointer events with pointerType 'touch'; the
# browser's own scrolling isn't simulated, only what the editor does).
TOUCH_JS = '''([kind, x, y, dx, dy]) => {
  const t = document.elementFromPoint(x, y);
  // down on what is under the finger; the rest to the document (the editor
  // redraws the stage while dragging, so that node may be gone by then)
  const ev = (type, cx, cy) => (type === 'pointerdown' ? t : document).dispatchEvent(new PointerEvent(type, {bubbles: true, cancelable: true,
    pointerType: 'touch', pointerId: 7, isPrimary: true, clientX: cx, clientY: cy}));
  ev('pointerdown', x, y);
  if (kind === 'swipe') for (let i = 1; i <= 6; i++) ev('pointermove', x + dx * i / 6, y + dy * i / 6);
  ev('pointerup', x + (kind === 'swipe' ? dx : 0), y + (kind === 'swipe' ? dy : 0));
}'''


async def fingers(pg, name):
    await js_click(pg, '[data-group="cay"]')
    await js_click(pg, '.se-asset[data-asset="9"]')
    await js_click(pg, '.se-asset[data-asset="3"]')   # lands on top of the first
    await pg.wait_for_timeout(300)
    x, y = await center(pg, '.se-item[data-i="0"]')   # inside both; the second is drawn over it
    pos = "[...document.querySelectorAll('.se-item')].map(n => n.style.left + n.style.top)"
    sel = "(document.querySelector('.se-grab') || {dataset: {}}).dataset.i || null"
    sx, sy = await pg.evaluate("(() => { const r = document.querySelector('.se-world').getBoundingClientRect(), s = document.querySelector('.se-stage').getBoundingClientRect(); return [Math.max(r.left, s.left) + 12, s.top + 40]; })()")
    await pg.evaluate(TOUCH_JS, ['tap', sx, sy, 0, 0])   # empty wall: let go
    check(await pg.evaluate(sel) is None, f'{name}: a tap on empty wall lets go of the piece')
    before = await pg.evaluate(pos)
    await pg.evaluate(TOUCH_JS, ['swipe', x, y, -120, 0])
    check(await pg.evaluate(pos) == before, f'{name}: a swipe over pieces moves none of them')
    await pg.evaluate(TOUCH_JS, ['tap', x, y, 0, 0])
    check(await pg.evaluate(sel) == '1', f'{name}: a tap selects the top piece')
    await pg.evaluate(TOUCH_JS, ['tap', x, y, 0, 0])
    check(await pg.evaluate(sel) == '0', f'{name}: tapping it again selects the one under it')
    await pg.evaluate(TOUCH_JS, ['swipe', x, y, 40, 30])
    after = await pg.evaluate(pos)
    check(after[0] != before[0] and after[1] == before[1], f'{name}: dragging moves only the selected piece, even under another')
    # the tool strip stays scrolled when a button in it is pressed again and again
    await pg.evaluate("document.querySelector('.se-tools').scrollLeft = 200")
    t0 = await pg.evaluate("document.querySelector('.se-tools').scrollLeft")
    await js_click(pg, '[data-act="up"]')
    await js_click(pg, '[data-act="down"]')
    t1 = await pg.evaluate("document.querySelector('.se-tools').scrollLeft")
    await js_click(pg, '[data-act="up"]')
    up = await pg.evaluate(sel)
    await js_click(pg, '[data-act="down"]')
    check((up, await pg.evaluate(sel)) == ('1', '0'), f'{name}: Lên / Xuống step over the piece on top of it ({up})')
    check((t0 > 0 or name != 'mobile') and t1 == t0, f'{name}: pressing Lên / Xuống keeps the tool strip where it was ({t0} → {t1})')
    await js_click(pg, '[data-act="lock"]')
    await pg.wait_for_timeout(200)
    check(await pg.evaluate("document.querySelectorAll('.se-lockpick').length") == 1, f'{name}: a locked piece is listed to unlock')
    await pg.evaluate(TOUCH_JS, ['tap', x + 40, y + 30, 0, 0])
    check(await pg.evaluate(sel) != '0', f'{name}: a tap passes through the locked piece')
    await js_click(pg, '.se-lockpick')
    await pg.wait_for_timeout(200)
    check(await pg.evaluate(sel) == '0' and await pg.evaluate("!!document.querySelector('[data-act=lock].on')"), f'{name}: the list selects it, "Mở khoá" ready')
    held = await pg.evaluate(pos)
    gx, gy = await center(pg, '.se-grab')
    await pg.evaluate(TOUCH_JS, ['swipe', gx, gy, 50, 0])
    check(await pg.evaluate(pos) == held, f'{name}: a locked piece does not move')
    await pg.screenshot(path=OUT / f'editor-{name}-fingers.png')
    check(not pg.errors, f'{name}: no script errors (fingers) {pg.errors}')


async def center(pg, sel):
    return await pg.evaluate("s => { const r = document.querySelector(s).getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; }", sel)


async def drag(pg, a, b):
    await pg.mouse.move(*a)
    await pg.mouse.down()
    await pg.mouse.move(a[0] + 30, a[1] + 20, steps=3)
    await pg.mouse.move(*b, steps=10)
    await pg.mouse.up()


async def shop(browser, db):
    print('shop')
    ctx = await browser.new_context(viewport={'width': 1300, 'height': 760})
    await ctx.route('**/*.supabase.co/**', lambda r: r.abort())   # built-in catalogue
    await ctx.add_init_script(GUIDE_OFF + "sessionStorage.setItem('gem-scene','in');localStorage.setItem('gem-studio-intro','1');localStorage.setItem('gem-studio-intro-touch','1')")
    pg = await ctx.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.goto(f'{BASE}/studio.html')
    await pg.wait_for_timeout(1500)
    await pg.add_style_tag(content='.lang-hint{display:none!important}')
    await js_click(pg, '[data-go="shelves"]')
    await pg.wait_for_timeout(2000)
    o = await center(pg, '.st-shelf-prod[data-sku="origami"]')
    shown = "(() => { const t = document.querySelector('.st-prod-label'); return t && !t.hidden ? t.textContent : ''; })()"
    await pg.mouse.move(o[0] - 40, o[1])
    await pg.mouse.move(*o)
    await pg.wait_for_timeout(150)
    name = await pg.evaluate(shown)
    check('Origami' in name, f'the mouse over a shelf product shows its name ({name})')
    await pg.screenshot(path=OUT / 'shop-name.png')
    await pg.mouse.move(o[0], 20)   # up to the top bar
    await pg.wait_for_timeout(150)
    check(await pg.evaluate(shown) == '', 'and the name goes when the mouse leaves')
    await pg.mouse.click(*o)
    await pg.wait_for_timeout(600)
    check('Origami' in (await pg.evaluate("document.getElementById('st-sheet-body').textContent")), 'tap a shelf product opens its card')
    check(await pg.evaluate(shown) == '', 'no name left behind under the card')
    await pg.keyboard.press('Escape')
    await pg.wait_for_timeout(300)
    await drag(pg, o, await center(pg, '.gb-widget'))
    await pg.wait_for_timeout(1200)
    check(await pg.evaluate("window.GemBasket.count()") == 1, 'drag a shelf product into the basket adds it')
    await js_click(pg, '.st-hot[data-hot="cabinet"]')
    await pg.wait_for_timeout(1500)
    await js_click(pg, '[data-design-from="goi"]')
    await pg.wait_for_timeout(1200)
    say = await pg.evaluate("(document.querySelector('.gv-say') || {}).textContent || ''")
    board = await pg.evaluate("(document.querySelector('.gv-photo img') || {}).src || ''")
    check('theo ý bạn' in say and 'goi' in board, f'"Tự thiết kế theo mẫu này" opens the design table on that piece ({say[:40]}…)')
    await pg.keyboard.press('Escape')
    await pg.wait_for_timeout(300)
    await js_click(pg, '[data-go="counter"]')
    await pg.wait_for_timeout(2000)
    await pg.keyboard.press('Escape')
    await pg.wait_for_timeout(300)
    await drag(pg, await center(pg, '.st-udon'), await center(pg, '.st-fr:not([hidden])'))
    await pg.wait_for_timeout(900)
    await pg.screenshot(path=OUT / 'shop-udon-cart.png')
    check(await pg.evaluate("document.querySelectorAll('.st-bob .st-udon-ghost').length") == 1, 'Udon dropped on the character rides in the cart')
    await pg.wait_for_timeout(4500)
    check(await pg.evaluate("document.querySelector('.st-udon').style.visibility") == '', 'Udon comes home')
    check(not errs, f'no script errors {errs}')
    await ctx.close()


async def spots(browser, db):
    print('spots')
    db.rows.clear()
    pg = await page(browser, db, 1440, 900)
    await pg.goto(f'{BASE}/admin.html')
    await pg.evaluate("sessionStorage.setItem('gem-admin-token','fake')")
    await pg.goto(f'{BASE}/admin.html')
    await pg.wait_for_timeout(800)
    await js_click(pg, '[data-tab="products"]')
    await pg.wait_for_timeout(800)
    await js_click(pg, '.ad-ps-place')
    await pg.wait_for_timeout(1800)
    n = await pg.evaluate("document.querySelectorAll('.se-item.is-prod').length")
    check(n == 1, f'"Đặt vào Studio" places the product in the editor ({n})')
    steps = (('memo', 'sp-on', None), ('tu', 'sp-vi', 'Tủ của tôi'), ('sofa', 'sp-act', 'link'), ('sofa', 'sp-link', 'workshop.html'),
             ('rail', 'sp-act', 'shop:pegboard'))
    for spot, field, value in steps:
        await pg.evaluate("id => { const n = document.querySelector('.se-hot[data-id=' + id + ']'); n.dispatchEvent(new PointerEvent('pointerdown', {bubbles: true})); document.dispatchEvent(new PointerEvent('pointerup', {bubbles: true})); }", spot)
        await pg.wait_for_timeout(200)
        if value is None:
            await pg.click(f'[name="{field}"]')
        elif field == 'sp-act':
            await pg.select_option(f'[name="{field}"]', value)
        else:
            await pg.fill(f'[name="{field}"]', value)
            await pg.press(f'[name="{field}"]', 'Tab')
        await pg.wait_for_timeout(200)
    await pg.screenshot(path=OUT / 'spots-editor.png')
    await js_click(pg, '[data-hd="publish"]')
    await pg.wait_for_timeout(200)
    await js_click(pg, '.se-dlg .ad-btn.on')
    await pg.wait_for_timeout(600)
    live = db.rows.get('live') or {}
    check(live.get('spots', {}).get('memo', {}).get('off') is True, f'spot settings saved ({live.get("spots")})')
    check(any(it.get('sku') == 'origami' for it in live.get('items', [])), 'product piece saved with its sku')
    check(not pg.errors, f'no script errors {pg.errors}')
    st = await page(browser, db, 1300, 760, "sessionStorage.setItem('gem-scene','in');localStorage.setItem('gem-studio-intro','1');localStorage.setItem('gem-studio-intro-touch','1')")
    await st.goto(f'{BASE}/studio.html')
    await st.wait_for_timeout(1800)
    check(await st.evaluate('!document.querySelector(".st-hot[data-hot=memo]")'), 'spot turned off is gone from the studio')
    check(await st.evaluate('document.querySelector(".st-hot[data-hot=tu]").textContent') == 'Tủ của tôi', 'renamed spot shows its new name')
    check(await st.evaluate('!!document.querySelector(".st-shelf-prod[data-sku=origami]")'), 'placed product is pickable in the studio')
    await js_click(st, '.st-hot[data-hot="rail"]')
    await st.wait_for_timeout(800)
    tab = await st.evaluate("(document.querySelector('.st-shop-tab.is-on') || {}).getAttribute ? document.querySelector('.st-shop-tab.is-on').getAttribute('data-shop') : null")
    check(tab == 'pegboard', f'spot set to "Kệ hàng — tab Phụ kiện" opens that tab ({tab})')
    if tab:
        await js_click(st, '[data-shop="all"]')
        await st.wait_for_timeout(300)
        n_all = await st.evaluate("document.querySelectorAll('.st-shop-body .st-prod').length")
        check(n_all >= 10, f'"Tất cả" tab lists every shelf product ({n_all})')
    await st.keyboard.press('Escape')
    await st.wait_for_timeout(300)
    await js_click(st, '.st-hot[data-hot="sofa"]')
    await st.wait_for_timeout(3000)
    check(st.url.endswith('workshop.html'), f'linked spot opens its page ({st.url})')
    check(not st.errors, f'no script errors {st.errors}')
    await st.context.close()
    await pg.context.close()


def test_photo(path, w=2000, h=1500):
    """A product shot on white paper: off-white background, a red ring with a
    white middle (must survive "Xoá nền trắng": it doesn't touch the edge)."""
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (w, h), (247, 245, 240))
    d = ImageDraw.Draw(im)
    d.ellipse((w * .3, h * .25, w * .7, h * .75), fill=(180, 60, 50))
    d.ellipse((w * .42, h * .4, w * .58, h * .6), fill=(250, 250, 250))
    im.save(path, quality=92)
    return str(path)


def decode(blob):
    from PIL import Image
    return Image.open(io.BytesIO(blob))


async def admin_page(browser, db, w, h):
    pg = await page(browser, db, w, h)
    await pg.goto(f'{BASE}/admin.html')
    await pg.evaluate("sessionStorage.setItem('gem-admin-token','fake')")
    await pg.goto(f'{BASE}/admin.html')
    await pg.wait_for_timeout(800)
    return pg


async def library(browser, db):
    print('library')
    db.rows.clear(); db.assets.clear(); db.files.clear()
    photo = test_photo(OUT / 'lib-photo.jpg', 1600, 1200)
    for name, w, h in (('mobile', 412, 900), ('desktop', 1440, 900)):
        db.assets.clear(); db.rows.clear()
        pg = await admin_page(browser, db, w, h)
        await js_click(pg, '[data-tab="studio"]')
        await pg.wait_for_timeout(1500)
        tabs = await pg.evaluate("[...document.querySelectorAll('.se-tabs [data-group]')].map(b => b.textContent)")
        check(tabs.count('Sản phẩm thật') == 1, f'{name}: one "Sản phẩm thật" tab (shipped + database cut-outs)')
        await pg.set_input_files('[name="se-file"]', photo)
        await pg.wait_for_timeout(300)
        check(await pg.evaluate("!!document.querySelector('.se-upform')"), f'{name}: picking a file asks where it goes')
        await pg.select_option('[name="up-grp"]', '__new')
        await pg.fill('[name="up-new"]', 'Đồ thử')
        await pg.dispatch_event('[name="up-new"]', 'change')
        await js_click(pg, '[name="up-cut"]')
        await pg.screenshot(path=OUT / f'library-{name}-1.png')
        await js_click(pg, '[data-up="save"]')
        await pg.wait_for_timeout(2500)
        a = db.assets[0] if db.assets else {}
        check(a.get('grp') == 'Đồ thử', f'{name}: saved to the new tab ({a.get("grp")})')
        f = db.files.get(a.get('src', '').split('/gem-media/')[-1])
        if f:
            im = decode(f[1]).convert('RGBA')
            check(im.getpixel((0, 0))[3] == 0, f'{name}: white background removed ({f[0]}, {im.size})')
            cx, cy = im.size[0] // 2, im.size[1] // 2
            check(im.getpixel((cx, cy))[3] == 255, f'{name}: white inside the product kept')
            check(max(im.size) <= 1280 and len(f[1]) < 300_000, f'{name}: shrunk ({im.size}, {len(f[1]) // 1024} KB)')
        else:
            check(False, f'{name}: file uploaded')
        check(await pg.evaluate("document.querySelector('.se-chip.is-on[data-group]').textContent") == 'Đồ thử',
              f'{name}: library shows the new tab')
        check(await pg.evaluate("document.querySelectorAll('.se-item').length") == 1, f'{name}: and puts the picture in the scene')
        await pg.screenshot(path=OUT / f'library-{name}-2.png')
        await js_click(pg, '[data-manage]')
        await js_click(pg, '.se-asset.is-own')
        await pg.wait_for_timeout(200)
        await pg.fill('[name="as-name"]', 'Bình hoa')
        await pg.select_option('[name="as-grp"]', 'cua')
        await js_click(pg, '[data-asset-save]')
        await pg.wait_for_timeout(500)
        check(db.assets and db.assets[0]['grp'] == 'cua' and db.assets[0]['name'] == 'Bình hoa', f'{name}: rename + move saved')
        check(await pg.evaluate("[...document.querySelectorAll('.se-tabs [data-group]')].every(b => b.textContent !== 'Đồ thử')"),
              f'{name}: emptied tab disappears')
        await js_click(pg, '.se-asset.is-own')
        await pg.wait_for_timeout(200)
        await js_click(pg, '[data-asset-del]')
        await pg.wait_for_timeout(100)
        await js_click(pg, '.se-dlg .ad-btn.danger')
        await pg.wait_for_timeout(500)
        check(not db.assets, f'{name}: removed from the library')

        # several at once: drop one before saving, one refused by storage
        files = [test_photo(OUT / f'{n}.jpg', 900, 700) for n in ('ghe', 'den', 'hong', 'thua')]
        items0 = await pg.evaluate("document.querySelectorAll('.se-item').length")
        await pg.set_input_files('[name="se-file"]', files)
        await pg.wait_for_timeout(300)
        check(await pg.evaluate("document.querySelectorAll('.se-up-strip img').length") == 4, f'{name}: four files in one go')
        await js_click(pg, '[data-up-drop="3"]')
        await pg.wait_for_timeout(100)
        await pg.screenshot(path=OUT / f'library-{name}-batch.png')
        await js_click(pg, '[data-up="save"]')
        await pg.wait_for_timeout(4000)
        names = sorted(a['name'] for a in db.assets)
        check(names == ['den', 'ghe'], f'{name}: the good ones saved, named after their files ({names})')
        left = await pg.evaluate("[...document.querySelectorAll('.se-upform img')].map(i => i.title || 'one')")
        check(len(left) == 1, f'{name}: the refused one stays in the form ({left})')
        msg = await pg.evaluate("document.querySelector('.se-status').textContent")
        check('hong' in msg, f'{name}: status names it ({msg[:70]}…)')
        check(await pg.evaluate("document.querySelectorAll('.se-item').length") == items0, f'{name}: a batch is not dropped into the scene')
        await js_click(pg, '[data-up="cancel"]')
        check(not pg.errors, f'{name}: no script errors after the batch {pg.errors}')
        check(not pg.errors, f'{name}: no script errors {pg.errors}')
        await pg.context.close()


async def product(browser, db):
    print('product')
    db.patches.clear(); db.files.clear()
    photo = test_photo(OUT / 'prod-photo.jpg')
    pg = await admin_page(browser, db, 412, 900)
    await js_click(pg, '[data-tab="products"]')
    await pg.wait_for_timeout(800)
    await js_click(pg, '.ad-edit-prod')
    await pg.wait_for_timeout(300)
    n0 = await pg.evaluate("document.querySelectorAll('.ad-gal img').length")
    await pg.set_input_files('[data-up="cover"]', photo)
    await pg.wait_for_timeout(2500)
    check(await pg.evaluate("document.querySelectorAll('.ad-gal img').length") == n0 + 1, 'main photo also goes first in the gallery')
    await pg.set_input_files('[data-up="gallery"]', [photo, photo])
    await pg.wait_for_timeout(3000)
    check(await pg.evaluate("document.querySelectorAll('.ad-gal img').length") == n0 + 3, 'two more gallery photos')
    await js_click(pg, '[data-gal-del="1"]')
    await js_click(pg, '.ad-cut-go')
    await pg.wait_for_timeout(2500)
    check((await pg.evaluate("document.querySelector('.ad-cut-prev img').src")).startswith('blob:'), '"Xoá nền trắng" shows a preview')
    await pg.select_option('[name="shelf"]', 'pegboard')
    await pg.screenshot(path=OUT / 'product-form.png', full_page=True)
    await js_click(pg, '.ad-post-form [type="submit"]')
    await pg.wait_for_timeout(1500)
    body = db.patches[-1] if db.patches else {}
    check(body.get('shelf') == 'pegboard', f'Kệ saved ({body.get("shelf")})')
    check(len(body.get('gallery') or []) == n0 + 2 and '/gem-media/' in body['gallery'][0], f'gallery saved, new photo first')
    sizes = {}
    for key in ('image', 'cutout'):
        f = db.files.get((body.get(key) or '').split('/gem-media/')[-1])
        sizes[key] = (decode(f[1]).size, len(f[1]) // 1024, f[0]) if f else None
    big = db.files.get(body['gallery'][0].split('/gem-media/')[-1]) if body.get('gallery') else None
    check(sizes['image'] and sizes['image'][0] == (600, 600), f'card photo is a 600px square {sizes["image"]}')
    check(big and max(decode(big[1]).size) == 1280, f'gallery photo shrunk to 1280px ({len(big[1]) // 1024 if big else "?"} KB)')
    check(sizes['cutout'] and sizes['cutout'][0][0] < 1024, f'cut-out uploaded on Lưu, trimmed {sizes["cutout"]}')
    check(not pg.errors, f'no script errors {pg.errors}')
    await pg.context.close()


async def prodlib(browser, db):
    print('prodlib')
    db.rows.clear(); db.patches.clear(); db.files.clear()
    bucket = 'https://dxdovvqsfjeizsoprrfn.supabase.co/storage/v1/object/public/gem-media/'
    db.assets = [{'id': 'a1', 'grp': 'products', 'name': 'nen-cupcake', 'src': bucket + '1-nen-cupcake-cut.webp', 'w': 300, 'h': 300},
                 {'id': 'a2', 'grp': 'products', 'name': 'túi (6)', 'src': bucket + '2-tui-6-.webp', 'w': 300, 'h': 300}]
    with_cut = sum(1 for r in product_rows() if r['cutout'])
    for name, w, h in (('mobile', 412, 900), ('desktop', 1440, 900)):
        db.rows.clear()
        pg = await admin_page(browser, db, w, h)
        await js_click(pg, '[data-tab="studio"]')
        await pg.wait_for_timeout(1500)
        await js_click(pg, '[data-group="sp"]')
        await pg.wait_for_timeout(200)
        got = await pg.evaluate("""[...document.querySelectorAll('.se-grid .se-asset')].map(b => [b.classList.contains('is-photo'), b.title])""")
        photos = [t for p, t in got if p]
        check(len(got) == len(PRODUCTS) and len(photos) == len(PRODUCTS) - with_cut and all('chưa cắt nền' in t for t in photos)
              and not got[0][0], f'{name}: every product in "Sản phẩm thật", cut-outs first, photos marked ({len(got)}, {len(photos)} photos)')
        await pg.screenshot(path=OUT / f'prodlib-{name}-editor.png')
        i = [p for p, _ in got].index(True)
        await js_click(pg, f'.se-grid .se-asset[data-asset="{i}"]')
        await pg.wait_for_timeout(600)
        it = await pg.evaluate("(() => { const n = [...document.querySelectorAll('.se-item')].pop(); return n ? n.className : ''; })()")
        check('is-frame' in it and 'is-prod' in it, f'{name}: a photo goes on framed, as a product ({it})')
        await pg.context.close()

    # the product form: "Chọn từ thư viện"
    pg = await admin_page(browser, db, 412, 900)
    await js_click(pg, '[data-tab="products"]')
    await pg.wait_for_timeout(800)
    await js_click(pg, '.ad-edit-prod')
    await pg.wait_for_timeout(300)
    await js_click(pg, '.ad-cut-lib-go')
    await pg.wait_for_timeout(500)
    n = await pg.evaluate("document.querySelectorAll('.ad-cut-pick').length")
    first = await pg.evaluate("(document.querySelector('.ad-cut-pick span') || {}).textContent")
    check(n == 2 and first == 'túi (6)', f'"Chọn từ thư viện" lists the uploaded pictures, newest first ({n}, {first})')
    await pg.fill('.ad-cut-find', 'cupcake')
    await pg.wait_for_timeout(100)
    check(await pg.evaluate("document.querySelectorAll('.ad-cut-pick').length") == 1, 'search by name')
    await pg.screenshot(path=OUT / 'prodlib-form.png', full_page=True)
    await js_click(pg, '.ad-cut-pick')
    await pg.wait_for_timeout(200)
    prev = await pg.evaluate("document.querySelector('.ad-cut-prev img').getAttribute('src')")
    check(prev == bucket + '1-nen-cupcake-cut.webp' and await pg.evaluate("document.querySelector('.ad-cut-lib').hidden"),
          f'picking shows it as the cut-out, the list closes ({prev})')
    files0 = len(db.files)
    await js_click(pg, '.ad-post-form [type="submit"]')
    await pg.wait_for_timeout(1500)
    body = db.patches[-1] if db.patches else {}
    check(body.get('cutout') == bucket + '1-nen-cupcake-cut.webp' and len(db.files) == files0,
          f'saved as that picture, nothing uploaded again ({body.get("cutout")}, {len(db.files) - files0} files)')
    check(not pg.errors, f'no script errors {pg.errors}')
    await pg.context.close()

    # "Thay ảnh trên kệ": a framed photo on the shelf becomes a cut-out
    db.patches.clear()
    frame = lambda src, x, sku, **kw: dict(dict(src=src, x=x, y=600, w=110, h=110, rot=0, flip=False, layer='back', frame=True, sku=sku), **kw)
    db.rows.clear()
    db.rows['draft'] = {
        'v': 1, 'bg': {'src': 'images/studio/bg/strip-tron.webp', 'w': 5792, 'h': 1024},
        'items': [frame('images/products/vai-vun-tui-9.jpg', 500, 'tui-moi'),
                  frame('images/studio/cay/cay-10.webp', 700, 'tui-moi', frame=False, w=120, h=140),   # a drawing of it
                  frame('images/products/vai-vun-bloom-charm-thumb.jpg', 900, 'bloom')],
        'udon': {'x': 5200, 'y': 560, 'w': 128, 'h': 140}, 'start': 700,
    }
    piece = "i => { const n = document.querySelector(`.se-item[data-i='${i}']`); return [n.classList.contains('is-frame'), n.querySelector('img').getAttribute('src'), n.classList.contains('is-prod')]; }"
    pg = await admin_page(browser, db, 1440, 900)
    await js_click(pg, '[data-tab="studio"]')
    await pg.wait_for_timeout(1500)
    await js_click(pg, '[data-group="sp"]')
    hint = await pg.evaluate("[...document.querySelectorAll('.se-lib .se-hint-s')].map(e => e.textContent).join(' ')")
    check('Sửa thư viện' in hint, f'"Sản phẩm thật" says how to change a picture ({hint[:50]}…)')
    await js_click(pg, '[data-manage]')
    i = await pg.evaluate("[...document.querySelectorAll('.se-grid .se-asset')].findIndex(b => b.title.startsWith('Túi mới thử'))")
    check(await pg.evaluate("document.querySelectorAll('.se-lib.is-manage .se-asset.is-prod').length") > 1, 'products stay lit in "Sửa thư viện"')
    await js_click(pg, f'.se-grid .se-asset[data-asset="{i}"]')
    await pg.wait_for_timeout(200)
    form = await pg.evaluate("(document.querySelector('.se-cutfor') || {}).textContent || ''")
    check('Túi mới thử' in form and 'Đổi luôn 1 món' in form, f'tapping it opens "Thay ảnh trên kệ", 1 piece to change ({form[:60]}…)')
    await pg.screenshot(path=OUT / 'prodlib-replace.png')
    await js_click(pg, '[data-group="products"]')
    i = await pg.evaluate("[...document.querySelectorAll('.se-grid .se-asset')].findIndex(b => b.title === 'nen-cupcake')")
    await js_click(pg, f'.se-grid .se-asset[data-asset="{i}"]')
    await pg.wait_for_timeout(800)
    body = db.patches[-1] if db.patches else {}
    p0, p1 = await pg.evaluate(piece, 0), await pg.evaluate(piece, 1)
    check(body == {'cutout': bucket + '1-nen-cupcake-cut.webp'}, f'a library picture becomes its cut-out ({body})')
    check(p0 == [False, bucket + '1-nen-cupcake-cut.webp', True] and p1 == [False, 'images/studio/cay/cay-10.webp', True],
          f'the framed photo on the shelf turns into it, still the product; the drawing stays ({p0}, {p1})')
    sp = await pg.evaluate("(() => { document.querySelector('[data-group=\"sp\"]').click();"
                           " const b = [...document.querySelectorAll('.se-grid .se-asset')].find(b => b.title === 'Túi mới thử');"
                           " return b ? [b.classList.contains('is-prod'), b.classList.contains('is-photo'), b.querySelector('img').getAttribute('src')] : null; })()")
    check(sp == [True, False, bucket + '1-nen-cupcake-cut.webp'], f'"Sản phẩm thật" shows it as that product\'s cut-out ({sp})')
    check(not await pg.evaluate("!!document.querySelector('.se-cutfor')"), 'and the form closes')
    # from a piece selected on the stage: upload a file already cut
    await js_click(pg, '[data-manage]')
    await pg.mouse.click(*(await center(pg, '.se-item[data-i="2"]')))
    await pg.wait_for_timeout(300)
    await js_click(pg, '[data-cf-open="bloom"]')
    await pg.wait_for_timeout(200)
    from PIL import Image
    png = OUT / 'cut-up.png'
    Image.new('RGBA', (200, 300), (200, 80, 90, 255)).save(png)
    n0 = len(db.assets)
    await pg.set_input_files('[name="cf-file"]', str(png))
    await pg.wait_for_timeout(2500)
    body = db.patches[-1] if db.patches else {}
    up = (body.get('cutout') or '').split('/gem-media/')[-1]
    p2 = await pg.evaluate(piece, 2)
    check(up in db.files and p2[0] is False and p2[1] == body.get('cutout') and p2[2],
          f'"Thay ảnh trên kệ…" on a selected piece: an uploaded file becomes its cut-out, the piece too ({up}, {p2[0]})')
    check(len(db.assets) == n0 + 1 and db.assets[-1].get('name') == 'Bloom Charm (cắt nền)', 'the file goes in the library too')
    check(not pg.errors, f'no script errors {pg.errors}')
    await pg.context.close()
    db.assets = []


async def workshop(browser, db):
    """Workshop types: cover + photo library in admin (shrunk before upload),
    and the type cards on workshop.html (photo, "+N ảnh", next-session line)
    — with and without sessions on the calendar."""
    print('workshop')
    db.files.clear(); db.wt_patches.clear(); db.sessions = []
    db.wtypes = [
        {'id': 't1', 'slug': 'bia-so-vai-vun', 'name_vi': 'Bìa sổ vải vụn', 'name_en': 'Scrap-fabric notebook cover',
         'desc_vi': 'Ghép vải vụn thành bìa sổ của riêng bạn.', 'desc_en': None, 'long_vi': 'Đoạn một.',
         'duration_minutes': 120, 'price': None, 'cover': None, 'images': [], 'sort_order': 1, 'is_published': True},
        {'id': 't2', 'slug': 'giay-tai-che', 'name_vi': 'Giấy tái chế', 'name_en': 'Recycled paper',
         'desc_vi': 'Xeo giấy từ giấy vụn.', 'desc_en': None, 'long_vi': 'Đoạn một.',
         'duration_minutes': 150, 'price': 250000, 'cover': None, 'images': [], 'sort_order': 2, 'is_published': True},
    ]
    photo = test_photo(OUT / 'ws-photo.jpg', 3000, 2000)
    pg = await admin_page(browser, db, 412, 900)
    await js_click(pg, '[data-tab="sessions"]')
    await pg.wait_for_timeout(800)
    await pg.evaluate("document.querySelector('.ad-wtypes').open = true")
    card = '.ad-wt[data-id="t1"] '
    await pg.set_input_files(card + '.wt-cover-in', photo)
    await pg.wait_for_timeout(2500)
    await pg.set_input_files(card + '.wt-gal-in', [photo, photo])
    await pg.wait_for_timeout(4000)
    check(await pg.evaluate(f"document.querySelectorAll('{card}.wt-gal img').length") == 2, 'two photos in the workshop library')
    await pg.screenshot(path=OUT / 'workshop-admin.png', full_page=True)
    await js_click(pg, card + '.wt-save')
    await pg.wait_for_timeout(1500)
    body = db.wt_patches[-1] if db.wt_patches else {}
    check('/gem-media/' in (body.get('cover') or ''), 'cover saved')
    check(len(body.get('images') or []) == 2, f'library saved ({len(body.get("images") or [])})')
    f = db.files.get((body.get('cover') or '').split('/gem-media/')[-1])
    check(f and max(decode(f[1]).size) == 1280, f'cover shrunk to 1280px ({len(f[1]) // 1024 if f else "?"} KB)')
    check(not pg.errors, f'no script errors {pg.errors}')
    await pg.context.close()

    for sessions, tag in (([], 'empty'), ([{'id': 's1', 'slug': 'giay-tai-che', 'name_vi': 'Giấy tái chế', 'name_en': 'Recycled paper',
                                             'duration_minutes': 150, 'price': 250000, 'starts_at': '2030-10-16T02:00:00Z',
                                             'seats_left': 4, 'capacity': 8}], 'sessions')):
        db.sessions = sessions
        for w, h in ((375, 844), (1440, 900)):
            pg = await page(browser, db, w, h)
            await pg.goto(f'{BASE}/workshop.html')
            await pg.wait_for_timeout(1200)
            n = await pg.evaluate("document.querySelectorAll('.ws-type').length")
            check(n == 2, f'{tag} {w}px: both workshop cards shown ({n})')
            # the cards sit below the "Đặt lịch" box now: bring the lazy photo into view first
            await pg.evaluate("document.querySelector('.ws-type-pic img').scrollIntoView({block: 'center'})")
            await pg.wait_for_timeout(800)
            pic = await pg.evaluate("(() => { const i = document.querySelector('.ws-type-pic img'); return i && i.complete && i.naturalWidth })()")
            check(pic, f'{tag} {w}px: card photo loaded')
            cnt = await pg.evaluate("(document.querySelector('.ws-type-count') || {}).textContent")
            check(cnt == '+2 ảnh', f'{tag} {w}px: photo count ({cnt})')
            # Booking by message is the way in (14/11/2026): every card has "Đặt lịch",
            # no card says "Chưa có lịch", and only a type with a session gets a next-session line
            nxt = await pg.evaluate("[...document.querySelectorAll('.ws-type-next')].map(e => e.textContent)")
            ok_nxt = (len(nxt) == 1 and 'Buổi gần nhất' in nxt[0]) if sessions else nxt == []
            check(ok_nxt, f'{tag} {w}px: next-session line only where there is a session ({nxt})')
            books = await pg.evaluate("[...document.querySelectorAll('.ws-type-book')].map(a => [a.textContent, a.getAttribute('href')])")
            check(len(books) == 2 and all(t == 'Đặt lịch' and h.endswith('#dat-mon') for t, h in books), f'{tag} {w}px: "Đặt lịch" on every card ({books})')
            check(not await pg.evaluate("document.body.innerText.includes('Chưa có lịch')"), f'{tag} {w}px: no "Chưa có lịch" anywhere')
            ch = await pg.evaluate("[...document.querySelectorAll('#dat-lich [data-ch]')].map(a => a.dataset.ch)")
            check(ch[:1] == ['zalo'] and len(ch) == 4, f'{tag} {w}px: the booking box has its chat buttons, Zalo first in Vietnamese ({ch})')
            sched = await pg.evaluate("[!document.querySelector('.ws-book-or').hidden, !!document.getElementById('ws-sched-h')]")
            check(sched == ([True, True] if sessions else [False, False]), f'{tag} {w}px: calendar heading + "Hoặc giữ chỗ…" only with sessions ({sched})')
            await pg.locator('#ws-root').screenshot(path=OUT / f'workshop-{tag}-{w}.png')
            check(not pg.errors, f'no script errors {pg.errors}')
            await pg.context.close()


async def design(browser, db):
    print('design')
    for name, w, h in (('mobile', 393, 852), ('desktop', 1440, 900)):
        pg = await page(browser, db, w, h, "sessionStorage.setItem('gem-scene','in');localStorage.setItem('gem-studio-intro','1');localStorage.setItem('gem-studio-intro-touch','1');localStorage.removeItem('gem-designer')")
        await pg.goto(f'{BASE}/studio.html')
        await pg.wait_for_timeout(1500)
        await pg.add_style_tag(content='.lang-hint{display:none!important}')
        await js_click(pg, '[data-go="sewing"]')
        await pg.wait_for_timeout(2500)
        check(await pg.evaluate("document.querySelector('.st-sheet').classList.contains('is-full')"), f'{name}: the table opens full screen')
        check(await pg.evaluate("!!document.querySelector('.pt-mood.is-on')"), f'{name}: a fresh piece starts in a mood')
        n = await pg.evaluate("document.querySelectorAll('.pt-board path[data-i]').length")
        check(n == 9, f'{name}: every patch of the cushion is tappable ({n})')
        check(await pg.evaluate("document.querySelectorAll('.pt-scrap').length") == 8, f'{name}: eight scraps in the basket')
        # tap a scrap, then a patch
        sid = await pg.evaluate("document.querySelectorAll('.pt-scrap')[5].getAttribute('data-scrap')")
        await pg.click('.pt-scrap >> nth=5')
        await pg.click('.pt-board [data-i="4"]')
        await pg.wait_for_timeout(300)
        cell = await pg.evaluate("document.querySelector('.pt-board [data-i=\"4\"]').getAttribute('fill')")
        # (already that fabric there: the tap only picks the patch)
        check(wears(cell, sid), f'{name}: tap scrap, tap patch puts that fabric there ({sid} in {cell})')
        # drag another scrap onto patch 0
        sid2 = await pg.evaluate("document.querySelectorAll('.pt-scrap')[2].getAttribute('data-scrap')")
        await pg.evaluate("document.querySelector('.pt-board').scrollIntoView({block: 'start'})")
        await pg.wait_for_timeout(200)
        bx = await center(pg, '.pt-board [data-i="0"]')
        a = await center(pg, '.pt-scrap:nth-child(3)')
        await drag(pg, a, bx)
        await pg.wait_for_timeout(300)
        cell0 = await pg.evaluate("document.querySelector('.pt-board [data-i=\"0\"]').getAttribute('fill')")
        check(wears(cell0, sid2), f'{name}: drag a scrap onto a patch ({sid2} in {cell0})')
        await pg.screenshot(path=OUT / f'design-{name}-1.png')
        if name == 'mobile':
            # phone: one column that does not change as it scrolls - the
            # piece, then the basket right under it, both on the first screen
            # above the action bar; the bar stays at the bottom edge to the
            # end (Anna: "khi scroll thì bố cục bị thay đổi nhìn hơi amateur")
            box_js = """(() => { const r = e => document.querySelector(e).getBoundingClientRect();
                const b = r('.pt-board'), s = r('.pt-scraps'), a = r('.pt-actions');
                return [Math.round(b.top), Math.round(b.bottom), Math.round(s.top), Math.round(s.bottom), Math.round(a.top), Math.round(a.bottom), innerHeight]; })()"""
            await pg.evaluate("document.querySelector('.st-sheet').scrollTop = 0")
            await pg.wait_for_timeout(300)
            box = await pg.evaluate(box_js)
            check(box[0] >= 0 and box[1] <= box[2] and box[3] <= box[4] and abs(box[5] - box[6]) <= 1,
                  f'{name}: the piece and the basket under it fit the first screen above the bar ({box})')
            await pg.evaluate("document.querySelector('.st-sheet').scrollTop = 1e6")
            await pg.wait_for_timeout(300)
            end = await pg.evaluate(box_js)
            check(abs(end[5] - end[6]) <= 1, f'{name}: scrolled to the end, the bar is still at the bottom ({end})')
            st = await pg.evaluate("[getComputedStyle(document.querySelector('.pt-sec-basket')).position, getComputedStyle(document.querySelector('.pt-stage')).zIndex]")
            check(st == ['static', '1'], f'{name}: the basket does not dock; the piece (and "Xoay vải") is one layer under it ({st})')
            await pg.evaluate("document.querySelector('.st-sheet').scrollTop = 0")
        # a mood changes the fabrics, not the layout the customer picked
        await js_click(pg, '[data-layout="chong"]')
        await js_click(pg, '[data-mood="tet"]')
        await pg.wait_for_timeout(200)
        lay = await pg.evaluate("document.querySelector('[data-layout].is-on').dataset.layout")
        mood = await pg.evaluate("(document.querySelector('.pt-mood.is-on') || {dataset: {}}).dataset.mood")
        check(lay == 'chong' and mood == 'tet', f'{name}: picking a mood keeps the layout ({lay}, {mood})')
        await js_click(pg, '[data-layout="vuong"]')
        # the rearranged table: Udon + the real piece by the board, no tone/print chips
        check(await pg.evaluate("!!document.querySelector('.gv-row .gv-udon') && !!document.querySelector('.gv-row .gv-polaroid') && !document.querySelector('.pt-tones, .pt-prints')"),
              f'{name}: Udon and the real piece sit by the board; tone / print chips are gone')
        # "from my drawing": draw straight on the piece
        await js_click(pg, '[data-layout="tuve"]')
        await pg.evaluate("document.querySelector('.pt-board').scrollIntoView({block: 'center'})")
        await pg.wait_for_timeout(200)
        cb = await pg.evaluate("(() => { const r = document.querySelector('.pt-canvas').getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; })()")
        await pg.mouse.move(cb[0] + cb[2] * 0.3, cb[1] + cb[3] * 0.4)
        await pg.mouse.down()
        await pg.mouse.move(cb[0] + cb[2] * 0.7, cb[1] + cb[3] * 0.6, steps=12)
        await pg.mouse.up()
        await pg.wait_for_timeout(200)
        check(await pg.evaluate("document.querySelectorAll('.pt-board svg path[stroke-linecap=round]').length") == 1,
              f'{name}: a line drawn on the piece lands in the design')
        await js_click(pg, '.pt-scrap:nth-child(3)')
        await pg.wait_for_timeout(200)
        check(await pg.evaluate("document.querySelector('.pt-board svg title').textContent.includes('vải từng mảnh')"),
              f'{name}: while drawing, a scrap from the basket becomes the fabric under the drawing')
        await js_click(pg, '[data-pt="clear"]')
        # "Ghép theo nét vẽ": a closed loop + an edge-to-edge line cut 3 pieces
        await js_click(pg, '[data-layout="net"]')
        await pg.wait_for_timeout(200)
        cb = await pg.evaluate("(() => { const r = document.querySelector('.pt-canvas').getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; })()")
        import math
        cx, cy, rr = cb[0] + cb[2] * 0.5, cb[1] + cb[3] * 0.55, cb[2] * 0.18
        await pg.mouse.move(cx + rr, cy)
        await pg.mouse.down()
        for k in range(1, 37):
            a = k * 10 * math.pi / 180
            await pg.mouse.move(cx + rr * math.cos(a), cy + rr * math.sin(a))
        await pg.mouse.up()
        await pg.mouse.move(cb[0] + cb[2] * 0.02, cb[1] + cb[3] * 0.2)
        await pg.mouse.down()
        await pg.mouse.move(cb[0] + cb[2] * 0.98, cb[1] + cb[3] * 0.25, steps=15)
        await pg.mouse.up()
        await pg.wait_for_timeout(300)
        n = await pg.evaluate("document.querySelectorAll('.pt-board path[data-i]').length")
        check(n == 3, f'{name}: lines cut the piece into patches ({n})')
        sid3 = await pg.evaluate("document.querySelectorAll('.pt-scrap')[6].dataset.scrap")
        await js_click(pg, '.pt-scrap:nth-child(7)')
        await pg.mouse.click(cx, cy)
        await pg.wait_for_timeout(300)
        fill1 = await pg.evaluate("[...document.querySelectorAll('.pt-board path[data-i]')].map(p => p.getAttribute('fill')).join(' ')")
        check(any(wears(f, sid3) for f in fill1.split(' ')), f'{name}: tapping a cut patch through the canvas lays the held scrap on it ({sid3})')
        await pg.screenshot(path=OUT / f'design-{name}-net.png')
        # through the canvas too: nothing in hand, a tap picks the patch; a tap
        # elsewhere lets go; a new cut line (patches renumbered) drops it
        await js_click(pg, f'.pt-scrap[data-scrap="{sid3}"]')   # put it down
        nsel = "document.querySelectorAll('.pt-board .is-sel').length"
        await pg.mouse.click(cx, cy)
        await pg.wait_for_timeout(200)
        picked = await pg.evaluate(nsel)
        # the cushion fills the whole canvas: "elsewhere" is just above it
        bare = await pg.evaluate("""(() => { const s = document.querySelector('.pt-stage').getBoundingClientRect();
            const x = s.left + s.width / 2, y = s.top - 6, e = document.elementFromPoint(x, y);
            return e && e.closest('.st-sheet') && !e.closest('button, a, input, [data-i], [data-pt], .pt-canvas') ? [x, y] : null; })()""")
        if bare:
            await pg.mouse.click(*bare)
            await pg.wait_for_timeout(200)
        check(picked == 1 and bare and await pg.evaluate(nsel) == 0, f'{name}: net: a tap picks the patch, a tap elsewhere lets go ({picked}, {bare})')
        await pg.mouse.click(cx, cy)
        await pg.wait_for_timeout(200)
        picked = await pg.evaluate(nsel)
        await pg.mouse.move(cb[0] + cb[2] * 0.5, cb[1] + cb[3] * 0.02)
        await pg.mouse.down()
        await pg.mouse.move(cb[0] + cb[2] * 0.55, cb[1] + cb[3] * 0.98, steps=15)
        await pg.mouse.up()
        await pg.wait_for_timeout(300)
        check(picked == 1 and await pg.evaluate(nsel) == 0, f'{name}: net: a new cut line drops the picked patch ({picked})')
        await js_click(pg, '[data-pt="clear"]')
        await js_click(pg, '[data-mood="gem"]')
        await pg.wait_for_timeout(200)
        note = await pg.evaluate("document.querySelector('.pt-board svg title').textContent")
        check('Gem chọn' in note, f'{name}: "Gem chọn giúp" leaves the fabrics to Gem ({note[:60]}…)')
        await js_click(pg, '[data-mood="hanoi"]')
        await js_click(pg, '[data-layout="vuong"]')
        # own colour: dye the basket, put one on a patch, it travels in the code
        await js_click(pg, '[data-pt="own"]')
        await pg.evaluate("document.querySelector('[name=own]').value = '#7a4fa0'")
        await js_click(pg, '[data-own-go]')
        try:   # the dye takes a second or two; sewing before it lands redraws the piece and drops the thread
            await pg.wait_for_function("getComputedStyle(document.querySelector('.pt-scrap .pt-sf')).backgroundImage.includes('blob:')", timeout=8000)
        except Exception:
            pass   # reported by the check below
        await pg.wait_for_timeout(500)
        keys = await pg.evaluate("[...document.querySelectorAll('.pt-scrap')].map(b => b.dataset.scrap)")
        check(len(keys) == 9 and all(k.endswith('7a4fa0') for k in keys), f'{name}: own colour fills the basket with 9 kinds ({keys[:2]}…)')
        dyed = await pg.evaluate("getComputedStyle(document.querySelector('.pt-scrap .pt-sf')).backgroundImage")
        check('blob:' in dyed, f'{name}: the painted fabric is dyed in the browser ({dyed[:40]})')
        await pg.click('.pt-scrap >> nth=4')
        await pg.click('.pt-board [data-i="8"]')
        await pg.wait_for_timeout(300)
        spec = await pg.evaluate("(() => { const t = document.querySelector('.pt-board svg title').textContent; return t; })()")
        check('#7a4fa0' in spec, f'{name}: the order note names the own colour ({spec[-60:]})')
        await pg.screenshot(path=OUT / f'design-{name}-own.png')
        # sew
        await js_click(pg, '[data-pt="sew"]')
        await pg.wait_for_timeout(600)
        check(await pg.evaluate("document.querySelectorAll('.pt-thread').length") > 0, f'{name}: a thread runs along the seams')
        await pg.wait_for_timeout(2600)
        check(await pg.evaluate("!document.querySelector('.pt-done').hidden"), f'{name}: name + number appear after sewing')
        title = await pg.evaluate("document.querySelector('.pt-done-name').value")
        sub = await pg.evaluate("document.querySelector('.pt-done-sub').textContent")
        check(bool(title) and '#' in sub, f'{name}: "{title}" / {sub}')
        await pg.fill('[name="title"]', 'Gối của mẹ')
        await pg.fill('[name="by"]', 'Linh <b>')
        await pg.wait_for_timeout(2500)
        size = await pg.evaluate("(() => { const i = document.querySelector('.pt-done-card img'); return [i.naturalWidth, i.naturalHeight]; })()")
        check(size == [1080, 1920], f'{name}: the share card is 1080x1920 ({size})')
        card = await pg.evaluate("document.querySelector('.pt-done-card img').src")
        import base64
        data = await pg.evaluate("(async u => { const b = await (await fetch(u)).blob(); return await new Promise(r => { const f = new FileReader(); f.onload = () => r(f.result); f.readAsDataURL(b); }); })(arguments[0])".replace('arguments[0]', repr(card)))
        (OUT / f'design-{name}-card.png').write_bytes(base64.b64decode(data.split(',', 1)[1]))
        await pg.evaluate("document.querySelector('.pt-done').scrollIntoView({block: 'center'})")
        await pg.wait_for_timeout(300)
        await pg.screenshot(path=OUT / f'design-{name}-2done.png')
        check(await pg.evaluate("!document.querySelector('.pt-done b')"), f'{name}: the typed name never becomes HTML')
        check(await pg.evaluate("!!document.querySelector('.pt-done [data-pt=add]') && !document.querySelector('.pt-done [data-pt=add]').disabled"),
              f'{name}: the card has its own "Đặt Gem may"')
        top = await pg.evaluate("document.querySelector('.pt-board').getBoundingClientRect().top")
        check(True, f'{name}: board top after sewing {round(top)}')
        check(not pg.errors, f'{name}: no script errors {pg.errors}')
        await pg.context.close()

    # round / square coaster
    pg = await page(browser, db, 393, 852, "sessionStorage.setItem('gem-scene','in');localStorage.setItem('gem-studio-intro','1');localStorage.setItem('gem-studio-intro-touch','1')")
    await pg.goto(f'{BASE}/studio.html')
    await pg.wait_for_timeout(1500)
    await js_click(pg, '[data-go="sewing"]')
    await pg.wait_for_timeout(2500)
    await js_click(pg, '[data-product="lotcoc"]')
    await pg.wait_for_timeout(300)
    check(await pg.evaluate("!document.querySelector('.pt-shapes').hidden"), 'coaster offers Tròn / Vuông')
    await js_click(pg, '[data-shape="lotcocv"]')
    await pg.wait_for_timeout(400)
    sq = await pg.evaluate("document.querySelector('.pt-board svg').innerHTML.includes('mon-lotcocv')")
    tab = await pg.evaluate("document.querySelector('.pt-tab.is-on').dataset.product")
    check(sq and tab == 'lotcoc', f'square coaster drawn, "Lót cốc" tab stays on ({tab})')
    await js_click(pg, '[data-product="goi"]')
    await pg.wait_for_timeout(300)
    check(await pg.evaluate("document.querySelector('.pt-shapes').hidden"), 'no shape choice on other pieces')
    check(not pg.errors, f'no script errors {pg.errors}')
    await pg.context.close()

    # the round coaster: its quarters run on under the mask into the board's
    # bare corners. A tap there is beside the piece: it lets the picked patch
    # go and lays no fabric; the same through the "Ghép theo nét vẽ" canvas
    pg = await page(browser, db, 393, 852, "sessionStorage.setItem('gem-scene','in');localStorage.setItem('gem-studio-intro','1');localStorage.setItem('gem-studio-intro-touch','1')")
    await pg.goto(f'{BASE}/studio.html')
    await pg.wait_for_timeout(1500)
    await js_click(pg, '[data-go="sewing"]')
    await pg.wait_for_timeout(2500)
    await js_click(pg, '[data-product="lotcoc"]')
    await pg.wait_for_timeout(300)
    await pg.evaluate("document.querySelector('.pt-board').scrollIntoView({block: 'center'})")
    nsel = "[...document.querySelectorAll('.pt-board .is-sel')].map(p => p.dataset.i).join()"
    # its fabric, without the render's own prefix (url(#gp<n>-…) changes on every redraw)
    fill0 = "document.querySelector('.pt-board [data-i=\"0\"]').getAttribute('fill').replace(/#gp\\d+-/, '#')"
    bb = await pg.evaluate("(() => { const r = document.querySelector('.pt-board svg').getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; })()")
    corner = (bb[0] + bb[2] * 0.04, bb[1] + bb[3] * 0.04)   # over quarter 0's square, outside the circle
    on0 = await pg.evaluate("([x, y]) => { const e = document.elementFromPoint(x, y); return !!e && e.getAttribute('data-i') === '0'; }", list(corner))
    await pg.mouse.click(bb[0] + bb[2] * 0.75, bb[1] + bb[3] * 0.75)
    await pg.wait_for_timeout(200)
    picked = await pg.evaluate(nsel)
    await pg.mouse.click(*corner)
    await pg.wait_for_timeout(200)
    check(on0 and picked == '3' and await pg.evaluate(nsel) == '',
          f'round coaster: a tap on the bare corner (quarter 0 runs on under it) lets go, picks nothing ({on0}, {picked})')
    before = await pg.evaluate(fill0)
    # a scrap not already on quarter 0 (the basket is shuffled)
    other = await pg.evaluate("""(f) => { const b = [...document.querySelectorAll('.pt-scrap')].find(b => !new RegExp('#f?' + b.dataset.scrap + '(p\\\\d+)?\\\\)').test(f));
        return b ? '.pt-scrap[data-scrap="' + b.dataset.scrap + '"]' : '.pt-scrap'; }""", before)
    await js_click(pg, other)
    await pg.mouse.click(*corner)
    await pg.wait_for_timeout(200)
    mid = await pg.evaluate(fill0)
    await pg.mouse.click(bb[0] + bb[2] * 0.25, bb[1] + bb[3] * 0.25)   # quarter 0 itself: that one takes it
    await pg.wait_for_timeout(200)
    after = await pg.evaluate(fill0)
    check(mid == before != after, f'round coaster: with a scrap in hand, a tap on the bare corner lays no fabric; on the quarter it does ({before} {mid} {after})')
    await js_click(pg, other)   # put it down
    await js_click(pg, '[data-layout="net"]')
    await pg.wait_for_timeout(300)
    cb = await pg.evaluate("(() => { const r = document.querySelector('.pt-canvas').getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; })()")
    await pg.mouse.click(cb[0] + cb[2] * 0.5, cb[1] + cb[3] * 0.5)
    await pg.wait_for_timeout(200)
    picked = await pg.evaluate(nsel)
    await pg.mouse.click(cb[0] + cb[2] * 0.04, cb[1] + cb[3] * 0.04)
    await pg.wait_for_timeout(200)
    check(picked == '0' and await pg.evaluate(nsel) == '',
          f'round coaster, net: a tap on the piece picks it; a tap on the bare corner (through the canvas) lets go ({picked})')
    check(not pg.errors, f'no script errors {pg.errors}')
    await pg.context.close()

    # a friend opens the shared link
    pg = await page(browser, db, 393, 852, "localStorage.setItem('gem-studio-intro','1');localStorage.setItem('gem-studio-intro-touch','1')")
    await pg.goto(f'{BASE}/studio.html')
    await pg.wait_for_timeout(800)
    spec = await pg.evaluate("(() => { const P = window.GemPatch, d = P.blank('goi'); P.applyMood(d, P.MOODS[2]); return P.encode(d); })()")
    url = await pg.evaluate("s => window.GemPatch.url(s, 'Linh', 'bien')", spec)
    await pg.goto(url)
    await pg.wait_for_timeout(3500)
    hdr = await pg.evaluate("(document.querySelector('.pt-shared-h') || {}).textContent || ''")
    check('Linh' in hdr, f'shared link greets with the designer\'s name ({hdr})')
    same = await pg.evaluate("s => window.GemPatch.encode(window.GemPatch.parse(s)) === s && document.querySelector('.pt-mood.is-on') && document.querySelector('.pt-mood.is-on').dataset.mood", spec)
    check(same == 'bien', f'the friend sees the same design ({same})')
    await pg.screenshot(path=OUT / 'design-shared.png')
    await js_click(pg, '.pt-shared [data-pt="add"]')
    await pg.wait_for_timeout(1200)
    check(await pg.evaluate("window.GemBasket.count()") == 1, '"Đặt may giống vậy" puts it in the basket')
    check(await pg.evaluate("!!document.querySelector('.gb-pile-item svg image')"), 'the basket shows the design itself, not a sprite')
    check(await pg.evaluate("document.querySelectorAll('.st-cargo .st-cargo-item').length") >= 3, 'the design rides in the character\'s cart (every push frame)')
    check(not pg.errors, f'no script errors {pg.errors}')
    await pg.context.close()


async def catalog(browser, db):
    print('catalog')
    for name, w, h in (('mobile', 375, 844), ('desktop', 1440, 900)):
        pg = await page(browser, db, w, h)
        await pg.goto(f'{BASE}/san-pham.html')
        await pg.wait_for_timeout(1500)
        info = await pg.evaluate("""() => {
          const c = document.querySelector('.product-grid[data-cat="vai-vun"] .product-card[data-sku="tui-moi"]');
          const skus = [...document.querySelectorAll('.product-grid[data-cat="vai-vun"] .product-card')].map(x => x.dataset.sku);
          return c && { h: c.querySelector('h4').textContent, add: !!c.querySelector('.gb-add'), hidden: c.hidden, skus };
        }""")
        check(bool(info) and info['h'] == 'Túi mới thử' and info['add'] and not info['hidden'],
              f'{name}: new product gets its card with a basket button ({info and info["h"]})')
        if info:
            check(info['skus'].index('tui-moi') == 12, f'{name}: in the shop\'s order ({info["skus"]})')
        await pg.evaluate("document.querySelector('[data-sku=\"tui-moi\"]').scrollIntoView({block: 'center'})")
        await pg.wait_for_timeout(400)
        await pg.screenshot(path=OUT / f'catalog-{name}.png')
        await pg.click('[data-sku="tui-moi"] h4')
        await pg.wait_for_timeout(500)
        check(await pg.evaluate("document.querySelector('.pg-modal').classList.contains('open') && document.querySelector('.pg-title').textContent") == 'Túi mới thử',
              f'{name}: its lightbox opens')
        await pg.keyboard.press('Escape')
        await pg.click('[data-sku="tui-moi"] .gb-add')
        await pg.wait_for_timeout(1200)
        check(await pg.evaluate("window.GemBasket.count()") == 1, f'{name}: basket button adds it, without opening the lightbox')
        check(await pg.evaluate("!document.querySelector('.pg-modal').classList.contains('open')"), f'{name}: lightbox stays shut')
        check(not pg.errors, f'{name}: no script errors {pg.errors}')
        await pg.context.close()

    # a category with nothing left (all hidden / deleted in admin) goes from the page and from both lists
    shown = """() => {
      const vis = el => !!el && getComputedStyle(el).display !== 'none' && !el.closest('[hidden]');
      const out = {};
      for (const id of ['phu-kien-vai-vun', 'van-phong-pham', 'quan-ao-2hand', 'gom-su-nhat', 'set-qua', 'dich-vu']) {
        const sec = document.getElementById(id), head = sec.querySelector('.category-header') || sec.querySelector('h2');
        out[id] = [vis(head), [...document.querySelectorAll('.toc-item[href="#' + id + '"]')].map(vis)];
      }
      return out;
    }"""
    for gone, name in (({'set-qua'}, 'one category emptied'), ({c for _, c, *_ in PRODUCTS}, 'every product gone')):
        db.gone = gone
        pg = await page(browser, db, 1440, 900)
        await pg.goto(f'{BASE}/san-pham.html')
        await pg.wait_for_timeout(1500)
        got = await pg.evaluate(shown)
        # Văn phòng phẩm and Gốm sứ Nhật are put away for now (data-off): hidden, in neither list, products or not
        off = [got.pop('van-phong-pham'), got.pop('gom-su-nhat')]
        check(off == [[False, []], [False, []]], f'{name}: Văn phòng phẩm and Gốm sứ Nhật stay put away ({off})')
        emptied = {'vai-vun': 'phu-kien-vai-vun', 'vpp': 'van-phong-pham', 'gom': 'gom-su-nhat', 'set-qua': 'set-qua'}
        want = {i: i not in {emptied[c] for c in gone} for i in got}
        ok = all(got[i][0] == want[i] and all(v == want[i] for v in got[i][1]) and len(got[i][1]) == 2 for i in got)
        check(ok, f'{name}: its block and both list entries are hidden, the rest stays ({ {i: got[i][0] for i in got} })')
        await pg.screenshot(path=OUT / f'catalog-{"all" if len(gone) > 1 else "setqua"}-gone.png')
        check(not pg.errors, f'{name}: no script errors {pg.errors}')
        await pg.context.close()
    db.gone = set()


async def kinds(browser, db):
    """What a piece does ("Loại"): set in the editor, played in the studio."""
    print('kinds')
    db.rows.clear(); db.info.clear()
    pg = await page(browser, db, 1440, 900, "sessionStorage.setItem('gem-admin-token','fake')")
    await pg.goto(f'{BASE}/admin.html')
    await pg.wait_for_timeout(800)
    await js_click(pg, '[data-tab="studio"]')
    await pg.wait_for_timeout(1500)
    await js_click(pg, '[data-group="cay"]')
    await js_click(pg, '.se-asset[data-asset="9"]')
    await pg.wait_for_timeout(200)
    await pg.select_option('[name="se-kind"]', 'story')
    await pg.wait_for_timeout(200)
    check(await pg.evaluate("!!document.querySelector('.se-kindbox [name=in-body_vi]')"), 'editor: "Câu chuyện" shows the story fields')
    await pg.fill('[name="in-title_vi"]', 'Chậu cây của bà')
    await pg.fill('[name="in-body_vi"]', 'Đoạn một.\n\nĐoạn hai <b>đậm</b>.')
    await js_click(pg, '[data-info="save"]')
    await pg.wait_for_timeout(500)
    row = next(iter(db.info.values()), {})
    check(row.get('kind') == 'story' and row.get('title_vi') == 'Chậu cây của bà', f'editor: the story is saved by picture ({row.get("src")})')
    await pg.select_option('[name="se-kind"]', 'zone')
    await pg.wait_for_timeout(200)
    await pg.select_option('[name="zn-act"]', 'memo')
    await pg.fill('[name="zn-vi"]', 'Bảng nhỏ')
    await pg.dispatch_event('[name="zn-vi"]', 'change')
    await pg.fill('[name="sh-from"]', '2026-01-01')
    await pg.dispatch_event('[name="sh-from"]', 'change')
    await pg.wait_for_timeout(2600)
    it = ((db.rows.get('draft') or {}).get('items') or [{}])[-1]
    check(it.get('kind') == 'zone' and it.get('zone', {}).get('act') == 'memo' and it.get('zone', {}).get('vi') == 'Bảng nhỏ',
          f'editor: a zone keeps its action + name in the layout ({it.get("zone")})')
    await pg.check('[name="zn-notag"]')
    await pg.wait_for_timeout(2600)
    it = ((db.rows.get('draft') or {}).get('items') or [{}])[-1]
    check(it.get('zone', {}).get('notag') is True, f'editor: "Ẩn nhãn" is kept in the layout ({it.get("zone")})')
    check(it.get('show') == {'from': '2026-01-01'}, f'editor: dates to show it ({it.get("show")})')
    # an upload with a big see-through margin comes back cut to the picture
    sz = await pg.evaluate("""async () => {
      const c = document.createElement('canvas'); c.width = 400; c.height = 300;
      c.getContext('2d').fillRect(150, 100, 100, 50);
      const b = await new Promise(r => c.toBlob(r, 'image/png'));
      const f = await GemImg.shrink(new File([b], 'x.png', {type: 'image/png'}), {alpha: true});
      return GemImg.size(f).then(d => [d.w, d.h]);
    }""")
    check(sz[0] < 130 and sz[1] < 80, f'upload: see-through margins are cut away ({sz})')
    # "Khung bấm" tab: add an own box, name it, give it an action; hide a built-in one
    await js_click(pg, '[data-boxes]')
    await pg.wait_for_timeout(200)
    await js_click(pg, '[data-box-add]')
    await pg.wait_for_timeout(200)
    await pg.fill('[name="bx-vi"]', 'Gối trên tủ')
    await pg.dispatch_event('[name="bx-vi"]', 'change')
    await pg.select_option('[name="bx-act"]', 'shop:cabinet')
    await js_click(pg, '[data-boxes]')
    await js_click(pg, '[data-box-off="sofa"]')
    await pg.wait_for_timeout(2600)
    d = db.rows.get('draft') or {}
    bx = (d.get('boxes') or [{}])[0]
    check(bx.get('vi') == 'Gối trên tủ' and bx.get('act') == 'shop:cabinet', f'editor: an own tap box is saved ({bx})')
    check((d.get('spots') or {}).get('sofa', {}).get('off') is True, 'editor: a built-in box can be hidden from the list')
    drawn = await pg.evaluate("""['.se-hot[data-id="sofa"]', '.se-hot-tag[data-id="sofa"]', '.se-stand[data-id="sofa"]', '.se-hot[data-id="rail"]']
      .map(s => !!document.querySelector(s))""")
    check(drawn == [False, False, False, True], f'editor: a hidden box is off the stage — no frame, name or pin ({drawn})')
    pins = await pg.evaluate("[...document.querySelectorAll('.se-stand')].map(p => (p.querySelector('.se-stand-name') || {}).textContent || '')")
    check(len(pins) > 3 and all(pins) and 'Gối trên tủ' in pins, f'editor: every stop pin says whose it is ({pins[:4]}…)')
    await js_click(pg, '[data-box-pick="sofa"]')
    await pg.wait_for_timeout(300)
    check(await pg.evaluate("!!document.querySelector('.se-hot[data-id=\"sofa\"].is-sel')"), 'editor: "Chọn" in the list brings a hidden box up to adjust')
    await pg.keyboard.press('Escape')
    await js_click(pg, '[data-box-del="' + bx.get('id', '') + '"]')
    await pg.wait_for_timeout(200)
    check(await pg.evaluate("document.querySelectorAll('.se-hot.is-own').length") == 0, 'editor: an own box can be deleted')
    await pg.screenshot(path=OUT / 'kinds-editor.png')
    check(not pg.errors, f'editor: no script errors {pg.errors}')
    await pg.context.close()

    # the studio: one piece of each kind, near the door so they are on screen
    src = lambda n: f'images/studio/cay/cay-{n:02d}.webp'
    piece = lambda n, x, **kw: dict(src=src(n), x=x, y=700, w=160, h=200, rot=0, flip=False, layer='back', frame=False, **kw)
    lay = json.loads(json.dumps(db.rows.get('draft')))
    lay['items'] = [
        piece(10, 500, kind='story'),
        piece(4, 700, kind='talk'),
        piece(5, 900, kind='zone', zone={'act': 'memo', 'vi': 'Bảng nhỏ'}),
        piece(6, 1100, kind='board', board={'feed': 'workshop'}),
        piece(7, 1300, show={'from': '2099-01-01'}),
    ]
    lay['udon'] = {'x': 1500, 'y': 560, 'w': 128, 'h': 140}
    lay['boxes'] = [{'id': 'k-t1', 'box': [1180, 380, 1420, 620], 'stand': 1300, 'act': 'memo', 'vi': 'Gối trên tủ'}]
    lay['start'] = 300   # away from the pieces: a tap right on the character means "walk"
    db.rows['live'] = lay
    db.info = {
        src(10): {'src': src(10), 'kind': 'story', 'title_vi': 'Chậu cây của bà', 'body_vi': 'Đoạn một.\n\nĐoạn hai <b>đậm</b>.', 'lines': []},
        src(4): {'src': src(4), 'kind': 'talk', 'lines': [{'vi': 'Câu một'}, {'vi': 'Câu hai'}]},
    }
    db.sessions = [{'slug': 'tui-vai', 'name_vi': 'Workshop túi vải', 'starts_at': '2099-05-02T09:00:00+07:00', 'seats_left': 4, 'capacity': 8}]
    st = await page(browser, db, 1440, 900, "sessionStorage.setItem('gem-scene','in');localStorage.setItem('gem-studio-intro','1');localStorage.setItem('gem-studio-intro-touch','1')")
    await st.goto(f'{BASE}/studio.html')
    await st.wait_for_timeout(2000)
    check(await st.evaluate("document.querySelectorAll('.st-item').length") == 4, 'studio: a piece outside its dates is not there')
    check(await st.evaluate("document.querySelectorAll('.st-thing').length") == 4, 'studio: four pieces that do something')
    board = await st.evaluate("(document.querySelector('.st-board') || {}).textContent || ''")
    check('Workshop túi vải' in board, f'studio: the board shows the next workshop ({board})')
    await st.mouse.click(*(await center(st, '.st-thing[data-kind="talk"]')))
    await st.wait_for_timeout(200)
    a = await st.evaluate("document.querySelector('.st-talk').textContent")
    await st.mouse.click(*(await center(st, '.st-thing[data-kind="talk"]')))
    await st.wait_for_timeout(200)
    b = await st.evaluate("document.querySelector('.st-talk').textContent")
    check((a, b) == ('Câu một', 'Câu hai'), f'studio: talk says the next line each tap ({a}, {b})')
    await st.mouse.click(*(await center(st, '.st-thing[data-kind="story"]')))
    await st.wait_for_timeout(500)
    body = await st.evaluate("document.getElementById('st-sheet-body').innerHTML")
    check('Chậu cây của bà' in body and '&lt;b&gt;' in body and body.count('<p>') >= 2, 'studio: tap a story — its card, text kept as text')
    await st.keyboard.press('Escape')
    await st.wait_for_timeout(400)
    await drag(st, await center(st, '.st-thing[data-kind="story"]'), await center(st, '.st-udon'))
    await st.wait_for_timeout(700)
    check(await st.evaluate("!!document.querySelector('#st-sheet-body .st-story-udon')"), 'studio: a story dropped on Udon — Udon tells it')
    await st.screenshot(path=OUT / 'kinds-story-udon.png')
    await st.keyboard.press('Escape')
    await st.wait_for_timeout(400)
    await st.mouse.click(*(await center(st, '.st-thing[data-kind="zone"]')))
    await st.wait_for_timeout(500)
    check(await st.evaluate("document.getElementById('st-modal').hidden"), 'studio: a tap on a zone piece walks there')
    await st.mouse.click(*(await center(st, '.st-zone-label')))
    await st.wait_for_timeout(500)
    check(await st.evaluate("!!document.querySelector('#st-sheet-body .mb-form')"), 'studio: its tag opens its action (memo board)')
    check(await st.evaluate("document.querySelector('.st-zone-label').textContent") == 'Bảng nhỏ', 'studio: the zone has its name')
    await st.keyboard.press('Escape')
    await st.wait_for_timeout(400)
    # the corner of the zone's box is see-through: a tap there is not on it
    r = await st.evaluate("(() => { const r = document.querySelector('.st-thing[data-kind=zone]').getBoundingClientRect(); return [r.x, r.y]; })()")
    await st.mouse.click(r[0] + 3, r[1] + 3)
    await st.wait_for_timeout(500)
    check(await st.evaluate("!document.querySelector('#st-sheet-body .mb-form') || document.getElementById('st-modal').hidden"),
          'studio: a tap on the see-through corner of a piece passes through')
    check(await st.evaluate("(document.querySelector('.st-hot[data-hot=k-t1] .st-hot-label') || {}).textContent") == 'Gối trên tủ',
          'studio: an own tap box is there, with its name')
    await js_click(st, '.st-hot[data-hot=k-t1] .st-hot-label')
    await st.wait_for_timeout(500)
    check(await st.evaluate("!!document.querySelector('#st-sheet-body .mb-form')"), 'studio: an own tap box runs its action')
    await st.keyboard.press('Escape')
    await st.wait_for_timeout(300)
    await st.screenshot(path=OUT / 'kinds-studio.png')
    check(not st.errors, f'studio: no script errors {st.errors}')
    await st.context.close()


async def layers(browser, db):
    """"Sau người" / "Trước người": a piece stays on its side of the character
    whatever its kind. Products and pieces with a "Loại" used to be drawn over
    the character from behind. On one side, the pieces are painted in the
    owner's order whatever their kind: a decoration hung on a "Khu vực" piece
    used to end up behind it."""
    print('layers')
    db.rows.clear(); db.info.clear()
    cay = lambda n: f'images/studio/cay/cay-{n:02d}.webp'
    piece = lambda src, x, y, w, h, layer='back', **kw: dict(src=src, x=x, y=y, w=w, h=h, rot=0, flip=False, layer=layer, frame=False, **kw)
    # the character stands at 780: the product and the zone are right behind it,
    # the small plant right in front; the last "Sau người" piece is a plain
    # decoration set on the zone and the board
    db.rows['live'] = {
        'v': 1, 'bg': {'src': 'images/studio/bg/strip-tron.webp', 'w': 5792, 'h': 1024},
        'items': [
            piece(cay(6), 480, 760, 220, 300),
            piece('images/studio/sp/origami.webp', 690, 780, 230, 266, sku='origami'),
            piece(cay(5), 870, 770, 150, 333, kind='zone', zone={'act': 'memo', 'vi': 'Khu'}),
            piece(cay(4), 1080, 770, 150, 328, kind='board', board={'feed': 'workshop'}),
            piece(cay(10), 975, 720, 260, 150),
            piece(cay(10), 790, 890, 140, 160, 'front'),
            piece(cay(7), 1300, 770, 200, 300, 'front', kind='zone', zone={'act': 'memo'}),
            piece(cay(8), 1500, 770, 200, 300, 'front', kind='board', board={'feed': 'workshop'}),
        ],
        'udon': {'x': 2400, 'y': 560, 'w': 128, 'h': 140}, 'start': 780,
    }
    names = ['decoration', 'product', 'zone', 'board', 'decoration', 'decoration', 'zone', 'board']
    back = 5
    for view, w, h in (('desktop', 1440, 900), ('mobile', 390, 844)):
        st = await page(browser, db, w, h, "sessionStorage.setItem('gem-scene','in');localStorage.setItem('gem-studio-intro','1');localStorage.setItem('gem-studio-intro-touch','1')")
        await st.goto(f'{BASE}/studio.html')
        await st.wait_for_timeout(2000)
        got = await st.evaluate("""(back) => {
          const z = el => parseInt(getComputedStyle(el).zIndex, 10) || 0;
          // painted over: a higher z-index, or the same and later in the page
          const over = (a, b) => z(a) !== z(b) ? z(a) > z(b) : !!(b.compareDocumentPosition(a) & Node.DOCUMENT_POSITION_FOLLOWING);
          const who = document.querySelector('.st-player'), hot = document.querySelector('.st-hot');
          const items = [...document.querySelectorAll('.st-item')], writing = [...document.querySelectorAll('.st-board')];
          // what the browser really paints on top at a point: the hit-test order,
          // with the pieces (plain ones take no taps) made hittable for a moment
          items.forEach(el => { el.dataset.pe = el.style.pointerEvents; el.style.pointerEvents = 'auto'; });
          const deco = items[back - 1], zone = items[2], r = deco.getBoundingClientRect(), zr = zone.getBoundingClientRect();
          const x = Math.max(r.left, zr.left) + 4, y = Math.max(r.top, zr.top) + 4;   // inside both boxes
          const stack = document.elementsFromPoint(x, y).filter(el => items.includes(el));
          items.forEach(el => { el.style.pointerEvents = el.dataset.pe; });
          return {
            n: items.length,
            items: items.map(el => over(el, who)),
            writing: writing.map(el => over(el, who)),
            onPicture: writing.map(el => over(el, document.querySelector('.st-item[data-thing="' + el.getAttribute('data-thing') + '"]'))),
            overHot: items.filter(el => el.matches('.st-thing, .st-shelf-prod')).every(el => over(el, hot)),
            inOrder: items.every((el, i) => !i || (i >= back) !== (i - 1 >= back) || over(el, items[i - 1])),
            painted: stack.map(el => items.indexOf(el)),
            labelsUp: [...document.querySelectorAll('.st-hot-label')].every(el => over(el, who) && items.every(it => over(el, it))),
          };
        }""", back)
        check(got['n'] == 8, f'{view}: eight pieces in the studio ({got["n"]})')
        for i, name in enumerate(names):
            front = i >= back
            check(got['items'][i] == front, f'{view}: a {name} set "{"Trước" if front else "Sau"} người" is {"in front of" if front else "behind"} the character')
        check(got['writing'] == [False, True], f'{view}: a board\'s writing is on the same side as its picture ({got["writing"]})')
        check(all(got['onPicture']), f'{view}: a board\'s writing is over its picture ({got["onPicture"]})')
        check(got['overHot'], f'{view}: pieces that take taps stay over the tap boxes')
        check(got['inOrder'], f'{view}: on one side of the character the pieces are painted in the owner\'s order, whatever their kind')
        check(got['painted'][:2] == [back - 1, 2], f'{view}: a decoration set on a "Khu vực" piece is painted over it ({got["painted"]})')
        check(got['labelsUp'], f'{view}: the name tags stay over every piece')
        await st.screenshot(path=OUT / f'layers-{view}.png')
        check(not st.errors, f'{view}: no script errors {st.errors}')
        await st.context.close()


async def zones(browser, db):
    """The owner hides built-in tap boxes and gives their jobs to pieces
    ("Khu vực"), often uploads that sit in a much wider see-through sheet.
    The studio goes by the pictures: what lights up, where the character
    stops, the nav, the notes on the board; no frame round a piece."""
    print('zones')
    from PIL import Image
    db.rows.clear(); db.info.clear()
    bucket = 'https://dxdovvqsfjeizsoprrfn.supabase.co/storage/v1/object/public/gem-media/'

    def sheet(name, pic, size, at, canvas=(1000, 707)):
        im = Image.new('RGBA', canvas, (0, 0, 0, 0))
        im.alpha_composite(Image.open(ROOT / pic).convert('RGBA').resize(size), at)
        buf = io.BytesIO()
        im.save(buf, 'WEBP', quality=85)
        db.files[name] = ('image/webp', buf.getvalue())
        return bucket + name
    sofa = sheet('z-sofa.webp', 'images/studio/cay/cay-06.webp', (254, 351), (373, 300))      # picture in the middle of its sheet
    table = sheet('z-table.webp', 'images/studio/cay/cay-05.webp', (183, 351), (700, 300))    # picture far right in its sheet
    pa = sheet('z-pa.webp', 'images/studio/sp/origami.webp', (150, 173), (30, 110), (400, 400))    # product pictures: left / right of
    pb = sheet('z-pb.webp', 'images/studio/cay/cay-10.webp', (150, 172), (220, 110), (400, 400))   # their sheets, the sheets overlap
    story = 'images/studio/cay/cay-04.webp'
    piece = lambda src, x, y, w, h, **kw: dict(src=src, x=x, y=y, w=w, h=h, rot=0, flip=False, layer='back', frame=False, **kw)
    db.rows['live'] = {
        'v': 1, 'bg': {'src': 'images/studio/bg/strip-tron.webp', 'w': 5792, 'h': 1024},
        'items': [
            piece(sofa, 900, 640, 1000, 707, kind='zone', zone={'act': 'sofa'}),
            piece('images/studio/cay/cay-10.webp', 900, 781, 80, 91),   # a plain decoration set on the sofa: after it in the list
            piece(table, 2300, 640, 1000, 707, kind='zone', zone={'act': 'sewing'}),
            piece('images/studio/props/bang-treo.webp', 1560, 330, 300, 230, kind='zone', zone={'act': 'memo'}),
            piece(pa, 1900, 600, 400, 400, sku='origami'),
            piece(pb, 1960, 600, 400, 400, sku='oxford'),
            piece(story, 1260, 700, 120, 262, kind='story'),
        ],
        'udon': {'x': 5200, 'y': 560, 'w': 128, 'h': 140}, 'start': 1380,
        'spots': {k: {'off': True} for k in ('sofa', 'sewing', 'memo', 'counter')},
    }
    db.info = {story: {'src': story, 'kind': 'story', 'title_vi': 'Mặt nạ giấy bồi', 'body_vi': 'Chuyện kể.', 'lines': []}}
    db.notes = [{'id': f'n{i}', 'body': f'Lời nhắn {i}', 'name': None, 'created_at': '2026-10-01T00:00:00Z'} for i in range(3)]
    st = await page(browser, db, 1440, 900, "sessionStorage.setItem('gem-scene','in');localStorage.setItem('gem-studio-intro','1');localStorage.setItem('gem-studio-intro-touch','1')")
    await st.goto(f'{BASE}/studio.html')
    await st.wait_for_timeout(2500)
    await st.add_style_tag(content='.lang-hint{display:none!important}')
    rect = "s => { const r = document.querySelector(s).getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; }"
    lit = "s => document.querySelector(s).classList.contains('is-over')"
    zsofa = f'.st-thing[src$="z-sofa.webp"]'

    # the nav goes by what can be reached, box or piece
    nav = await st.evaluate("Object.fromEntries([...document.querySelectorAll('.st-nav [data-go]')].map(b => [b.dataset.go, !b.classList.contains('is-off')]))")
    check(nav.get('sewing') is True, 'nav: "Bàn thiết kế" stays, a piece does that job now')
    check(nav.get('counter') is False, 'nav: "Quầy" goes, nothing does that job')

    # by the picture, not by the sheet round it: a click on a "Khu vực" walks
    # there, its tag opens it, so the mouse over the picture lights the tag
    tag_lit = f"(() => {{ const t = document.querySelector('[data-thing-label=\"' + document.querySelector('{zsofa}').dataset.thing + '\"]'); return [document.querySelector('{zsofa}').classList.contains('is-over'), t.classList.contains('is-hover')]; }})()"
    b = await st.evaluate(rect, zsofa)
    await st.mouse.move(b[0] + b[2] * 0.12, b[1] + b[3] * 0.25)
    await st.wait_for_timeout(150)
    got = await st.evaluate(tag_lit)
    check(got == [False, False], f'the mouse on the see-through part of a piece lights nothing ({got})')
    await st.mouse.move(b[0] + b[2] * 0.5, b[1] + b[3] * 0.7)   # where the decoration lies on it
    await st.wait_for_timeout(150)
    got = await st.evaluate(tag_lit)
    check(got == [False, True], f'the mouse on its picture lights its tag, not the piece (a decoration lying on it takes nothing) ({got})')
    # the decoration is painted over the zone it was set on: the hit-test order
    # (what the browser paints on top) with the decoration made hittable for a moment
    on_top = await st.evaluate("""() => {
      const d = document.querySelector('.st-item[src$="cay/cay-10.webp"]'), z = document.querySelector('.st-thing[src$="z-sofa.webp"]');
      const r = d.getBoundingClientRect();
      d.style.pointerEvents = 'auto';
      const stack = document.elementsFromPoint(r.left + r.width / 2, r.top + r.height / 2);
      d.style.pointerEvents = '';
      return stack.indexOf(d) >= 0 && stack.indexOf(d) < stack.indexOf(z);
    }""")
    check(on_top, 'a decoration set on a "Khu vực" piece shows over it')
    a = await st.evaluate(rect, '.st-shelf-prod[src$="z-pa.webp"]')
    await st.mouse.move(a[0] + a[2] * 0.3, a[1] + a[3] * 0.5)   # on A's picture, inside B's sheet
    await st.wait_for_timeout(150)
    over = await st.evaluate("[...document.querySelectorAll('.st-shelf-prod.is-over')].map(e => e.dataset.sku)")
    tag = await st.evaluate("(() => { const t = document.querySelector('.st-prod-label'); return t && !t.hidden ? t.textContent : ''; })()")
    check(over == ['origami'] and 'Origami' in tag, f'two products whose sheets overlap: only the one under the mouse lights up ({over}, "{tag}")')
    await st.screenshot(path=OUT / 'zones-hover.png')

    # the notes sit on the board piece
    pins = await st.evaluate("""() => {
      const p = document.querySelector('.st-pins'), bd = document.querySelector('.st-thing[src$="bang-treo.webp"]');
      if (!p || !bd) return null;
      const a = p.getBoundingClientRect(), b = bd.getBoundingClientRect();
      return { n: p.children.length, inside: a.left >= b.left && a.right <= b.right && a.top >= b.top && a.bottom <= b.bottom,
               over: (parseInt(getComputedStyle(p).zIndex) || 0) >= (parseInt(getComputedStyle(bd).zIndex) || 0) && !!(bd.compareDocumentPosition(p) & Node.DOCUMENT_POSITION_FOLLOWING) };
    }""")
    check(bool(pins) and pins['n'] == 3 and pins['inside'] and pins['over'], f'memo box hidden: the notes are pinned on the board piece ({pins})')

    # a tap (it walks there), its tag (it opens), then a key: no frame round the piece
    await st.mouse.click(b[0] + b[2] * 0.5, b[1] + b[3] * 0.7)
    await st.wait_for_timeout(2600)
    walked = await st.evaluate("document.getElementById('st-modal').hidden")
    tag = await st.evaluate(f"(() => {{ const r = document.querySelector('[data-thing-label=\"' + document.querySelector('{zsofa}').dataset.thing + '\"]').getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; }})()")
    await st.mouse.click(*tag)
    await st.wait_for_timeout(600)
    opened = await st.evaluate("!document.getElementById('st-modal').hidden")
    await st.keyboard.press('Escape')
    await st.wait_for_timeout(400)
    ring = await st.evaluate(f"(() => {{ const e = document.querySelector('{zsofa}'); return [e.matches(':focus-visible'), getComputedStyle(e).outlineStyle]; }})()")
    check(walked and opened and ring == [False, 'none'], f'tap a piece (walks), its tag (opens), close with Escape: no frame left round it (walked {walked}, opened {opened}, {ring})')
    await st.keyboard.press('Tab')
    for _ in range(14):
        if await st.evaluate("!!document.activeElement && document.activeElement.matches('.st-thing')"):
            break
        await st.keyboard.press('Tab')
    kb = await st.evaluate("(() => { const e = document.activeElement, c = getComputedStyle(e); return [e.matches('.st-thing:focus-visible'), c.outlineStyle, c.filter.includes('drop-shadow')]; })()")
    check(kb == [True, 'none', True], f'reached with Tab: a rim along its outline, no box ({kb})')

    # a story in hand: Udon's bubble comes up as the place to drop it
    await st.mouse.move(600, 80)
    s = await center(st, '.st-thing[data-kind="story"]')
    await st.mouse.move(*s)
    await st.mouse.down()
    await st.mouse.move(s[0] - 60, s[1] - 120, steps=6)
    await st.wait_for_timeout(200)
    drop = await st.evaluate("(() => { const b = document.getElementById('st-bubble'); return [!b.hidden && b.classList.contains('is-drop'), b.textContent.trim()]; })()")
    check(drop[0] and 'Udon' in drop[1], f'dragging a story: the bubble says where to drop it ({drop[1][:40]})')
    await st.screenshot(path=OUT / 'zones-story-drag.png')
    bb = await center(st, '#st-bubble')
    await st.mouse.move(*bb, steps=8)
    await st.mouse.up()
    await st.wait_for_timeout(700)
    check(await st.evaluate("!!document.querySelector('#st-sheet-body .st-story-udon')"), 'dropped on the bubble: Udon tells the story')
    check(await st.evaluate("document.getElementById('st-bubble').hidden"), 'and the bubble goes')
    await st.keyboard.press('Escape')
    await st.wait_for_timeout(400)

    # the nav button walks to the middle of the picture, not of its sheet
    await js_click(st, '.st-nav [data-go="sewing"]')
    await st.wait_for_timeout(6000)
    x = await st.evaluate("parseFloat(document.querySelector('.st-player').style.left) / (document.getElementById('st-world').getBoundingClientRect().height / 1024)")
    check(await st.evaluate("!!document.querySelector('#st-sheet-body .pt')"), 'nav "Bàn thiết kế" opens the design table through the piece')
    check(abs(x - 2591.5) < 14, f'and the character stops at the middle of the picture (x {x:.0f}, picture 2500-2683, sheet middle 2300)')
    check(not st.errors, f'no script errors {st.errors}')
    await st.context.close()


async def cart(browser, db):
    """What the basket shows (the cart the character pushes, the basket
    widget, its rows): a cut-out wherever the Studio has one — the very piece
    picked up, else the product's own, else a piece of it standing in the
    Studio — and the catalogue photo only when there is none. One product can
    hang as several pictures (a green shirt, a yellow one)."""
    print('cart')
    from PIL import Image, ImageDraw
    db.rows.clear(); db.info.clear()
    bucket = 'https://dxdovvqsfjeizsoprrfn.supabase.co/storage/v1/object/public/gem-media/'

    def shirt(name, colour):
        im = Image.new('RGBA', (300, 340), (0, 0, 0, 0))
        ImageDraw.Draw(im).rounded_rectangle((40, 30, 260, 310), 40, fill=colour)
        buf = io.BytesIO()
        im.save(buf, 'WEBP', quality=85)
        db.files[name] = ('image/webp', buf.getvalue())
        return bucket + name
    green, yellow = shirt('ao-xanh.webp', (95, 150, 110, 255)), shirt('ao-vang.webp', (225, 190, 80, 255))
    cushion, photo = 'images/studio/cay/cay-10.webp', 'images/products/vai-vun-bia-so-thumb.jpg'
    piece = lambda src, x, y, w, h, **kw: dict(src=src, x=x, y=y, w=w, h=h, rot=0, flip=False, layer='back', frame=False, **kw)
    db.rows['live'] = {
        'v': 1, 'bg': {'src': 'images/studio/bg/strip-tron.webp', 'w': 5792, 'h': 1024},
        'items': [
            piece(green, 1050, 560, 150, 170, sku='oxford'),
            piece(yellow, 1260, 560, 150, 170, sku='oxford'),
            piece(cushion, 1460, 580, 140, 160, sku='goi'),
            dict(piece(photo, 1660, 560, 150, 150, sku='biaso'), frame=True),   # a framed photo is no cut-out
        ],
        'udon': {'x': 5200, 'y': 560, 'w': 128, 'h': 140}, 'start': 700,
    }
    # two things already in the basket (picked on the products page): no piece of their own
    init = ("sessionStorage.setItem('gem-scene','in');localStorage.setItem('gem-studio-intro','1');localStorage.setItem('gem-studio-intro-touch','1');"
            "if(!localStorage.getItem('t-set')){localStorage.setItem('t-set','1');"
            "localStorage.setItem('gem-basket',JSON.stringify([{sku:'goi',qty:1},{sku:'biaso',qty:1}]))}")
    st = await page(browser, db, 1440, 900, init)
    await st.goto(f'{BASE}/studio.html')
    await st.wait_for_timeout(2500)
    await st.add_style_tag(content='.lang-hint{display:none!important}')
    cargo = "[...document.querySelector('.st-cargo').querySelectorAll('img')].map(i => [i.className, i.getAttribute('src')])"
    pile = "[...document.querySelectorAll('.gb-pile-item img')].map(i => [i.className, i.getAttribute('src')])"
    stored = "JSON.parse(localStorage.getItem('gem-basket')).find(i => i.sku === 'oxford')"
    want = [['is-cut', cushion], ['is-photo', photo]]
    got = await st.evaluate(cargo)
    check(got == want, f'a product with no cut-out of its own rides as its Studio piece; one with none anywhere keeps its photo ({got})')
    check(await st.evaluate(pile) == want, 'the basket widget shows the same pictures')

    # the yellow shirt dragged into the cart: that shirt, not the first "oxford" piece
    await drag(st, await center(st, '.st-shelf-prod[src$="ao-vang.webp"]'), await center(st, '.st-fr:not([hidden])'))
    await st.wait_for_timeout(1300)
    got = await st.evaluate(cargo)
    check(await st.evaluate('window.GemBasket.count()') == 3 and got[-1] == ['is-cut', yellow], f'the piece dragged into the cart is the one that rides in it ({got[-1:]})')
    # the green one tapped, then "Thêm vào giỏ" on its card
    await st.mouse.click(*(await center(st, '.st-shelf-prod[src$="ao-xanh.webp"]')))
    await st.wait_for_timeout(600)
    await js_click(st, '#st-sheet-body [data-add="oxford"]')
    await st.wait_for_timeout(1300)
    await st.keyboard.press('Escape')
    await st.wait_for_timeout(300)
    got = await st.evaluate(cargo)
    line = await st.evaluate(stored)
    check(got[-2:] == [['is-cut', yellow], ['is-cut', green]], f'tap a piece, add from its card: that piece too ({got[-2:]})')
    check(line == {'sku': 'oxford', 'qty': 2, 'pics': [yellow, green]}, f'one basket line, a picture per piece picked ({line})')
    await st.screenshot(path=OUT / 'cart-pieces.png')

    # it is the same basket on every page, and after a reload
    await st.reload()
    await st.wait_for_timeout(2500)
    check((await st.evaluate(cargo))[-2:] == [['is-cut', yellow], ['is-cut', green]], 'after a reload the cart still shows the pieces picked')
    await st.evaluate('window.GemBasket.open()')
    await st.wait_for_timeout(400)
    row = await st.evaluate("document.querySelector('.gb-row[data-key=\"oxford\"] .gb-row-sprite img').getAttribute('src')")
    check(row == yellow, f'the basket row shows the first piece picked ({row[-14:]})')
    await js_click(st, '.gb-row[data-key="oxford"] [data-act="minus"]')
    await st.wait_for_timeout(300)
    line = await st.evaluate(stored)
    check(line == {'sku': 'oxford', 'qty': 1, 'pics': [yellow]}, f'one taken out: its picture goes with it ({line})')
    await st.keyboard.press('Escape')
    other = await page(browser, db, 1440, 900)
    await other.goto(f'{BASE}/san-pham.html')
    await other.evaluate("""([y]) => localStorage.setItem('gem-basket', JSON.stringify([{sku: 'oxford', qty: 1, pics: [y]}]))""", [yellow])
    await other.reload()
    await other.wait_for_timeout(1200)
    got = await other.evaluate(pile)
    check(got == [['is-cut', yellow]], f'products page: the basket shows the piece picked in the Studio ({got})')
    await other.context.close()

    # a picture address that is not ours (storage can be tampered with) is dropped
    await st.evaluate("""() => localStorage.setItem('gem-basket', JSON.stringify([{sku: 'oxford', qty: 2,
      pics: ['https://evil.example/x.png', 'images/studio/../../x.png']}]))""")
    await st.reload()
    await st.wait_for_timeout(2500)
    got = await st.evaluate(cargo)
    check(got == [['is-cut', green]] * 2, f'a picture that is not one of ours is dropped: the product\'s Studio piece instead ({got})')
    check(not await st.evaluate("!!document.querySelector('img[src*=\"evil\"], img[src*=\"..\"]')"), 'and it reaches no <img>')
    check(not st.errors, f'no script errors {st.errors}')
    await st.context.close()


def choice_rows():
    """Three products as admin saves them: 120g jars (a scent each, one sold
    out, a photo each), socks (sizes, no photos of their own), a cupcake
    candle (no choices, but a consignor and notes)."""
    base = {'category': 'ky-gui', 'desc_vi': None, 'desc_en': None, 'price_max': None, 'in_stock': True,
            'is_published': True, 'cutout': None, 'sprite': None}
    jar = lambda k, vi, out=False: {'key': k, 'vi': vi, 'en': vi + ' EN', 'note_vi': 'Hương ' + vi, 'note_en': vi + ' notes',
                                    'image': f'images/products/ky-gui-nen-{k}.webp', 'out': out}
    return [
        dict(base, id='k1', sku='nen-thom-120', sort_order=200, name_vi='Nến thơm hũ 120g', name_en='Scented candle, 120g jar',
             price=170000, consignor="Tiny's Herbal", shelf='display',
             image='images/products/ky-gui-nen-thom-thumb.webp',
             gallery=['images/products/ky-gui-nen-matcha-latte.webp', 'images/products/ky-gui-nen-camp-fire.webp'],
             options={'label_vi': 'Mùi hương', 'label_en': 'Scent',
                      'choices': [jar('matcha-latte', 'Matcha Latte'), jar('camp-fire', 'Camp Fire'),
                                  jar('rosie-blush', 'Rosie Blush', True), jar('lotus-grace', 'Lotus Grace')]},
             notes_vi='Hũ thuỷ tinh 120g.\nĐốt 2–3 giờ mỗi lần.', notes_en='120g glass jar.\nBurn 2–3 hours at a time.'),
        dict(base, id='k2', sku='tat-ha-noi', sort_order=250, name_vi='Tất Hà Nội', name_en='Hà Nội socks',
             price=79000, consignor='Re.socks', shelf=None, image='images/products/ky-gui-tat-ha-noi-thumb.webp',
             gallery=['images/products/ky-gui-tat-ha-noi.webp'],
             options={'label_vi': 'Cỡ', 'label_en': 'Size',
                      'choices': [{'key': k, 'vi': k.upper(), 'en': k.upper()} for k in ('s', 'm', 'l')]},
             notes_vi='S: chân 35–38', notes_en='S: feet 35–38'),
        dict(base, id='k3', sku='nen-cupcake', sort_order=210, name_vi='Nến cupcake', name_en='Cupcake candle',
             price=179000, consignor="Tiny's Herbal", shelf=None, image='images/products/ky-gui-nen-cupcake-thumb.webp',
             gallery=['images/products/ky-gui-nen-cupcake.webp'], options=None,
             notes_vi='Sáp đậu nành.', notes_en='Soy wax.'),
    ]


def kit_rows():
    """The Kinusaiga kit as supabase/migrations/20261118_kit_kinusaiga_9_mau.sql
    writes it (9 Mẫu with a difficulty each), and the custom kit, no price."""
    sql = (ROOT / 'supabase/migrations/20261118_kit_kinusaiga_9_mau.sql').read_text(encoding='utf-8')
    opts = json.loads(re.search(r"set options = '(.*?)'::jsonb", sql, re.S).group(1))
    base = {'category': 'kit', 'price_max': None, 'in_stock': True, 'is_published': True, 'cutout': None,
            'sprite': None, 'shelf': None, 'consignor': None}
    return [
        dict(base, id='kit1', sku='kit-kinusaiga', sort_order=10, name_vi='Kit DIY Kinusaiga', name_en='DIY Kinusaiga kit',
             desc_vi='9 mẫu tranh, độ khó từ 1 đến 5 sao', desc_en='9 designs, difficulty from 1 to 5 stars', price=250000,
             image='images/products/kit-kinusaiga-thumb.jpg', gallery=[c['image'] for c in opts['choices']], options=opts,
             notes_vi='Bộ kit gồm…', notes_en='The kit has…'),
        dict(base, id='kit2', sku='kit-kinusaiga-theo-yeu-cau', sort_order=20, name_vi='Kit Kinusaiga theo yêu cầu',
             name_en='Custom Kinusaiga kit', desc_vi='Từ 300.000đ · Gem thiết kế từ ảnh hoặc ý tưởng của bạn',
             desc_en='From 300,000₫ · Gem designs it from your photo or idea', price=None,
             image='images/products/kit-kinusaiga-theo-yeu-cau-thumb.jpg',
             gallery=['images/products/kit-kinusaiga-theo-yeu-cau.jpg'], options=None,
             notes_vi='Cách đặt: …', notes_en='How to order: …'),
    ]


async def kit_levels(browser, db):
    """Kit Kinusaiga (18/11/2026): each Mẫu shows its difficulty as five stars
    (3.5 fills half of the fourth), read out as "Độ khó 3,5 trên 5"; a product
    without levels shows none; admin keeps every level when it saves."""
    print('kitlevel')
    db.rows.clear(); db.info.clear(); db.patches.clear()
    db.extra = kit_rows() + choice_rows()
    pg = await page(browser, db, 1440, 900)
    await pg.goto(f'{BASE}/san-pham.html')
    await pg.wait_for_timeout(1500)
    custom = await pg.evaluate("(() => { const c = document.querySelector('.product-card[data-sku=\"kit-kinusaiga-theo-yeu-cau\"]');"
                               " return c ? [c.closest('.product-grid').dataset.cat, c.querySelector('.gb-price').textContent, c.hidden] : null; })()")
    check(custom == ['kit', 'Liên hệ', False], f'the custom kit gets a card in the kit grid, "Liên hệ" ({custom})')
    await pg.evaluate("document.querySelector('.product-card[data-sku=\"kit-kinusaiga\"]').click()")
    await pg.wait_for_timeout(600)
    stars = """[...document.querySelectorAll('.pg-chip')].map(b => { const s = b.querySelector('.pg-stars');
        return s ? [b.dataset.key, s.getAttribute('aria-label'), s.querySelector('.pg-stars-on').style.width] : [b.dataset.key, null, null]; })"""
    got = await pg.evaluate(stars)
    check(len(got) == 9 and [g[0] for g in got][:2] == ['non-la', 'meo-beo'] and got[-1][0] == 'meo-nam-ngua',
          f'9 Mẫu, easiest first ({[g[0] for g in got]})')
    qt = dict((g[0], g) for g in got).get('non-quai-thao')
    check(qt == ['non-quai-thao', 'Độ khó 3,5 trên 5', '70%'] and all(g[1] for g in got),
          f'every Mẫu has stars; nón quai thao 3,5 = 70% filled ({qt})')
    check(await pg.evaluate("!document.querySelector('.pg-level-hint').hidden"), 'the "start with 1 star" line shows')
    await pg.screenshot(path=OUT / 'kitlevel-sheet.png')
    await pg.evaluate("window.GemI18n.setLang('en')")
    await pg.wait_for_timeout(300)
    en = await pg.evaluate("document.querySelector('.pg-chip[data-key=\"non-quai-thao\"] .pg-stars').getAttribute('aria-label')")
    check(en == 'Difficulty 3.5 out of 5', f'in English: "Difficulty 3.5 out of 5" ({en})')
    await pg.evaluate("window.GemI18n.setLang('vi')")
    await pg.keyboard.press('Escape')
    await pg.wait_for_timeout(300)
    await pg.evaluate("document.querySelector('.product-card[data-sku=\"nen-thom-120\"]').click()")
    await pg.wait_for_timeout(600)
    plain = await pg.evaluate("[document.querySelectorAll('.pg-stars').length, document.querySelector('.pg-level-hint').hidden]")
    check(plain == [0, True], f'a product without levels: no stars, no line ({plain})')
    check(not pg.errors, f'no script errors {pg.errors}')
    await pg.context.close()

    pg = await admin_page(browser, db, 1440, 900)
    await js_click(pg, '[data-tab="products"]')
    await pg.wait_for_timeout(800)
    await pg.evaluate("(() => { const c = [...document.querySelectorAll('.ad-edit-prod')].find(b => (b.closest('li, article, .ad-prod, tr') || b.parentNode).textContent.includes('Kit DIY Kinusaiga')); c.click(); })()")
    await pg.wait_for_timeout(400)
    sel = await pg.evaluate("[...document.querySelectorAll('[data-cf=\"level\"]')].map(s => s.value)")
    check(sel == ['1', '1', '2', '2', '3', '3', '3.5', '4', '5'], f'admin: each Mẫu shows its level ({sel})')
    await pg.evaluate("""(() => { const s = [...document.querySelectorAll('[data-cf="level"]')];
        s[1].value = '1.5'; s[1].dispatchEvent(new Event('input', {bubbles: true}));
        s[8].value = ''; s[8].dispatchEvent(new Event('input', {bubbles: true})); })()""")
    await pg.screenshot(path=OUT / 'kitlevel-admin.png')
    await js_click(pg, '.ad-post-form [type="submit"]')
    await pg.wait_for_timeout(1200)
    body = db.patches[-1] if db.patches else {}
    lv = [c.get('level') for c in (body.get('options') or {}).get('choices', [])]
    check(lv == [1, 1.5, 2, 2, 3, 3, 3.5, 4, None], f'admin: saving keeps every level, a changed one, an emptied one gone ({lv})')
    check(not pg.errors, f'admin: no script errors {pg.errors}')
    await pg.context.close()
    db.extra = []


async def choices(browser, db):
    """One drawing on the shelf stands for a whole range; its sheet is where
    people pick the real thing by its photo."""
    print('choices')
    db.rows.clear(); db.info.clear()
    db.extra = choice_rows()
    # close together and left of a phone's first screen; the character starts left of them
    piece = lambda src, x, sku: dict(src=src, x=x, y=560, w=100, h=120, rot=0, flip=False, layer='back', frame=False, sku=sku)
    jar_piece, sock_piece = 'images/studio/cay/cay-10.webp', 'images/studio/sp/origami.webp'
    db.rows['live'] = {
        'v': 1, 'bg': {'src': 'images/studio/bg/strip-tron.webp', 'w': 5792, 'h': 1024},
        'items': [piece(jar_piece, 180, 'nen-thom-120'), piece(sock_piece, 300, 'tat-ha-noi'),
                  piece('images/studio/cay/cay-10.webp', 420, 'nen-cupcake'), piece('images/studio/sp/origami.webp', 540, 'origami')],
        'udon': {'x': 5200, 'y': 560, 'w': 128, 'h': 140}, 'start': 40,
    }
    init = ("sessionStorage.setItem('gem-scene','in');localStorage.setItem('gem-studio-intro','1');"
            "localStorage.setItem('gem-studio-intro-touch','1');localStorage.removeItem('gem-basket')")
    stored = "JSON.parse(localStorage.getItem('gem-basket') || '[]')"
    body = "document.getElementById('st-sheet-body')"
    for name, w, h in (('desktop', 1440, 900), ('mobile', 390, 844)):
        pg = await page(browser, db, w, h, init)
        await pg.goto(f'{BASE}/studio.html')
        await pg.wait_for_timeout(2500)
        await pg.add_style_tag(content='.lang-hint{display:none!important}')

        async def tap(sku):
            c = await center(pg, f'.st-shelf-prod[data-sku="{sku}"]')
            if name == 'mobile':   # a finger: the first tap names it, a tap on its name opens it
                await pg.touchscreen.tap(*c)
                await pg.wait_for_timeout(900)
                await pg.touchscreen.tap(*(await center(pg, '.st-pick-label')))
            else:
                await pg.mouse.click(*c)
            await pg.wait_for_timeout(700)

        await tap('nen-thom-120')
        got = await pg.evaluate(f"""(() => {{ const b = {body};
            return {{ pd: !!b.querySelector('.st-pd'), title: b.querySelector('h2').textContent,
                      consign: (b.querySelector('.pg-consign') || {{}}).textContent || '',
                      chips: b.querySelectorAll('.pg-chip').length, off: b.querySelectorAll('.pg-chip:disabled').length,
                      img: b.querySelector('.st-pd-img').getAttribute('src'),
                      notes: (b.querySelector('.pg-notes-body') || {{}}).textContent || '' }}; }})()""")
        check(got['pd'] and got['title'] == 'Nến thơm hũ 120g' and got['chips'] == 4 and got['off'] == 1,
              f"{name}: the jar opens its sheet, 4 scents, 1 sold out ({got['title']}, {got['chips']}, {got['off']})")
        check(got['img'].endswith('matcha-latte.webp') and "Tiny's Herbal" in got['consign'] and '2–3 giờ' in got['notes'],
              f"{name}: real photo first, consignor tag, notes ({got['img']}, {got['consign']})")
        await js_click(pg, '[data-pd-add]')
        await pg.wait_for_timeout(200)
        msg = await pg.evaluate(f"{body}.querySelector('.pg-msg').textContent")
        focus = await pg.evaluate("document.activeElement.getAttribute('data-pd-pick')")
        check('mùi hương' in msg and focus == 'matcha-latte' and await pg.evaluate(stored) == [],
              f'{name}: "Thêm vào giỏ" before a pick asks for one, nothing added ({msg}, focus {focus})')
        await pg.click('[data-pd-pick="camp-fire"]')
        await pg.wait_for_timeout(200)
        got = await pg.evaluate(f"""(() => {{ const b = {body};
            return [b.querySelector('.st-pd-img').getAttribute('src'), b.querySelector('[data-pd-pick="camp-fire"]').getAttribute('aria-pressed'),
                    b.querySelector('.pg-choice-note').textContent, document.activeElement.getAttribute('data-pd-pick'),
                    b.querySelector('.pg-msg').textContent]; }})()""")
        check(got[0].endswith('camp-fire.webp') and got[1] == 'true' and got[2] == 'Hương Camp Fire' and got[3] == 'camp-fire' and got[4] == '',
              f'{name}: picking Camp Fire shows its photo and note, keeps the focus ({got})')
        await pg.click('[data-pd-pick="lotus-grace"]')
        await pg.wait_for_timeout(200)
        check((await pg.evaluate(f"{body}.querySelector('.st-pd-img').getAttribute('src')")).endswith('lotus-grace.webp'),
              f'{name}: a scent not in the gallery shows its own photo too')
        await pg.screenshot(path=OUT / f'choices-{name}-jar.png')
        wide = await pg.evaluate("(() => { const s = document.querySelector('.st-sheet'); return [s.scrollWidth, s.clientWidth]; })()")
        check(wide[0] <= wide[1], f'{name}: the sheet has no sideways scroll ({wide})')
        await pg.click('[data-pd-pick="camp-fire"]')
        await js_click(pg, '[data-pd-add]')
        await pg.wait_for_timeout(1200)
        got = await pg.evaluate(stored)
        check(got == [{'sku': 'nen-thom-120', 'qty': 1, 'opt': 'camp-fire'}],
              f'{name}: added as Camp Fire, its photo (no piece picture) ({got})')
        if name == 'desktop':
            # the language changes while the sheet is open
            await pg.evaluate("window.GemI18n.setLang('en')")
            await pg.wait_for_timeout(300)
            got = await pg.evaluate(f"""(() => {{ const b = {body};
                return [b.querySelector('h2').textContent, b.querySelector('.pg-opts-label').textContent,
                        b.querySelector('[data-pd-pick="camp-fire"]').textContent, b.querySelector('.pg-notes-h').textContent]; }})()""")
            check(got == ['Scented candle, 120g jar', 'Scent', 'Camp Fire EN', 'Notes'], f'{name}: English while open ({got})')
            await pg.evaluate("window.GemI18n.setLang('vi')")
            await pg.wait_for_timeout(300)
        await pg.keyboard.press('Escape')
        await pg.wait_for_timeout(400)

        if name == 'desktop':
            # a drag into the basket: the sheet opens on the choices, nothing added
            await drag(pg, await center(pg, '.st-shelf-prod[data-sku="nen-thom-120"]'), await center(pg, '.gb-widget'))
            await pg.wait_for_timeout(900)
            got = await pg.evaluate(f"[!!{body}.querySelector('.st-pd'), ({body}.querySelector('.pg-msg') || {{}}).textContent || '']")
            n = len(await pg.evaluate(stored))
            check(got[0] and 'mùi hương' in got[1] and n == 1, f'{name}: dragging the jar opens its sheet and asks for a scent ({got}, {n} line)')
            await pg.keyboard.press('Escape')
            await pg.wait_for_timeout(400)

        # socks: sizes, no photos of their own — the piece's picture goes in the basket
        await tap('tat-ha-noi')
        await pg.click('[data-pd-pick="m"]')
        await pg.wait_for_timeout(150)
        img = await pg.evaluate(f"{body}.querySelector('.st-pd-img').getAttribute('src')")
        await js_click(pg, '[data-pd-add]')
        await pg.wait_for_timeout(1200)
        line = [i for i in await pg.evaluate(stored) if i['sku'] == 'tat-ha-noi']
        check(img.endswith('ky-gui-tat-ha-noi.webp') and line and line[0].get('opt') == 'm' and line[0].get('pics') == [sock_piece],
              f'{name}: socks size M, the poster stays, the piece rides in the basket ({img}, {line})')
        await pg.keyboard.press('Escape')
        await pg.wait_for_timeout(400)

        # cupcake: consignment and notes, no choices — added at once
        await tap('nen-cupcake')
        got = await pg.evaluate(f"[!!{body}.querySelector('.st-pd'), {body}.querySelectorAll('.pg-chip').length, ({body}.querySelector('.pg-consign') || {{}}).textContent || '', !!{body}.querySelector('.st-prod-tip')]")
        await js_click(pg, '[data-pd-add]')
        await pg.wait_for_timeout(1200)
        n = sum(1 for i in await pg.evaluate(stored) if i['sku'] == 'nen-cupcake')
        check(got[0] and got[1] == 0 and 'Ký gửi' in got[2] and got[3] and n == 1,
              f'{name}: the cupcake candle: consignor, no chips, the drag tip, added at once ({got}, {n})')
        await pg.screenshot(path=OUT / f'choices-{name}-cupcake.png')
        await pg.keyboard.press('Escape')
        await pg.wait_for_timeout(400)

        # a product of Gem's own keeps the small card
        await tap('origami')
        got = await pg.evaluate(f"[!!{body}.querySelector('.st-pd'), !!{body}.querySelector('.st-prod [data-add]')]")
        check(got == [False, True], f'{name}: Origami Pouch keeps its card ({got})')
        await pg.keyboard.press('Escape')
        await pg.wait_for_timeout(400)

        # the shelves' list: "Chọn mùi hương" opens the sheet
        await js_click(pg, '.st-hot[data-hot="display"]')
        await pg.wait_for_timeout(3000)
        await pg.evaluate(f"(() => {{ const t = {body}.querySelector('[data-shop=\"all\"]'); if (t) t.click(); }})()")
        await pg.wait_for_timeout(300)
        label = await pg.evaluate(f"({body}.querySelector('[data-pd-open=\"nen-thom-120\"]') || {{}}).textContent || ''")
        check(label == 'Chọn mùi hương', f'{name}: the shelves list says "Chọn mùi hương" ({label!r})')
        if label:
            await js_click(pg, '[data-pd-open="nen-thom-120"]')
            await pg.wait_for_timeout(300)
            check(await pg.evaluate(f"!!{body}.querySelector('.st-pd .pg-chip')"), f'{name}: and it opens the sheet')
        check(not pg.errors, f'{name}: no script errors {pg.errors}')
        kept = await pg.evaluate(stored)
        await pg.context.close()
        if name == 'desktop':
            # another page later: products only the database knows (all of
            # these) stay in the basket, they are not dropped while it answers
            pg = await page(browser, db, w, h, "localStorage.setItem('gem-basket', %s);" % json.dumps(json.dumps(kept)))
            await pg.goto(f'{BASE}/san-pham.html')
            await pg.wait_for_timeout(2000)
            got = [await pg.evaluate("document.querySelector('.gb-badge').textContent"), await pg.evaluate(stored)]
            check(len(kept) == 3 and got == [str(sum(i['qty'] for i in kept)), kept],
                  f'{name}: the consignment lines are still in the basket on the next page ({got})')
            check(not pg.errors, f'{name}: next page: no script errors {pg.errors}')
            await pg.context.close()
    db.extra = []


async def kit_tabs(browser, db):
    """Kit Kinusaiga in the Studio (Anna 16/12/2026): the kit on the counter
    opens one sheet with a tab for every kit on sale (the year-round one, each
    festive one, the custom one), in the shop's order; each tab is that kit's
    own sheet. Other products keep their sheet without tabs."""
    print('kittabs')
    db.rows.clear(); db.info.clear()
    xmas = {'label_vi': 'Mẫu', 'label_en': 'Design', 'choices': [
        {'key': f'gs-{i}', 'vi': f'Giáng Sinh {i}', 'en': f'Christmas {i}', 'image': 'images/products/kit-kinusaiga-giang-sinh-thumb.jpg'}
        for i in range(1, 6)]}
    rows = kit_rows()
    rows.append(dict(rows[0], id='kit3', sku='kit-kinusaiga-giang-sinh', sort_order=30, name_vi='Kit DIY Kinusaiga Giáng Sinh',
                     name_en='Christmas DIY Kinusaiga kit', desc_vi='5 mẫu tranh Giáng Sinh', desc_en='5 Christmas designs',
                     price=280000, image='images/products/kit-kinusaiga-giang-sinh-thumb.jpg',
                     gallery=['images/products/kit-kinusaiga-giang-sinh-thumb.jpg'], options=xmas))
    db.extra = rows + choice_rows()
    db.rows['live'] = {
        'v': 1, 'bg': {'src': 'images/studio/bg/strip-tron.webp', 'w': 5792, 'h': 1024},
        'items': [dict(src='images/products/kit-kinusaiga-thumb.jpg', x=200, y=560, w=110, h=110, rot=0, flip=False, layer='back',
                       frame=True, sku='kit-kinusaiga', kind='product'),
                  dict(src='images/studio/cay/cay-10.webp', x=380, y=560, w=100, h=120, rot=0, flip=False, layer='back',
                       frame=False, sku='nen-thom-120')],
        'udon': {'x': 5200, 'y': 560, 'w': 128, 'h': 140}, 'start': 40,
    }
    init = ("sessionStorage.setItem('gem-scene','in');localStorage.setItem('gem-studio-intro','1');"
            "localStorage.setItem('gem-studio-intro-touch','1');localStorage.removeItem('gem-basket')")
    body = "document.getElementById('st-sheet-body')"
    STATE = f"""(() => {{ const b = {body};
        return {{ tabs: [...b.querySelectorAll('[data-pd-kit]')].map(t => [t.dataset.pdKit, t.textContent, t.getAttribute('aria-selected')]),
                  title: (b.querySelector('.st-pd h2') || {{}}).textContent || '', price: (b.querySelector('.pg-price') || {{}}).textContent || '',
                  desc: (b.querySelector('.st-pd-desc') || {{}}).textContent || '', chips: b.querySelectorAll('.pg-chip').length,
                  img: (b.querySelector('.st-pd-img') || {{ getAttribute: () => '' }}).getAttribute('src') }}; }})()"""
    for name, w, h in (('desktop', 1440, 900), ('mobile', 390, 844)):
        pg = await page(browser, db, w, h, init)
        await pg.goto(f'{BASE}/studio.html')
        await pg.wait_for_timeout(2500)
        await pg.add_style_tag(content='.lang-hint{display:none!important}')

        async def tap(sku):
            c = await center(pg, f'.st-shelf-prod[data-sku="{sku}"]')
            if name == 'mobile':
                await pg.touchscreen.tap(*c)
                await pg.wait_for_timeout(900)
                await pg.touchscreen.tap(*(await center(pg, '.st-pick-label')))
            else:
                await pg.mouse.click(*c)
            await pg.wait_for_timeout(700)

        await tap('kit-kinusaiga')
        got = await pg.evaluate(STATE)
        check([t[0] for t in got['tabs']] == ['kit-kinusaiga', 'kit-kinusaiga-theo-yeu-cau', 'kit-kinusaiga-giang-sinh']
              and [t[2] for t in got['tabs']] == ['true', 'false', 'false'],
              f"{name}: three kit tabs, shop order, the tapped one on ({got['tabs']})")
        check(got['title'] == 'Kit DIY Kinusaiga' and got['chips'] == 9 and got['desc'].startswith('9 mẫu'),
              f"{name}: its own sheet: 9 Mẫu, the line under the price ({got['title']}, {got['chips']}, {got['desc']})")
        await pg.screenshot(path=OUT / f'kittabs-{name}-kit.png')
        await js_click(pg, '[data-pd-kit="kit-kinusaiga-giang-sinh"]')
        await pg.wait_for_timeout(300)
        got = await pg.evaluate(STATE)
        check(got['title'] == 'Kit DIY Kinusaiga Giáng Sinh' and got['chips'] == 5 and got['tabs'][2][2] == 'true'
              and got['img'].endswith('kit-kinusaiga-giang-sinh-thumb.jpg'),
              f"{name}: the Christmas tab: its name, 5 Mẫu, its photo ({got['title']}, {got['chips']}, {got['img']})")
        await js_click(pg, '.pg-chip[data-pd-pick="gs-2"]')
        await pg.wait_for_timeout(200)
        await js_click(pg, '[data-pd-add]')
        await pg.wait_for_timeout(1200)
        bag = await pg.evaluate("JSON.parse(localStorage.getItem('gem-basket') || '[]').map(i => [i.sku, i.opt])")
        check(['kit-kinusaiga-giang-sinh', 'gs-2'] in [list(b) for b in bag], f'{name}: a Christmas Mẫu goes in the basket ({bag})')
        await js_click(pg, '[data-pd-kit="kit-kinusaiga-theo-yeu-cau"]')
        await pg.wait_for_timeout(300)
        got = await pg.evaluate(STATE)
        check(got['title'] == 'Kit Kinusaiga theo yêu cầu' and got['price'] == 'Liên hệ' and got['desc'].startswith('Từ 300.000đ')
              and got['chips'] == 0, f"{name}: the custom tab: Liên hệ, from 300.000đ, no Mẫu ({got['price']}, {got['desc']})")
        await pg.screenshot(path=OUT / f'kittabs-{name}-custom.png')
        await pg.evaluate("window.GemI18n.setLang('en')")
        await pg.wait_for_timeout(300)
        got = await pg.evaluate(STATE)
        check([t[1] for t in got['tabs']] == ['DIY Kinusaiga kit', 'Custom Kinusaiga kit', 'Christmas DIY Kinusaiga kit']
              and got['title'] == 'Custom Kinusaiga kit', f"{name}: in English the tabs follow ({[t[1] for t in got['tabs']]})")
        await pg.evaluate("window.GemI18n.setLang('vi')")
        await pg.keyboard.press('Escape')
        await pg.wait_for_timeout(400)
        await tap('nen-thom-120')
        got = await pg.evaluate(STATE)
        check(got['tabs'] == [] and got['title'] == 'Nến thơm hũ 120g' and got['desc'] == '',
              f"{name}: a candle's sheet has no tabs ({got['tabs']}, {got['title']})")
        check(not pg.errors, f'{name}: no script errors {pg.errors}')
        await pg.context.close()
    db.extra = []


async def zither(browser, db):
    print('zither')
    db.rows.clear(); db.info.clear()
    db.rows['live'] = {
        'v': 1, 'bg': {'src': 'images/studio/bg/strip-tron.webp', 'w': 5792, 'h': 1024}, 'items': [],
        'udon': {'x': 5200, 'y': 560, 'w': 128, 'h': 140}, 'start': 700,
        'outside': {'bg': {'src': 'images/studio/bg/ngoai.webp', 'w': 2686, 'h': 1024}, 'start': 300,
                    'items': [dict(src='images/studio/vn/vn-36.webp', x=560, y=820, w=312, h=200, rot=0, flip=False,
                                   layer='back', frame=False, kind='zone', zone={'act': 'dantranh'})]},
    }
    # count what Web Audio is asked to do (headless: nothing is heard); bends are
    # setTargetAtTime calls on a playbackRate
    spy = ("window.__pl = 0; window.__osc = 0; window.__bend = []; window.__set = []; (() => { const A = window.AudioContext; if (!A) return;"
           " const b = A.prototype.createBufferSource, o = A.prototype.createOscillator, st = AudioParam.prototype.setTargetAtTime, sv = AudioParam.prototype.setValueAtTime;"
           " A.prototype.createBufferSource = function () { window.__pl++; return b.apply(this, arguments); };"
           " A.prototype.createOscillator = function () { window.__osc++; return o.apply(this, arguments); };"
           " AudioParam.prototype.setTargetAtTime = function (v) { window.__bend.push(v); return st.apply(this, arguments); };"
           " AudioParam.prototype.setValueAtTime = function (v) { window.__set.push(v); return sv.apply(this, arguments); }; })();"
           "localStorage.setItem('gem-studio-intro','1');localStorage.setItem('gem-studio-intro-touch','1');sessionStorage.removeItem('gem-scene')")
    body = "document.getElementById('st-sheet-body')"

    async def finger(pg, pts, hold=0):
        # a real finger (touch events, so touch pointers) along pts
        cdp = await pg.context.new_cdp_session(pg)
        await cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': pts[0][0], 'y': pts[0][1], 'id': 1}]})
        for x, y in pts[1:]:
            await pg.wait_for_timeout(30)
            await cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x, 'y': y, 'id': 1}]})
        if hold:
            await pg.wait_for_timeout(hold)
        await cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
        await cdp.detach()

    for name, w, h in (('desktop', 1440, 900), ('mobile', 390, 844)):
        pg = await page(browser, db, w, h, spy)
        await pg.goto(f'{BASE}/studio.html')
        await pg.wait_for_timeout(2500)
        await pg.add_style_tag(content='.lang-hint{display:none!important}')
        tag = await pg.evaluate("[...document.querySelectorAll('[data-thing-label]')].map(l => l.textContent)")
        check('Đàn tranh' in tag, f'{name}: the piece on the street is tagged "Đàn tranh" ({tag})')
        await js_click(pg, '[data-thing-label]')
        await pg.wait_for_timeout(900)
        got = await pg.evaluate(f"""(() => {{ const b = {body}, s = [...b.querySelectorAll('.zt-str')];
            return {{ n: s.length, names: s.map(x => x.querySelector('.zt-name').textContent).slice(0, 6).join(' '),
                      shown: getComputedStyle(s[0].querySelector('.zt-name')).display !== 'none',
                      row: Math.round(s[0].getBoundingClientRect().height),
                      bottom: Math.round(s[s.length - 1].getBoundingClientRect().bottom), vh: innerHeight,
                      widget: getComputedStyle(document.querySelector('.gb-widget')).display }}; }})()""")
        check(got['n'] == 16 and got['names'] == 'Rê Mi Sol La Đô Rê' and got['shown'],
              f'{name}: 16 strings (traditional) to start, named Rê Mi Sol La Đô… ({got["n"]}, {got["names"]})')
        check(got['row'] >= 30 and got['bottom'] <= got['vh'], f'{name}: rows of {got["row"]}px, all on screen ({got["bottom"]}/{got["vh"]})')
        check(got['widget'] == 'none', f'{name}: the basket button is out of the way while playing ({got["widget"]})')
        hl = await pg.evaluate("[...new Set(['.zt-str', '.zt-name', '.zt-sel', '.zt-tone button'].map(q => getComputedStyle(document.querySelector(q)).webkitTapHighlightColor))]")
        check(hl == ['rgba(0, 0, 0, 0)'], f'{name}: no blue box over a string or button when tapped ({hl})')
        r = await pg.evaluate("(() => { const r = document.querySelector('.zt-body').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; })()")
        lines = await pg.evaluate("[...document.querySelectorAll('.zt-str')].map(b => { const r = b.getBoundingClientRect(); return r.top + r.height / 2; })")
        gap = lines[1] - lines[0]
        x = r[0] + r[2] * 0.85
        if name == 'desktop':
            await pg.mouse.move(x, lines[2])
            await pg.mouse.down()
            await pg.mouse.up()
        else:
            await finger(pg, [(x, lines[2])])
        await pg.wait_for_timeout(100)
        got = await pg.evaluate("[window.__pl, [...document.querySelectorAll('.zt-str')].findIndex(b => b.classList.contains('is-on'))]")
        check(got == [1, 2], f'{name}: a tap plucks that string ({got})')
        # a finger resting on a string, wobbling a little: one pluck, not more
        wob = [(x, lines[6]), (x, lines[6] - 4), (x, lines[6] + 4), (x, lines[6] - 3), (x, lines[6] + 3)]
        if name == 'desktop':
            await pg.mouse.move(*wob[0]); await pg.mouse.down()
            for p_ in wob[1:]:
                await pg.mouse.move(*p_)
            await pg.mouse.up()
        else:
            await finger(pg, wob)
        await pg.wait_for_timeout(100)
        n = await pg.evaluate('window.__pl')
        check(n == 2, f'{name}: a finger wobbling on a string plucks it once ({n - 1})')
        # between two strings: moving there crosses no line, plucks nothing more
        mid = (lines[9] + lines[10]) / 2
        if name == 'desktop':
            await pg.mouse.move(x, lines[9]); await pg.mouse.down()
            await pg.mouse.move(x, mid - gap * 0.2); await pg.mouse.move(x, mid + gap * 0.2); await pg.mouse.move(x, mid - gap * 0.2)
            await pg.mouse.up()
        else:
            await finger(pg, [(x, lines[9]), (x, mid - gap * 0.2), (x, mid + gap * 0.2), (x, mid - gap * 0.2)])
        await pg.wait_for_timeout(100)
        n = await pg.evaluate('window.__pl')
        check(n == 3, f'{name}: a finger moving between two strings plucks neither ({n - 3} extra)')
        # a sweep top to bottom, in big steps
        steps = [(x, lines[0] + (lines[-1] - lines[0]) * i / 5) for i in range(6)]
        if name == 'desktop':
            await pg.mouse.move(*steps[0]); await pg.mouse.down()
            for p_ in steps[1:]:
                await pg.mouse.move(*p_)
            await pg.mouse.up()
        else:
            await finger(pg, steps)
        await pg.wait_for_timeout(100)
        n2 = await pg.evaluate('window.__pl')
        check(n2 - n == 16, f'{name}: a sweep top to bottom plucks each of the 16 strings once ({n2 - n})')
        # nhấn: hold Mi, it rises half a tone to Fa; hold La, a whole tone to Si; let go, back
        pl0 = await pg.evaluate('window.__pl')
        for idx, want, ratio in ((1, 'Fa', 2 ** (1 / 12)), (3, 'Si', 2 ** (2 / 12))):
            await pg.evaluate('window.__bend = []')
            if name == 'desktop':
                await pg.mouse.move(x, lines[idx]); await pg.mouse.down()
                await pg.wait_for_timeout(500)
                held = await pg.evaluate(f"document.querySelectorAll('.zt-name')[{idx}].textContent")
                await pg.mouse.up()
            else:
                cdp = await pg.context.new_cdp_session(pg)
                await cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': lines[idx], 'id': 1}]})
                await pg.wait_for_timeout(500)
                held = await pg.evaluate(f"document.querySelectorAll('.zt-name')[{idx}].textContent")
                await cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
                await cdp.detach()
            await pg.wait_for_timeout(100)
            bend = await pg.evaluate('window.__bend')
            after = await pg.evaluate(f"document.querySelectorAll('.zt-name')[{idx}].textContent")
            check(len(bend) == 2 and abs(bend[0] / bend[1] - ratio) < 1e-3 and held == want and after != want,
                  f'{name}: holding the {after} string reads {held} and rises {round(bend[0] / bend[1], 4) if len(bend) == 2 else bend}, letting go brings it back')
        await pg.wait_for_timeout(300)
        n = await pg.evaluate('window.__pl')
        check(n - pl0 == 2, f'{name}: letting go of a held string plucks nothing more ({n - pl0} plucks for 2 holds)')
        await pg.evaluate("document.querySelectorAll('.zt-str')[5].focus()")
        n = await pg.evaluate('window.__pl')
        await pg.keyboard.press('Enter')
        await pg.wait_for_timeout(100)
        check(await pg.evaluate('window.__pl') == n + 1, f'{name}: Enter on a string plucks it')
        # the part just left of a Mi / La bridge plays Fa / Si (its small name), slides up and stays
        press = await pg.evaluate(f"[...{body}.querySelectorAll('.zt-str')].map(b => b.dataset.press || '').join(',')")
        check(press == ',Fa,,Si,,,Fa,,Si,,,Fa,,Si,,', f'{name}: the Mi strings say Fa left of their bridge, the La strings Si ({press})')
        async def tap_at(x_, y_):
            if name == 'desktop':
                await pg.mouse.click(x_, y_)
            else:
                await finger(pg, [(x_, y_)])
            await pg.wait_for_timeout(120)
        for idx, want, ratio in ((1, 'Fa', 2 ** (1 / 12)), (3, 'Si', 2 ** (2 / 12))):
            c = await pg.evaluate(f"(() => {{ const r = document.querySelectorAll('.zt-str')[{idx}].querySelector('.zt-press').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }})()")
            await pg.evaluate('window.__bend = []; window.__set = []')
            n = await pg.evaluate('window.__pl')
            await tap_at(*c)
            got = await pg.evaluate(f"[window.__pl, window.__bend, window.__set[0], document.querySelectorAll('.zt-name')[{idx}].textContent]")
            await pg.wait_for_timeout(900)
            back = await pg.evaluate(f"document.querySelectorAll('.zt-name')[{idx}].textContent")
            check(got[0] == n + 1 and len(got[1]) == 1 and abs(got[1][0] / got[2] - ratio) < 1e-3 and got[3] == want and back != want,
                  f'{name}: a tap on "{want}" plays it at once ({got[0] - n} pluck, x{round(got[1][0] / got[2], 4) if got[1] else got[1]}, reads {got[3]}, then {back})')
        # on the string's name: the open string, not the pressed note
        c = await pg.evaluate("(() => { const r = document.querySelectorAll('.zt-str')[6].querySelector('.zt-name').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; })()")
        await pg.evaluate('window.__bend = []')
        n = await pg.evaluate('window.__pl')
        await tap_at(*c)
        got = await pg.evaluate('[window.__pl, window.__bend.length]')
        check(got == [n + 1, 0], f'{name}: a tap on a Mi string\'s name plays Mi ({got})')
        # a sweep down through the small names plays the open strings
        c = await pg.evaluate("(() => { const r = document.querySelectorAll('.zt-str')[1].querySelector('.zt-press').getBoundingClientRect(); return r.left + r.width / 2; })()")
        await pg.evaluate('window.__bend = []')
        n = await pg.evaluate('window.__pl')
        pts = [(c, lines[0] + (lines[5] - lines[0]) * i / 5) for i in range(6)]
        if name == 'desktop':
            await pg.mouse.move(*pts[0]); await pg.mouse.down()
            for p_ in pts[1:]:
                await pg.mouse.move(*p_)
            await pg.mouse.up()
        else:
            await finger(pg, pts)
        await pg.wait_for_timeout(120)
        got = await pg.evaluate('[window.__pl, window.__bend.length]')
        check(got == [n + 6, 0], f'{name}: a sweep through the small names plays 6 open strings ({got[0] - n}, {got[1]} pressed)')
        await pg.wait_for_timeout(600)
        # 19 strings (the improved đàn)
        await js_click(pg, '[data-zt-kind="19"]')
        got = await pg.evaluate(f"""(() => {{ const s = [...{body}.querySelectorAll('.zt-str')];
            return [s.length, s.map(x => x.querySelector('.zt-name').textContent).slice(0, 6).join(' '),
                    Math.round(s[0].getBoundingClientRect().height), Math.round(s[s.length - 1].getBoundingClientRect().bottom) <= innerHeight]; }})()""")
        check(got[0] == 19 and got[1] == 'La Đô Rê Mi Sol La' and got[2] >= 30 and got[3],
              f'{name}: "19 dây" gives 19 strings from La, rows of {got[2]}px, all on screen ({got})')
        osc0 = await pg.evaluate('window.__osc')
        n = await pg.evaluate('window.__pl')
        await js_click(pg, '[data-zt-run]')
        await pg.wait_for_timeout(1600)
        got = await pg.evaluate('[window.__pl, window.__osc]')
        check(got[0] - n == 19 and got[1] - osc0 == 19, f'"Rải dây" runs all 19, with the rung (vibrato) on by default ({got[0] - n}, {got[1] - osc0})')
        about = await pg.evaluate("document.querySelector('.zt-about p').textContent")
        check('Fa' in about and 'Si' in about and '16 dây' in about, 'the note says why there is no Fa or Si string')
        await js_click(pg, '[data-zt-kind="16"]')
        strs = f"[...{body}.querySelectorAll('.zt-str')]"
        def tune():
            return pg.evaluate(f"""(() => {{ const s = {strs}; return {{ names: s.map(x => x.querySelector('.zt-name').textContent).slice(0, 6).join(' '),
                press: s.map(x => x.dataset.press || '').slice(0, 5).join(','), hz: s.map(x => +x.dataset.hz),
                tone: document.querySelector('.zt-tone-v').textContent.trim(), tonic: s.findIndex(x => x.classList.contains('is-do')) }}; }})()""")
        await pg.select_option('[data-zt-hoi]', 'nam')
        got = await tune()
        check(got['names'] == 'Rê Fa Sol Si♭ Đô Rê' and got['press'] == 'Mi♭,,La,,' and abs(got['hz'][3] - 233.08) < 0.02,
              f'{name}: "Dây Nam" is Sol Si♭ Đô Rê Fa, the pressed notes La and Mi♭ ({got["names"]}; {got["press"]}; {got["hz"][3]})')
        await pg.select_option('[data-zt-hoi]', 'dao')
        got = await tune()
        check(got['names'] == 'Rê Fa Sol La Đô Rê' and got['press'] == 'Mi,,,Si♭,', f'{name}: "Dây Đảo" is Sol La Đô Rê Fa, pressed Si♭ and Mi ({got["names"]}; {got["press"]})')
        await pg.select_option('[data-zt-hoi]', 'bac')
        n = await pg.evaluate('window.__pl')
        await js_click(pg, '[data-zt-tone="1"]'); await js_click(pg, '[data-zt-tone="1"]')
        got = await tune()
        n2 = await pg.evaluate('window.__pl')
        check(got['tone'] == 'Tông Rê' and abs(got['hz'][0] - 146.83 * 2 ** (2 / 12)) < 0.02 and got['names'].startswith('Rê Mi Sol') and n2 - n == 2,
              f'{name}: "+" twice: Tông Rê, every string up a whole tone, names kept, the Đô heard each time ({got["tone"]}, {got["hz"][0]}, {n2 - n} plucks)')
        for _ in range(6):
            await js_click(pg, '[data-zt-tone="1"]')
        got = await tune()
        check(got['tone'] == 'Tông Fa♯' and abs(got['hz'][0] - 146.83 * 2 ** 0.5) < 0.02, f'{name}: the tông stops at +6 ({got["tone"]}, {got["hz"][0]})')
        for _ in range(6):
            await js_click(pg, '[data-zt-tone="-1"]')
        got = await tune()
        check(got['tone'] == 'Tông Đô' and abs(got['hz'][0] - 146.83) < 0.02, f'{name}: and back to Tông Đô ({got["tone"]}, {got["hz"][0]})')
        await pg.select_option('[data-zt-names]', 'ho')
        got = await tune()
        check(got['names'] == 'Xê Cống Hò Xự Xang Xê' and got['press'] == ',Phan,,Si,' and got['tonic'] == 2,
              f'{name}: "Hò Xự Xang" names the strings from Hò = Sol, Fa is Phan, Hò marked ({got["names"]}; {got["press"]}; {got["tonic"]})')
        await pg.select_option('[data-zt-names]', '')
        hidden = await pg.evaluate("[getComputedStyle(document.querySelector('.zt-name')).display, getComputedStyle(document.querySelector('.zt-press')).display]")
        check(hidden == ['none', 'none'], f'{name}: "Ẩn tên nốt" hides the names and the small ones ({hidden})')
        await pg.select_option('[data-zt-names]', 'do')
        saved = await pg.evaluate("JSON.parse(localStorage.getItem('gem-zt'))")
        check(saved == {'kind': 16, 'hoi': 'bac', 'tone': 0, 'names': 'do', 'vib': True}, f'{name}: the choices are kept for next time ({saved})')
        if name == 'desktop':
            await pg.evaluate("document.activeElement && document.activeElement.blur()")
            n = await pg.evaluate('window.__pl')
            await pg.keyboard.press('a')
            await pg.wait_for_timeout(80)
            got = await pg.evaluate(f"[window.__pl, {strs}.findIndex(b => b.classList.contains('is-on')), getComputedStyle(document.querySelector('.zt-key')).display, document.querySelector('.zt-key').textContent]")
            check(got[0] == n + 1 and got[1] == 0 and got[2] != 'none' and got[3] == 'A', f'{name}: key A plucks the lowest string and the keys show on the strings ({got})')
            await pg.evaluate('window.__bend = []; window.__set = []')
            await pg.keyboard.press('Shift+KeyS')
            await pg.wait_for_timeout(80)
            got = await pg.evaluate("[window.__bend, window.__set[0], document.querySelectorAll('.zt-name')[1].textContent]")
            check(len(got[0]) == 1 and abs(got[0][0] / got[1] - 2 ** (1 / 12)) < 1e-3 and got[2] == 'Fa', f'{name}: Shift + S presses the Mi string to Fa ({got[2]})')
            await pg.focus('[data-zt-hoi]')
            n = await pg.evaluate('window.__pl')
            await pg.keyboard.press('d')
            check(await pg.evaluate('window.__pl') == n, f'{name}: keys typed in a list don\'t pluck')
            await pg.evaluate("window.GemI18n.setLang('en')")
            await pg.wait_for_timeout(200)
            got = await pg.evaluate("[document.querySelector('.zt-tone-v').textContent.trim(), document.querySelector('[data-zt-hoi] option').textContent, document.querySelector('.zt-about p').textContent.slice(0, 30)]")
            check(got[0] == 'Key C' and got[1] == 'Bắc tuning', f'{name}: English on the đàn ({got})')
            await pg.evaluate("window.GemI18n.setLang('vi')")
        await pg.screenshot(path=OUT / f'zither-{name}.png')
        wide = await pg.evaluate("(() => { const s = document.querySelector('.st-sheet'); return [s.scrollWidth, s.clientWidth]; })()")
        check(wide[0] <= wide[1], f'{name}: no sideways scroll ({wide})')
        if name == 'desktop':
            await pg.evaluate("window.GemI18n.setLang('en')")
            await pg.wait_for_timeout(300)
            got = await pg.evaluate(f"[{body}.querySelector('h2').textContent, document.querySelector('[data-thing-label]').textContent]")
            check(got == ['Đàn tranh', 'Đàn tranh zither'], f'English ({got})')
            await pg.evaluate("window.GemI18n.setLang('vi')")
            acts = await pg.evaluate("window.GemLayout.ACTS.map(a => a.vi)")
            check('Chơi đàn tranh' in acts, 'the editor offers "Chơi đàn tranh" for a Khu vực')
        await pg.keyboard.press('Escape')
        await pg.wait_for_timeout(400)
        check(await pg.evaluate("getComputedStyle(document.querySelector('.gb-widget')).display") != 'none', f'{name}: the basket button is back once the đàn is closed')
        check(not pg.errors, f'{name}: no script errors {pg.errors}')
        await pg.context.close()

    # the choices a visitor left are the đàn they find
    pg = await page(browser, db, 390, 844, spy + ";localStorage.setItem('gem-zt', JSON.stringify({kind: 19, hoi: 'dao', tone: -3, names: 'ho', vib: false}))")
    await pg.goto(f'{BASE}/studio.html')
    await pg.wait_for_timeout(2500)
    await js_click(pg, '[data-thing-label]')
    await pg.wait_for_timeout(900)
    got = await pg.evaluate(f"""(() => {{ const s = [...{body}.querySelectorAll('.zt-str')]; return [s.length, document.querySelector('[data-zt-hoi]').value,
        document.querySelector('[data-zt-names]').value, document.querySelector('.zt-tone-v').textContent.trim(), document.querySelector('[data-zt-vib]').checked,
        +s[0].dataset.hz, s[0].querySelector('.zt-name').textContent]; }})()""")
    check(got[:5] == [19, 'dao', 'ho', 'Tông La', False] and abs(got[5] - 110 * 2 ** (-3 / 12)) < 0.02 and got[6] == 'Xự',
          f'the đàn opens as the visitor left it: 19 strings, Đảo, Hò Xự Xang, Tông La, no vibrato ({got})')
    check(not pg.errors, f'no script errors {pg.errors}')
    await pg.context.close()

    # the same from a "Khung bấm" on the street (it used to take you inside first)
    db.rows['live']['outside']['items'] = []
    db.rows['live']['outside']['boxes'] = [{'id': 'k-zt1', 'vi': 'Chơi đàn tranh', 'act': 'dantranh', 'box': [281, 683, 855, 776], 'stand': 1671}]
    for name, w, h in (('desktop', 1440, 900), ('mobile', 390, 844)):
        pg = await page(browser, db, w, h, spy)
        await pg.goto(f'{BASE}/studio.html')
        await pg.wait_for_timeout(2500)
        await pg.add_style_tag(content='.lang-hint{display:none!important}')
        lab = await pg.evaluate("(document.querySelector('.st-hot[data-hot=\"k-zt1\"] .st-hot-label') || {}).textContent || ''")
        await js_click(pg, '.st-hot[data-hot="k-zt1"] .st-hot-label')
        await pg.wait_for_timeout(1200)
        n = await pg.evaluate(f"{body}.querySelectorAll('.zt-str').length")
        check(lab == 'Chơi đàn tranh' and n in (16, 19) and 'ngoai' in (await bg(pg)),
              f'{name}: a "Khung bấm" on the street set to đàn tranh opens it right there ({lab!r}, {n} strings, still outside)')
        check(not pg.errors, f'{name}: no script errors {pg.errors}')
        await pg.context.close()

    # the street's places are in the bottom nav too: on a phone the đàn is off
    # screen, left of the door, and visitors only saw "Vào studio"
    db.rows['live']['outside']['items'] = [dict(src='images/studio/vn/vn-36.webp', x=560, y=820, w=312, h=200, rot=0, flip=False,
                                                layer='back', frame=False, kind='zone', zone={'act': 'dantranh'})]
    db.rows['live']['outside']['boxes'] = [
        {'id': 'k-zt1', 'vi': 'Chơi đàn tranh', 'act': 'dantranh', 'box': [281, 683, 855, 776], 'stand': 555},
        {'id': 'k-map', 'vi': 'Xem bản đồ', 'en': 'See the map', 'act': 'link', 'link': 'https://example.com/', 'box': [2300, 600, 2500, 800], 'stand': 2400},
        {'id': 'k-quiet', 'vi': 'Cây', 'act': 'none', 'box': [2000, 600, 2100, 800], 'stand': 2050}]
    shown = "[...document.querySelectorAll('.st-nav button')].filter(b => getComputedStyle(b).display !== 'none').map(b => b.textContent.trim())"
    for name, w, h in (('desktop', 1440, 900), ('mobile', 390, 664)):
        pg = await page(browser, db, w, h, spy)
        await pg.goto(f'{BASE}/studio.html')
        await pg.wait_for_timeout(2500)
        await pg.add_style_tag(content='.lang-hint{display:none!important}')
        got = await pg.evaluate(shown)
        check(got == ['Chơi đàn tranh', 'Vào studio', 'Xem bản đồ'],
              f'{name}: the street nav has its places in street order round "Vào studio", once each, none for a box that does nothing ({got})')
        await pg.click('.st-nav .st-go-out')
        await pg.wait_for_timeout(1500)
        n = await pg.evaluate(f"{body}.querySelectorAll('.zt-str').length")
        check(n in (16, 19) and 'ngoai' in (await bg(pg)), f'{name}: "Chơi đàn tranh" in the nav opens the đàn on the street ({n} strings)')
        await pg.keyboard.press('Escape')
        await pg.wait_for_timeout(400)
        await pg.evaluate("window.GemI18n.setLang('en')")
        got = await pg.evaluate(shown)
        # no English name on the đàn's box: what it does, in English (11/2026; it used to stay "Chơi đàn tranh")
        check(got == ['Đàn tranh zither', 'Go in', 'See the map'], f'{name}: English, the owner\'s English name where set, else what the place does ({got})')
        await pg.evaluate("window.GemI18n.setLang('vi')")
        await pg.click('.st-nav .st-go-in')
        await pg.wait_for_timeout(2500)
        await pg.keyboard.press('Escape')
        got = await pg.evaluate(shown)
        check('Chơi đàn tranh' not in got and 'Vào studio' not in got and 'Kệ hàng' in got and 'ngoai' not in (await bg(pg)),
              f'{name}: inside, the street places leave the nav ({got})')
        check(not pg.errors, f'{name}: no script errors {pg.errors}')
        await pg.context.close()


async def guide(browser, db):
    """First visit: tips one at a time (swipe, the door + the đàn, inside),
    each gone once the visitor does the thing; the bell and the welcome on the
    way in; the tags at the screen's edges; the "?" sheet; a second visit
    quiet; "Bỏ qua hướng dẫn" ends them all."""
    print('guide')
    db.rows.clear(); db.info.clear()
    db.rows['live'] = {
        'v': 1, 'bg': {'src': 'images/studio/bg/strip-tron.webp', 'w': 5792, 'h': 1024}, 'items': [],
        'udon': {'x': 5200, 'y': 560, 'w': 128, 'h': 140}, 'start': 700,
        'outside': {'bg': {'src': 'images/studio/bg/ngoai.webp', 'w': 2686, 'h': 1024}, 'start': 1507, 'items': [],
                    'boxes': [{'id': 'k-zt1', 'vi': 'Chơi đàn tranh', 'act': 'dantranh', 'box': [281, 683, 855, 776], 'stand': 555}]},
    }
    spy = ("window.__osc = 0; (() => { const A = window.AudioContext; if (!A) return; const o = A.prototype.createOscillator;"
           " A.prototype.createOscillator = function () { window.__osc++; return o.apply(this, arguments); }; })();")
    # a first visit on the first load only: a reload is the same visitor again
    first = spy + ("if (!sessionStorage.getItem('t-first')) { localStorage.removeItem('gem-guide'); sessionStorage.removeItem('gem-scene');"
                   " sessionStorage.setItem('t-first', '1'); }")
    ST = """(() => { const t = document.getElementById('st-tip'), l = document.querySelector('.st-edge.is-l'), r = document.querySelector('.st-edge.is-r'),
        b = document.getElementById('st-bubble');
        return { tip: t.hidden ? null : document.getElementById('st-tip-text').textContent, swipe: t.classList.contains('is-swipe'),
                 L: l.hidden ? null : l.textContent, R: r.hidden ? null : r.textContent, bubble: b.hidden ? null : b.textContent.trim(),
                 osc: window.__osc, saved: JSON.parse(localStorage.getItem('gem-guide') || 'null'),
                 world: Math.round(document.getElementById('st-world').getBoundingClientRect().left) }; })()"""

    # --- a phone, first visit
    pg = await page(browser, db, 390, 750, first)
    await pg.goto(f'{BASE}/studio.html')
    await pg.wait_for_timeout(2500)
    await pg.add_style_tag(content='.lang-hint{display:none!important}')
    got = await pg.evaluate(ST)
    check(got['tip'] == 'Vuốt sang trái, phải để đi dạo.' and got['swipe'], f'phone, first visit: "swipe to walk", with the moving fingertip ({got["tip"]})')
    check(got['L'] == '‹ Chơi đàn tranh', f'the đàn, out of view on the left, has a tag at the screen\'s edge ({got["L"]})')
    through = await pg.evaluate("""(() => { const r = document.getElementById('st-tip-text').getBoundingClientRect();
        const e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return !e.closest('.st-tip'); })()""")
    check(through, 'a tap on the tip goes through to the scene (only its two buttons take taps)')
    cdp = await pg.context.new_cdp_session(pg)
    await cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': 120, 'y': 420, 'id': 1}]})
    for i in range(1, 9):
        await pg.wait_for_timeout(16)
        await cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': 120 + 20 * i, 'y': 420, 'id': 1}]})
    await cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
    await cdp.detach()
    await pg.wait_for_timeout(300)
    got = await pg.evaluate(ST)
    check(got['tip'] is None and got['saved']['seen'].get('swipe') == 1, f'a swipe and the tip is gone, for good ({got["tip"]}, {got["saved"]})')
    await pg.wait_for_timeout(1700)
    got = await pg.evaluate(ST)
    check(got['tip'] and 'cửa' in got['tip'] and 'đàn tranh' in got['tip'], f'then the next tip: the door, and the đàn out here ({got["tip"]})')
    w0 = got['world']
    await pg.touchscreen.tap(*(await pg.evaluate("(() => { const r = document.querySelector('.st-edge.is-l').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; })()")))
    await pg.wait_for_timeout(1800)
    got = await pg.evaluate(ST)
    tag = await pg.evaluate("(() => { const l = document.querySelector('.st-hot[data-hot=\"k-zt1\"] .st-hot-label'); const r = l.getBoundingClientRect(); return [getComputedStyle(l).visibility, Math.round(r.left), Math.round(r.right), innerWidth]; })()")
    check(got['world'] > w0 and got['L'] is None and tag[0] == 'visible' and tag[1] >= 0 and tag[2] <= tag[3],
          f'a tap on the edge tag walks there: the đàn and its own tag in view ({w0} -> {got["world"]}, tag {tag})')
    check(got['tip'] and 'cửa' in got['tip'], 'walking does not end the door tip')
    await pg.click('.st-nav .st-go-in')
    await pg.wait_for_timeout(2800)
    got = await pg.evaluate(ST)
    check(got['osc'] == 8 and got['bubble'] == 'Chào mừng bạn đến Gem Studio 2D!' and got['tip'] is None,
          f'through the door: the bell (2 strikes) and the welcome, the door tip done ({got["osc"]} oscillators, {got["bubble"]!r})')
    await pg.wait_for_timeout(3600)
    got = await pg.evaluate(ST)
    check(got['tip'] == 'Chạm một món để xem tên, chạm lần nữa để mở.' and got['bubble'] is None,
          f'after the welcome, the one tip inside ({got["tip"]})')
    await pg.click('.st-help-b')
    await pg.wait_for_timeout(500)
    sheet = await pg.evaluate("""[document.querySelector('#st-sheet-body h2').textContent, [...document.querySelectorAll('.st-help-places li span')].map(s => s.textContent),
        getComputedStyle(document.querySelector('.st-help-b')).display, document.getElementById('st-tip').hidden]""")
    check(sheet[0] == 'Cách chơi' and 'Bàn thiết kế' in sheet[1] and len(sheet[1]) >= 5 and sheet[2] == 'none' and sheet[3],
          f'"?" opens "Cách chơi": how to walk and open, what is here; the tip and the "?" step aside ({sheet[1]})')
    pol = await pg.evaluate("(() => { const a = document.querySelector('.st-help-again a'); return a ? [a.getAttribute('href'), a.target, a.textContent] : null; })()")
    check(pol == ['chinh-sach.html', '_blank', 'Chính sách mua hàng & bảo mật'], f'the Studio has no footer: the policy page is linked from "?" ({pol})')
    idx = sheet[1].index('Bàn thiết kế')
    w0 = (await pg.evaluate(ST))['world']
    await pg.click(f'[data-help-go="{idx}"]')
    await pg.wait_for_timeout(1800)
    got = await pg.evaluate(ST)
    check(await pg.evaluate("document.getElementById('st-modal').hidden") and got['world'] != w0, f'"Đi tới" walks to the design table ({w0} -> {got["world"]})')
    await pg.reload()
    await pg.wait_for_timeout(6500)
    got = await pg.evaluate(ST)
    check(got['tip'] is None and got['osc'] == 0, f'next visit (same browser): no tips, and no bell without the door ({got["tip"]}, {got["osc"]})')
    await pg.click('.st-help-b')
    await pg.wait_for_timeout(400)
    await pg.click('[data-help-replay]')
    await pg.wait_for_timeout(800)
    got = await pg.evaluate(ST)
    check(got['tip'] and 'chạm lần nữa' in got['tip'], f'"Xem lại hướng dẫn từ đầu" brings the tips back ({got["tip"]})')
    await pg.click('.st-tip-skip')
    await pg.wait_for_timeout(200)
    got = await pg.evaluate(ST)
    check(got['tip'] is None and got['saved']['off'] is True, f'"Bỏ qua hướng dẫn" ends them all ({got["saved"]})')
    check(not pg.errors, f'no script errors {pg.errors}')
    await pg.context.close()

    # --- a computer: the mouse and the arrow keys; ✕; English
    pg = await page(browser, db, 1440, 900, first)
    await pg.goto(f'{BASE}/studio.html')
    await pg.wait_for_timeout(2500)
    got = await pg.evaluate(ST)
    check(got['tip'] == 'Kéo chuột hoặc bấm phím ← → để đi dạo.', f'computer: "drag, or ← →" ({got["tip"]})')
    await pg.evaluate("window.GemI18n.setLang('en')")
    await pg.wait_for_timeout(200)
    got = await pg.evaluate(ST)
    check(got['tip'] == 'Drag, or press ← →, to walk around.', f'English ({got["tip"]})')
    await pg.evaluate("window.GemI18n.setLang('vi')")
    await pg.keyboard.press('ArrowLeft')
    await pg.wait_for_timeout(2000)
    got = await pg.evaluate(ST)
    check(got['tip'] and 'cửa' in got['tip'], f'← walks: the swipe tip done, the door tip next ({got["tip"]})')
    await pg.click('.st-tip-x')
    await pg.wait_for_timeout(200)
    got = await pg.evaluate(ST)
    check(got['tip'] is None and got['saved']['seen'].get('door') == 1 and got['saved']['off'] is False, f'✕ closes that tip only ({got["saved"]})')
    check(not pg.errors, f'no script errors {pg.errors}')
    await pg.context.close()

    # --- motion off: the fingertip stands still
    pg = await page(browser, db, 390, 750, first + "localStorage.setItem('gem-motion','off');")
    await pg.goto(f'{BASE}/studio.html')
    await pg.wait_for_timeout(2500)
    anim = await pg.evaluate("getComputedStyle(document.querySelector('#st-tip .st-swipe-dot')).animationName")
    check(anim == 'none', f'"Hiệu ứng" off: the fingertip does not move ({anim})')
    await pg.context.close()


async def slow(browser, db):
    """The owner's layout must win even on a slow phone (it used to be given up
    on after 2.5 s, and the built-in street stayed)."""
    print('slow')
    db.rows.clear()
    mine = 'images/studio/props/xe.webp'   # a piece only the owner's street has
    def street(extra=None):
        items = [dict(src=mine, x=900, y=850, w=146, h=150, rot=0, flip=False, layer='back', frame=False)]
        if extra:
            items.append(dict(src=extra, x=1300, y=850, w=146, h=150, rot=0, flip=False, layer='back', frame=False))
        return {'v': 1, 'bg': {'src': 'images/studio/bg/strip-tron.webp', 'w': 5792, 'h': 1024}, 'items': [],
                'udon': {'x': 5200, 'y': 560, 'w': 128, 'h': 140}, 'start': 700,
                'outside': {'bg': {'src': 'images/studio/bg/ngoai.webp', 'w': 2686, 'h': 1024}, 'start': 600, 'items': items}}
    pieces = "[...document.querySelectorAll('#st-world .st-item')].map(i => (i.getAttribute('src') || '').split('/').pop())"
    ctx = await browser.new_context(viewport={'width': 1280, 'height': 800})
    await ctx.route('**/*.supabase.co/**', db.route)
    await ctx.add_init_script(GUIDE_OFF + "localStorage.setItem('gem-studio-intro','1');localStorage.setItem('gem-studio-intro-touch','1');sessionStorage.removeItem('gem-scene')")
    pg = await ctx.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))

    # 1. first visit, the layout takes 4 s: wait for it, no built-in street in between
    db.rows['live'] = street()
    db.layout_delay = 4
    await pg.goto(f'{BASE}/studio.html')
    await pg.wait_for_timeout(3000)
    hidden = await pg.evaluate("document.documentElement.classList.contains('st-wait')")
    # the first wait: Udon says the door is opening; the nav, "?" and the basket are not there to tap yet
    boot = "(() => { const l = document.querySelector('.st-loading'), v = s => { const e = document.querySelector(s); return e ? getComputedStyle(e).visibility : null; };" \
           " return [document.documentElement.classList.contains('st-boot'), getComputedStyle(l).display, +getComputedStyle(l).opacity, l.textContent.trim(), v('.st-nav'), v('.st-help-b'), v('.gb-widget')]; })()"
    wait = await pg.evaluate(boot)
    await pg.wait_for_timeout(2500)
    got = await pg.evaluate(pieces)
    check(hidden and got == ['xe.webp'], f'a layout 4 s late: the scene waits for it, then shows the owner\'s street ({got})')
    after = await pg.evaluate(boot)
    nav = await pg.evaluate("[...document.querySelectorAll('.st-nav button')].filter(b => b.offsetParent).map(b => b.textContent)")
    check(wait[0] and wait[1] == 'flex' and wait[2] > 0.9 and wait[3] == 'Đang mở cửa studio…' and wait[4:] == ['hidden', 'hidden', 'hidden'],
          f'while it waits: "Đang mở cửa studio…" over the empty wall, no nav / "?" / basket to tap ({wait})')
    check(not after[0] and after[1] == 'none' and after[4:] == ['visible', 'visible', 'visible'] and nav == ['Vào studio'],
          f'the scene up: the line gone, the street\'s own nav ({after[:2]}, {nav})')

    # 2. next visit: the kept layout at once; a newer one swaps in when it comes
    db.rows['live'] = street('images/studio/vn/vn-41.webp')
    await pg.goto(f'{BASE}/studio.html')
    await pg.wait_for_timeout(1500)
    first = await pg.evaluate(pieces)
    await pg.wait_for_timeout(4000)
    later = await pg.evaluate(pieces)
    check(first == ['xe.webp'] and later == ['xe.webp', 'vn-41.webp'],
          f'next visit: the last layout at once ({first}), the newer one when it comes ({later})')

    # 3. nothing kept and 10 s late: the built-in street, then the owner's
    await pg.evaluate("localStorage.removeItem('gem-layout')")
    db.rows['live'] = street()
    db.layout_delay = 10
    await pg.goto(f'{BASE}/studio.html')
    await pg.wait_for_timeout(9000)
    first = await pg.evaluate(pieces)
    await pg.wait_for_timeout(2500)
    later = await pg.evaluate(pieces)
    check('xe.webp' not in first and len(first) > 3 and later == ['xe.webp'],
          f'10 s late: the built-in street first ({len(first)} pieces), then the owner\'s ({later})')
    check(not errs, f'no script errors {errs}')
    db.layout_delay = 0
    await ctx.close()


async def launch_bits(browser, db):
    """What went in for the public launch (11/2026): places named in
    Vietnamese only go by their built-in English name in English; ?src= in the
    link is kept for the order note; the page can be shared (a picture, no
    noindex)."""
    print('launch')
    db.rows.clear(); db.info.clear()
    item = lambda src, x, zone: dict(src=src, x=x, y=820, w=312, h=200, rot=0, flip=False, layer='back', frame=False, kind='zone', zone=zone)
    db.rows['live'] = {
        'v': 1, 'bg': {'src': 'images/studio/bg/strip-tron.webp', 'w': 5792, 'h': 1024}, 'items': [],
        'udon': {'x': 5200, 'y': 560, 'w': 128, 'h': 140}, 'start': 700,
        'outside': {'bg': {'src': 'images/studio/bg/ngoai.webp', 'w': 2686, 'h': 1024}, 'start': 1300,
                    'items': [item('images/studio/vn/vn-36.webp', 560, {'vi': 'Chơi đàn tranh', 'act': 'dantranh'}),
                              item('images/studio/vn/vn-41.webp', 2300, {'vi': 'Kho vải của Gem', 'en': 'Gem\'s fabric store', 'act': 'khovai'})],
                    'boxes': [{'id': 'k-test1', 'vi': 'Góc Phân Loại', 'act': 'phanloai', 'box': [1750, 100, 2000, 700], 'stand': 1850}]},
    }
    names = "[...document.querySelectorAll('.st-nav .st-go-out')].map(b => b.textContent)"
    tags = "[...document.querySelectorAll('#st-world .st-hot-label')].map(l => l.textContent).filter(Boolean).sort()"
    pg = await page(browser, db, 1280, 800, "sessionStorage.removeItem('gem-scene');")
    await pg.goto(f'{BASE}/studio.html?src=fb')
    await pg.wait_for_timeout(2500)
    await pg.add_style_tag(content='.lang-hint{display:none!important}')
    vi = [await pg.evaluate(names), await pg.evaluate(tags)]
    check(vi[0] == ['Chơi đàn tranh', 'Góc Phân Loại', 'Kho vải của Gem'] and 'Góc Phân Loại' in vi[1] and 'Chơi đàn tranh' in vi[1],
          f'Vietnamese: the owner\'s names, in the nav and on the tags ({vi})')
    await pg.click('.lang-btn[data-lang="en"]')
    await pg.wait_for_timeout(500)
    en = [await pg.evaluate(names), await pg.evaluate(tags)]
    check(en[0] == ['Đàn tranh zither', 'Sort the waste', "Gem's fabric store"] and 'Sort the waste' in en[1] and 'Đàn tranh zither' in en[1]
          and not any('Góc' in x or 'Chơi' in x for x in en[0] + en[1]),
          f'English: no English name set = what the place does; one set = that one ({en})')
    await pg.click('.lang-btn[data-lang="vi"]')
    await pg.wait_for_timeout(300)
    back = await pg.evaluate(names)
    check(back == vi[0], f'back to Vietnamese: the owner\'s names again ({back})')
    src = await pg.evaluate("sessionStorage.getItem('gem-src')")
    await pg.evaluate("sessionStorage.removeItem('gem-src')")
    await pg.goto(f'{BASE}/studio.html?src=Not%20a%20tag!')
    await pg.wait_for_timeout(800)
    bad = await pg.evaluate("sessionStorage.getItem('gem-src')")
    check(src == 'fb' and bad is None, f'?src=fb is kept for the order note, a malformed one is not ({src!r}, {bad!r})')
    check(not pg.errors, f'no script errors {pg.errors}')
    await pg.context.close()
    html = (ROOT / 'studio.html').read_text(encoding='utf-8')
    img = re.search(r'<meta property="og:image" content="([^"]+)"', html)
    # the address may end in ?v=…: a new number makes Facebook and Zalo fetch a changed picture
    check(bool(img) and img[1].startswith('https://gemchamsac.com/') and (ROOT / img[1].replace('https://gemchamsac.com/', '').split('?')[0]).exists()
          and 'noindex' not in html and 'property="og:url"' not in html and 'rel="canonical"' not in html,
          f'studio.html shares with a picture that exists (absolute URL), is not noindex, names no canonical address ({img and img[1]})')
    for f in ('index.html', 'season-02.html'):
        m = re.search(r'<meta property="og:image" content="([^"]+)"', (ROOT / f).read_text(encoding='utf-8'))
        check(bool(m) and m[1].startswith('https://gemchamsac.com/') and (ROOT / m[1].replace('https://gemchamsac.com/', '')).exists(),
              f'{f}: og:image is an absolute URL to a file that exists ({m and m[1]})')


def policy_bits():
    """The policy page (11/2026) and the ways to it. A sales site has to publish
    who runs it, its prices, payment, delivery, complaints and what it does
    with personal details, one tap from every page (docs/design.md, "Pháp lý")."""
    read = lambda f: (ROOT / f).read_text(encoding='utf-8')
    pages = ['index.html', 'cau-chuyen.html', 'mo-hinh.html', 'doi-tac.html', 'san-pham.html', 'ghe-tham.html',
             'season-02.html', 'workshop.html', 'ban-tin.html', 'chinh-sach.html']
    pol = read('chinh-sach.html')
    ids = [i for i in ('ve-gem', 'gia', 'dat-hang', 'thanh-toan', 'nhan-hang', 'doi-tra', 'gop-y', 'thong-tin-ca-nhan') if f'id="{i}"' not in pol]
    check(not ids, f'chinh-sach.html has its eight parts, exchanges and cancelling included ({ids})')
    keys = set(re.findall(r'data-i18n(?:-html)?="(policy\.[a-z0-9_]+)"', pol))
    lost = sorted(k for k in keys if f"'{k}':" not in read('js/i18n.js'))
    check(len(keys) > 40 and not lost, f'every policy sentence has its text in both languages ({len(keys)} keys, missing {lost})')
    nolink = [f for f in pages if 'href="chinh-sach.html" class="footer-policy"' not in read(f)]
    check(not nolink, f'the footer of every page links to it ({nolink})')
    # who sells (18/11/2026): the household business, its tax code, its registered address
    nolegal = [f for f in pages if 'class="footer-legal" data-i18n-html="footer.legal"' not in read(f)]
    check(not nolegal and 'HỘ KINH DOANH GEM CHẠM SẮC' in pol and 'policy.who_tax' in pol and 'policy.who_reg' in pol,
          f'the seller\'s registered name, tax code and address: on the policy page and in every footer ({nolegal})')
    nonote = [f for f in ('index.html', 'ghe-tham.html', 'ban-tin.html') if 'class="ml-note"' not in read(f)]
    check(not nonote, f'each newsletter form says what the address is used for ({nonote})')
    check('class="ws-legal"' in read('js/workshop.js') and "'studio.memo_note'" in read('js/studio.js'),
          'the reservation form and the message board carry their own line')


async def order_form(browser, db):
    """The order form and what follows it (11/2026). Each field's complaint
    sits under the field (the one line after the button was below the fold on
    a phone); a phone number is one that can be called ("abc" went through); an
    address unless the order is picked up. The QR code and its amount only when
    the price is settled: with a piece priced as a range or "Liên hệ" the screen
    used to fill in the sum of the lowest prices and say there was no need to
    tell Gem; now Gem sends the total and the code later."""
    print('order')
    policy_bits()
    db.rows.clear(); db.info.clear()
    db.payment = {'bank_bin': '970407', 'bank_name': 'Techcombank', 'account_no': '1234567890', 'account_name': 'GEM THU',
                  'qr_enabled': True, 'cod_enabled': True, 'prepay_threshold': 0}
    db.extra = [{'id': 'px1', 'sku': 'tui-thu', 'category': 'vai-vun', 'name_vi': 'Túi thử', 'name_en': 'Test bag', 'desc_vi': 'Mỗi chiếc một giá',
                 'desc_en': None, 'price': 80000, 'price_max': 300000, 'in_stock': True, 'is_published': True,
                 'image': 'images/products/vai-vun-tui-9.jpg', 'gallery': [], 'sort_order': 900, 'shelf': None, 'cutout': None, 'sprite': None}]
    bad = "[...document.querySelectorAll('.gb-field-err')].map(e => e.closest('.gb-field').querySelector('input').name)"
    hints = "[...document.querySelectorAll('.gb-pay:not(.gb-recv) .gb-pay-opt small')].map(e => e.textContent)"
    after = ("[!!document.querySelector('.gb-qr svg'), document.querySelectorAll('.gb-pay-row').length, !!document.querySelector('.gb-qr-ship'),"
             " document.querySelector('.gb-empty-p').textContent, (document.querySelector('.gb-code') || {}).textContent]")

    async def form(basket):
        pg = await page(browser, db, 390, 664, f"localStorage.setItem('gem-basket', {json.dumps(json.dumps(basket))});")
        await pg.goto(f'{BASE}/san-pham.html')
        await pg.wait_for_timeout(1500)
        await pg.add_style_tag(content='.lang-hint{display:none!important}')
        await js_click(pg, '.gb-widget')
        await pg.wait_for_timeout(400)
        await js_click(pg, '.gb-go-form')
        await pg.wait_for_timeout(400)
        return pg

    async def send(pg, name, phone, pay='qr'):
        await pg.fill('.gb-form [name="name"]', name)
        await pg.fill('.gb-form [name="phone"]', phone)
        await js_click(pg, f'.gb-form [name="pay"][value="{pay}"]')
        await js_click(pg, '.gb-form .gb-submit')
        await pg.wait_for_timeout(700)

    # 1. a fixed price, delivered
    db.order_calls.clear()
    db.order_reply = {'payment_method': 'qr', 'subtotal': 100000}
    pg = await form([{'sku': 'origami', 'qty': 2}])
    kids = await pg.evaluate("[...document.querySelector('.gb-form').children].map(c => c.className.split(' ').pop())")
    check(kids.index('gb-err') < kids.index('gb-submit'), f'the form\'s own error line is above the button ({kids[-3:]})')
    legal = await pg.evaluate("(() => { const p = document.querySelector('.gb-legal'), a = p && p.querySelector('a');"
                              " return [p ? p.textContent.trim() : '', a ? a.getAttribute('href') : null, a ? a.target : null]; })()")
    check('chỉ để xử lý đơn' in legal[0] and 'đồng ý' in legal[0] and legal[1] == 'chinh-sach.html' and legal[2] == '_blank'
          and kids.index('gb-legal') < kids.index('gb-submit'),
          f'over the button: what the details are used for and what sending agrees to, with the policy page a tap away ({legal[1:]})')
    await js_click(pg, '.gb-form .gb-submit')
    await pg.wait_for_timeout(300)
    e = await pg.evaluate(bad)
    at = await pg.evaluate("[document.activeElement.name, (() => { const r = document.querySelector('.gb-field-err').getBoundingClientRect(); return r.top >= 0 && r.bottom <= innerHeight; })()]")
    check(e == ['name', 'phone', 'address'] and at == ['name', True] and not db.order_calls,
          f'nothing filled in: each field says so under itself, the first is in view and has the cursor, nothing is sent ({e}, {at})')
    await pg.fill('.gb-form [name="name"]', 'Khách thử')
    await pg.fill('.gb-form [name="phone"]', 'abc')
    await js_click(pg, '.gb-form .gb-submit')
    await pg.wait_for_timeout(300)
    e2 = await pg.evaluate(bad)
    await pg.fill('.gb-form [name="phone"]', '090 000.00-00')
    e3 = await pg.evaluate(bad)
    check(e2 == ['phone', 'address'] and e3 == ['address'] and not db.order_calls,
          f'"abc" is not a phone number ({e2}); typing in a field clears its complaint ({e3})')
    await pg.fill('.gb-form [name="address"]', '12 Hàng Bông')
    await send(pg, 'Khách thử', '090 000.00-00')
    call = db.order_calls[-1] if db.order_calls else {}
    got = await pg.evaluate(after)
    check(call.get('p_phone') == '0900000000' and call.get('p_address') == '12 Hàng Bông' and call.get('p_payment') == 'qr',
          f'sent with the number as digits ({call.get("p_phone")!r}, {call.get("p_address")!r}, {call.get("p_payment")!r})')
    check(got[0] and got[1] == 5 and got[2] and 'xác nhận đã nhận được tiền' in got[3] and call.get('p_pickup') is False,
          f'a fixed price, delivered: the QR code with its amount, and a line that shipping is not in it ({got[:3]}, pickup {call.get("p_pickup")!r})')
    # the receipt (Anna 18/11/2026): one tap copies a line with the code and the sum, then opens the chat
    await pg.evaluate("navigator.clipboard.writeText = (t) => { window.__copied = t; return Promise.resolve(); }")
    bill = await pg.evaluate("[...document.querySelectorAll('.gb-bill .gb-channel')].map(a => a.getAttribute('href'))")
    await pg.evaluate("document.querySelector('.gb-bill .gb-ch-zalo').addEventListener('click', e => e.preventDefault()); document.querySelector('.gb-bill .gb-ch-zalo').click()")
    await pg.wait_for_timeout(200)
    copied = await pg.evaluate("[window.__copied || '', !document.querySelector('.gb-bill .gb-copied').hidden]")
    check(len(bill) == 3 and bill[0].startswith('https://zalo.me/') and copied[1]
          and 'GEM-TEST1' in copied[0] and '100.000đ' in copied[0],
          f'after the QR: Zalo / Messenger / Instagram to send the receipt, the line with code and sum copied ({copied[0]!r})')
    kept = await pg.evaluate("(() => { const t = document.querySelector('.gb-order-text'), b = document.querySelector('.gb-order .gb-copy');"
                             " return [t ? t.textContent : '', b ? b.getAttribute('data-copy') : null,"
                             " (document.querySelector('.st-basket-items, .gb-list') || {}).childElementCount || 0]; })()")
    need = [got[4] or '?', 'Origami Pouch', '× 2', 'Khách thử', '0900000000', '12 Hàng Bông', 'Chuyển khoản QR']
    check(all(w in kept[0] for w in need) and kept[1] == kept[0],
          f'the thank-you screen keeps the order to read again and to copy: code, pieces, name, phone, address, payment ({[w for w in need if w not in kept[0]]})')
    check(not pg.errors, f'no script errors {pg.errors}')
    await pg.context.close()

    # 2. picked up at the shop
    db.order_calls.clear()
    pg = await form([{'sku': 'origami', 'qty': 1}])
    recv = await pg.evaluate("[...document.querySelectorAll('.gb-form [name=recv]')].map(r => [r.value, r.checked])")
    check(recv == [['ship', True], ['pickup', False]], f'"Cách nhận hàng" opens the form: delivery or reserve and pick up ({recv})')
    await js_click(pg, '.gb-form [name="recv"][value="pickup"]')
    h = await pg.evaluate(hints)
    gone = await pg.evaluate("document.querySelector('.gb-addr').hidden")
    await send(pg, 'Khách thử', '+84 90 000 0000')
    call = db.order_calls[-1] if db.order_calls else {}
    got = await pg.evaluate(after)
    check(gone and h[0] == 'Trả tại cửa hàng khi bạn đến lấy: tiền mặt hoặc chuyển khoản, không nhận thẻ.' and call.get('p_phone') == '+84900000000' and got[0] and not got[2]
          and call.get('p_pickup') is True and 'hẹn ngày bạn đến nhận' in got[3],
          f'picked up: no address asked, "pay at the shop", +84… accepted, the QR code without the shipping line ({h[0]!r}, {call.get("p_phone")!r}, {got[:3]})')
    await pg.context.close()

    # 3. a piece priced as a range: nothing to pay yet
    db.order_calls.clear()
    db.order_reply = {'payment_method': 'qr', 'subtotal': 80000}
    pg = await form([{'sku': 'tui-thu', 'qty': 1}])
    h = await pg.evaluate(hints)
    await js_click(pg, '.gb-form [name="recv"][value="pickup"]')
    await send(pg, 'Khách thử', '0900000000')
    got = await pg.evaluate(after)
    await pg.evaluate("window.GemI18n.setLang('en')")
    en = await pg.evaluate("document.querySelector('.gb-empty-p').textContent")
    check(h[1] == 'Gem nhắn bạn tổng tiền kèm mã QR sau khi chốt giá.' and db.order_calls and db.order_calls[-1].get('p_payment') == 'qr'
          and not got[0] and got[1] == 0 and 'chưa có mã QR' in got[3] and got[4] == 'GEM-TEST1' and 'no QR code yet' in en,
          f'80.000–300.000đ by QR: the form says the code comes later, the order still goes in as QR, no code and no amount on the screen ({h[1]!r}, {got[:2]}, {en[:40]!r})')
    check(not pg.errors, f'no script errors {pg.errors}')
    await pg.context.close()

    # 4. the database says a piece has no price yet
    db.order_reply = {'payment_method': 'qr', 'subtotal': 50000, 'has_unpriced': True}
    pg = await form([{'sku': 'origami', 'qty': 1}])
    await js_click(pg, '.gb-form [name="recv"][value="pickup"]')
    await send(pg, 'Khách thử', '0900000000')
    got = await pg.evaluate(after)
    check(not got[0] and 'chưa có mã QR' in got[3] and not await pg.evaluate("!!document.querySelector('.gb-bill')"),
          f'has_unpriced from the database: no code either, no receipt step yet ({got[:2]})')
    await pg.context.close()

    # 5. transfer first for a big delivery, not for a pick-up (Anna 18/11/2026)
    db.payment = dict(db.payment, prepay_threshold=100000)
    db.order_calls.clear()
    db.order_reply = {'payment_method': 'cod', 'subtotal': 100000}
    pg = await form([{'sku': 'origami', 'qty': 2}])
    state = "[document.querySelector('[name=pay][value=cod]').disabled, document.querySelector('[name=pay][value=qr]').checked, (document.querySelector('.gb-pay-note') || {}).hidden, (document.querySelector('.gb-pay-note') || {}).textContent]"
    ship = await pg.evaluate(state)
    await js_click(pg, '.gb-form [name="recv"][value="pickup"]')
    pick = await pg.evaluate(state)
    check(ship[:3] == [True, True, False] and '100.000đ' in ship[3] and pick[0] is False and pick[2] is True,
          f'100.000đ delivered: "Trả khi nhận" locked, QR picked, a line says why; picked up: open again ({ship}, {pick[:3]})')
    await send(pg, 'Khách thử', '0900000000', pay='cod')
    call = db.order_calls[-1] if db.order_calls else {}
    check(call.get('p_payment') == 'cod' and call.get('p_pickup') is True, f'a pick-up over the line still goes as "pay at the studio" ({call.get("p_payment")}, {call.get("p_pickup")})')
    check(not pg.errors, f'no script errors {pg.errors}')
    await pg.context.close()

    # 6. made to order (the custom kit): nothing to pick at checkout, 30% up front once Gem confirms
    db.payment = dict(db.payment, prepay_threshold=0)
    db.extra = kit_rows()
    db.order_calls.clear()
    db.order_reply = {'payment_method': None, 'subtotal': 0, 'has_unpriced': True}
    pg = await form([{'sku': 'kit-kinusaiga-theo-yeu-cau', 'qty': 1}])
    fine = await pg.evaluate("[document.querySelectorAll('[name=pay]').length, (document.querySelector('.gb-form .gb-fine') || {}).textContent || '']")
    await pg.fill('.gb-form [name="address"]', '12 Hàng Bông')
    await pg.fill('.gb-form [name="name"]', 'Khách thử')
    await pg.fill('.gb-form [name="phone"]', '0900000000')
    await js_click(pg, '.gb-form .gb-submit')
    await pg.wait_for_timeout(700)
    call = db.order_calls[-1] if db.order_calls else {}
    done = await pg.evaluate("[document.querySelector('.gb-empty-p').textContent, (document.querySelector('.gb-order-text') || {}).textContent || '']")
    check(fine[0] == 0 and 'trả trước 30%' in fine[1] and call.get('p_payment') is None and 'trả trước 30%' in done[0]
          and 'Trả trước 30%' in done[1],
          f'the custom kit: no payment choice, "trả trước 30%" before and after sending ({fine}, {call.get("p_payment")!r})')
    check(not pg.errors, f'no script errors {pg.errors}')
    await pg.context.close()
    db.order_reply = None; db.payment = None; db.extra = []

    # 7. admin: a transfer waiting, a made-to-order piece waiting for its 30%
    order = lambda i, pm, items: {'id': i, 'code': 'GEM-' + i, 'status': 'new', 'created_at': '2026-11-18T03:00:00Z', 'name': 'Khách thử',
                                  'phone': '0900000000', 'address': 'Tự đến lấy tại studio', 'payment_method': pm, 'payment_status': 'unpaid',
                                  'subtotal': 250000, 'has_unpriced': pm is None, 'note': None, 'order_items': items}
    db.orders = [order('A1', 'qr', [{'sku': 'kit-kinusaiga', 'name_vi': 'Kit DIY Kinusaiga', 'qty': 1, 'price': 250000, 'price_max': None, 'option_vi': 'Nón lá'}]),
                 order('A2', None, [{'sku': 'kit-kinusaiga-theo-yeu-cau', 'name_vi': 'Kit Kinusaiga theo yêu cầu', 'qty': 1, 'price': None, 'price_max': None, 'option_vi': None}])]
    pg = await admin_page(browser, db, 412, 900)
    await js_click(pg, '[data-tab="orders"]')
    await pg.wait_for_timeout(1000)
    got = await pg.evaluate("""[...document.querySelectorAll('.ad-order')].map(a => [
        (a.querySelector('.ad-od-pay') || {}).textContent || '', !!a.querySelector('.ad-paid-hint'),
        (a.querySelector('[data-paid]') || {}).textContent || ''])""")
    money_n = await pg.evaluate("(document.querySelector('.ad-filter[data-filter=\"money\"] b') || {}).textContent || ''")
    check(len(got) == 2 and got[0][1] and got[0][2] == 'Đã nhận tiền' and 'Làm riêng · trả trước 30%' in got[1][0]
          and got[1][1] and got[1][2] == 'Đã nhận trả trước' and money_n == '2',
          f'admin: "check the bank app" over the button; the custom kit waits for its 30% and counts in "Chờ tiền" ({got}, {money_n})')
    check(not pg.errors, f'admin: no script errors {pg.errors}')
    await pg.context.close()
    db.orders = []


async def tien(browser, db):
    print('tien')
    item = lambda sku, name, price, opt=None: {'sku': sku, 'name_vi': name, 'option_vi': opt, 'qty': 1, 'price': price, 'price_max': None}
    base = {'phone': '0900000000', 'address': 'Tự đến lấy tại studio', 'note': None, 'created_at': '2026-12-16T03:00:00Z',
            'amount_paid': 0, 'agreed_total': None, 'paid_at': None, 'payment_status': 'unpaid', 'has_unpriced': False}
    db.orders = [
        dict(base, id='o1', code='GEM-KIT1', name='Khách kit', status='confirmed', payment_method=None, subtotal=300000,
             order_items=[item('kit-kinusaiga-theo-yeu-cau', 'Kit theo yêu cầu', 300000)]),
        dict(base, id='o2', code='GEM-QR1', name='Khách QR', status='new', payment_method='qr', subtotal=200000,
             order_items=[item('tui-a', 'Túi', 200000)]),
        dict(base, id='o3', code='GEM-LH1', name='Khách liên hệ', status='new', payment_method=None, subtotal=0, has_unpriced=True,
             order_items=[item('mon-x', 'Túi thiết kế', None, 'Thiết kế riêng · GEM-ABC')]),
        dict(base, id='o4', code='GEM-PART', name='Khách một phần', status='shipped', payment_method=None, subtotal=500000,
             payment_status='partial', amount_paid=200000,
             order_items=[item('mon-y', 'Túi thiết kế', 500000, 'Thiết kế riêng · GEM-DEF')]),
    ]
    db.order_patches = []
    pg = await admin_page(browser, db, 412, 900)
    dialogs = []
    pg.on('dialog', lambda d: dialogs.append(d.message))
    await js_click(pg, '.ad-tabs [data-tab="orders"]')
    await pg.wait_for_timeout(800)

    card = lambda oid: f'.ad-order[data-id="{oid}"]'
    btns = lambda oid: pg.evaluate("s => [...document.querySelectorAll(s + ' [data-pay]')].map(b => b.textContent)", card(oid))
    word = lambda oid: pg.evaluate("s => (document.querySelector(s + ' .ad-paid') || {}).textContent", card(oid))
    last = lambda: db.order_patches[-1] if db.order_patches else (None, {})

    check(await btns('o1') == ['Đã nhận trả trước 30%', 'Đã nhận đủ'], 'made to order, nothing paid: 30% and paid in full')
    check(await btns('o2') == ['Đã nhận đủ'], 'transfer order: only paid in full')
    check(await word('o4') == 'đã nhận một phần', 'part-paid (not 30%) reads "đã nhận một phần"')
    money_o4 = await pg.evaluate("s => document.querySelector(s + ' .ad-od-money').textContent", card('o4'))
    check('200.000đ' in money_o4 and '500.000đ' in money_o4 and 'còn 300.000đ' in money_o4, f'what is left shows: {money_o4!r}')
    chips = await pg.evaluate("[...document.querySelectorAll('.ad-filter')].map(b => b.textContent)")
    check('Chờ tiền 2' in chips and 'Còn thiếu 1' in chips, f'filter counts: {chips}')

    await js_click(pg, card('o1') + ' [data-pay="thirty"]')
    await pg.wait_for_timeout(600)
    i, b = last()
    check(i == 'o1' and b.get('amount_paid') == 90000 and b.get('payment_status') == 'partial' and b.get('paid_at'),
          f'30% of 300.000đ saved as part paid: {b}')
    check(await word('o1') == 'đã nhận trả trước 30%', 'then reads "đã nhận trả trước 30%"')
    check(await btns('o1') == ['Đã nhận đủ'], 'then only "Đã nhận đủ" is left')
    await pg.screenshot(path=str(OUT / 'tien-30.png'), full_page=True)

    await js_click(pg, card('o2') + ' [data-pay="full"]')
    await pg.wait_for_timeout(600)
    i, b = last()
    check(i == 'o2' and b.get('amount_paid') == 200000 and b.get('payment_status') == 'paid',
          f'paid in full straight from nothing: {b}')

    n = len(db.order_patches)
    await js_click(pg, card('o3') + ' [data-pay="thirty"]')
    await pg.wait_for_timeout(400)
    is_open = await pg.evaluate("s => document.querySelector(s + ' .ad-pay-more').open", card('o3'))
    check(len(db.order_patches) == n and is_open, 'a "Liên hệ" order without an agreed price: nothing saved, the fold opens for it')
    await pg.fill(card('o3') + ' [name=agreed]', '400.000')
    await pg.fill(card('o3') + ' [name=got]', '120000')
    await js_click(pg, card('o3') + ' .ad-pay-save')
    await pg.wait_for_timeout(600)
    i, b = last()
    check(i == 'o3' and b.get('agreed_total') == 400000 and b.get('amount_paid') == 120000 and b.get('payment_status') == 'partial',
          f'"Số tiền khác": agreed price and total received saved: {b}')
    check(await word('o3') == 'đã nhận trả trước 30%', '120.000đ of 400.000đ reads as 30%')

    await js_click(pg, '.ad-filter[data-filter="owing"]')
    await pg.wait_for_timeout(300)
    listed = await pg.evaluate("[...document.querySelectorAll('.ad-order')].map(a => a.dataset.id)")
    check(sorted(listed) == ['o1', 'o3', 'o4'], f'"Còn thiếu" lists the part-paid orders: {listed}')

    await pg.fill(card('o1') + ' [name=got]', '0')
    await js_click(pg, card('o1') + ' .ad-pay-save')
    await pg.wait_for_timeout(600)
    i, b = last()
    check(i == 'o1' and b.get('amount_paid') == 0 and b.get('payment_status') == 'unpaid' and b.get('paid_at') is None,
          f'0 takes it back to nothing received: {b}')

    await js_click(pg, '.ad-filter[data-filter="all"]')
    await pg.wait_for_timeout(300)
    await js_click(pg, card('o4') + ' [data-to="done"]')
    await pg.wait_for_timeout(600)
    i, b = last()
    check(any('còn thiếu' in d and '300.000đ' in d for d in dialogs) and i == 'o4' and b == {'status': 'done'},
          f'"Xong" on a part-paid order asks first ({dialogs})')
    await pg.screenshot(path=str(OUT / 'tien-all.png'), full_page=True)
    check(not pg.errors, f'no page errors {pg.errors}')
    await pg.context.close()


async def plphone(browser, db):
    """Phân loại rác on a phone's own screen (11/2026). Safari on an iPhone
    shows about 390 x 664 and a small Android 360 x 640: every bag of levels 1
    and 4 sat under the fold there, with the clock running and nothing
    scrolling by itself. The tools and the bags are now pinned to the bottom of
    the sheet (.pl-dock), a level starts with its clock at the top, and the
    basket steps out while the game is open."""
    print('plphone')
    db.rows.clear(); db.info.clear()
    db.rows['live'] = {
        'v': 1, 'bg': {'src': 'images/studio/bg/strip-tron.webp', 'w': 5792, 'h': 1024},
        'items': [dict(src='images/studio/tagom/nhua-245.webp', x=900, y=420, w=180, h=256, rot=0, flip=False,
                       layer='back', frame=False, kind='zone', zone={'act': 'phanloai'})],
        'udon': {'x': 5200, 'y': 560, 'w': 128, 'h': 140}, 'start': 700,
    }
    geo = """(() => { const vh = innerHeight, r = e => e.getBoundingClientRect();
        const out = [...document.querySelectorAll('[data-pl-bin], [data-pl-tool]')].filter(b => r(b).bottom > vh + 1 || r(b).top < 0).length;
        const dock = document.querySelector('.pl-dock'), stage = document.querySelector('.pl-stage'), top = document.querySelector('.pl-hud, .pl-count');
        return [getComputedStyle(dock).position, out, Math.round(r(top).top), Math.round(r(dock).top - r(stage).top),
                getComputedStyle(document.querySelector('.gb-widget')).display, document.querySelectorAll('[data-pl-bin]').length]; })()"""
    for name, w, h in (('iphone', 390, 664), ('small android', 360, 640), ('sideways', 844, 390)):
        pg = await page(browser, db, w, h, GUIDE_OFF + "localStorage.setItem('gem-studio-intro','1');localStorage.setItem('gem-studio-intro-touch','1');sessionStorage.setItem('gem-scene','in');"
                        "localStorage.setItem('gem-pl', JSON.stringify({lv: 5}));")
        await pg.goto(f'{BASE}/studio.html')
        await pg.wait_for_timeout(2500)
        for lv, bags in (('chai', 6), ('sort', 7), ('nhanh', 7), ('ban', 7), ('tiec', 7)):
            await js_click(pg, '[data-thing-label]')
            await pg.wait_for_timeout(1200)
            await js_click(pg, '.pl-back[data-pl-go="hub"]')
            await pg.wait_for_timeout(200)
            await js_click(pg, f'[data-pl-go="{lv}"]')
            await pg.wait_for_timeout(400)
            if await pg.evaluate("!!document.querySelector('.pl-guide') && !document.querySelector('.pl-guide').hidden"):
                await js_click(pg, '.pl-g-go')
            await pg.wait_for_timeout(3400 if lv in ('nhanh', 'ban', 'tiec') else 400)   # 3, 2, 1
            g = await pg.evaluate(geo)
            await pg.screenshot(path=str(OUT / f'plphone-{name.split()[0]}-{lv}.png'))
            # the clock (or the count) is on screen, at least a row of the table shows above the bags
            check(g[0] == 'sticky' and g[1] == 0 and g[2] >= 0 and g[3] >= 100 and g[4] == 'none' and g[5] == bags,
                  f'{name}, level "{lv}": every tool and bag on screen, the table above them, the basket out of the way ({g})')
            if lv == 'sort' and name == 'iphone':
                # dragged from the table to its bag: both are on screen, nothing to scroll
                bag = await pg.evaluate("(() => { const id = document.querySelector('.pl-one [data-pl-item]').dataset.plItem; return GemPhanLoai.ITEMS.filter(x => x.id === id)[0].bin; })()")
                a = await center(pg, '.pl-one [data-pl-item] img')
                b = await center(pg, f'[data-pl-bin="{bag}"]')
                await pg.mouse.move(*a)
                await pg.mouse.down()
                await pg.mouse.move(a[0] + 10, a[1] + 20, steps=3)
                await pg.mouse.move(*b, steps=10)
                await pg.mouse.up()
                await pg.wait_for_timeout(300)
                n = await pg.evaluate("document.querySelector('.pl-count').textContent")
                check('đúng 1' in n, f'{name}: a thing dragged straight into its bag ({n!r})')
            await js_click(pg, '.st-close')
            await pg.wait_for_timeout(300)
        back = await pg.evaluate("[getComputedStyle(document.querySelector('.gb-widget')).display, document.documentElement.classList.contains('pl-open')]")
        check(back[0] != 'none' and not back[1], f'{name}: the game closed, the basket is back ({back})')
        check(not pg.errors, f'{name}: no script errors {pg.errors}')
        await pg.context.close()


async def topbar(browser, db):
    """The top bar on a phone: the logo and the three controls side by side,
    none on top of another, none past the edge, in both languages. (A fourth
    control once pushed the language switch off the screen.)"""
    print('topbar')
    for lang in ('vi', 'en'):
        for w in (320, 360, 390, 480):
            pg = await page(browser, db, w, 844, f"localStorage.setItem('gem-lang','{lang}')")
            await pg.goto(f'{BASE}/studio.html')
            await pg.wait_for_timeout(800)
            await pg.evaluate('document.fonts.ready.then(() => true)')
            got = await pg.evaluate("""() => {
              const bar = document.querySelector('.st-top');
              const box = s => bar.querySelector(s).getBoundingClientRect();
              const name = box('.st-brand span'), shown = name.width > 2;
              const seen = [box('.st-brand img')].concat(shown ? [name] : [], [box('.st-list-link'), box('.st-motion'), box('.lang-switch')]);
              const en = box('.lang-btn[data-lang=en]');
              const hit = document.elementFromPoint(en.left + en.width / 2, en.top + en.height / 2);
              return {
                clash: seen.some((b, i) => i > 0 && b.left < seen[i - 1].right - 0.5),
                past: Math.round(seen[seen.length - 1].right - innerWidth),
                shown: shown,
                read: bar.querySelector('.st-brand').textContent.includes('Gem Studio 2D'),
                en: !!hit && hit.getAttribute('data-lang') === 'en',
              };
            }""")
            check(not got['clash'] and got['past'] <= 0, f'{lang} {w}px: the top bar fits (past the edge: {max(0, got["past"])}px)')
            check(got['en'], f'{lang} {w}px: the EN button can be tapped')
            check(got['shown'] == (w >= 480) and got['read'], f'{lang} {w}px: the name is {"shown" if w >= 480 else "left to the logo, still read out"}')
            if lang == 'vi':
                await pg.screenshot(path=OUT / f'topbar-{w}.png', clip={'x': 0, 'y': 0, 'width': w, 'height': 120})
            await pg.context.close()


async def motion(browser, db):
    """A device that asks for less motion: no walking, a line saying why, and
    the "Hiệu ứng" button turns walking back on (remembered)."""
    print('motion')
    ctx = await browser.new_context(viewport={'width': 390, 'height': 844}, reduced_motion='reduce', is_mobile=True, has_touch=True)
    await ctx.route('**/*.supabase.co/**', lambda r: r.abort())
    await ctx.add_init_script(GUIDE_OFF + "sessionStorage.setItem('gem-scene','in');localStorage.setItem('gem-studio-intro','1');localStorage.setItem('gem-studio-intro-touch','1')")
    pg = await ctx.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.goto(f'{BASE}/studio.html')
    await pg.wait_for_timeout(3000)
    said = await pg.evaluate("document.getElementById('st-bubble-text').textContent")
    check('giảm chuyển động' in said, f'reduced motion: Udon says why the character does not walk ({said[:40]}…)')

    async def frames(go):
        await pg.keyboard.press('Escape')
        await pg.evaluate("g => document.querySelector('[data-go=\"' + g + '\"]').click()", go)
        seen = set()
        for _ in range(8):
            await pg.wait_for_timeout(90)
            seen.add(await pg.evaluate("[...document.querySelectorAll('.st-fr')].findIndex(f => !f.hidden)"))
        return seen
    check(len(await frames('counter')) == 1, 'reduced motion: the character does not walk')
    await js_click(pg, '.st-motion')
    check(len(await frames('door')) > 2, '"Hiệu ứng" on: the character walks')
    check(await pg.evaluate("localStorage.getItem('gem-motion')") == 'on', 'the choice is remembered')
    check(not errs, f'no script errors {errs}')
    await ctx.close()


async def phone(browser, db):
    """What Anna saw on a real phone (14/10/2026): held sideways the studio
    fits (one bar, the scene to the bottom, nothing cut, nothing to scroll);
    pictures far along the strip wait until they are near; a dropped fabric
    shows at once (the swatch stands in while its big photo comes); the
    Oxford collar is traced off the painting with the strap over it; the
    origami's folds get a light layer."""
    print('phone')
    db.rows.clear(); db.info.clear()
    db.fabrics = fabric_rows()
    inside = "sessionStorage.setItem('gem-scene','in');localStorage.setItem('gem-studio-intro','1');localStorage.setItem('gem-studio-intro-touch','1');"
    # sideways: Android with its address bar (788 x 250), a small iPhone (667 x 320)
    for name, w, h in (('android', 788, 250), ('iphone-se', 667, 320)):
        for scene in ('out', 'in'):
            ctx = await browser.new_context(viewport={'width': w, 'height': h}, is_mobile=True, has_touch=True)
            await ctx.route('**/*.supabase.co/**', db.route)
            await ctx.add_init_script(GUIDE_OFF + (inside if scene == 'in' else ''))
            pg = await ctx.new_page()
            await pg.goto(f'{BASE}/studio.html')
            await pg.wait_for_timeout(1500)
            m = await pg.evaluate("""(() => { const r = s => document.querySelector(s).getBoundingClientRect();
              const st = r('.st-stage'), top = r('.st-top'), nav = r('.st-nav'), help = r('.st-help-b'), cart = r('.gb-widget');
              const shown = [...document.querySelectorAll('.st-nav button')].filter(b => b.offsetWidth).map(b => b.getBoundingClientRect());
              return { vh: innerHeight, sh: document.documentElement.scrollHeight, stTop: st.top, stBot: st.bottom, top: top.bottom,
                       nav: [nav.top, nav.bottom], btns: shown.every(b => b.top >= 0 && b.bottom <= nav.bottom + 1) && shown.length > 0,
                       corners: help.bottom <= innerHeight && cart.bottom <= innerHeight && help.top >= st.top && cart.top >= st.top }; })()""")
            check(abs(m['stBot'] - m['vh']) <= 1 and m['sh'] <= m['vh'] and abs(m['stTop'] - m['top']) <= 1,
                  f'sideways {name} {scene}: the scene runs to the bottom, nothing cut or to scroll ({m})')
            check(m['nav'][0] <= 1 and m['btns'], f'sideways {name} {scene}: the places are in the one bar at the top ({m["nav"]})')
            check(m['corners'], f'sideways {name} {scene}: "?" and the cart sit in the scene\'s corners')
            await ctx.close()

    # pictures along a long strip: the near ones at once, the far ones later
    piece = lambda src, x: dict(src=src, x=x, y=700, w=160, h=200, rot=0, flip=False, layer='back', frame=False)
    xs = [400, 700, 1500, 2600, 3400, 4300, 5200, 6100, 7000, 7600]
    db.rows['live'] = {'v': 1, 'bg': {'src': 'images/studio/bg/strip-tron.webp', 'w': 7872, 'h': 1024},
                       'items': [piece(f'images/studio/cay/cay-{i + 3:02d}.webp', x) for i, x in enumerate(xs)],
                       'udon': {'x': 7200, 'y': 404, 'w': 133, 'h': 145}, 'start': 500}
    pg = await page(browser, db, 390, 844, inside)
    await pg.goto(f'{BASE}/studio.html')
    await pg.wait_for_timeout(800)
    got = await pg.evaluate("[...document.querySelectorAll('.st-item')].map(e => !!e.getAttribute('src'))")
    check(got[:2] == [True, True] and not any(got[4:]), f'pictures near the start load first, far ones wait ({got})')
    await pg.wait_for_timeout(6000)
    got = await pg.evaluate("[...document.querySelectorAll('.st-item')].map(e => !!e.getAttribute('src'))")
    check(all(got), f'the rest follow on their own ({got})')
    check(not pg.errors, f'lazy pictures: no script errors {pg.errors}')
    await pg.context.close()
    db.rows.clear()

    # a dropped real fabric shows at once: its big photo is slow, the swatch stands in
    ctx = await browser.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
    await ctx.route('**/*.supabase.co/**', db.route)

    async def late_photo(r):
        await asyncio.sleep(8)
        await r.continue_()
    await ctx.route('**/vai-that/lon/**', late_photo)
    await ctx.add_init_script(GUIDE_OFF + inside + "localStorage.removeItem('gem-designer');")
    pg = await ctx.new_page()
    await pg.goto(f'{BASE}/studio.html')
    await pg.wait_for_timeout(1500)
    await js_click(pg, '[data-go="sewing"]')
    await pg.wait_for_timeout(2500)
    sid = await pg.evaluate("[...document.querySelectorAll('.pt-scrap')].map(b => b.dataset.scrap).find(k => /^r\\d+$/.test(k) && !document.querySelector('.pt-board [data-i=\"4\"]').getAttribute('fill').includes('-r' + k.slice(1) + 'p'))")
    await js_click(pg, f'.pt-scrap[data-scrap="{sid}"]')
    await pg.click('.pt-board [data-i="4"]')   # an SVG path: a real click, it has no .click()
    await pg.wait_for_timeout(150)
    st = await pg.evaluate("""(sid) => { const fill = document.querySelector('.pt-board [data-i="4"]').getAttribute('fill');
      const id = fill.slice(5, -1), pat = document.getElementById(id);
      return { fill, under: !!pat && !!pat.querySelector('rect[fill^="url("]'),
               photo: !!pat && [...pat.querySelectorAll('image')].some(i => i.getAttribute('href').includes('/lon/')) }; }""", sid)
    check(st['under'] and st['photo'], f'a dropped fabric whose big photo is not in yet wears its swatch under it ({sid}: {st})')
    await ctx.close()

    # the Oxford collar off the painting, the strap behind it (sewn on under
    # the collar, 23/10: the collar shows whole); origami's light layer
    pg = await page(browser, db, 600, 400)
    await pg.goto(f'{BASE}/studio.html')
    await pg.wait_for_timeout(1200)
    got = await pg.evaluate("""(() => { const P = window.GemPatch;
      const ox = P.svg(P.blank('oxford')), ori = P.svg(P.blank('origami'));
      const co = ox.indexOf('d="M157 92'), quai = ox.indexOf('d="M146 113');
      return { co: co > 0, strapUnder: quai > 0 && quai < co, light: /mon-origami-sang\\.webp[^>]*mix-blend-mode:screen/.test(ori),
               noLightOx: !ox.includes('-sang.webp') }; })()""")
    check(got['co'] and got['strapUnder'], f'Oxford: the collar traced off the painting, the strap drawn behind it ({got})')
    check(got['light'] and got['noLightOx'], f'origami: the light layer over its folds (only where asked) ({got})')
    await pg.context.close()


async def taps(browser, db):
    """Taps near "Khu vực" pieces, which stand on the floor inside see-through
    sheets like the owner's uploads. The rule: a tap on a piece's picture walks
    there, its tag opens it. What went wrong on phones: a tap on the character
    standing at a piece did nothing; a tap in front of / behind it, or on the
    piece next to it, opened a piece; a piece's tag took no taps (most had
    none); a double tap opened a sheet and closed it at once; then the guard
    against that ate a quick tap on the sheet's ✕; a tag sat on the character."""
    print('taps')
    from PIL import Image
    db.rows.clear(); db.info.clear()
    bucket = 'https://dxdovvqsfjeizsoprrfn.supabase.co/storage/v1/object/public/gem-media/'

    def upload(name, im):
        buf = io.BytesIO()
        im.save(buf, 'WEBP', quality=85)
        db.files[name] = ('image/webp', buf.getvalue())
        return bucket + name

    def sheet(name, prop, item, fh, floor):
        # an upload like the owner's: 1280 px wide, the painted furniture in the
        # middle of the sheet, standing on the floor (fh its height, floor its foot)
        x, y, w, h = item
        pic = Image.open(ROOT / 'images/studio/props' / prop).convert('RGBA')
        s = 1280 / w
        fw = fh * pic.width / pic.height
        im = Image.new('RGBA', (1280, round(1280 * h / w)), (0, 0, 0, 0))
        im.alpha_composite(pic.resize((round(fw * s), round(fh * s))), (round((w - fw) / 2 * s), round((floor - fh - (y - h / 2)) * s)))
        return upload(name, im)

    sofa = sheet('t-sofa.webp', 'sofa.webp', (1250, 739, 1006, 711), 337, 922)            # furniture x 815-1685, y 585-922
    fit = sheet('t-fit.webp', 'thu-do-day.webp', (2428, 666, 1067, 754), 550, 865)
    table = sheet('t-table.webp', 'ban-may-day.webp', (4637, 518, 1285, 909), 736, 898)   # x 4271-5003
    rug = upload('t-rug.webp', Image.new('RGBA', (420, 200), (184, 153, 104, 255)))       # solid: x 3190-3610, y 750-950
    dot = upload('t-dot.webp', Image.new('RGBA', (60, 60), (135, 150, 90, 255)))          # a small solid product
    piece = lambda src, x, y, w, h, **kw: dict(src=src, x=x, y=y, w=w, h=h, rot=0, flip=False, layer='back', frame=False, **kw)
    layout = {
        'v': 1, 'bg': {'src': 'images/studio/bg/strip-tron.webp', 'w': 5792, 'h': 1024},
        'items': [
            piece('images/studio/props/cua-di.webp', 376, 432, 537, 760, kind='zone', zone={'act': 'door'}),
            piece(sofa, 1250, 739, 1006, 711, kind='zone', zone={'act': 'sofa'}),
            piece(fit, 2428, 666, 1067, 754, kind='zone', zone={'act': 'fitting', 'vi': 'Góc thử đồ'}),
            piece(dot, 2000, 330, 60, 60, sku='origami'),
            piece(dot, 1300, 700, 50, 50, sku='oxford'),   # a small product hung on the sofa piece
            piece(rug, 3400, 850, 420, 200, kind='zone', zone={'act': 'rail'}),
            piece('images/studio/props/cua-so-4.webp', 4900, 338, 932, 380, kind='zone', zone={'act': 'tu'}),
            piece(table, 4637, 518, 1285, 909, kind='zone', zone={'act': 'sewing'}),
        ],
        # the live layout's slip: a built-in box moved, its stop point left far away
        'hot': {'cabinet': {'box': [3200, 456, 3900, 623], 'stand': 5600}},
        'spots': {k: {'off': True} for k in ('door', 'sofa', 'rail', 'fitting', 'pegboard', 'display', 'sewing', 'tu', 'counter', 'memo')},
        'udon': {'x': 5500, 'y': 560, 'w': 128, 'h': 140}, 'start': 363,
    }
    INSIDE = "sessionStorage.setItem('gem-scene','in');localStorage.setItem('gem-studio-intro','1');localStorage.setItem('gem-studio-intro-touch','1');localStorage.setItem('gem-motion','off');"
    OPEN = """(() => { const m = document.getElementById('st-modal'); if (m.hidden) return null;
      const b = document.getElementById('st-sheet-body'), h = b.querySelector('#st-sheet-title');
      return h ? h.getAttribute('data-i18n') : b.querySelector('.st-prod') ? 'product' : 'sheet'; })()"""
    X = "parseFloat(document.querySelector('.st-player').style.left) / (document.getElementById('st-world').getBoundingClientRect().height / 1024)"
    AT = """(p) => { const s = document.getElementById('st-stage').getBoundingClientRect(), w = document.getElementById('st-world').getBoundingClientRect(), k = w.height / 1024;
      return [w.left + p[0] * k, s.top + p[1] * k]; }"""
    TAG = """(name) => { const l = [...document.querySelectorAll('.st-zone-label')].find(e => e.textContent === name); if (!l) return null;
      const r = l.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2, here: l.classList.contains('is-here'),
        nod: l.classList.contains('is-nudge'), left: parseFloat(l.style.left) * 57.92, top: parseFloat(l.style.top) * 10.24, pe: getComputedStyle(l).pointerEvents }; }"""
    RINGS = "document.querySelectorAll('.st-tap').length"

    async def fresh(start, w=390, h=844, init=INSIDE):
        db.rows['live'] = dict(layout, start=start)
        pg = await page(browser, db, w, h, init)
        await pg.goto(f'{BASE}/studio.html')
        await pg.wait_for_timeout(2500)
        await pg.add_style_tag(content='.lang-hint{display:none!important}')
        return pg

    async def tap(pg, x, y, strip=True):
        if strip:
            x, y = await pg.evaluate(AT, [x, y])
        if pg.viewport_size['width'] < 768:
            await pg.touchscreen.tap(x, y)
        else:
            await pg.mouse.click(x, y)
        await pg.wait_for_timeout(120)

    async def close(pg):
        await pg.keyboard.press('Escape')
        await pg.wait_for_timeout(400)

    async def swipe(pg, dx, steps=12):
        # a finger dragged across the stage (touch events, so touch pointers)
        cdp = await pg.context.new_cdp_session(pg)
        x, y = await pg.evaluate("(() => { const r = document.getElementById('st-stage').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height * 0.85]; })()")
        pt = lambda i: [{'x': x + dx * i / steps, 'y': y, 'id': 1}]
        await cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': pt(0)})
        for i in range(1, steps + 1):
            await pg.wait_for_timeout(30)
            await cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': pt(i)})
        await cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
        await cdp.detach()

    # every frame from now: is the tag lit (G/w), is the character moving (m/s)
    REC = """(name) => { const l = [...document.querySelectorAll('.st-zone-label')].find(e => e.textContent === name), p = document.querySelector('.st-player');
      window.__rec = []; window.__on = true;
      (function f() { if (!window.__on) return; window.__rec.push((l && l.classList.contains('is-here') ? 'G' : 'w') + (p.classList.contains('is-moving') ? 'm' : 's')); requestAnimationFrame(f); })(); }"""
    STOP = "(() => { window.__on = false; return window.__rec; })()"

    def runs(rec):
        out = []
        for f in rec:
            if out and out[-1][0] == f: out[-1][1] += 1
            else: out.append([f, 1])
        return ' '.join(f'{f}{n}' for f, n in out)

    # A. where the scene starts is not "visited": the door opens with one tap;
    #    every piece has a tag on top of its picture, and the tags take taps
    pg = await fresh(363)
    tags = await pg.evaluate("[...document.querySelectorAll('.st-zone-label')].map(e => e.textContent)")
    want = ['Chọn nhân vật', 'Góc nghỉ chân', 'Góc thử đồ', 'Đồ 2hand', 'Tủ sưu tầm', 'Bàn thiết kế']
    check(sorted(tags) == sorted(want), f'every "Khu vực" has a tag, named after what it does when the owner gave none ({tags})')
    t = await pg.evaluate(TAG, 'Góc nghỉ chân') or {'left': 0, 'top': 0, 'pe': None}
    check(abs(t['left'] - 1250) < 6 and abs(t['top'] - 585) < 6 and t['pe'] == 'auto',
          f'the tag sits on top of the picture, not of its see-through sheet, and takes taps (x {t["left"]:.0f}, y {t["top"]:.0f}, sheet top 384)')
    x0 = await pg.evaluate(X)
    await tap(pg, 520, 300)
    t = await pg.evaluate(TAG, 'Chọn nhân vật') or {}
    check(await pg.evaluate(OPEN) is None and abs(await pg.evaluate(X) - 520) < 8 and t.get('nod'),
          f'a tap on a piece\'s picture walks there, no sheet; its tag nods ({x0:.0f} → {await pg.evaluate(X):.0f})')
    await tap(pg, t.get('x', 0), t.get('y', 0), strip=False)
    first = await pg.evaluate(OPEN)
    await tap(pg, t.get('x', 0), t.get('y', 0), strip=False)   # a double tap on the tag: the second lands on the backdrop
    await pg.wait_for_timeout(500)
    check(first == 'studio.door_h', 'its tag opens it')
    check(await pg.evaluate(OPEN) == 'studio.door_h', 'a double tap keeps the sheet it opened')
    await close(pg)
    await tap(pg, t.get('x', 0), t.get('y', 0), strip=False)
    await pg.wait_for_timeout(150)
    xb = await pg.evaluate("(() => { const r = document.querySelector('.st-close').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; })()")
    await tap(pg, *xb, strip=False)
    await pg.wait_for_timeout(300)
    check(await pg.evaluate(OPEN) is None, 'the sheet\'s ✕ closes it at once, even right after it opened')
    await pg.evaluate("""() => { const s = document.getElementById('st-stage'), r = s.getBoundingClientRect();
      s.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, pointerType: 'touch', clientX: r.left + 30, clientY: r.top + 30 })); }""")
    menu = await pg.evaluate("document.getElementById('st-stage').dispatchEvent(new MouseEvent('contextmenu', { bubbles: true, cancelable: true }))")
    check(menu is False, 'a long press brings up no "save image" menu')
    check(not pg.errors, f'no script errors {pg.errors}')
    await pg.context.close()

    # B. at a piece: a tap in front of the character walks, a tap on the
    #    character is never dead, the tag opens it again
    pg = await fresh(720)
    await tap(pg, 980, 680)
    x = await pg.evaluate(X)
    check(await pg.evaluate(OPEN) is None and abs(x - 980) < 8, f'a tap on a piece from afar walks to where it was tapped, no sheet (x {x:.0f})')
    check((await pg.evaluate(TAG, 'Góc nghỉ chân') or {}).get('here'), 'standing at the piece, its tag lights up')
    fr = await pg.evaluate("(() => { const r = document.querySelector('.st-fr:not([hidden]) img').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height * 0.3]; })()")
    await tap(pg, *fr, strip=False)
    rings = await pg.evaluate(RINGS)
    check(await pg.evaluate(OPEN) is None and rings > 0, f'a tap on the character there: no sheet, a ring shows it was felt (rings {rings})')
    await pg.wait_for_timeout(500)
    x0 = await pg.evaluate(X)
    await tap(pg, x0 + 130, 690)
    x1 = await pg.evaluate(X)
    t = await pg.evaluate(TAG, 'Góc nghỉ chân') or {}
    check(await pg.evaluate(OPEN) is None and abs(x1 - x0 - 130) < 8, f'a tap on the piece in front of the character walks, no sheet ({x0:.0f} → {x1:.0f})')
    check(t.get('nod'), 'and the tag nods: that is how it opens again')
    await pg.screenshot(path=OUT / 'taps-here.png')
    await close(pg)
    if t:
        await tap(pg, t['x'], t['y'], strip=False)
    check(await pg.evaluate(OPEN) == 'studio.sofa_h', 'a tap on the lit tag opens the piece again')
    await close(pg)
    check(not pg.errors, f'no script errors {pg.errors}')
    await pg.context.close()

    # B2. a tag changes only when the character comes to rest, so it never
    #     flickers: walking into a piece lights it once, after the character
    #     stops; a swipe or a walk within the piece keeps it lit in every frame
    #     (a swipe used to turn it white, the fling lit it again)
    pg = await fresh(720, init=INSIDE.replace("'gem-motion','off'", "'gem-motion','on'"))
    await pg.evaluate(REC, 'Góc nghỉ chân')
    await tap(pg, 980, 680)
    await pg.wait_for_timeout(1600)
    rec = await pg.evaluate(STOP)
    flips = sum(1 for a, b in zip(rec, rec[1:]) if a[0] != b[0])
    check('wm' in rec and 'Gm' not in rec and rec[-1] == 'Gs' and flips == 1,
          f'walking into a piece: its tag lights once, after the character stops ({runs(rec)})')
    for what, act in (('a swipe', lambda: swipe(pg, -60)), ('a walk', lambda: tap(pg, x0 - 120, 800))):   # back, away from the product on it
        x0 = await pg.evaluate(X)
        await pg.evaluate(REC, 'Góc nghỉ chân')
        await act()
        await pg.wait_for_timeout(1600)
        rec = await pg.evaluate(STOP)
        x1 = await pg.evaluate(X)
        check(abs(x1 - x0) > 40 and 'Gm' in rec and all(f[0] == 'G' for f in rec) and await pg.evaluate(OPEN) is None,
              f'{what} within the piece: its tag stays lit in every frame ({x0:.0f} → {x1:.0f}; {runs(rec)})')
    check(not pg.errors, f'no script errors {pg.errors}')
    await pg.context.close()

    # C. the floor walks, even on a piece; the same piece above the floor opens;
    #    a stop point left far off its box is ignored
    for where, y in (('on the floor', 905), ('above the floor', 790)):
        pg = await fresh(3080)
        await tap(pg, 3260, y)
        x = await pg.evaluate(X)
        check(await pg.evaluate(OPEN) is None and abs(x - 3260) < 8, f'a tap on a piece {where} walks (x {x:.0f})')
        await pg.context.close()
    pg = await fresh(3080)
    await tap(pg, 3300, 540)
    check(await pg.evaluate(OPEN) is None, 'a tap in a tap box walks too')
    lab = await center(pg, '.st-hot[data-hot="cabinet"] .st-hot-label')
    await tap(pg, *lab, strip=False)
    x = await pg.evaluate(X)
    check(await pg.evaluate(OPEN) == 'studio.shop_h' and abs(x - 3550) < 12, f'its tag opens it; a stop point left far off the box: the character stops at its middle (x {x:.0f}, stop 5600)')
    await pg.context.close()

    # D. two places one above the other: standing at the design table, the
    #    window over it ("Tủ") walks too, and its tag opens it
    pg = await fresh(4400)
    await tap(pg, 4600, 600)
    t = await pg.evaluate(TAG, 'Bàn thiết kế') or {}
    check(await pg.evaluate(OPEN) is None and t.get('here'), 'a tap on the design table walks there; its tag lights up')
    await tap(pg, 4650, 330)
    w = await pg.evaluate(TAG, 'Tủ sưu tầm') or {}
    check(await pg.evaluate(OPEN) is None and w.get('here'), 'standing at the table, a tap on the window above walks; its tag is lit')
    await close(pg)
    if w:
        await tap(pg, w['x'], w['y'], strip=False)
    check(await pg.evaluate(OPEN) == 'studio.tu_h', 'and the tag opens "Tủ của bạn"')
    await close(pg)
    await pg.context.close()

    # E. a small product forgives a finger, not a mouse: on the wall, and on
    #    a "Khu vực" piece it hangs on (the piece behind would take the tap)
    for view, w, h in (('phone', 390, 844), ('desktop', 1440, 900)):
        for start, sku, behind in ((2000, 'origami', False), (1500, 'oxford', True)):
            pg = await fresh(start, w, h)
            r = await pg.evaluate("s => { const r = document.querySelector('.st-shelf-prod[data-sku=\"' + s + '\"]').getBoundingClientRect(); return [r.left, r.top + r.height / 2]; }", sku)
            await tap(pg, r[0] - 8, r[1], strip=False)
            await pg.wait_for_timeout(300)
            got = await pg.evaluate(OPEN)
            on = 'on a "Khu vực" piece' if behind else 'on the wall'
            if view == 'phone':
                # touch: the first tap names it (no hover to show it can be tapped), its tag opens it
                tag = await pg.evaluate("""() => { const l = document.querySelector('.st-pick-label'); if (!l || l.hidden) return null;
                  const r = l.getBoundingClientRect(); return { name: l.textContent, x: r.left + r.width / 2, y: r.top + r.height / 2 }; }""")
                check(got is None and tag and tag['name'], f'phone: a tap 8 px off a small product {on} names it, opens nothing ({got}, {tag and tag["name"]})')
                await pg.wait_for_timeout(1500)   # let the walk end: the tag moves with the world
                tag = await pg.evaluate("""() => { const r = document.querySelector('.st-pick-label').getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; }""")
                await tap(pg, tag['x'], tag['y'], strip=False)
                await pg.wait_for_timeout(300)
                check(await pg.evaluate(OPEN) == 'product', f'phone: its name tag opens it')
            else:
                check(got is None, f'{view}: a tap 8 px off a small product {on} is not on it ({got})')
            await pg.context.close()

    # E2. touch: a second tap on the thing itself opens it too; a tap anywhere else lets the name go
    PICK = "(() => { const l = document.querySelector('.st-pick-label'); return l && !l.hidden ? l.textContent : null; })()"
    PROD = "s => { const r = document.querySelector('.st-shelf-prod[data-sku=\"' + s + '\"]').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }"
    pg = await fresh(2000)
    await tap(pg, *(await pg.evaluate(PROD, 'origami')), strip=False)
    await pg.wait_for_timeout(1500)
    check(await pg.evaluate(OPEN) is None and await pg.evaluate(PICK) == 'Origami Pouch', 'phone: first tap on a product names it')
    await pg.screenshot(path=OUT / 'taps-named.png')
    await tap(pg, 2150, 960)
    check(await pg.evaluate(PICK) is None, 'phone: a tap elsewhere lets the name go (and walks)')
    await pg.wait_for_timeout(1500)
    await tap(pg, *(await pg.evaluate(PROD, 'origami')), strip=False)
    await pg.wait_for_timeout(1500)
    await tap(pg, *(await pg.evaluate(PROD, 'origami')), strip=False)
    await pg.wait_for_timeout(400)
    check(await pg.evaluate(OPEN) == 'product' and await pg.evaluate(PICK) is None, 'phone: a second tap on the product opens it')
    check(not pg.errors, f'no script errors {pg.errors}')
    await pg.context.close()
    pg = await fresh(2000, 1440, 900)
    await tap(pg, *(await pg.evaluate(PROD, 'origami')), strip=False)
    await pg.wait_for_timeout(400)
    check(await pg.evaluate(OPEN) == 'product', 'desktop: one click on a product opens it, as before')
    await pg.context.close()

    # E3. the one-time tip on a phone tells the two-tap rule (after the welcome)
    pg = await fresh(2000, init="localStorage.removeItem('gem-guide');sessionStorage.setItem('gem-scene','in');localStorage.setItem('gem-studio-intro','1');localStorage.setItem('gem-motion','off');")
    await pg.wait_for_timeout(1500)
    txt = await pg.evaluate("(() => { const b = document.getElementById('st-tip'); return b && !b.hidden ? b.textContent : null; })()")
    check(txt and 'chạm lần nữa' in txt, f'phone: the tip shows once, even to a visitor who saw the old hint ({txt})')
    await pg.context.close()

    # F. the street door always opens, even with the character brought to rest in front of it
    pg = await fresh(363, init="localStorage.setItem('gem-studio-out','1');localStorage.setItem('gem-motion','off');")
    await tap(pg, 1540, 930)   # walk a little: now at rest in front of the door
    await tap(pg, 1630, 450)
    await pg.wait_for_timeout(3000)
    check('ngoai' not in (await bg(pg)), 'on the street, a tap on the door goes in even after walking up to it')
    await pg.context.close()

    # G. a tag never sits on the character at rest (the sofa's top is at head
    #    height): it steps aside along the sofa's top. Pushing a cart, after a walk.
    for view, w, h in (('phone', 390, 844), ('desktop', 1440, 900)):
        pg = await fresh(1100, w, h, init=INSIDE + "localStorage.setItem('gem-basket', JSON.stringify([{sku:'goi',qty:1}]));")
        await tap(pg, 1250, 905)   # come to rest right under the tag's own spot (the sofa's middle)
        await pg.wait_for_timeout(300)
        got = await pg.evaluate("""() => {
          const t = [...document.querySelectorAll('.st-zone-label')].find(e => e.textContent === 'Góc nghỉ chân').getBoundingClientRect();
          const img = document.querySelector('.st-fr:not([hidden]) img'), c = img.getBoundingClientRect(), s = document.getElementById('st-stage').getBoundingClientRect();
          // the character's painted pixels under the tag (its picture redrawn as on screen)
          const cv = document.createElement('canvas'), g = cv.getContext('2d');
          cv.width = Math.round(c.width); cv.height = Math.round(c.height);
          if (getComputedStyle(document.querySelector('.st-player')).transform.startsWith('matrix(-1')) { g.translate(cv.width, 0); g.scale(-1, 1); }
          g.drawImage(img, 0, 0, cv.width, cv.height);
          const x0 = Math.max(0, Math.floor(t.left - c.left)), x1 = Math.min(cv.width, Math.ceil(t.right - c.left));
          const y0 = Math.max(0, Math.floor(t.top - c.top)), y1 = Math.min(cv.height, Math.ceil(t.bottom - c.top));
          let under = 0;
          if (x1 > x0 && y1 > y0) { const d = g.getImageData(x0, y0, x1 - x0, y1 - y0).data; for (let i = 3; i < d.length; i += 4) if (d[i] > 40) under++; }
          return { under, cart: c.width / c.height > 0.6, onScreen: t.left >= s.left && t.right <= s.right,
                   dy: Math.round(t.top + t.height * 0.6 - (s.top + 585 * s.height / 1024)) };
        }""")
        check(got['cart'] and got['under'] < 5 and got['onScreen'] and abs(got['dy']) < 4,
              f'{view}: at rest under it, the sofa\'s tag steps aside along the sofa\'s top, off the character ({got})')
        await pg.screenshot(path=OUT / f'taps-tag-{view}.png')
        await pg.context.close()

    # H. desktop: what lights up under the mouse is what a click opens
    pg = await fresh(720, 1440, 900)
    door_px = await pg.evaluate(AT, [376, 300])
    lit = "(s) => { const e = document.querySelector(s); return [e.classList.contains('is-over'), getComputedStyle(e).cursor]; }"
    await pg.mouse.move(*door_px)
    await pg.wait_for_timeout(150)
    b = await pg.evaluate(lit, '.st-thing[src$="cua-di.webp"]')
    t = await pg.evaluate(TAG, 'Chọn nhân vật') or {}
    lit_tag = await pg.evaluate("[...document.querySelectorAll('.st-zone-label')].find(e => e.textContent === 'Chọn nhân vật').classList.contains('is-hover')")
    wall = await pg.evaluate("getComputedStyle(document.getElementById('st-world')).cursor")
    await pg.mouse.move(t.get('x', 0), t.get('y', 0))
    await pg.wait_for_timeout(150)
    hand = await pg.evaluate("getComputedStyle([...document.querySelectorAll('.st-zone-label')].find(e => e.textContent === 'Chọn nhân vật')).cursor")
    check(b == [False, 'default'] and lit_tag and wall == 'default' and hand == 'pointer',
          f'desktop: the mouse over a piece lights its tag, not the piece (a click walks); the hand only on the tag (piece {b}, tag lit {lit_tag}, wall {wall}, tag {hand})')
    await pg.context.close()

    # I. the basket panel: the second tap of a double tap does not close it
    pg = await fresh(720)
    shut = """async () => {
      const open = () => document.querySelector('.gb-panel').classList.contains('open');
      const at = (el, x, y) => el.dispatchEvent(new MouseEvent('click', { bubbles: true, detail: 1, clientX: x, clientY: y }));
      document.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, clientX: 30, clientY: 40 }));   // the tap that opens it
      window.GemBasket.open();
      at(document.querySelector('.gb-overlay'), 32, 41);   // its second tap, right there
      const kept = open();
      const x = document.querySelector('.gb-close').getBoundingClientRect();
      at(document.querySelector('.gb-close'), x.left + 5, x.top + 5);   // the ✕ at once
      const shut = !open();
      document.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, clientX: 30, clientY: 40 }));
      window.GemBasket.open();
      await new Promise(r => setTimeout(r, 500));
      at(document.querySelector('.gb-overlay'), 32, 41);   // the same spot a moment later
      return [kept, shut, !open()];
    }"""
    got = await pg.evaluate(shut)
    check(got == [True, True, True], f'the basket panel: a double tap keeps it, its ✕ closes it at once, the overlay later ({got})')
    check(not pg.errors, f'no script errors {pg.errors}')
    await pg.context.close()


async def open_table(browser, db, w, h, init=''):
    # the table's welcome seen already (its own check opens it: intro())
    pg = await page(browser, db, w, h, "sessionStorage.setItem('gem-scene','in');localStorage.setItem('gem-studio-intro','1');"
                    "localStorage.setItem('gem-studio-intro-touch','1');localStorage.removeItem('gem-designer');"
                    "localStorage.setItem('gem-guide',JSON.stringify({seen:{ban:1}}));" + init)
    await pg.goto(f'{BASE}/studio.html')
    await pg.wait_for_timeout(1500)
    await pg.add_style_tag(content='.lang-hint{display:none!important}')
    await js_click(pg, '[data-go="sewing"]')
    await pg.wait_for_timeout(2500)
    return pg


async def vai(browser, db):
    """Kho vải on the design table: the basket holds the real fabrics."""
    print('vai')
    db.fabrics = fabric_rows()
    byid = {f['id']: f for f in db.fabrics}
    byid[2]['in_stock'] = False            # Caro xanh lá: sold out
    byid[4]['is_visible'] = False          # Gấm lá xanh: hidden
    gone = {'r2', 'r4'}
    lam = sorted('r%d' % f['id'] for f in db.fabrics if f['tone'] == 'lam')
    for name, w, h in (('mobile', 393, 852), ('desktop', 1440, 900)):
        db.fab_urls.clear()
        pg = await open_table(browser, db, w, h)
        # a fresh piece wears the first mood: 5 basic colours + 3 real prints
        keys = await pg.evaluate("[...document.querySelectorAll('.pt-scrap')].map(b => b.dataset.scrap)")
        check(len(keys) == 8 and all(re.fullmatch(r'c0[0-9a-f]{6}', k) for k in keys[:5]) and all(re.fullmatch(r'r\d+', k) for k in keys[5:]),
              f'{name}: the mood\'s basket: five basic colours, three real fabrics ({keys})')
        srcs = await pg.evaluate("[...document.querySelectorAll('.pt-scrap.is-real .pt-sf')].map(e => e.style.backgroundImage)")
        check(len(srcs) == 3 and all('vai-that/' in x for x in srcs), f'{name}: each real scrap is its photo')
        check(await pg.evaluate("document.querySelectorAll('.pt-board image[href*=\"vai-that\"]').length") > 0, f'{name}: the piece is dressed in the photos')
        check(await pg.evaluate("document.querySelector('.pt-board image[href*=\"-bong\"]').getAttribute('opacity')") == '0.6',
              f'{name}: lighter shading over real fabric')
        line = await pg.evaluate("(() => { const e = document.querySelector('.pt-onpiece'); return e && !e.hidden ? e.textContent : ''; })()")
        check(line.startswith('Vải trên món:') and '×' in line, f'{name}: "Vải trên món" names the fabrics ({line[:70]})')
        chips = await pg.evaluate("[...document.querySelectorAll('.pt-vtone')].map(b => b.textContent)")
        on = len(db.fabrics) - len(gone)
        check(len(chips) == 7 and chips[0].startswith(f'Tất cả {on}') and chips[1] == 'Màu cơ bản 27',
              f'{name}: colour chips, sold-out / hidden left out, "Màu cơ bản" second ({chips})')
        # one colour: only blues, and "Lục rổ" walks through all of them, 8 at a time
        await js_click(pg, '[data-vtone="lam"]')
        seen = set(await pg.evaluate("[...document.querySelectorAll('.pt-scrap')].map(b => b.dataset.scrap)"))
        for _ in range((len(lam) - 1) // 8):
            await js_click(pg, '[data-pt="rummage"]')
            seen |= set(await pg.evaluate("[...document.querySelectorAll('.pt-scrap')].map(b => b.dataset.scrap)"))
        check(sorted(seen) == lam, f'{name}: "Xanh lam" + rummaging shows all {len(lam)} blues ({len(seen)})')
        await js_click(pg, '[data-vtone=""]')
        for _ in range(12):
            await js_click(pg, '[data-pt="rummage"]')
            got = set(await pg.evaluate("[...document.querySelectorAll('.pt-scrap')].map(b => b.dataset.scrap)"))
            if got & gone:
                break
        check(not (got & gone), 'sold-out and hidden fabrics never come up in the basket')
        # pick one up: its name + material; put it on a patch
        k = await pg.evaluate("document.querySelectorAll('.pt-scrap')[2].dataset.scrap")
        await js_click(pg, '.pt-scrap:nth-child(3)')
        hint = await pg.evaluate("document.querySelector('.pt-hint').textContent")
        mat = next(f['material'] for f in db.fabrics if 'r%d' % f['id'] == k)
        check(f'({mat})' in hint, f'{name}: holding a scrap says its material ({hint})')
        await pg.click('.pt-board [data-i="4"]')
        await pg.wait_for_timeout(300)
        fill = await pg.evaluate("document.querySelector('.pt-board [data-i=\"4\"]').getAttribute('fill')")
        # a real fabric's fill: its own pattern per patch, "…-r<id>p<n>)"
        check(re.search(r'-r(\d+)p\d+\)$', fill or '') and re.search(r'-r(\d+)p\d+\)$', fill)[1] == k[1:],
              f'{name}: tap scrap, tap patch: that fabric ({k} in {fill})')
        # turning: a tap only picks a patch, "Xoay vải" turns the picked one
        # (Anna: a tap used to change the fabric before it could be turned)
        pat = """(i) => { const f = document.querySelector('.pt-board [data-i="' + i + '"]').getAttribute('fill').match(/#([^)]+)\\)/)[1];
            return document.getElementById(f).getAttribute('patternTransform') || ''; }"""
        fab = "(i) => document.querySelector('.pt-board [data-i=\"' + i + '\"]').getAttribute('fill').replace(/^url\\(#gp\\d+-/, '').replace(/p\\d+\\)$/, '')"
        await pg.click('.pt-board [data-i="4"]')   # the same scrap again: nothing turns by itself
        await pg.wait_for_timeout(300)
        check(await pg.evaluate(pat, 4) == '', f'{name}: the scrap in hand on its own patch again: no turn')
        await js_click(pg, f'.pt-scrap[data-scrap="{k}"]')   # put it down
        before = await pg.evaluate(fab, 2)
        await pg.click('.pt-board [data-i="2"]')
        await pg.wait_for_timeout(300)
        after, sel, hint = await pg.evaluate(fab, 2), await pg.evaluate("document.querySelector('.pt-board [data-i=\"2\"]').classList.contains('is-sel')"), await pg.evaluate("document.querySelector('.pt-hint').textContent")
        check(before == after and sel and 'Xoay vải' in hint, f'{name}: nothing in hand, a tap picks the patch and keeps its fabric ({before} → {after}, {hint})')
        await pg.click('.pt-board [data-i="4"]')
        await js_click(pg, '[data-pt="turn"]')
        await pg.wait_for_timeout(300)
        rot, hint = await pg.evaluate(pat, 4), await pg.evaluate("document.querySelector('.pt-hint').textContent")
        check(rot.startswith('rotate(45') and '45°' in hint and await pg.evaluate(fab, 4) == 'r' + k[1:],
              f'{name}: pick a patch, "Xoay vải": its fabric turns 45°, the same fabric ({rot}, {hint})')
        await js_click(pg, '[data-pt="turn"]')
        await pg.wait_for_timeout(300)
        rot = await pg.evaluate(pat, 4)
        title = await pg.evaluate("document.querySelector('.pt-board svg title').textContent")
        check(rot.startswith('rotate(90') and 'vải xoay: mảnh 5 90°' in title, f'{name}: "Xoay vải" again: on to 90°; the order says so ({rot})')
        await pg.screenshot(path=OUT / f'vai-{name}.png')
        # letting go (Anna: "allow unselecting, since the green square affects
        # the visual"): the picked patch tapped again, or a tap anywhere else
        # (a bare spot, the hint, a scrap): no outline, no "Xoay vải"
        SEL = "[document.querySelectorAll('.pt-board .is-sel').length, document.querySelector('.pt-turn').hidden]"
        await pg.click('.pt-board [data-i="4"]')
        await pg.wait_for_timeout(300)
        got, hint = await pg.evaluate(SEL), await pg.evaluate("document.querySelector('.pt-hint').textContent")
        check(got == [0, True] and 'Xoay vải' not in hint and (await pg.evaluate(pat, 4)).startswith('rotate(90'),
              f'{name}: the picked patch tapped again lets go: no outline, no "Xoay vải"; the turn stays ({got}, {hint})')
        await pg.screenshot(path=OUT / f'vai-{name}-bo-chon.png')
        await pg.click('.pt-board [data-i="4"]')
        await pg.wait_for_timeout(200)
        picked = await pg.evaluate(SEL)
        # a bare spot: just above the piece, under the product tabs (the
        # cushion fills its whole stage, so nothing bare beside it)
        await pg.evaluate("document.querySelector('.pt-stage').scrollIntoView({block: 'center'})")
        bare = await pg.evaluate("""(() => { const s = document.querySelector('.pt-stage').getBoundingClientRect();
            const x = s.left + s.width / 2, y = s.top - 6, e = document.elementFromPoint(x, y);
            return e && e.closest('.st-sheet') && !e.closest('button, a, input, [data-i], [data-pt], .pt-canvas') ? [x, y] : null; })()""")
        if bare:
            await pg.mouse.click(*bare)
            await pg.wait_for_timeout(200)
        check(picked == [1, False] and bare and await pg.evaluate(SEL) == [0, True],
              f'{name}: tapped again it is picked; a tap on a bare spot lets go ({picked}, {bare})')
        await pg.click('.pt-board [data-i="4"]')
        await pg.click('.pt-hint')
        await pg.wait_for_timeout(200)
        check(await pg.evaluate(SEL) == [0, True], f'{name}: a tap on the hint lets go too')
        await pg.click('.pt-board [data-i="4"]')
        await js_click(pg, '.pt-scrap:nth-child(1)')
        await pg.wait_for_timeout(200)
        check(await pg.evaluate(SEL) == [0, True], f'{name}: picking up a scrap lets the patch go')
        await js_click(pg, '.pt-scrap:nth-child(1)')   # put it down
        check(not any('fabric_private' in x for x in db.fab_urls), f'{name}: the studio never asks where fabrics are kept')
        check(not pg.errors, f'{name}: no script errors {pg.errors}')
        await pg.context.close()

    # Kho vải for customers: pick fabrics, "Ghép thử" puts them on the piece
    for name, w, h in (('mobile', 393, 852), ('desktop', 1440, 900)):
        pg = await open_table(browser, db, w, h)
        await js_click(pg, '[data-pt="kho"]')
        await pg.wait_for_timeout(500)
        on_sale = [f for f in db.fabrics if f['in_stock'] and f['is_visible']]
        n = await pg.evaluate("document.querySelectorAll('.kho-f').length")
        check(n == len(on_sale), f'{name}: Kho vải shows every fabric in stock ({n} of {len(on_sale)})')
        names = await pg.evaluate("[...document.querySelectorAll('.kho-f b')].map(b => b.textContent).slice(0, 3)")
        check(names[0] == 'Thô xanh rêu', f'{name}: each card has its name ({names})')
        await js_click(pg, '[data-ktone="hong"]')
        n2 = await pg.evaluate("document.querySelectorAll('.kho-f').length")
        hong = len([f for f in on_sale if f['tone'] == 'hong'])
        check(n2 == hong, f'{name}: the "Hồng – đỏ" chip: {hong} fabrics ({n2})')
        await js_click(pg, '[data-kho="clear"]')
        picks = await pg.evaluate("[...document.querySelectorAll('.kho-f')].slice(0, 9).map(b => b.dataset.khoF)")
        for k in picks:
            await js_click(pg, f'[data-kho-f="{k}"]')
        bar = await pg.evaluate("document.querySelector('.kho-n').textContent")
        on = await pg.evaluate("document.querySelectorAll('.kho-f.is-on').length")
        check(on == 8 and 'đầy' in bar, f'{name}: eight at most, the ninth is refused ({on}, {bar})')
        await pg.screenshot(path=OUT / f'kho-khach-{name}.png')
        await js_click(pg, '[data-kho="go"]')
        await pg.wait_for_timeout(800)
        basket = await pg.evaluate("[...document.querySelectorAll('.pt-scrap')].map(b => b.dataset.scrap)")
        check(basket == picks[:8], f'{name}: "Ghép thử": the basket is the eight picked')
        used = await pg.evaluate("[...new Set([...document.querySelectorAll('.pt-board [data-i]')].map(p => (p.getAttribute('fill').match(/-r(\\d+)p\\d+\\)$/) || [])[1]))]")
        check(all(u and 'r' + u in picks[:8] for u in used), f'{name}: every patch wears one of them ({used})')
        check(not pg.errors, f'{name}: no script errors {pg.errors}')
        await pg.context.close()

    # a design code with real fabrics: the shared link, the order line
    pg = await page(browser, db, 1440, 900)
    await pg.goto(f'{BASE}/studio.html')
    await pg.wait_for_timeout(1200)
    got = await pg.evaluate("""() => window.GemPatch.loadReal().then(() => {
      const P = window.GemPatch, d = P.blank('goi');
      P.applyMood(d, P.MOODS[1]);
      P.setPatch(d, 0, 'r2');                    // a sold-out one on purpose
      const spec = P.encode(d), back = P.parse(spec);
      return [spec, !!back && P.encode(back) === spec, P.describe(spec, 'vi'), P.url(spec)];
    })""")
    check(got[1] and re.search(r'~r2\.', got[0]) and re.search(r'\.r\d+', got[0]) and re.search(r'\.0[0-9a-f]{6}', got[0]),
          f'design code carries the real fabrics and the basic colours, and reads back ({got[0][-60:]})')
    check('Caro xanh lá (đã hết)' in got[2] and '(màu cơ bản)' in got[2] and 'chất vải: Gem chọn' in got[2],
          f'order line: real names, sold out marked; basic colours named, the cloth left to Gem ({got[2][:160]})')
    # real fabrics only: the material is known, no "chất vải" line
    only = await pg.evaluate("(() => { const P = window.GemPatch, d = P.blank('goi'); P.scatter(d, ['r2', 'r5', 'r6']); return P.describe(P.encode(d), 'vi'); })()")
    check('chất vải' not in only, f'real fabrics only: no "chất vải" line ({only[:100]})')
    await pg.goto(got[3])
    await pg.wait_for_timeout(3500)
    check(await pg.evaluate("document.querySelectorAll('.pt-board image[href*=\"vai-that\"]').length") > 0, 'a shared link opens with the fabric photos')
    check(not pg.errors, f'no script errors {pg.errors}')
    await pg.context.close()

    # the database has no fabrics (or is down): painted ones, as before
    db.fabrics = []
    pg = await open_table(browser, db, 393, 852)
    keys = await pg.evaluate("[...document.querySelectorAll('.pt-scrap')].map(b => b.dataset.scrap)")
    check(len(keys) == 8 and all(k.startswith('c0') for k in keys[:5]) and all(k.isdigit() for k in keys[5:]),
          f'no fabrics in the database: the basic colours + painted prints ({keys})')
    onp = await pg.evaluate("(() => { const e = document.querySelector('.pt-onpiece'); return e.hidden ? '' : e.textContent; })()")
    check(await pg.evaluate("document.querySelector('.pt-vtones').hidden") and 'đúng các tấm' not in onp,
          f'no colour chips then, and no word of "the very fabrics Gem has" ({onp[:90]})')
    check(not pg.errors, f'no script errors {pg.errors}')
    await pg.context.close()


def fabric_photo(path):
    """A wrinkled plain cloth: one colour, a fold of shadow across it."""
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.new('RGB', (1600, 1200), (190, 70, 90))
    d = ImageDraw.Draw(im)
    d.polygon([(0, 500), (1600, 300), (1600, 420), (0, 640)], fill=(110, 35, 50))
    im = im.filter(ImageFilter.GaussianBlur(30))
    im.save(path, quality=92)
    return str(path)


async def tui(browser, db):
    """Bàn thiết kế: the bags (shapes from Gem's own), the laptop sleeve, size + options, the design's price."""
    print('tui')
    db.fabrics = []          # painted fabrics: quick, no photos to wait for
    db.order_calls.clear()
    # the ready-made bags a design is ordered as: one-offs with a "Mẫu" to
    # pick, all sold out — a design is made to order, neither applies
    mau = {'label_vi': 'Mẫu', 'label_en': 'Design', 'choices': [{'key': 'a', 'vi': 'Mẫu A', 'en': 'A'}]}
    bags = [dict(product_rows()[0], id='pt-' + sku, sku=sku, category='vai-vun', name_vi=nm, name_en=nm, price=80000,
                 price_max=300000, in_stock=False, options=mau if sku != 'tui-laptop' else None, shelf=None, cutout=None)
            for sku, nm in (('tui-di-cho', 'Túi đi chợ'), ('tui-di-choi', 'Túi đi chơi'), ('tui-laptop', 'Túi đựng laptop'))]
    db.extra += bags
    price = "document.querySelector('.pt-actions .pt-price').textContent"
    num = lambda t: int(re.sub(r'\D', '', t) or 0)
    for name, w, h in (('mobile', 393, 852), ('desktop', 1440, 900)):
        pg = await open_table(browser, db, w, h, "localStorage.removeItem('gem-basket');")
        await js_click(pg, '.pt-tab[data-product="tuitote"]')
        await pg.wait_for_timeout(500)
        shapes = await pg.evaluate("[...document.querySelectorAll('.pt-shapes [data-shape]')].map(b => b.textContent)")
        # only the bags redrawn in pencil (Anna 20/10: tam giác, buộc vai off)
        check(shapes == ['Tote', 'Quai nơ', 'Khoá kéo'], f'{name}: "Túi" offers the three redrawn shapes ({shapes})')
        drawn = []
        for sid in ('tuitote', 'tuino', 'tuikhoa'):
            await js_click(pg, f'.pt-shapes [data-shape="{sid}"]')
            await pg.wait_for_timeout(250)
            drawn.append(await pg.evaluate(f"!!document.querySelector('.pt-board image[href*=\"mon-{sid}\"][href$=\"-mask.webp\"]')"))
        check(all(drawn) and not await pg.evaluate("!!document.querySelector('[data-tie]')"),
              f'{name}: each shape draws its own bag; no tie choices ({drawn})')
        await js_click(pg, '.pt-shapes [data-shape="tuitote"]')
        await js_click(pg, '.pt-layouts [data-layout="mot"]')
        await pg.wait_for_timeout(300)
        p0 = num(await pg.evaluate(price))
        check(p0 >= 160000, f'{name}: a price shows (base and fabrics) ({p0})')
        await js_click(pg, '[data-bagopt="q"]')
        await pg.wait_for_timeout(250)
        p1 = num(await pg.evaluate(price))
        check(p1 - p0 == 70000 and await pg.evaluate("!!document.querySelector('.pt-board pattern[id$=\"qd\"]')"),
              f'{name}: "Chần bông" adds 70.000đ and quilting shows ({p0} -> {p1})')
        check('Chần bông +70.000đ' in await pg.evaluate("document.querySelector('.pt-price-lines').textContent"), f'{name}: the breakdown names it')
        await js_click(pg, '[data-pocket="1"]')
        await js_click(pg, '[data-pocket="1"]')
        await pg.wait_for_timeout(250)
        check(num(await pg.evaluate(price)) - p1 == 40000 and '1 túi có sẵn + 2' in await pg.evaluate("document.querySelector('.pt-pockets').textContent"),
              f'{name}: two more inside pockets: +40.000đ (one stays free)')
        await js_click(pg, '[data-bagopt="z"]')
        await js_click(pg, '[data-bagopt="n"]')
        await pg.wait_for_timeout(250)
        check(await pg.evaluate("document.querySelectorAll('.pt-board [stroke-dasharray=\"1 1.4\"]').length") == 1, f'{name}: an added zip is drawn')
        await js_click(pg, '[data-psize="c"]')
        await pg.wait_for_timeout(250)
        check(await pg.evaluate("!document.querySelector('.pt-own-size').hidden"), f'{name}: "Cỡ riêng" asks for width and height')
        await pg.fill('[name="cw"]', '30')
        await pg.wait_for_timeout(250)
        lbl = await pg.evaluate(price)
        check(lbl.startswith('từ'), f'{name}: an own size: "từ …", Gem quotes ({lbl})')
        # laptop sleeve: with or without a strap, the zip comes with it
        await js_click(pg, '.pt-tab[data-product="laptop"]')
        await pg.wait_for_timeout(400)
        lap = await pg.evaluate("[...document.querySelectorAll('.pt-shapes [data-shape]')].map(b => b.textContent)")
        check(lap == ['Không quai', 'Có quai đeo'], f'{name}: "Túi laptop": with or without a strap ({lap})')
        check('Khoá kéo có sẵn' in await pg.evaluate("document.querySelector('.pt-bagopts').textContent")
              and not await pg.evaluate("!!document.querySelector('[data-bagopt=\"z\"]')"), f'{name}: the sleeve\'s zip is included, not sold')
        await js_click(pg, '.pt-shapes [data-shape="laptopq"]')
        await pg.wait_for_timeout(300)
        check(await pg.evaluate("!!document.querySelector('.pt-board image[href*=\"mon-laptopq-mask\"]')"), f'{name}: "Có quai đeo" draws the strap')
        sizes = await pg.evaluate("[...document.querySelectorAll('[data-psize]')].map(b => b.textContent)")
        check(len(sizes) == 4 and sizes[0].startswith('13 inch'), f'{name}: laptop sizes by inch + own size ({sizes})')
        # materials when picking by colour
        await js_click(pg, '[data-pt="own"]')
        await pg.wait_for_timeout(200)
        mats = await pg.evaluate("[...document.querySelectorAll('.pt-own-mats .pt-chip')].map(b => [b.textContent, b.getAttribute('aria-pressed')])")
        check(len(mats) == 10 and mats[0] == ['Để Gem chọn', 'true'], f'{name}: "Màu riêng": materials you are happy with, or Gem picks ({mats[:3]})')
        await js_click(pg, '.pt-own-mats [data-fabric="dui"]')
        await js_click(pg, '.pt-own-mats [data-fabric="bo"]')
        await pg.wait_for_timeout(200)
        on = await pg.evaluate("[...document.querySelectorAll('.pt-own-mats .is-on')].map(b => b.textContent)")
        check(on == ['Đũi / linen', 'Vải bò'], f'{name}: two materials ticked, "Gem chọn" off ({on})')
        if name == 'desktop':
            # into the basket and the order: the design rides with its code, priced from it
            await js_click(pg, '.pt-actions [data-pt="add"]')
            await pg.wait_for_timeout(1500)
            basket = await pg.evaluate("JSON.parse(localStorage.getItem('gem-basket') || '[]')")
            check(len(basket) == 1 and basket[0]['sku'] == 'tui-laptop' and '~laptopq~' in basket[0].get('spec', ''),
                  f'basket: the sleeve design as "tui-laptop" with its code ({basket})')
            want = await pg.evaluate("window.GemPatch.price(JSON.parse(localStorage.getItem('gem-basket'))[0].spec).total")
            await js_click(pg, '.gb-widget')
            await pg.wait_for_timeout(500)
            row = await pg.evaluate("document.querySelector('.gb-row-total').textContent")
            check(num(row) == want, f'basket line priced by the design ({row} = {want})')
            await js_click(pg, '.gb-go-form')
            await pg.wait_for_timeout(300)
            await pg.fill('.gb-form [name="name"]', 'Khách thử')
            await pg.fill('.gb-form [name="phone"]', '0900000000')
            await js_click(pg, '.gb-form [name="recv"][value="pickup"]')
            await js_click(pg, '.gb-form .gb-submit')
            await pg.wait_for_timeout(1200)
            items = db.order_calls[-1]['p_items'] if db.order_calls else []
            check(items and items[0].get('spec', '').startswith('2~laptopq~') and 'price' not in items[0],
                  f'create_order gets the code, never a price ({items})')
            check('laptopq' in (db.order_calls[-1].get('p_note') or '') if db.order_calls else False, 'the order note links the design')
        check(not pg.errors, f'{name}: no script errors {pg.errors}')
        await pg.context.close()

    # a bow in the basket: the line is a range, the total "từ" the lower end
    bow = '2~tuibuoc~mot~~~~~~~~~~t1'
    pg = await open_table(browser, db, 1440, 900, "localStorage.setItem('gem-basket', JSON.stringify([{sku: 'tui-di-choi', qty: 1, spec: '%s'}]));" % bow)
    lo, hi = await pg.evaluate("(p => [p.total, p.max])(window.GemPatch.price('%s'))" % bow)
    await js_click(pg, '.gb-widget')
    await pg.wait_for_timeout(500)
    row = await pg.evaluate("document.querySelector('.gb-row-total').textContent")
    tot = await pg.evaluate("document.querySelector('.gb-sum strong').textContent")
    fine = await pg.evaluate("[...document.querySelectorAll('.gb-fine')].map(p => p.textContent).join(' | ')")
    check(hi - lo == 30000 and [num(x) for x in row.split('–')] == [lo, hi] and tot.startswith('từ') and num(tot) == lo and 'cỡ nơ' in fine,
          f'basket: a bow design shows its range, the total is "từ" the lower end ({row}; {tot}; {fine})')
    check('thắt nơ +10–40k (tuỳ cỡ nơ, Gem tư vấn cỡ)' in await pg.evaluate("window.GemPatch.describe(window.GemPatch.parse('%s'))" % bow),
          'the order line says the bow is 10–40k by its size, Gem helps choose')
    check(not pg.errors, f'no script errors {pg.errors}')
    await pg.context.close()

    # the tie bag is off the table, but a link to one made before still opens
    # on it: drawn, its shape shown (on) beside the three, its ties to change
    pg = await page(browser, db, 393, 852, "localStorage.setItem('gem-studio-intro','1');localStorage.setItem('gem-studio-intro-touch','1')")
    await pg.goto(f'{BASE}/studio.html')
    await pg.wait_for_timeout(800)
    await pg.goto(await pg.evaluate("s => window.GemPatch.url(s, 'Linh')", bow))
    await pg.wait_for_timeout(3500)
    got = await pg.evaluate("""(() => ({ shapes: [...document.querySelectorAll('.pt-shapes [data-shape]')].map(b => b.dataset.shape + (b.classList.contains('is-on') ? '*' : '')),
        drawn: !!document.querySelector('.pt-board image[href*="mon-tuibuoc-no-mask"]'), ties: document.querySelectorAll('[data-tie]').length }))()""")
    check(got['shapes'] == ['tuitote', 'tuino', 'tuikhoa', 'tuibuoc*'] and got['drawn'] and got['ties'] == 4,
          f'an old tie-bag link still opens on it: drawn, its shape shown beside the three, its ties ({got})')
    check(not pg.errors, f'no script errors {pg.errors}')
    await pg.context.close()

    # the owner's numbers (settings) win over the starting ones
    db.pricing = {'fabric': 5000, 'products': {'tuitote': {'base': 200000, 'quilt': 90000}}}
    pg = await open_table(browser, db, 1440, 900)
    await js_click(pg, '.pt-tab[data-product="tuitote"]')
    await pg.wait_for_timeout(400)
    got = await pg.evaluate("[window.GemPatch.PRICING.products.tuitote.base, window.GemPatch.PRICING.products.tuitote.quilt, window.GemPatch.PRICING.products.tuitote.pocket]")
    check(got == [200000, 90000, 20000], f'settings "design_pricing" read: owner numbers + defaults kept ({got})')
    check(not pg.errors, f'no script errors {pg.errors}')
    await pg.context.close()
    db.pricing = None

    # admin: Sản phẩm → Giá thiết kế (owner)
    pg = await admin_page(browser, db, 1280, 900)
    await js_click(pg, '[data-tab="products"]')
    await pg.wait_for_timeout(800)
    await js_click(pg, '.ad-dp-open')
    await pg.wait_for_timeout(600)
    n = await pg.evaluate("document.querySelectorAll('.ad-dp').length")
    check(n == 14 and not await pg.evaluate("!!document.querySelector('.ad-dp[data-id=\"tuibuoc\"], .ad-dp[data-id=\"tuitamgiac\"]')"),
          f'admin: one price card per piece on the table; the bags taken off are not shown ({n})')
    emb = await pg.evaluate("""['daydeo', 'tuitote', 'laptop'].map(k => { const i = document.querySelector('[name="o.' + k + '.embroider"]');
        return i ? i.parentElement.textContent : null; })""")
    check(emb == ['Thêu chỉ giữa dây', 'Thêu chỉ giữa quai', None], f'admin: the stitch priced on the strap and a handled bag, named by piece ({emb})')
    await pg.fill('[name="o.tuitote.quilt"]', '80000')
    await js_click(pg, '.ad-dp-save')
    await pg.wait_for_timeout(800)
    saved = db.pricing_saved[-1] if db.pricing_saved else {}
    check(saved.get('key') == 'design_pricing' and saved['value']['products']['tuitote']['quilt'] == 80000
          and saved['value']['products']['goi']['layouts']['sao'] == 50000, 'admin saves the whole table, the change in it')
    prods = saved.get('value', {}).get('products', {})
    check(prods.get('tuibuoc', {}).get('ties') == [0, [10000, 40000], 30000, 20000] and prods.get('tuitamgiac', {}).get('base') == 100000,
          f'admin: the bags taken off keep their prices (old designs still priced) ({prods.get("tuibuoc", {}).get("ties")})')
    check(not pg.errors, f'admin: no script errors {pg.errors}')
    await pg.context.close()
    db.extra = [x for x in db.extra if x not in bags]


async def kho(browser, db):
    """admin.html → Kho vải: the cards, Còn / Hết, add with a framed photo, edit, delete; orders say where."""
    print('kho')
    db.fabrics = fabric_rows(); db.fab_log.clear(); db.files.clear()
    pg = await admin_page(browser, db, 412, 900)
    await js_click(pg, '[data-tab="fabrics"]')
    await pg.wait_for_timeout(800)
    n0, nid = len(db.fabrics), max(f['id'] for f in db.fabrics) + 1
    n = await pg.evaluate("document.querySelectorAll('.ad-fab').length")
    check(n == n0, f'all {n0} fabrics on cards ({n})')
    check('Chỗ để: Phòng' in await pg.evaluate("document.querySelector('.ad-fab .ad-fab-place').textContent"), 'each card says where it is kept')
    await js_click(pg, '[data-ff="xanh"]')
    xanh = len([f for f in db.fabrics if f['tone'] == 'xanh'])
    check(await pg.evaluate("document.querySelectorAll('.ad-fab').length") == xanh, f'the "Xanh lá" chip: {xanh} cards')
    await js_click(pg, '[data-ff="all"]')
    # Còn -> Hết
    await js_click(pg, '.ad-fab [data-fs="stock"]')
    await pg.wait_for_timeout(600)
    check(('patch', 1, {'in_stock': False}) in db.fab_log, 'Còn -> Hết saves in_stock false')
    check(await pg.evaluate("document.querySelector('.ad-fab[data-id=\"1\"]').classList.contains('is-out')") and
          await pg.evaluate("!!document.querySelector('[data-ff=\"out\"]')"), 'the card turns grey, an "Đang hết" chip appears')
    # a new fabric: no photo yet -> refused
    await js_click(pg, '.ad-new-fab')
    await pg.fill('[name="name_vi"]', 'Lụa đỏ thử')
    await js_click(pg, '.ad-fab-form [type="submit"]')
    await pg.wait_for_timeout(300)
    check('ảnh' in (await pg.evaluate("[...document.querySelectorAll('.ad-toast')].map(t => t.textContent).join('|')")),
          'saving a new fabric without a photo asks for one')
    await pg.set_input_files('[data-fab-photo]', fabric_photo(OUT / 'kho-photo.jpg'))
    await pg.wait_for_timeout(1500)
    check(await pg.evaluate("!document.querySelector('.ad-crop').hidden"), 'the photo comes up with a square to frame')
    box0 = await pg.evaluate("(() => { const r = document.querySelector('.ad-crop-box').getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; })()")
    check(abs(box0[2] - box0[3]) < 1.5, f'the frame is square ({box0})')
    await pg.mouse.move(box0[0] + box0[2] / 2, box0[1] + box0[3] / 2)
    await pg.mouse.down()
    await pg.mouse.move(box0[0] + box0[2] / 2 - 40, box0[1] + box0[3] / 2 - 30, steps=6)
    await pg.mouse.up()
    await pg.wait_for_timeout(600)
    box1 = await pg.evaluate("(() => { const r = document.querySelector('.ad-crop-box').getBoundingClientRect(); return [r.x, r.y]; })()")
    check(box1[0] < box0[0] - 20 and box1[1] < box0[1] - 10, f'dragging moves the frame ({box0[:2]} -> {box1})')
    # plain cloth: the fold is gone from the preview
    spread = await pg.evaluate("""(() => {
      const c = document.querySelector('.ad-fab-out canvas'), g = c.getContext('2d'), d = g.getImageData(0, 0, 320, 320).data;
      let lo = 255, hi = 0;
      for (let y = 20; y < 300; y += 10) { const i = (y * 320 + 160) * 4, L = 0.3 * d[i] + 0.59 * d[i + 1] + 0.11 * d[i + 2]; lo = Math.min(lo, L); hi = Math.max(hi, L); }
      return [lo, hi];
    })()""")
    check(spread[1] - spread[0] < 25, f'"Vải trơn": drawn again flat, the fold gone (light {spread})')
    await pg.select_option('[data-crop-mode]', 'none')
    await pg.wait_for_timeout(800)
    spread2 = await pg.evaluate("""(() => {
      const c = document.querySelector('.ad-fab-out canvas'), g = c.getContext('2d'), d = g.getImageData(0, 0, 320, 320).data;
      let lo = 255, hi = 0;
      for (let y = 20; y < 300; y += 10) { const i = (y * 320 + 160) * 4, L = 0.3 * d[i] + 0.59 * d[i + 1] + 0.11 * d[i + 2]; lo = Math.min(lo, L); hi = Math.max(hi, L); }
      return [lo, hi];
    })()""")
    check(spread2[1] - spread2[0] > spread[1] - spread[0] + 15, f'"Giữ nguyên" keeps the fold ({spread2})')
    await pg.select_option('[data-crop-mode]', 'plain')
    await pg.select_option('[name="tone"]', 'hong')
    await pg.fill('[name="material"]', 'Lụa')
    await pg.fill('[name="place"]', 'Kệ thử, tầng 2')
    await pg.screenshot(path=OUT / 'kho-new.png', full_page=True)
    await js_click(pg, '.ad-fab-form [type="submit"]')
    await pg.wait_for_timeout(2500)
    new = [x for x in db.fab_log if x[0] == 'new']
    row = new[-1][1] if new else {}
    check(row.get('name_vi') == 'Lụa đỏ thử' and row.get('tone') == 'hong' and '/gem-media/' in (row.get('img') or ''),
          f'new fabric saved with its uploaded photo ({row.get("img", "")[-40:]})')
    f = db.files.get((row.get('img') or '').split('/gem-media/')[-1])
    check(f and decode(f[1]).size == (320, 320) and f[0] == 'image/webp', f'the photo is a 320px WebP ({decode(f[1]).size if f else None}, {len(f[1]) // 1024 if f else 0} KB)')
    check(('place', {'fabric_id': nid, 'place': 'Kệ thử, tầng 2'}) in db.fab_log, 'its place goes to fabric_private')
    check(await pg.evaluate("document.querySelectorAll('.ad-fab').length") == n0 + 1, f'back on the cards: {n0 + 1} now')
    # edit: rename + move
    await js_click(pg, f'.ad-fab[data-id="{nid}"] [data-fs="edit"]')
    check(await pg.evaluate("document.querySelector('[name=\"name_vi\"]').value") == 'Lụa đỏ thử', 'the form opens filled in')
    await pg.fill('[name="name_vi"]', 'Lụa đỏ')
    places = len([x for x in db.fab_log if x[0] == 'place'])
    await js_click(pg, '.ad-fab-form [type="submit"]')
    await pg.wait_for_timeout(1000)
    pat = [x for x in db.fab_log if x[0] == 'patch' and x[1] == nid]
    check(pat and pat[-1][2].get('name_vi') == 'Lụa đỏ' and 'img' not in pat[-1][2], 'edit saves the name, keeps the photo')
    check(len([x for x in db.fab_log if x[0] == 'place']) == places, 'an unchanged place is not written again')
    # delete
    await js_click(pg, f'.ad-fab[data-id="{nid}"] [data-fs="edit"]')
    await js_click(pg, '.ad-fab-del')   # page() accepts the confirm
    await pg.wait_for_timeout(1000)
    check(('delete', nid) in db.fab_log and await pg.evaluate("document.querySelectorAll('.ad-fab').length") == n0, 'Xoá removes it')
    check(not pg.errors, f'no script errors {pg.errors}')
    await pg.context.close()

    # an order with a custom design: which fabrics, how many patches, where
    pg = await page(browser, db, 1440, 900)
    await pg.goto(f'{BASE}/studio.html')
    await pg.wait_for_timeout(800)
    link = await pg.evaluate("""() => window.GemPatch.loadReal().then(() => {
      const P = window.GemPatch, d = P.blank('goi');
      P.scatter(d, ['r2', 'r20', 'r63']);
      return [P.url(P.encode(d)), P.describe(d, 'vi')];
    })""")
    await pg.context.close()
    db.orders = [{'id': 'o1', 'code': 'GEM-1047', 'status': 'new', 'created_at': '2026-10-14T03:00:00Z', 'name': 'Khách thử',
                  'phone': '0900000000', 'address': '', 'payment_method': 'cod', 'payment_status': 'unpaid', 'subtotal': 300000,
                  'has_unpriced': False, 'note': 'Gói giúp mình nhé\nThiết kế riêng × 2 — ' + link[1] + '\n' + link[0],
                  'order_items': [{'name_vi': 'Gối Chắp Sắc', 'qty': 2, 'price': 150000, 'price_max': None, 'option_vi': None}]}]
    pg = await admin_page(browser, db, 412, 900)
    await js_click(pg, '[data-tab="orders"]')
    await pg.wait_for_timeout(1000)
    txt = await pg.evaluate("(document.querySelector('.ad-od-fab') || {}).innerText || ''")
    check('Vải cần lấy' in txt and 'Caro xanh lá' in txt and 'Phòng lớn, tủ trưng bày vàng' in txt and 'Phòng nhỏ' in txt,
          f'the order lists the fabrics and where they are ({txt[:120]!r})')
    counts = [int(x) for x in re.findall(r'· (\d+) mảnh', txt)]
    check(sum(counts) == 18, f'patches counted × 2 pieces (9 patches × 2 = {sum(counts)})')
    await pg.screenshot(path=OUT / 'kho-order.png', full_page=True)
    check(not pg.errors, f'no script errors {pg.errors}')
    await pg.context.close()
    db.orders = []; db.fabrics = []


async def guidance(browser, db):
    """Bàn thiết kế, 22/10: the welcome in three steps and "?", "Màu riêng" as a
    drawer (the basket stays under the piece), the table scrolling under a
    dragged scrap, the strap pieced across / along with a stitch down it
    (and a bag's handle; picked, not drawn), the Bloom flowers and the bow
    bag's handle traced off the drawings."""
    print('guidance')
    db.fabrics = fabric_rows()
    # 1. the first time: the welcome, once
    pg = await open_table(browser, db, 393, 852, "localStorage.removeItem('gem-guide');")
    check(await pg.evaluate("!document.querySelector('.pt-intro').hidden"), 'the first visit opens the welcome')
    steps = await pg.evaluate("[...document.querySelectorAll('.pt-in-step b')].map(b => b.textContent)")
    check(steps == ['1. Chọn món', '2. Đắp vải', '3. May xong'], f'three steps ({steps})')
    check(await pg.evaluate("document.querySelectorAll('.pt-in-step img').length") >= 3, 'each step has its picture')
    await pg.click('.pt-in-go')
    await pg.wait_for_timeout(200)
    check(await pg.evaluate("document.querySelector('.pt-intro').hidden && JSON.parse(localStorage.getItem('gem-guide')).seen.ban === 1"),
          '"Bắt đầu thiết kế" closes it, and it stays closed')
    await pg.click('.pt-help')
    await pg.wait_for_timeout(200)
    more = await pg.evaluate("[document.querySelector('.pt-in-more').open, [...document.querySelectorAll('.pt-hb dt')].map(d => d.textContent)]")
    check(more[0] and 'Lục rổ' in more[1] and 'Màu riêng' in more[1] and 'Kho vải' in more[1], f'"?" opens it again with what each button does ({more[1]})')
    await pg.mouse.click(10, 10)   # the backdrop
    await pg.wait_for_timeout(200)
    check(await pg.evaluate("document.querySelector('.pt-intro').hidden"), 'a tap beside it closes it')
    # 2. "Màu riêng": a drawer, the basket stays where it was
    top = "document.querySelector('.pt-basket').getBoundingClientRect().top"
    b0 = await pg.evaluate(top)
    await pg.click('.pt-sec-acts [data-pt="own"]')
    await pg.wait_for_timeout(300)
    st = await pg.evaluate("(() => { const o = document.querySelector('.pt-own'); return [!o.hidden, getComputedStyle(o).position, o.querySelectorAll('.pt-own-steps li').length]; })()")
    check(st == [True, 'fixed', 3], f'"Màu riêng" opens a drawer with three steps ({st})')
    b1 = await pg.evaluate(top)
    check(abs(b1 - b0) < 2, f'the basket does not move ({b0} -> {b1})')
    await pg.click('.pt-own [data-own-pick] >> nth=0')
    await pg.click('.pt-own-go')
    await pg.wait_for_timeout(500)
    tip = await pg.evaluate("(() => { const p = document.querySelector('.pt-basket-tip'); return [document.querySelector('.pt-own').hidden, p.hidden, p.textContent]; })()")
    check(tip[0] and not tip[1] and 'nhuộm' in tip[2], f'"Nhuộm vào rổ": the drawer goes, a line says what next ({tip})')
    await pg.click('.pt-scrap >> nth=0')
    await pg.click('.pt-board [data-i="0"]')
    await pg.wait_for_timeout(300)
    check(await pg.evaluate("document.querySelector('.pt-basket-tip').hidden"), 'the line goes once a scrap is laid')
    # 3. a scrap held at the top edge: the table scrolls up to the piece
    await pg.evaluate("document.querySelector('.st-sheet').scrollTop = 300")   # the piece half out of view
    await pg.wait_for_timeout(300)
    s0 = await pg.evaluate("document.querySelector('.st-sheet').scrollTop")
    sc = await pg.evaluate("(() => { const r = document.querySelector('.pt-scrap').getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; })()")
    await pg.mouse.move(sc[0], sc[1])
    await pg.mouse.down()
    await pg.mouse.move(sc[0], sc[1] - 30, steps=3)
    await pg.mouse.move(sc[0], 12, steps=6)
    await pg.wait_for_timeout(700)
    s1 = await pg.evaluate("document.querySelector('.st-sheet').scrollTop")
    await pg.mouse.up()
    check(s1 < s0 - 40, f'a scrap held at the top edge scrolls the table ({s0} -> {s1})')
    check(not pg.errors, f'no script errors {pg.errors}')
    await pg.context.close()

    pg = await open_table(browser, db, 1440, 900)
    async def at(x, y):
        # the patch on top at a point of the drawing (340 square)
        return await pg.evaluate("""([x, y]) => {
          const b = document.querySelector('.pt-board svg'); b.scrollIntoView({block: 'center'});
          const r = b.getBoundingClientRect(), e = document.elementFromPoint(r.x + x / 340 * r.width, r.y + y / 340 * r.height);
          const p = e && e.closest('[data-i]'); return p ? +p.dataset.i : null; }""", [x, y])
    # 4. the strap: across / along, one strap
    await js_click(pg, '.pt-tab[data-product="daydeo"]')
    await pg.wait_for_timeout(300)
    lays = await pg.evaluate("[...document.querySelectorAll('.pt-layouts [data-layout]')].map(b => b.dataset.layout)")
    check(lays == ['mot', 'ngang', 'tuve'], f'the strap: one fabric, across, drawn ({lays})')
    await js_click(pg, '.pt-layouts [data-layout="ngang"]')
    await pg.wait_for_timeout(300)
    got = [await at(170, 60), await at(170, 200)]
    check(got == [0, 1], f'"Ghép ngang": top half and bottom half ({got})')
    # "Ghép dọc" is gone (Anna 25/10): an old code of it opens pieced across
    lays = await pg.evaluate("[...document.querySelectorAll('.pt-layouts [data-layout]')].map(b => b.dataset.layout)")
    old = await pg.evaluate("(() => { const d = GemPatch.parse('2~daydeo~doc~~~~~~~~AB'); return d && [d.layout, d.fab]; })()")
    check('doc' not in lays and 'ngang' in lays and old == ['ngang', 'AB'], f'the strap: "Ghép ngang" only; an old "ghép dọc" code opens across ({lays}, {old})')
    check(await pg.evaluate("document.querySelectorAll('.pt-board image[href*=\"mon-daydeo-mask\"]').length") == 1, 'one strap, not two')
    # an old two-sided code: its two fabrics piece the one side, across
    old = await pg.evaluate("(() => { const d = GemPatch.parse('2~daydeo~hai~~~~~~~~AB'); return d && [d.layout, d.fab]; })()")
    check(old == ['ngang', 'AB'], f'an old "hai mặt" code opens as "ghép ngang", both fabrics kept ({old})')
    # the stitch down the middle
    await js_click(pg, '[data-emb]')
    await pg.wait_for_timeout(300)
    n0 = await pg.evaluate("[document.querySelectorAll('[data-stitch]').length, document.querySelectorAll('[data-thread]').length, document.querySelectorAll('[data-stitch] .pt-stitch path').length >= 9, document.querySelectorAll('.pt-board .pt-stitch').length]")
    check(n0 == [9, 7, True, 0], f'"Thêu chỉ giữa dây": the nine stitches of the Janome (each its icon), seven threads, nothing drawn on the strap ({n0})')
    await js_click(pg, '[data-stitch="5"]')
    await js_click(pg, '[data-thread="2"]')
    await pg.wait_for_timeout(300)
    rt = await pg.evaluate("(() => { const d = GemPatch.parse('2~daydeo~ngang~~~~~~~~AB~~e52'); return d && [d.ext.e, d.ext.ec, GemPatch.encode(d).split('~').pop()]; })()")
    check(rt == [5, 2, 'e52'], f'the stitch travels in the design code ({rt})')
    check(await pg.evaluate("GemPatch.parse('2~goi~mot~~~~~~~~A~~e52') === null"), 'a cushion takes no stitch')
    lines = await pg.evaluate("document.querySelector('.pt-price-lines').textContent")
    check('Thêu chỉ giữa dây' in lines, f'the stitch is in the price ({lines})')
    order = await pg.evaluate("GemPatch.describe('2~daydeo~ngang~~~~~~~~AB~~e52', 'vi')")
    check('thêu chỉ giữa dây: hình thoi, chỉ đỏ gạch' in order, f'the order says which stitch, which thread ({order})')
    # a bag's handle takes it too (not drawn); the sleeve without a handle does not
    await js_click(pg, '.pt-tab[data-product="tuitote"]')
    await js_click(pg, '.pt-shapes [data-shape="tuitote"]')
    await pg.wait_for_timeout(300)
    await js_click(pg, '[data-emb]')
    await pg.wait_for_timeout(300)
    bag = await pg.evaluate("""[document.querySelector('[data-emb]').textContent, document.querySelectorAll('[data-stitch]').length,
        document.querySelectorAll('.pt-board .pt-stitch').length, document.querySelector('.pt-price-lines').textContent]""")
    check(bag[0].startswith('Thêu chỉ giữa quai') and bag[1] == 9 and bag[2] == 0 and 'Thêu chỉ giữa quai' in bag[3],
          f'the tote: "Thêu chỉ giữa quai", priced, not drawn ({bag[0]}, {bag[1]}, {bag[2]})')
    hands = await pg.evaluate("['tuino', 'tuikhoa', 'laptopq', 'laptop'].map(k => !!GemPatch.parse('2~' + k + '~mot~~~~~~~~A~~e11'))")
    check(hands == [True, True, True, False], f'every bag with a handle takes a stitch, the laptop sleeve without one does not ({hands})')
    check(not pg.errors, f'no script errors {pg.errors}')
    # 5. Bloom: each flower to its own lines (the cord no longer shows in them)
    await js_click(pg, '.pt-tab[data-product="bloom"]')
    await js_click(pg, '.pt-layouts [data-layout="hoa3"]')
    await pg.wait_for_timeout(300)
    got = [await at(165, 100), await at(170, 300), await at(200, 219), await at(140, 231)]
    check(got == [0, 1, 2, 3], f'Bloom: the cord, the middle, right and left flowers each where drawn ({got})')
    # one and two flowers: drawings of their own (no flower hidden over the stems)
    for lay, img, pts, want in (('hoa1', 'mon-bloom1-', [(168, 150), (175, 300)], [0, 1]),
                                ('hoa2', 'mon-bloom2-', [(143, 170), (168, 160), (140, 300), (215, 230)], [0, 0, 1, 2])):
        await js_click(pg, f'.pt-layouts [data-layout="{lay}"]')
        await pg.wait_for_timeout(300)
        got = [await at(x, y) for x, y in pts]
        n = await pg.evaluate(f"document.querySelectorAll('.pt-board image[href*=\"{img}\"]').length")
        check(got == want and n >= 2, f'Bloom "{lay}": its own drawing ({n} layers), the cord and each flower where drawn ({got})')
    names = await pg.evaluate("document.querySelector('.pt-onpiece').textContent")
    check('Bông trái' in names and 'Bông phải' in names, f'two flowers named left and right ({names[:90]})')
    # 6. the bow bag: its handle down to the opening, the body below
    await js_click(pg, '.pt-tab[data-product="tuitote"]')
    await js_click(pg, '.pt-shapes [data-shape="tuino"]')
    await js_click(pg, '.pt-layouts [data-layout="mot"]')
    await pg.wait_for_timeout(300)
    got = [await at(105, 125), await at(236, 125), await at(170, 260)]
    check(got[0] == got[1] and got[0] not in (None, 0) and got[2] == 0, f'the bow bag: both straps in the handle\'s fabric, the body its own ({got})')
    # 7. the origami: a base and six petals, each a piece of its own; no cut lines
    await js_click(pg, '.pt-tab[data-product="origami"]')
    await pg.wait_for_timeout(300)
    lays = await pg.evaluate("[...document.querySelectorAll('.pt-layouts [data-layout]')].map(b => b.dataset.layout)")
    check(lays == ['mot', 'canh', 'xen', 'moi', 'tuve'], f'the origami: one fabric, petals apart, alternating, each its own, drawn — no cut lines ({lays})')
    petals = [(155, 145), (223, 141), (265, 196), (234, 259), (156, 262), (119, 204)]
    for lay, want in (('moi', [1, 2, 3, 4, 5, 6]), ('xen', [1, 2, 1, 2, 1, 2]), ('canh', [1] * 6)):
        await js_click(pg, f'.pt-layouts [data-layout="{lay}"]')
        await pg.wait_for_timeout(300)
        got = [await at(x, y) for x, y in petals] + [await at(185, 100)]
        check(got == want + [0], f'origami "{lay}": the petals {want}, the base 0 ({got})')
    names = await pg.evaluate("document.querySelector('.pt-onpiece').textContent")
    check('Nền túi' in names and 'Cánh' in names, f'the fabrics on it named by part ({names[:80]})')
    old = await pg.evaluate("[GemPatch.parse('2~origami~hai~~~~~~~~AB'), GemPatch.parse('2~origami~net~~~~~~~~A')].map(d => d && [d.layout, d.fab])")
    check(old == [['canh', 'AB'], ['mot', 'A']], f'old origami codes: two sectors become base + petals, cut lines one fabric ({old})')
    check(not pg.errors, f'no script errors {pg.errors}')
    await pg.context.close()


async def mau(browser, db):
    """25/10 (Anna: the moods didn't fit the fabric Gem has): 27 basic colours
    in Kho vải (the cloth chosen with Gem), moods of 5 basic colours + 3 real
    prints (a sold-out one: the nearest in stock), "Tâm trạng ngẫu nhiên"
    bringing more palettes one at a time, a "Màu cơ bản" chip on the basket."""
    print('mau')
    db.fabrics = fabric_rows()
    pg = await page(browser, db, 1440, 900)
    await pg.goto(f'{BASE}/studio.html')
    await pg.wait_for_timeout(1200)
    got = await pg.evaluate("""() => window.GemPatch.loadReal().then(() => {
      const P = window.GemPatch;
      return [P.BASIC.length, P.BASIC_GROUPS.length, P.MOODS.length, P.MOOD_POOL.length,
        P.MOODS.concat(P.MOOD_POOL).map(m => [m.id, P.moodKeys(m).join(' '), m.prints.map(x => 'r' + x[0]).join(' ')]),
        P.keyName('c0e3232c', 'vi'), P.keyName('c0123456', 'vi'), P.keyName('c0e3232c', 'en')];
    })""")
    check(got[:4] == [27, 6, 5, 5], f'27 basic colours in 6 groups, 5 moods + 5 more for "ngẫu nhiên" ({got[:4]})')
    for mid, keys, prints in got[4]:
        k = keys.split()
        check(len(k) == 8 and all(re.fullmatch(r'c0[0-9a-f]{6}', x) for x in k[:5]) and k[5:] == prints.split(),
              f'mood {mid}: five basic colours + its three prints ({keys})')
    check(got[5:] == ['Đỏ tươi (màu cơ bản)', 'Trơn màu riêng #123456', 'Bright red (basic colour)'],
          f'a basic colour goes by its name, an own colour as before ({got[5:]})')
    # a print sold out: the nearest one in stock (same family, same kind)
    sub = await pg.evaluate("""() => window.GemDB.fabrics().then(rows => {
      const P = window.GemPatch;
      rows.forEach(r => { if (r.id === 48) r.in_stock = false; });
      P.setReal(rows);
      const k = P.moodKeys(P.moodById('hanoi')), f = P.realOf(k[5]);
      const out = [k.length, k.indexOf('r48'), f && f.tone, f && f.kind];
      rows.forEach(r => { if (r.id === 48) r.in_stock = true; });
      P.setReal(rows);
      return out;
    })""")
    check(sub[0] == 8 and sub[1] < 0 and sub[2:] == ['nau', 'hoato'], f'a mood\'s print sold out: another brown big floral in its place ({sub})')
    # the dyed plain sheet keeps the colour bright (Anna: "thêm màu tươi")
    dye = await pg.evaluate("""() => new Promise(done => {
      const P = window.GemPatch, hexes = ['e3232c', 'f7821f', '27b4b6', '242223', 'f7f6f1'];
      hexes.forEach(h => P.customSrc(0, h));
      setTimeout(() => Promise.all(hexes.map(h => new Promise(ok => {
        const im = new Image();
        im.onload = () => {
          const c = document.createElement('canvas'); c.width = im.naturalWidth; c.height = im.naturalHeight;
          const g = c.getContext('2d'); g.drawImage(im, 0, 0);
          const px = g.getImageData(0, 0, c.width, c.height).data; let r = 0, gg = 0, b = 0, n = 0;
          for (let i = 0; i < px.length; i += 16) { r += px[i]; gg += px[i + 1]; b += px[i + 2]; n++; }
          const t = [0, 2, 4].map(j => parseInt(h.slice(j, j + 2), 16));
          ok([h, Math.round(Math.hypot(r / n - t[0], gg / n - t[1], b / n - t[2]))]);
        };
        im.onerror = () => ok([h, 999]);
        im.src = P.customSrc(0, h);
      }))).then(done), 2500);
    })""")
    check(all(d < 30 for h, d in dye), f'a basic colour dyed on the plain sheet stays that colour (distance per colour: {dye})')
    await pg.context.close()

    for name, w, h in (('mobile', 393, 852), ('desktop', 1440, 900)):
        pg = await open_table(browser, db, w, h)
        # "Tâm trạng ngẫu nhiên": five taps, the five palettes of the pool,
        # each with its own basket; the layout stays as picked
        await js_click(pg, '.pt-layouts [data-layout="chong"]')
        await pg.wait_for_timeout(200)
        seen = []
        for i in range(5):
            await js_click(pg, '[data-mood="mix"]')
            await pg.wait_for_timeout(250)
            seen.append(await pg.evaluate("""(() => { const b = document.querySelector('[data-mood="mix"]');
                const sc = [...document.querySelectorAll('.pt-scrap')].map(x => x.dataset.scrap).join(' ');
                const lay = document.querySelector('.pt-layouts .is-on'), tiles = b.querySelectorAll('.pt-mood-mix i').length;
                return [b.textContent, b.classList.contains('is-on'), lay && lay.dataset.layout, sc, tiles]; })()"""))
        names = [x[0] for x in seen]
        pool = await pg.evaluate("GemPatch.MOOD_POOL.map(m => ['Ngẫu nhiên: ' + m.vi, GemPatch.moodKeys(m).join(' ')])")
        check(sorted(names) == sorted(p[0] for p in pool), f'{name}: five taps, the five palettes of the pool ({names})')
        check(all(x[1] and x[2] == 'chong' and x[4] == 4 for x in seen), f'{name}: the chip is on, four fabrics in its circle, the layout kept ({[x[1:3] + [x[4]] for x in seen]})')
        want = dict(pool)
        check(all(x[3] == want[x[0]] for x in seen), f'{name}: the basket is the palette picked')
        t2 = await pg.evaluate("""(() => { const P = window.GemPatch, d = P.blank('goi'); P.applyMood(d, P.moodById('demnhung'));
            return [P.title(d, 'vi'), P.url(P.encode(d), '', 'demnhung').split('&m=')[1]]; })()""")
        check(t2 == ['Đêm nhung', 'demnhung'], f'{name}: a pool palette names the card and travels in the share link ({t2})')
        # the basket's own "Màu cơ bản" chip: only basic colours, "Lục rổ" walks through all 27
        await js_click(pg, '[data-vtone="basic"]')
        got = set(await pg.evaluate("[...document.querySelectorAll('.pt-scrap')].map(b => b.dataset.scrap)"))
        first = len(got)
        for _ in range(3):
            await js_click(pg, '[data-pt="rummage"]')
            got |= set(await pg.evaluate("[...document.querySelectorAll('.pt-scrap')].map(b => b.dataset.scrap)"))
        check(first == 8 and len(got) == 27 and all(k.startswith('c0') for k in got), f'{name}: "Màu cơ bản" over the basket: all 27 in four rummages ({first}, {len(got)})')
        # Màu riêng: the 27 as starting points, by name
        dots = await pg.evaluate("[...document.querySelectorAll('.pt-own-dot')].map(b => b.getAttribute('aria-label'))")
        check(len(dots) == 27 and dots[5] == 'Đỏ tươi', f'{name}: Màu riêng offers the 27 basic colours by name ({len(dots)}, {dots[5:6]})')
        # Kho vải: the "Màu cơ bản" chip, six groups; two colours + one real fabric → Ghép thử
        await js_click(pg, '[data-pt="kho"]')
        await pg.wait_for_timeout(500)
        chips = await pg.evaluate("[...document.querySelectorAll('.kho .pt-vtone')].map(b => b.textContent)")
        check(chips[1] == 'Màu cơ bản 27', f'{name}: Kho vải has "Màu cơ bản 27" next to "Tất cả" ({chips[:2]})')
        await js_click(pg, '[data-kho="clear"]')
        await js_click(pg, '[data-ktone="basic"]')
        grid = await pg.evaluate("[document.querySelectorAll('.kho-grp').length, document.querySelectorAll('.kho-c').length, document.querySelector('.kho-gp').textContent]")
        check(grid[:2] == [6, 27] and 'Gem tư vấn' in grid[2], f'{name}: six groups, 27 colours, the cloth chosen with Gem ({grid})')
        await js_click(pg, '[data-kho-f="c0e3232c"]')
        await js_click(pg, '[data-kho-f="c02a6fd0"]')
        await pg.screenshot(path=OUT / f'mau-kho-{name}.png')
        await js_click(pg, '[data-ktone=""]')
        real = await pg.evaluate("document.querySelector('.kho-f').dataset.khoF")
        await js_click(pg, f'[data-kho-f="{real}"]')
        bar = await pg.evaluate("[document.querySelector('.kho-n').textContent, document.querySelectorAll('.kho-picked i').length, document.querySelectorAll('.kho-picked img').length]")
        check(bar == ['Đã chọn 3/8', 2, 1], f'{name}: two colours + one fabric picked, all three in the bar ({bar})')
        await js_click(pg, '[data-kho="go"]')
        await pg.wait_for_timeout(800)
        basket = await pg.evaluate("[...document.querySelectorAll('.pt-scrap')].map(b => b.dataset.scrap)")
        check(basket == ['c0e3232c', 'c02a6fd0', real], f'{name}: "Ghép thử": the basket is the three picked ({basket})')
        onp = await pg.evaluate("document.querySelector('.pt-onpiece').textContent")
        # (the pinwheel has few patches: not every pick needs to be on it)
        check(re.search(r'(Đỏ tươi|Xanh coban) \(màu cơ bản\)', onp) and 'chọn chất vải cùng bạn' in onp,
              f'{name}: "Vải trên món" names the colours, the cloth chosen with Gem ({onp[:160]})')
        await pg.screenshot(path=OUT / f'mau-ban-{name}.png')
        check(not pg.errors, f'{name}: no script errors {pg.errors}')
        await pg.context.close()


# the fabrics on the board now, as keys (r<id>, c<kind><hex>, painted number)
ON_PIECE = r"""(() => [...new Set([...document.querySelectorAll('.pt-board [data-i]')].map(p => {
  const f = p.getAttribute('fill') || '';
  const m = f.match(/-(r\d+)(p\d+)?\)$/) || f.match(/-(c\d[0-9a-f]{6})(o\d+)?\)$/) || f.match(/-f(\d+)(o\d+)?\)$/);
  return m ? m[1] : f; }))])()"""


async def phoi(browser, db):
    """25/10 (Anna: a mood laid all eight of its fabrics on a cushion, "xấu
    cái gối"): a suggestion is two or three fabrics — a plain base, one
    print, maybe a second plain — in a pattern; the basket keeps all eight,
    more fabrics are the customer's to add."""
    print('phoi')
    db.fabrics = fabric_rows()
    pg = await page(browser, db, 1440, 900)
    await pg.goto(f'{BASE}/studio.html')
    await pg.wait_for_timeout(1200)
    got = await pg.evaluate("""() => window.GemPatch.loadReal().then(() => {
      const P = window.GemPatch, bad = [], seen = {};
      const kind = k => typeof k === 'number' ? P.fabric(k).kind : /^r/.test(k) ? (P.realOf(k) || {}).kind : 'tron';
      const pieces = Object.keys(P.PRODUCTS);
      P.MOODS.concat(P.MOOD_POOL).forEach(m => pieces.forEach(pr => P.PRODUCTS[pr].layouts.forEach(L => {
        if (L === 'tuve' || L === 'net') return;
        for (let t = 0; t < 6; t++) {
          const d = P.blank(pr); d.layout = L; P.suggest(d, m);
          const keys = [...new Set(d.fab.split('').map((c, i) => P.keyAt(d, i)))];
          const prints = keys.filter(k => kind(k) !== 'tron');
          seen[keys.length] = (seen[keys.length] || 0) + 1;
          if (keys.length > 3 || prints.length > 1 || (P.moodOf(d) || {}).id !== m.id || d.fab.length !== P.slots(d))
            bad.push([m.id, pr, L, d.fab, keys.join(' ')]);
        }
      })));
      // the patterns
      const pl = (pr, L, v, three) => { const d = P.blank(pr); d.layout = L; return P.plan(d, v, three).join(''); };
      return [bad.slice(0, 6), bad.length, seen, pl('goi', 'vuong', 0, false), pl('goi', 'vuong', 0, true), pl('goi', 'vuong', 2, true),
        pl('goi', 'vuong', 2, false), pl('goi', 'vuong', 1, false), pl('goi', 'sao', 0, true), pl('goi', 'cabin', 0, false)[0],
        pl('tuitote', 'doc', 0, true), pl('origami', 'moi', 0, false), pl('bloom', 'hoa3', 0, false)];
    })""")
    check(got[1] == 0 and not got[0], f'every mood on every piece and layout: at most three fabrics, one print, the mood kept ({got[1]} bad: {got[0]}; fabrics per suggestion {got[2]})')
    check(set(got[2]) <= {'1', '2', '3'} and got[2].get('2', 0) and got[2].get('3', 0), f'two or three fabrics, both happen ({got[2]})')
    check(got[3:7] == ['010101010', '010121010', '101020101', '010101010'],
          f'cushion squares: a checkerboard, its middle the second plain; the print on the corners round a plain cross (a checkerboard in two) ({got[3:7]})')
    check(got[7] == '000111000' and got[8] == '012' and got[9] == '2', f'stripes; star: background, points, middle; log cabin: the middle its own ({got[7:10]})')
    check(got[10] == '01210' + got[10][5:] and got[11] == '0' + '121212' and got[12][0] == '0', f'the tote in strips, the origami petals turning on its base, the charm\'s cord the base ({got[10:]})')
    await pg.context.close()

    for name, w, h in (('mobile', 393, 852), ('desktop', 1440, 900)):
        pg = await open_table(browser, db, w, h)
        start = await pg.evaluate(ON_PIECE)
        check(1 <= len(start) <= 3, f'{name}: a fresh piece starts in two or three fabrics ({start})')
        await js_click(pg, '.pt-layouts [data-layout="vuong"]')
        await js_click(pg, '[data-mood="dong"]')
        await pg.wait_for_timeout(300)
        on = await pg.evaluate(ON_PIECE)
        basket = await pg.evaluate("[...document.querySelectorAll('.pt-scrap')].map(b => b.dataset.scrap)")
        mood = await pg.evaluate("GemPatch.moodKeys(GemPatch.moodById('dong'))")
        check(2 <= len(on) <= 3 and set(on) <= set(mood) and basket == mood,
              f'{name}: "Đồng xanh": two or three of its fabrics on the cushion, all eight in the basket ({on}; {len(basket)})')
        await pg.screenshot(path=OUT / f'phoi-dong-{name}.png')
        fabs, chips = set(), []
        for _ in range(4):
            await js_click(pg, '[data-pt="shuffle"]')
            await pg.wait_for_timeout(250)
            o = await pg.evaluate(ON_PIECE)
            fabs.add(' '.join(sorted(o)))
            chips.append(await pg.evaluate("(document.querySelector('.pt-mood.is-on') || {dataset: {}}).dataset.mood"))
            check(len(o) <= 3 and set(o) <= set(mood), f'{name}: "Xáo mảnh": another pairing of the same set ({o})')
        check(chips == ['dong'] * 4 and len(fabs) >= 2, f'{name}: "Xáo mảnh" stays in the mood and pairs differently ({chips}, {len(fabs)} pairings)')
        # another piece: the same fabrics, in its own pattern
        was = set(await pg.evaluate(ON_PIECE))
        await js_click(pg, '.pt-tab[data-product="lotcoc"]')
        await pg.wait_for_timeout(300)
        now = set(await pg.evaluate(ON_PIECE))
        check(now and now <= was, f'{name}: on another piece the same fabrics ({sorted(was)} -> {sorted(now)})')
        await js_click(pg, '.pt-tab[data-product="goi"]')
        await js_click(pg, '[data-pt="random"]')
        await pg.wait_for_timeout(300)
        o = await pg.evaluate(ON_PIECE)
        check(1 <= len(o) <= 3, f'{name}: "Ngẫu nhiên": two or three fabrics ({o})')
        # fabrics the customer chose in Kho vải: all of them go on
        await js_click(pg, '.pt-layouts [data-layout="vuong"]')
        await js_click(pg, '[data-pt="kho"]')
        await pg.wait_for_timeout(500)
        await js_click(pg, '[data-kho="clear"]')
        picks = await pg.evaluate("[...document.querySelectorAll('.kho-f')].slice(0, 5).map(b => b.dataset.khoF)")
        for k in picks:
            await js_click(pg, f'[data-kho-f="{k}"]')
        await js_click(pg, '[data-kho="go"]')
        await pg.wait_for_timeout(800)
        o = await pg.evaluate(ON_PIECE)
        check(sorted(o) == sorted(picks), f'{name}: five fabrics picked in Kho vải: all five on the cushion ({o})')
        await js_click(pg, '[data-pt="shuffle"]')
        await pg.wait_for_timeout(250)
        o2 = await pg.evaluate(ON_PIECE)
        check(sorted(o2) == sorted(picks), f'{name}: "Xáo mảnh" moves them about, keeps all five ({o2})')
        check(not pg.errors, f'{name}: no script errors {pg.errors}')
        await pg.context.close()


# products.wear of the five pieces of the first round (20261025_thu_do.sql)
WEAR_DB = {'denim': {'slot': 'bag', 'h': 0.2, 'dy': -0.02, 'ax': 0.44, 'ay': 0, 'img': 'images/studio/wear/denim.webp'},
           'oxford': {'slot': 'bag', 'h': 0.18, 'dy': -0.02, 'ax': 0.42, 'ay': 0, 'img': 'images/studio/wear/oxford.webp'},
           'daydeo': {'slot': 'wrist', 'h': 0.13, 'dy': -0.05, 'ax': 0.22, 'ay': 0, 'img': 'images/studio/wear/daydeo.webp'},
           'bloom': {'slot': 'charm', 'h': 0.1, 'dy': 0, 'ax': 0.2, 'ay': 0.04, 'img': 'images/studio/wear/bloom.webp'},
           'scrunchie': {'slot': 'hair', 'h': 0.075, 'dy': 0, 'ax': 0.55, 'ay': 0.5, 'img': 'images/studio/wear/scrunchie.webp'}}


async def thudo(browser, db):
    """25/10 (Anna: more accessories / bags to try on): Góc thử đồ reads what
    can be tried from the database (products.wear); the picture is the
    character picked at the door wearing it; a product with Mẫu is tried in
    each of them (its own cut-out); a piece sewn from one's own design is
    tried once it was bought; admin.html sets how a piece is worn."""
    print('thudo')
    bucket = 'https://dxdovvqsfjeizsoprrfn.supabase.co/storage/v1/object/public/gem-media/'
    jeans = bucket + '1-tui-jeans-cut.webp'
    db.wear = dict(WEAR_DB)
    choi = db.extra = [dict(product_rows()[0], id='p-choi', sku='tui-di-choi', name_vi='Túi đi chơi', name_en='Day bag', shelf=None,
                     sort_order=5, cutout='images/studio/wear/denim.webp', wear={'slot': 'bag', 'h': 0.28, 'ax': 0.45, 'ay': 0},
                     options={'label_vi': 'Mẫu', 'label_en': 'Design', 'choices': [
                         {'key': 'jeans-xanh', 'vi': 'Jeans xanh', 'en': 'Blue jeans', 'cut': jeans},
                         {'key': 'caro', 'vi': 'Caro xanh', 'en': 'Green check', 'cut': 'images/studio/wear/oxford.webp'},
                         {'key': 'het', 'vi': 'Đã bán', 'out': True, 'cut': 'images/studio/wear/tui-di-choi-do-den.webp'},
                         {'key': 'moi', 'vi': 'Mẫu mới'}]})]
    patch = (ROOT / 'images/studio/wear/denim.webp').read_bytes()
    seen = "localStorage.setItem('gem-studio-intro','1');localStorage.setItem('gem-studio-intro-touch','1');"

    async def fitting(pg):
        await pg.evaluate("(() => { const b = [...document.querySelectorAll('.st-nav button, .st-bar button, button')].find(x => x.textContent.trim() === 'Thử đồ'); b && b.click(); })()")
        for _ in range(24):
            if await pg.evaluate("!!document.querySelector('.fit')"):
                break
            await pg.evaluate("(() => { const e = [...document.querySelectorAll('button, [role=button], span')].find(x => x.textContent.trim().startsWith('Góc thử đồ') && x.offsetParent); e && e.click(); })()")
            await pg.wait_for_timeout(500)
        await pg.wait_for_timeout(600)

    # a design of one's own, bought on this browser (and one only saved)
    pg = await page(browser, db, 800, 800)
    await pg.goto(f'{BASE}/studio.html')
    await pg.wait_for_timeout(1200)
    specs = await pg.evaluate("""(() => { const P = window.GemPatch, a = P.blank('tuitote'), b = P.blank('goi');
        P.applyMood(a, P.MOODS[3]); P.applyMood(b, P.MOODS[1]); return [P.encode(a), P.encode(b)]; })()""")
    await pg.context.close()
    tu = json.dumps({'designs': [{'spec': specs[0], 'at': 1}], 'owned': [{'sku': 'tui-di-cho', 'spec': specs[0], 'code': 'GEM1234', 'at': 1}]})
    tu_saved = json.dumps({'designs': [{'spec': specs[0], 'at': 1}], 'owned': []})

    for name, w, h in (('mobile', 393, 852), ('desktop', 1440, 900)):
        init = (f"sessionStorage.setItem('gem-scene','in');localStorage.setItem('gem-char','p2');{seen}{GUIDE_OFF}"
                f"localStorage.setItem('gem-tu',{json.dumps(tu)});"
                "sessionStorage.setItem('gem-mac', JSON.stringify(['tuibut']));")
        pg = await page(browser, db, w, h, init)
        await pg.route(jeans, lambda r: r.fulfill(status=200, content_type='image/webp', body=patch))
        await pg.goto(f'{BASE}/studio.html')
        await pg.wait_for_timeout(2500)
        await fitting(pg)
        ids = await pg.evaluate("[...document.querySelectorAll('.fit-pick')].map(b => b.dataset.try)")
        check(ids[:2] == ['origami', 'tui-di-choi/jeans-xanh'] or 'tui-di-choi/jeans-xanh' in ids, f'{name}: a bag with Mẫu is offered, in its first mẫu with a cut-out ({ids})')
        want = sorted(['oxford', 'denim', 'bloom', 'daydeo', 'scrunchie', 'tui-di-choi/jeans-xanh', 'd:' + specs[0]])
        check(sorted(ids) == want, f'{name}: what the database offers + the bag designed and bought; nothing without "wear" ({ids})')
        check(await pg.evaluate("!!document.querySelector('.fit-list-h')"), f'{name}: "Món bạn tự thiết kế" heads the own designs')
        fr = await pg.evaluate("[...document.querySelectorAll('.fit-fr img')].map(i => i.getAttribute('src'))")
        check(fr and fr[0] == 'images/studio/char/p2-front.webp', f'{name}: the picture is the character picked at the door ({fr[:1]})')
        # the scrunchie keeps its close-up (a hair tie on a character facing
        # us reads as a hair flower); the next piece: the character again
        vis = "[document.querySelector('.fit-fr').hidden, document.querySelector('.fit-mac').hidden, document.querySelector('.fit-mac').getAttribute('src')]"
        await js_click(pg, '.fit-pick[data-try="scrunchie"]')
        await pg.wait_for_timeout(300)
        sc = await pg.evaluate(vis)
        await pg.screenshot(path=OUT / f'thudo-{name}-buoctoc.png')
        await js_click(pg, '.fit-pick[data-try="oxford"]')
        await pg.wait_for_timeout(300)
        ox = await pg.evaluate(vis)
        check(sc == [True, False, 'images/studio/wear/scrunchie-mac.webp'] and ox[:2] == [False, True],
              f'{name}: Dây buộc tóc shows its close-up as before; Oxford, the character ({sc}, {ox[:2]})')
        # the wrist strap and the charm too: their drawings, as before
        mac = []
        for sku in ('daydeo', 'bloom'):
            await js_click(pg, f'.fit-pick[data-try="{sku}"]')
            await pg.wait_for_timeout(200)
            mac.append(await pg.evaluate(vis))
        check(mac == [[True, False, 'images/studio/wear/daydeo-mac.webp'], [True, False, 'images/studio/wear/bloom-mac.webp']],
              f'{name}: Dây đeo cổ tay, Bloom Charm: their own drawings as before ({mac})')
        # the bag with Mẫu: its chips, each its own picture; the one sold out shown, not bought
        await js_click(pg, '[data-try="tui-di-choi/jeans-xanh"]')
        await pg.wait_for_timeout(300)
        st = await pg.evaluate("""(() => { const r = document.querySelector('.fit');
            return [[...r.querySelectorAll('.fit-opts [data-try]')].map(b => b.textContent + (b.classList.contains('is-on') ? '*' : '')),
              [...r.querySelectorAll('.fit-fr .st-acc')].map(i => i.getAttribute('src')), r.querySelector('.fit-cap').textContent]; })()""")
        check(st[0] == ['Jeans xanh*', 'Caro xanh', 'Đã bán', 'Mẫu mới'] and jeans in st[1] and st[2] == 'Túi đi chơi · Jeans xanh',
              f'{name}: its Mẫu under the picture, the bag in hand is that mẫu ({st})')
        # a mẫu without its own cut-out (the others have one): not tried in another's picture
        nc = await pg.evaluate("document.querySelector('.fit-opts [data-try=\"tui-di-choi/moi\"]').disabled")
        check(nc, f'{name}: a mẫu with no cut-out of its own can\'t be tried ({nc})')
        await pg.screenshot(path=OUT / f'thudo-{name}-mau.png')
        await js_click(pg, '.fit-opts [data-try="tui-di-choi/caro"]')
        await pg.wait_for_timeout(300)
        src = await pg.evaluate("[...document.querySelectorAll('.fit-fr .st-acc')].map(i => i.getAttribute('src'))")
        check('images/studio/wear/oxford.webp' in src and jeans not in src, f'{name}: another mẫu, another bag in hand ({src})')
        n0 = await pg.evaluate("window.GemBasket.count()")
        await js_click(pg, '.fit-add')
        await pg.wait_for_timeout(1500)   # it flies into the basket first
        line = await pg.evaluate("JSON.parse(localStorage.getItem('gem-basket') || '[]').filter(i => i.sku === 'tui-di-choi')")
        check(await pg.evaluate("window.GemBasket.count()") == n0 + 1 and line and line[0].get('opt') == 'caro',
              f'{name}: "Thêm vào giỏ" adds the very mẫu tried ({line})')
        await js_click(pg, '.fit-opts [data-try="tui-di-choi/het"]')
        await pg.wait_for_timeout(200)
        sold = await pg.evaluate("[document.querySelector('.fit-add').disabled, document.querySelector('.fit-add').textContent]")
        check(sold[0] and 'hết' in sold[1], f'{name}: a mẫu sold out can be looked at, not bought ({sold})')
        await js_click(pg, '.fit-opts [data-try="tui-di-choi/caro"]')
        # worn in the scene: every frame, the fist over the handle; the
        # "tuibut" kept from before (not offered) is gone
        await js_click(pg, '.fit-wear [data-wear]')
        await pg.wait_for_timeout(600)
        fr = await pg.evaluate("""[...document.querySelectorAll('.st-fr')].map(f => [...f.querySelectorAll('.st-acc')].map(i => i.getAttribute('src') || 'svg'))""")
        check(len(fr) == 10 and all('images/studio/wear/oxford.webp' in f and any(x.endswith('-tay.webp') for x in f) for f in fr),
              f'{name}: "Đeo thử": the bag on all 10 frames, the fist over its handle ({fr[0]})')
        mac = await pg.evaluate("sessionStorage.getItem('gem-mac')")
        check(mac == '["tui-di-choi/caro"]', f'{name}: kept for this visit as that mẫu; a piece not offered dropped ({mac})')
        # the bag sewn from one's design: drawn from its code, worn too
        await fitting(pg)
        await js_click(pg, f'.fit-pick[data-try="d:{specs[0]}"]')
        await pg.wait_for_timeout(400)
        d = await pg.evaluate("""(() => { const a = document.querySelector('.fit-fr .st-acc-d'); return a ? [a.querySelectorAll('svg path').length, a.querySelector('svg').getAttribute('viewBox'), document.querySelector('.fit-add').hidden, document.querySelector('.fit-cap').textContent] : null; })()""")
        check(d and d[0] > 3 and d[1] == '60 0 220 340' and d[2] and d[3].startswith('Túi tote · '),
              f'{name}: your own tote, drawn from its code, in hand; nothing to buy ({d})')
        await pg.screenshot(path=OUT / f'thudo-{name}-thietke.png')
        await js_click(pg, '.fit-wear [data-wear]')
        await pg.wait_for_timeout(600)
        mac = json.loads(await pg.evaluate("localStorage.getItem('gem-mac')") or '[]')
        n = await pg.evaluate("[...document.querySelectorAll('.st-fr')].filter(f => f.querySelector('.st-acc-d')).length")
        check(n == 10 and mac == ['d:' + specs[0]], f'{name}: worn in the scene (one bag at a time), kept for good: it is bought ({n}, {len(mac)})')
        await pg.evaluate("document.querySelectorAll('.st-fr').forEach((f, k) => f.hidden = k !== 0)")
        await pg.screenshot(path=OUT / f'thudo-{name}-canh.png')
        check(not pg.errors, f'{name}: no script errors {pg.errors}')
        await pg.context.close()

    # only saved, not bought: not offered; the database without the column:
    # the five of the first round, as before
    pg = await page(browser, db, 1440, 900, f"sessionStorage.setItem('gem-scene','in');{seen}{GUIDE_OFF}localStorage.setItem('gem-tu',{json.dumps(tu_saved)});")
    await pg.goto(f'{BASE}/studio.html')
    await pg.wait_for_timeout(2500)
    await fitting(pg)
    ids = await pg.evaluate("[...document.querySelectorAll('.fit-pick')].map(b => b.dataset.try)")
    check(not any(i.startswith('d:') for i in ids), f'a design only saved (not bought) is not tried on ({len(ids)})')
    await pg.context.close()
    db.wear = None; db.extra = []
    pg = await page(browser, db, 1440, 900, f"sessionStorage.setItem('gem-scene','in');{seen}{GUIDE_OFF}")
    await pg.goto(f'{BASE}/studio.html')
    await pg.wait_for_timeout(2500)
    await fitting(pg)
    ids = await pg.evaluate("[...document.querySelectorAll('.fit-pick')].map(b => b.dataset.try)")
    check(sorted(ids) == sorted(WEAR_DB), f'no "wear" column yet: the five of the first round ({ids})')
    check(not pg.errors, f'no script errors {pg.errors}')
    await pg.context.close()

    # admin.html: the way, the size, a drag; each mẫu its own cut-out
    db.wear = dict(WEAR_DB); db.patches.clear(); db.files.clear(); db.extra = choi
    pg = await admin_page(browser, db, 1440, 900)
    await pg.route(jeans, lambda r: r.fulfill(status=200, content_type='image/webp', body=patch))
    await js_click(pg, '[data-tab="products"]')
    await pg.wait_for_timeout(800)
    edit = "(sku) => { const c = [...document.querySelectorAll('.ad-edit-prod')].find(b => (b.closest('li, article, .ad-prod, tr') || b.parentNode).textContent.includes(sku)); c.click(); }"
    await pg.evaluate(edit, 'Origami Pouch')
    await pg.wait_for_timeout(400)
    check(await pg.evaluate("!document.querySelector('[name=wear_on]').checked && document.querySelector('.ad-wear-body').hidden"),
          'admin: a piece not worn yet: "Cho khách đeo thử" off')
    await js_click(pg, '[name="wear_on"]')
    await pg.wait_for_timeout(200)
    await pg.evaluate("(() => { const r = document.querySelector('[name=wear_h]'); r.value = '0.15'; r.dispatchEvent(new Event('input', {bubbles: true})); })()")
    await pg.evaluate("document.querySelector('.ad-wear-prev').scrollIntoView({block: 'center', behavior: 'instant'})")
    await pg.wait_for_timeout(300)
    a = await center(pg, '.ad-wear-acc')
    await drag(pg, a, (a[0] + 36, a[1] + 18))
    await pg.wait_for_timeout(200)
    await pg.screenshot(path=OUT / 'thudo-admin.png')
    await js_click(pg, '.ad-post-form [type="submit"]')
    await pg.wait_for_timeout(1200)
    body = db.patches[-1] if db.patches else {}
    wv = body.get('wear') or {}
    check(wv.get('slot') == 'bag' and wv.get('h') == 0.15 and 0.07 < wv.get('dx', 0) < 0.13 and 0.02 < wv.get('dy', 0) < 0.04 and 'img' not in wv,
          f'admin: "Cầm tay", size, the drag saved with the product ({wv})')
    await pg.evaluate(edit, 'Túi đi chơi')
    await pg.wait_for_timeout(400)
    st = await pg.evaluate("[document.querySelector('[name=wear_on]').checked, [...document.querySelectorAll('.ad-choice-cut img')].length, document.querySelector('.ad-wear-acc').getAttribute('src')]")
    check(st == [True, 3, jeans], f'admin: a bag with Mẫu: each mẫu its cut-out, the preview in the first ({st})')
    await pg.evaluate("[...document.querySelectorAll('[data-choice=\"nocut\"]')][0].click()")
    await pg.wait_for_timeout(200)
    await js_click(pg, '.ad-post-form [type="submit"]')
    await pg.wait_for_timeout(1200)
    body = db.patches[-1] if db.patches else {}
    cuts = [c.get('cut') for c in (body.get('options') or {}).get('choices', [])]
    check(cuts == [None, 'images/studio/wear/oxford.webp', 'images/studio/wear/tui-di-choi-do-den.webp', None],
          f'admin: "Bỏ ảnh cắt" on one mẫu, the others kept ({cuts})')
    await pg.evaluate(edit, 'Túi đi chơi')
    await pg.wait_for_timeout(400)
    await js_click(pg, '[name="wear_on"]')
    await js_click(pg, '.ad-post-form [type="submit"]')
    await pg.wait_for_timeout(1200)
    body = db.patches[-1] if db.patches else {}
    check('wear' in body and body['wear'] is None, f'admin: off again: not tried on any more ({body.get("wear", "missing")})')
    check(not pg.errors, f'admin: no script errors {pg.errors}')
    await pg.context.close()

    # the real photo before the drawing (Anna 25/10): Bloom has an Ảnh cắt
    # nền, so it is worn; Denim has none, its drawing stays; the wrist strap
    # keeps its drawing even with a cut-out (Anna 26/10)
    db.extra = []; db.cuts = {'bloom': 'images/studio/sp/origami.webp', 'daydeo': 'images/studio/sp/origami.webp'}
    pg = await page(browser, db, 1440, 900, f"sessionStorage.setItem('gem-scene','in');{seen}{GUIDE_OFF}"
                    "sessionStorage.setItem('gem-mac', JSON.stringify(['bloom', 'denim', 'daydeo']));")
    await pg.goto(f'{BASE}/studio.html')
    await pg.wait_for_timeout(2500)
    srcs = await pg.evaluate("[...new Set([...document.querySelectorAll('.st-fr .st-acc')].map(i => i.getAttribute('src')))]")
    check('images/studio/sp/origami.webp' in srcs and 'images/studio/wear/denim.webp' in srcs and 'images/studio/wear/bloom.webp' not in srcs
          and 'images/studio/wear/daydeo.webp' in srcs,
          f'a piece with an Ảnh cắt nền is worn in it; without one, its drawing; the wrist strap keeps its drawing ({srcs})')
    check(not pg.errors, f'no script errors {pg.errors}')
    await pg.context.close()
    pg = await admin_page(browser, db, 1440, 900)
    await js_click(pg, '[data-tab="products"]')
    await pg.wait_for_timeout(800)
    await pg.evaluate(edit, 'Bloom Charm')
    await pg.wait_for_timeout(400)
    st = await pg.evaluate("[document.querySelector('.ad-wear-acc').getAttribute('src'), document.querySelector('.ad-wear-src').textContent, document.querySelector('.ad-wear-noimg').hidden]")
    check(st[0] == 'images/studio/sp/origami.webp' and 'ảnh thật' in st[1] and st[2] is False,
          f'admin: the preview wears the Ảnh cắt nền, the drawing is only kept in reserve ({st})')
    check(not pg.errors, f'admin: no script errors {pg.errors}')
    await pg.context.close()
    pg = await admin_page(browser, db, 1440, 900)
    await js_click(pg, '[data-tab="products"]')
    await pg.wait_for_timeout(800)
    await pg.evaluate(edit, 'Reimagine the Denim')
    await pg.wait_for_timeout(400)
    st = await pg.evaluate("[document.querySelector('.ad-wear-acc').getAttribute('src'), document.querySelector('.ad-wear-src').textContent, document.querySelector('.ad-wear-noimg').hidden]")
    check(st[0] == 'images/studio/wear/denim.webp' and 'chưa có Ảnh cắt nền' in st[1] and st[2] is True,
          f'admin: no Ảnh cắt nền yet: the drawing, and how to bring in the real photo ({st})')
    check(not pg.errors, f'admin: no script errors {pg.errors}')
    await pg.context.close()
    pg = await admin_page(browser, db, 1440, 900)
    await js_click(pg, '[data-tab="products"]')
    await pg.wait_for_timeout(800)
    await pg.evaluate(edit, 'Dây đeo cổ tay')
    await pg.wait_for_timeout(400)
    st = await pg.evaluate("[document.querySelector('.ad-wear-acc').getAttribute('src'), document.querySelector('.ad-wear-src').textContent]")
    check(st == ['images/studio/wear/daydeo.webp', 'Món này giữ tranh vẽ cũ ở Góc thử đồ.'], f'admin: the wrist strap keeps its drawing ({st})')
    check(not pg.errors, f'admin: no script errors {pg.errors}')
    await pg.context.close()
    db.wear = None; db.extra = []; db.cuts = {}


async def onefab(browser, db):
    """23/10: one fabric over a pieced layout is no piecing (no layout fee,
    same rule as design_price); the real-photo card says whose photo it is
    (a ready-made bag under "Đồ thật" on the coaster read as a mistake)."""
    print('onefab')
    pg = await open_table(browser, db, 1440, 900)
    got = await pg.evaluate("""['2~lotcoc~vuong~~~~~~~~AAAA', '2~lotcoc~vuong~~~~~~~~ABAB', '2~lotcoc~vuong~~~~~~', '2~lotcoc~tuve~~~~~~~~A',
        '2~bloom~hoa2~~~~~~~~AAA', '2~tuitote~doc~~~~~~~~AA', '2~tuitote~doc~~~~~~~~AB', '2~origami~canh~~~~~~~~AA']
        .map(c => { const p = GemPatch.price(c); return [p.total, p.waived]; })""")
    want = [[30000, 5000], [40000, 0], [45000, 0], [35000, 0], [35000, 0], [160000, 20000], [190000, 0], [70000, 5000]]
    check(got == want, f'one fabric: no piecing fee; two, Gem picking, the drawn one and the Bloom\'s flowers as before ({got})')
    card = "(() => { const r = document.querySelector('.pt'); return [r.querySelector('.gv-cap').textContent, r.querySelector('.gv-photo img').alt]; })()"
    # the board still shows the last piece's own photo while Udon taps it for
    # the coaster: that photo is not the coaster's, so it goes by its name
    await js_click(pg, '.pt-tab[data-product="origami"]')
    await pg.wait_for_timeout(900)
    await js_click(pg, '.pt-tab[data-product="lotcoc"]')
    await pg.wait_for_timeout(60)
    mid = await pg.evaluate(card)
    check(mid[1] != 'Lót Cốc' and mid[0] == mid[1], f'switching piece: the old photo goes by its own name at once, not "Đồ thật" ({mid})')
    await pg.wait_for_timeout(700)
    own = await pg.evaluate(card)
    check(own[0] == 'Đồ thật' and own[1] == 'Lót Cốc', f'the coaster: its own real photo, "Đồ thật" ({own})')
    moods = await pg.evaluate("[...document.querySelectorAll('[data-mood]')].map(b => b.dataset.mood)")
    other = None
    for m in moods:
        await js_click(pg, f'[data-mood="{m}"]')
        await pg.wait_for_timeout(1300)
        c = await pg.evaluate(card)
        if c[1] != 'Lót Cốc':
            other = c
            break
    check(other is not None and other[0] == other[1] and other[0] != 'Đồ thật',
          f'another ready-made piece shown: its name under it, not "Đồ thật" ({other})')
    # one fabric on all four squares: the price says why there is no piecing fee
    await js_click(pg, '.pt-layouts [data-layout="vuong"]')
    await pg.wait_for_timeout(300)
    await pg.evaluate("document.querySelector('.pt-board').scrollIntoView({block: 'start'})")
    for i in range(4):
        if not await pg.evaluate("!!document.querySelector('.pt-scrap.is-held')"):
            await pg.click('.pt-scrap >> nth=0')
        await pg.click(f'.pt-board [data-i="{i}"]')
        await pg.wait_for_timeout(150)
    # the picture each square is filled with (a real fabric's photo gets a
    # pattern of its own per square: compare what they show)
    fills = await pg.evaluate("""[0, 1, 2, 3].map(i => {
        const id = document.querySelector('.pt-board [data-i="' + i + '"]').getAttribute('fill').replace(/^url\\(#|\\)$/g, '');
        const im = document.getElementById(id) && document.getElementById(id).querySelector('image');
        return im ? im.getAttribute('href') : id; })""")
    lines = await pg.evaluate("document.querySelector('.pt-price-lines').textContent")
    check(len(set(fills)) == 1 and 'Kiểu ghép' not in lines and 'Một vải nên không tính phí kiểu ghép' in lines,
          f'four squares, one fabric: no piecing fee, and it says why ({lines})')
    # a drawn cut with more than 6 lines: Gem looks, then quotes the work
    q = await pg.evaluate("""[6, 7].map(n => { const c = '2~lotcoc~net~~~~~' + Array(n).fill('AAAzz').join('.') + '~';
        const p = GemPatch.price(c); return [n, !!p && p.quote, !!p && p.netq, GemPatch.describe(c, 'vi').indexOf('báo giá công') >= 0]; })""")
    check(q == [[6, False, False, False], [7, True, True, True]], f'"Ghép theo nét vẽ": six lines priced, seven quoted by Gem, the order says so ({q})')
    # the Oxford bag: the strap is sewn behind the collar, the collar shows whole
    top = await pg.evaluate("""(() => {
        const host = document.createElement('div');
        host.style.cssText = 'position:fixed;left:0;top:0;width:340px;height:340px;z-index:99999;background:#fff';
        document.body.appendChild(host);
        host.innerHTML = GemPatch.svg(GemPatch.parse('2~oxford~mot~~~~~~~~ABC'), { hit: true });
        const s = host.querySelector('svg'); s.setAttribute('width', 340); s.setAttribute('height', 340);
        const at = (x, y) => { const e = document.elementFromPoint(x, y); return e && e.getAttribute('data-i'); };
        const r = [at(168, 104), at(168, 60), at(120, 250)];
        host.remove();
        return r; })()""")
    check(top == ['1', '2', '0'], f'Oxford: the back of the collar over the strap, the strap above it, the body below ({top})')
    # squares: under the collar is the front, the square below on each side
    # (not the shoulder squares); the shoulders keep theirs
    neck = await pg.evaluate("""(() => {
        const host = document.createElement('div');
        host.style.cssText = 'position:fixed;left:0;top:0;width:340px;height:340px;z-index:99999;background:#fff';
        document.body.appendChild(host);
        host.innerHTML = GemPatch.svg(GemPatch.parse('2~oxford~vuong~~~~~~~~ABCDEF'), { hit: true });
        const s = host.querySelector('svg'); s.setAttribute('width', 340); s.setAttribute('height', 340);
        const at = (x, y) => { const e = document.elementFromPoint(x, y); return e && e.getAttribute('data-i'); };
        const r = [at(160, 130), at(180, 130), at(100, 250), at(250, 250), at(70, 140), at(270, 140)];
        host.remove();
        return r; })()""")
    check(neck == ['2', '3', '2', '3', '0', '1'], f'Oxford squares: under the collar, the body square below on each side ({neck})')
    check(not pg.errors, f'no script errors {pg.errors}')
    await pg.context.close()


async def taggroup(browser, db):
    """23/10: pieces that do the same thing and stand together share one tag
    (the name the owner gave one of them), over the lot: it opens the place as
    a whole, each picture still opens itself (a tap names it, a second opens
    it; one click with a mouse). "Ẩn nhãn" takes a piece's tag away. The tip
    out on the street names the sorting corner too."""
    print('taggroup')
    db.rows.clear(); db.info.clear()
    def poster(pid, x, y, **z):
        return dict(src=f'images/studio/tagom/{pid}.webp', x=x, y=y, w=148, h=210, rot=0, flip=False, layer='back', frame=False,
                    kind='zone', zone=dict(act='phanloai', **z))
    db.rows['live'] = {
        'v': 1, 'bg': {'src': 'images/studio/bg/strip-tron.webp', 'w': 5792, 'h': 1024}, 'items': [],
        'udon': {'x': 5200, 'y': 560, 'w': 128, 'h': 140}, 'start': 700,
        'outside': {'bg': {'src': 'images/studio/bg/ngoai.webp', 'w': 2686, 'h': 1024}, 'start': 700, 'items': [
            poster('nilon-cung', 400, 300), poster('nilon-mem', 560, 300, vi='Góc Phân Loại'), poster('nhua-1-de', 720, 300),
            poster('nhua-245', 400, 520), poster('nhua-67', 560, 520), poster('nhua-1-kho', 720, 520),
            poster('nilon-cung', 2400, 420),   # far off: a tag of its own
            dict(src='images/studio/vn/vn-36.webp', x=1150, y=820, w=312, h=200, rot=0, flip=False, layer='back', frame=False,
                 kind='zone', zone={'act': 'dantranh', 'notag': True})]},
    }
    tags = "[...document.querySelectorAll('[data-thing-label]')].map(l => [l.textContent, parseFloat(l.style.left)])"
    rect = "s => { const r = [...document.querySelectorAll('.st-thing')].filter(e => (e.getAttribute('src') || '').endsWith(s))[0].getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; }"
    view = "(() => { const p = document.querySelector('.pl'); return p ? [p.dataset.plView, (document.querySelector('.pl-big img') || {}).src || ''] : null; })()"
    out = "localStorage.setItem('gem-studio-intro','1');localStorage.setItem('gem-studio-intro-touch','1');sessionStorage.removeItem('gem-scene');"
    # the door tip, first visit: what else is out here
    pg = await page(browser, db, 1440, 900, out + "localStorage.removeItem('gem-guide')")
    await pg.goto(f'{BASE}/studio.html')
    await pg.wait_for_timeout(2500)
    await pg.keyboard.press('ArrowRight')
    await pg.wait_for_timeout(2200)
    tip = await pg.evaluate("document.getElementById('st-tip').hidden ? null : document.getElementById('st-tip-text').textContent")
    check(tip == 'Chạm vào cửa để vào studio. Ngoài này còn có đàn tranh để chơi và góc phân loại rác để bạn thử tài.',
          f'street tip: the door, the đàn and the sorting corner ({tip})')
    await pg.context.close()
    # desktop: one tag over the six, one for the far one, none for the hidden
    pg = await page(browser, db, 1440, 900, GUIDE_OFF + out)
    await pg.goto(f'{BASE}/studio.html')
    await pg.wait_for_timeout(2500)
    got = await pg.evaluate(tags)
    names = sorted(g[0] for g in got)
    mid = [g[1] for g in got if g[0] == 'Góc Phân Loại']
    check(names == ['Góc Phân Loại', 'Phân loại rác'] and mid and abs(mid[0] - 560 / 2686 * 100) < 1.5,
          f'six posters together: one tag, the owner\'s name, over the middle; the far one its own; the hidden none ({got})')
    await js_click(pg, '.st-zone-label')   # the shared one comes first in the page
    await pg.wait_for_timeout(1200)
    v = await pg.evaluate(view)
    check(v and v[0] == 'hub', f'the shared tag opens the game on its six posters ({v})')
    await js_click(pg, '.st-close')
    await pg.wait_for_timeout(400)
    await pg.mouse.click(*(await pg.evaluate(rect, 'tagom/nhua-245.webp')))
    await pg.wait_for_timeout(1200)
    v = await pg.evaluate(view)
    check(v and v[0] == 'poster' and v[1].endswith('tagom/to/nhua-245.webp'), f'a click on one poster opens that poster ({v})')
    await js_click(pg, '.st-close')
    await pg.wait_for_timeout(400)
    await pg.mouse.click(*(await pg.evaluate(rect, 'vn/vn-36.webp')))
    await pg.wait_for_timeout(1200)
    zt = await pg.evaluate("!!document.querySelector('.zt-wrap')")
    check(zt, f'a piece with its tag hidden still opens with a click ({zt})')
    check(not pg.errors, f'no script errors {pg.errors}')
    await pg.context.close()
    # a phone: a tap names the poster, a second opens it
    pg = await page(browser, db, 390, 844, GUIDE_OFF + out)
    await pg.goto(f'{BASE}/studio.html')
    await pg.wait_for_timeout(2500)
    await pg.touchscreen.tap(*(await pg.evaluate(rect, 'tagom/nhua-1-kho.webp')))
    await pg.wait_for_timeout(1500)
    one = await pg.evaluate("[(document.querySelector('.st-pick-label') || {}).textContent, !!document.querySelector('.pl')]")
    await pg.touchscreen.tap(*(await pg.evaluate(rect, 'tagom/nhua-1-kho.webp')))
    await pg.wait_for_timeout(1200)
    v = await pg.evaluate(view)
    check(one == ['Phân loại rác', False] and v and v[1].endswith('tagom/to/nhua-1-kho.webp'),
          f'phone: a tap on a poster names it, a second opens it ({one}, {v})')
    check(not pg.errors, f'no script errors {pg.errors}')
    await pg.context.close()


async def phanloai(browser, db):
    """23/10: "Phân loại rác" (js/phanloai.js, loaded on first use): a Tagom
    poster hung as a "Khu vực" opens on itself; level 1 takes a bottle apart
    (cap, label, squashed bottle, each to its bag); level 2 sorts ten things,
    Udon tugs at the first mistake only; the end says where to take it."""
    print('phanloai')
    db.rows.clear(); db.info.clear()
    db.rows['live'] = {
        'v': 1, 'bg': {'src': 'images/studio/bg/strip-tron.webp', 'w': 5792, 'h': 1024},
        'items': [dict(src='images/studio/tagom/nilon-cung.webp', x=900, y=420, w=180, h=256, rot=0, flip=False,
                       layer='back', frame=False, kind='zone', zone={'act': 'phanloai'})],
        'udon': {'x': 5200, 'y': 560, 'w': 128, 'h': 140}, 'start': 700,
    }
    for name, w, h in (('desktop', 1440, 900), ('mobile', 390, 844)):
        # the same ten things every run (a seeded Math.random)
        pg = await page(browser, db, w, h, GUIDE_OFF + "localStorage.setItem('gem-studio-intro','1');localStorage.setItem('gem-studio-intro-touch','1');sessionStorage.setItem('gem-scene','in');"
                        "(() => { let s = 7; Math.random = () => (s = (s * 16807) % 2147483647) / 2147483647; })();"
                        "window.__src = 0; (() => { const A = window.AudioContext; if (!A) return; const b = A.prototype.createBufferSource;"
                        " A.prototype.createBufferSource = function () { window.__src++; return b.apply(this, arguments); }; })()")
        loaded = []
        pg.on('request', lambda r: loaded.append(r.url) if '/js/phanloai.js' in r.url or '/images/studio/rac/' in r.url else None)
        await pg.goto(f'{BASE}/studio.html')
        await pg.wait_for_timeout(2500)
        check(not loaded, f'{name}: nothing of the game is loaded until it is opened ({len(loaded)})')
        tag = await pg.evaluate("[...document.querySelectorAll('[data-thing-label]')].map(l => l.textContent)")
        check('Phân loại rác' in tag, f'{name}: the poster on the wall is tagged "Phân loại rác" ({tag})')
        await js_click(pg, '[data-thing-label]')
        await pg.wait_for_timeout(1500)
        got = await pg.evaluate("[document.querySelector('.pl') && document.querySelector('.pl').dataset.plView, (document.querySelector('.pl-big img') || {}).src || '']")
        check(got[0] == 'poster' and got[1].endswith('images/studio/tagom/to/nilon-cung.webp'),
              f'{name}: the poster tapped opens big, on its own ({got})')
        check(any('/js/phanloai.js' in u for u in loaded), f'{name}: the game is loaded on opening')
        # the hub: six posters, five levels, only the first open to a new visitor
        await js_click(pg, '.pl-back')
        await pg.wait_for_timeout(200)
        n = await pg.evaluate("[document.querySelectorAll('.pl-poster').length, document.querySelectorAll('.pl-lv').length, [...document.querySelectorAll('.pl-lv')].filter(b => b.disabled).length, document.querySelector('.pl-lv[data-pl-go=\"ban\"]').textContent]")
        check(n[:3] == [6, 5, 4] and 'Xong màn 3 để mở' in n[3], f'{name}: the hub: six posters, five levels, all but the first locked ({n})')
        # level 1: how to play, the first time; "?" brings it back; the music comes in
        await js_click(pg, '[data-pl-go="chai"]')
        await pg.wait_for_timeout(300)
        if name == 'desktop':
            n0 = await pg.evaluate('window.__src')
            await pg.wait_for_timeout(1500)
            n1 = await pg.evaluate('window.__src')
            await js_click(pg, '[data-pl-music]')
            await pg.wait_for_timeout(600)
            n2 = await pg.evaluate('window.__src')
            await pg.wait_for_timeout(1500)
            n3 = await pg.evaluate('window.__src')
            sw = await pg.evaluate("[document.querySelector('[data-pl-music]').textContent, document.querySelector('[data-pl-music]').getAttribute('aria-pressed'), JSON.parse(localStorage.getItem('gem-pl')).nhac]")
            check(n1 > n0 and n3 == n2 and sw == ['Nhạc: tắt', 'false', 0], f'music: plays with the level, "Nhạc" turns it off and is kept ({n0}, {n1}, {n2}, {n3}, {sw})')
            await js_click(pg, '[data-pl-music]')
            await pg.wait_for_timeout(1500)
            n4 = await pg.evaluate('window.__src')
            check(n4 > n3, f'music: on again ({n3} -> {n4})')
        g = await pg.evaluate("[!document.querySelector('.pl-guide').hidden, document.querySelectorAll('.pl-g-step').length, document.querySelector('.pl-g-h').textContent]")
        check(g[0] and g[1] == 3 and 'Cách chơi' in g[2], f'{name}: level 1 opens on how to play, three steps ({g})')
        if name == 'mobile':
            await pg.screenshot(path=OUT / 'phanloai-guide-mobile.png')
        await js_click(pg, '.pl-g-go')
        await js_click(pg, '[data-pl-guide]')
        again = await pg.evaluate("!document.querySelector('.pl-guide').hidden")
        await js_click(pg, '.pl-g-x')
        shut = await pg.evaluate("document.querySelector('.pl-guide').hidden")
        await js_click(pg, '[data-pl-guide]')
        await pg.mouse.click(*(await center(pg, '.st-close')))   # the backdrop lies over the sheet's ×
        await pg.wait_for_timeout(200)
        beside = await pg.evaluate("[document.querySelector('.pl-guide').hidden, document.querySelector('.st-modal').hidden]")
        check(again and shut and beside == [True, False], f'{name}: "?" shows it again, × closes it, so does a tap beside it ({again}, {shut}, {beside})')
        # level 1 is on the table (24/10): the bottle, picked; into a bag as it
        # is: Udon tugs, says so over it, a hint (no clock, nothing taken off)
        bottle = await pg.evaluate("[document.querySelectorAll('.pl-thing').length, document.querySelector('.pl-thing.is-sel .pl-tn').textContent, !document.querySelector('.pl-clock')]")
        check(bottle == [1, 'Chai nước', True], f'{name}: level 1: the bottle alone on the table, picked, no clock ({bottle})')
        await js_click(pg, '[data-pl-bin="nhua-1-de"]')
        await pg.wait_for_timeout(1200)
        got = await pg.evaluate("[!document.querySelector('.pl-tug').hidden, document.querySelector('.pl-say').textContent, document.querySelector('.pl-tug-say').textContent, (() => { const b = document.querySelector('.pl-tug-say').getBoundingClientRect(), i = [...document.querySelectorAll('.pl-tug img')].filter(e => e.offsetParent)[0].getBoundingClientRect(); return b.bottom <= i.top + 1 && b.top >= 0; })()]")
        check(got[0] and 'chạm vào nắp' in got[1] and 'giây' not in got[1] and 'Chưa sửa soạn' in got[2] and got[3],
              f'{name}: the bottle whole into a bag: Udon tugs, his line above him, take the cap off first, no time off ({got})')
        if name == 'mobile':
            await pg.screenshot(path=OUT / 'phanloai-tug-mobile.png')
        await pg.wait_for_timeout(2400)
        # a tool it doesn't need: what to tap on it, as a hint
        tools = await pg.evaluate("[...document.querySelectorAll('[data-pl-tool]')].map(b => b.dataset.plTool)")
        await js_click(pg, '[data-pl-tool="rua"]')
        hint = await pg.evaluate("document.querySelector('.pl-say').textContent")
        check(tools == ['rua', 'xep', 'gap'] and 'Chạm vào nắp' in hint, f'{name}: three tools; a wrong one: tap the cap ({tools}, {hint})')
        # by hand (24/10): the cap at its top, the label in its middle, then the
        # bare bottle anywhere; below the label with the cap on: nothing yet
        k = await pg.evaluate("document.querySelector('.pl-thing').dataset.plItem")
        async def tap(f):
            await pg.mouse.click(*(await pg.evaluate(f"""(() => {{ const r = document.querySelector('.pl-thing[data-pl-item="{k}"] .pl-pic img').getBoundingClientRect();
                return [r.left + r.width / 2, r.top + r.height * {f}]; }})()""")))
            await pg.wait_for_timeout(350)
        await tap(0.9)
        still = await pg.evaluate("[document.querySelectorAll('.pl-thing').length, document.querySelector('.pl-say').textContent]")
        await tap(0.08)
        cap = await pg.evaluate("document.querySelector('.pl-thing.is-sel .pl-tn').textContent")
        await js_click(pg, '[data-pl-bin="nhua-245"]')
        await pg.wait_for_timeout(400)
        await tap(0.5)
        label = await pg.evaluate("document.querySelector('.pl-thing.is-sel .pl-tn').textContent")
        await js_click(pg, '[data-pl-bin="nilon-cung"]')
        await pg.wait_for_timeout(400)
        await tap(0.5)
        flat = await pg.evaluate(f"[document.querySelector('.pl-thing[data-pl-item=\"{k}\"] img').getAttribute('src').endsWith('chai-bep.webp'), document.querySelector('.pl-say').textContent]")
        check(still[0] == 1 and 'Chạm vào nắp' in still[1] and cap == 'Nắp chai' and label == 'Tem nhãn' and flat[0] and 'bẹp' in flat[1],
              f'{name}: by hand: the cap tapped off (a thing of its own: {cap}), the label ({label}), the bottle squashed ({still}, {flat})')
        # a drag this time: the flat bottle onto plastic 1; what follows the
        # finger is seen, over the sheet (it was drawn under it, 23/10)
        a = await center(pg, f'.pl-thing[data-pl-item="{k}"] img')
        bx = await center(pg, '[data-pl-bin="nhua-1-de"]')
        await pg.mouse.move(*a)
        await pg.mouse.down()
        await pg.mouse.move(a[0] + 30, a[1] + 20, steps=3)
        seen = await pg.evaluate("""(() => { const g = document.querySelector('.pl-ghost'), m = document.querySelector('.st-modal');
            return !!g && +getComputedStyle(g).zIndex > +getComputedStyle(m).zIndex; })()""")
        check(seen, f'{name}: the thing being dragged is drawn over the sheet ({seen})')
        await pg.mouse.move(*bx, steps=10)
        await pg.mouse.up()
        await pg.wait_for_timeout(700)
        nxt = await pg.evaluate("[document.querySelector('.pl-say').textContent, [...document.querySelectorAll('.pl-thing')].map(b => [b.querySelector('img').getAttribute('src').split('/').pop(), [...b.querySelectorAll('.pl-chips i')].map(i => i.textContent).join()]), document.querySelector('.pl-count').textContent]")
        check('Xong cái chai' in nxt[0] and nxt[1] == [['ly-tra-sua-day.webp', 'Còn trà']] and nxt[2] == 'Phần 2/4',
              f'{name}: the bottle done, then a cup with tea left (its own picture), part 2 of 4 ({nxt})')
        # three more: clean the cup, air out the cushion; the snack bag, its
        # crumbs cleaned before it is folded (folded first: a hint); the
        # cushion and the snack bag, once ready, felt: pulled (one gives, one
        # won't), squeezed
        for tool, to, after in (('rua', 'nhua-1-kho', 'ly-tra-sua.webp'), ('xep', 'nilon-mem', 'tui-khi-xep.webp'), ('gap', 'nilon-cung', 'goi-snack-gap.webp')):
            if tool == 'gap':
                bag = "[!!document.querySelector('.pl-thing .pl-crumbs'), [...document.querySelectorAll('.pl-thing .pl-chips i')].map(i => i.textContent), document.querySelector('.pl-say').textContent]"
                b0 = await pg.evaluate(bag)
                await js_click(pg, '[data-pl-tool="gap"]')
                b1 = await pg.evaluate(bag)
                await js_click(pg, '[data-pl-tool="rua"]')
                b2 = await pg.evaluate(bag)
                pic = await pg.evaluate("document.querySelector('.pl-thing img').getAttribute('src').split('/').pop()")
                check(b0[:2] == [True, ['Còn vụn bánh', 'Chưa gấp']] and b1[:2] == b0[:2] and 'Làm sạch trước rồi mới gấp' in b1[2]
                      and b2[:2] == [False, ['Chưa gấp']] and 'Thử "Gấp gọn"' in b2[2] and pic == 'goi-snack.webp',
                      f'{name}: the snack bag: crumbs in, folded first: clean it first; cleaned: the crumbs gone, fold next ({b0}, {b1}, {b2}, {pic})')
            await js_click(pg, f'[data-pl-tool="{tool}"]')
            pic = await pg.evaluate("document.querySelector('.pl-thing img').getAttribute('src').split('/').pop()")
            check(pic == after, f'{name}: "{tool}": the thing as it is after ({pic})')
            if tool != 'rua':
                hard = tool == 'gap'
                said = await pg.evaluate("[document.querySelector('.pl-say').textContent, document.querySelectorAll('.pl-thing[data-pl-film] .pl-grip').length]")
                await pg.wait_for_timeout(1100)
                g = await center(pg, '.pl-thing .pl-grip.is-r')
                await pg.mouse.move(*g)
                await pg.mouse.down()
                for i in range(1, 11):
                    await pg.mouse.move(g[0] + 9 * i, g[1])
                    await pg.wait_for_timeout(16)
                pull = await pg.evaluate("[parseFloat((document.querySelector('.pl-thing .pl-stretch').style.transform.match(/scaleX\\(([\\d.]+)/) || [0, 1])[1]), (document.querySelector('.pl-sfx b') || {}).textContent || '']")
                if name == 'mobile' and not hard:
                    await pg.screenshot(path=OUT / 'phanloai-gian-mobile.png')
                await pg.mouse.up()
                await pg.wait_for_timeout(1100)
                await js_click(pg, '.pl-thing')
                await pg.wait_for_timeout(150)
                word = await pg.evaluate("(document.querySelector('.pl-sfx b') || {}).textContent || ''")
                check('Kéo thử' in said[0] and said[1] == 2 and (pull[0] <= 1.05 if hard else pull[0] > 1.3)
                      and pull[1] == ('KHÔNG GIÃN!' if hard else 'GIÃÃN~') and word == ('SỘT SOẠT!' if hard else '~ ~ ~'),
                      f'{name}: level 1, {after}: pull it ({said}, {pull}), squeeze it ({word})')
                await pg.wait_for_timeout(1100)
            await js_click(pg, f'[data-pl-bin="{to}"]')
            await pg.wait_for_timeout(800)
        done = await pg.evaluate("[!document.querySelector('.pl-done').hidden, document.querySelector('.pl-say').textContent, JSON.parse(localStorage.getItem('gem-pl')).lv]")
        check(done[0] and 'Xong màn 1' in done[1] and done[2] == 1, f'{name}: the bottle and three more: level 1 done, level 2 open ({done})')
        if name == 'mobile':
            await pg.screenshot(path=OUT / 'phanloai-mo-mobile.png')
        # level 2: ten things; a wrong one shows the right bag and Tagom's reason
        await js_click(pg, '.pl-done [data-pl-go="sort"]')
        await pg.wait_for_timeout(400)
        g = await pg.evaluate("[!document.querySelector('.pl-guide').hidden, document.querySelectorAll('.pl-g-step').length, document.querySelectorAll('.pl-g-step img').length]")
        check(g[0] and g[1] == 3 and g[2] >= 5, f'{name}: level 2 opens on its own how to play ({g})')
        await js_click(pg, '.pl-g-go')
        items = await pg.evaluate("[document.querySelectorAll('[data-pl-bin]').length, document.querySelector('.pl-count').textContent]")
        check(items[0] == 7 and '1/10' in items[1], f'{name}: Tagom\'s six bags and general waste, ten things ({items})')
        rules = await pg.evaluate("""(() => { const I = GemPhanLoai.ITEMS, B = GemPhanLoai.BINS.map(b => b.id);
            return [B.indexOf('gem') < 0, I.filter(i => i.id === 'xop' || i.id === 'dia-cd').map(i => i.bin),
                    I.filter(i => /^nilon/.test(i.bin) && i.code).length,
                    I.filter(i => ['ban-chai', 'dia-cd', 'xop'].indexOf(i.id) >= 0 && i.code).length,
                    I.filter(i => i.code && !({ 'nhua-1-de': [1], 'nhua-1-kho': [1], 'nhua-245': [2, 4, 5], 'nhua-67': [6, 7] })[i.bin].includes(i.code)).length]; })()""")
        check(rules == [True, ['nhua-67', 'nhua-67'], 0, 0, 0],
              f'{name}: no Gem basket (foam, CDs to 6-7); numbers only on hard plastics, as on Tagom\'s posters ({rules})')
        wrong_seen, tugs, looked, marks, felt, scraps, ready = 0, [], False, [], {}, [], []
        for i in range(10):
            it = await pg.evaluate("(() => { const id = document.querySelector('.pl-one [data-pl-item]').dataset.plItem; return [id, GemPhanLoai.ITEMS.filter(x => x.id === id)[0].bin]; })()")
            if it[0] in ('chai-tran', 'lo-thuoc', 'tui-khi', 'goi-snack', 'tui-vai'):   # no tools here: these come ready
                ready.append(await pg.evaluate("[document.querySelector('.pl-one img').getAttribute('src').split('/').pop(), document.querySelector('.pl-one [data-pl-item] > span:not(.pl-pic)').textContent]"))
            if it[1].startswith('nilon') and it[1] not in felt and name == 'desktop':
                # nylon, felt: a tap squeezes it, a grip pulls it
                felt[it[1]] = True
                await js_click(pg, '.pl-one [data-pl-item]')
                await pg.wait_for_timeout(150)
                word = await pg.evaluate("([...document.querySelectorAll('.pl-sfx b')].pop() || {}).textContent || ''")
                await pg.wait_for_timeout(1200)
                g = await pg.evaluate("(() => { const r = document.querySelector('.pl-one .pl-grip.is-r').getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; })()")
                await pg.mouse.move(*g)
                await pg.mouse.down()
                for k in range(1, 11):
                    await pg.mouse.move(g[0] + 9 * k, g[1])
                    await pg.wait_for_timeout(16)
                pull = await pg.evaluate("[parseFloat((document.querySelector('.pl-stretch').style.transform.match(/scaleX\\(([\\d.]+)/) || [0, 1])[1]), (document.querySelector('.pl-sfx b') || {}).textContent || '']")
                await pg.mouse.up()
                await pg.wait_for_timeout(600)
                back = await pg.evaluate("[document.querySelector('.pl-stretch').style.transform, document.querySelector('.pl-one [data-pl-item]') ? 1 : 0, document.querySelector('.pl-next-row').hidden]")
                hard = it[1] == 'nilon-cung'
                check(word == ('SỘT SOẠT!' if hard else '~ ~ ~') and (pull[0] <= 1.05 if hard else pull[0] > 1.25)
                      and pull[1] == ('KHÔNG GIÃN!' if hard else 'GIÃÃN~') and back == ['', 1, True],
                      f'{name}: {it[1]}: a tap squeezes it ({word}), a grip pulls it ({pull}), it springs back, not sorted by it ({back})')
            marks.append(await pg.evaluate("""(() => { const one = document.querySelector('.pl-one'), id = one.querySelector('[data-pl-item]').dataset.plItem,
                it = GemPhanLoai.ITEMS.filter(x => x.id === id)[0], m = one.querySelector('.pl-code'), f = one.querySelector('.pl-feel');
                return (it.code ? !!m && m.textContent.startsWith(String(it.code)) : !m) && (/^nilon/.test(it.bin) ? !!f && one.querySelectorAll('.pl-grip').length === 2 : !f); })()"""))
            # the first two answered wrong, the rest right
            pick = it[1] if i >= 2 else ('nilon-mem' if it[1] != 'nilon-mem' else 'nilon-cung')
            await js_click(pg, f'[data-pl-bin="{pick}"]')
            await pg.wait_for_timeout(120)
            st = await pg.evaluate("[document.querySelector('.pl-say').className, document.querySelector('.pl-say').textContent, !document.querySelector('.pl-tug').hidden, document.querySelector('.pl-tug-say').textContent]")
            if it[1] == 'rac-thuong':
                scraps.append(i < 2 or 'is-ok' in st[0])
            if i < 2:
                wrong_seen += 'is-no' in st[0] and 'vào' in st[1]
                tugs.append(st[2] and 'Không phải bao này' in st[3])
                if i == 0:
                    await pg.wait_for_timeout(2800)   # the tug runs its course
            if i < 2 and it[1] != 'gem' and not looked:
                # "Xem poster" mid-round, then back to the round on the next thing
                looked = True
                await js_click(pg, '[data-pl-see]')
                await pg.wait_for_timeout(200)
                back = await pg.evaluate("[document.querySelector('.pl').dataset.plView, document.querySelector('.pl-back').textContent]")
                await js_click(pg, '.pl-back')
                await pg.wait_for_timeout(200)
                now = await pg.evaluate("[document.querySelector('.pl').dataset.plView, document.querySelector('.pl-count').textContent, document.querySelector('.pl-guide').hidden]")
                check(back[0] == 'poster' and 'Chơi tiếp' in back[1] and now[0] == 'sort' and f'{i + 2}/10' in now[1] and now[2],
                      f'{name}: a poster looked at mid-round, back to the round on the next thing, no guide again ({back}, {now})')
                continue
            await js_click(pg, '[data-pl-go="next"]')
            await pg.wait_for_timeout(120)
        check(looked, f'{name}: a poster was looked at mid-round')
        check(all(r[0] in ('chai-bep.webp', 'lo-thuoc-tran.webp', 'tui-khi-xep.webp', 'goi-snack-gap.webp', 'tui-vai-gap.webp') and '(đã' in r[1] for r in ready),
              f'{name}: the bottles, the cushion, the bags come ready (squashed; cap off; air out; cleaned, folded) ({ready})')
        # every thing levels 2–3 may show that wants getting ready has its ready picture
        # (the milk-tea cup's own picture is the clean one)
        unready = await pg.evaluate("GemPhanLoai.ITEMS.filter(i => GemPhanLoai.PREP[i.id] && !GemPhanLoai.READY[i.id] && i.id !== 'ly-tra-sua').map(i => i.id)")
        check(unready == [], f'{name}: nothing in levels 2–3 needs a step the level cannot show done ({unready})')
        check(scraps and all(scraps), f'{name}: food scraps come up, general waste takes them ({scraps})')
        check(all(marks), f'{name}: each thing shows its number (hard plastics) or how it feels (nylon), nothing else ({marks})')
        if name == 'desktop':
            check(len(felt) == 2, f'{name}: both nylons were felt ({list(felt)})')
        check(wrong_seen == 2, f'{name}: a wrong bag: where it goes and why ({wrong_seen})')
        check(tugs == [True, False], f'{name}: Udon tugs at the first mistake only ({tugs})')
        end = await pg.evaluate("[document.querySelector('.pl').dataset.plView, document.querySelector('h2').textContent, document.querySelectorAll('.pl-miss li').length, !!document.querySelector('.pl-acts [data-pl-go=\"nhanh\"]'), JSON.parse(localStorage.getItem('gem-pl')).lv]")
        check(end == ['end', 'Bạn phân loại đúng 8/10 món', 2, True, 2], f'{name}: the end: 8 of 10, the two missed listed, level 3 open ({end})')
        await js_click(pg, '.pl [data-pl-go="where"]')
        await pg.wait_for_timeout(200)
        wh = await pg.evaluate("[...document.querySelectorAll('.pl-place')].map(s => s.textContent)")
        links = await pg.evaluate("[...document.querySelectorAll('.pl-place a')].map(a => [a.href, a.target, a.rel])")
        check(len(wh) == 2 and '105B1' in wh[0] and '14h' in wh[0] and 'xốp tấm phẳng' in wh[1] and 'CD' in wh[1],
              f'{name}: where to take it: Tagom\'s station with its hours, what Gem takes ({[w[:40] for w in wh]})')
        check(all(t_ == '_blank' and 'noopener' in r_ for _, t_, r_ in links) and any('facebook.com/tagom' in h_ for h_, _, _ in links),
              f'{name}: directions and Tagom\'s page open in a new tab ({len(links)})')
        # what the whole game cost, each file once (this server sends no cache
        # headers, so a picture drawn again is fetched again here, not online;
        # nor does it gzip: the script counts ~90 KB here, ~26 KB online).
        # 900 KB since 24/10: level 1's three more things, before and after
        # the sheet's × closes the game when tapped where it is drawn (the
        # game's header lay over it and took the tap, 24/10), the sheet
        # scrolled down too: the × stays at its top (it scrolled away, 25/10)
        await pg.evaluate("document.querySelector('.st-sheet').scrollTop = 99999")
        await pg.wait_for_timeout(200)
        x = await center(pg, '.st-close')
        pinned = await pg.evaluate("(() => { const s = document.querySelector('.st-sheet').getBoundingClientRect(), x = document.querySelector('.st-close').getBoundingClientRect(); return x.top >= s.top && x.top < s.top + 60; })()")
        await pg.mouse.click(*x)
        await pg.wait_for_timeout(600)
        check(pinned and await pg.evaluate("document.querySelector('.st-modal').hidden"), f'{name}: the × at the sheet\'s top, scrolled down too; a tap on it closes the game ({pinned})')
        if name == 'desktop':
            m0 = await pg.evaluate('window.__src')
            await pg.wait_for_timeout(1500)
            m1 = await pg.evaluate('window.__src')
            check(m1 == m0, f'music: stops when the game is closed ({m0}, {m1})')
        weight = await pg.evaluate("Object.values(Object.fromEntries(performance.getEntriesByType('resource').filter(r => /\\/(rac|tagom)\\//.test(r.name) || /phanloai/.test(r.name)).map(r => [r.name.split('?')[0], r.encodedBodySize]))).reduce((a, b) => a + b, 0)")
        print(f'    {name}: the game played through, {round(weight / 1024)} KB')
        check(weight < 900 * 1024, f'{name}: the game played through stays light ({round(weight / 1024)} KB)')
        await pg.screenshot(path=OUT / f'phanloai-{name}.png')
        check(not pg.errors, f'{name}: no script errors {pg.errors}')
        await pg.context.close()


async def phanloai_lv(browser, db):
    """23/10: levels 3–5 of "Phân loại rác", each opened by the one before.
    3: sixty seconds (nothing before "Bắt đầu!", a wrong bag −3 s and the
    right one lights up, red in the last ten, a best kept); 4: the party
    table (tags; the bottle two rows tall, its cap, label and squash by a tap
    on it, the cap and label things of their own; three tools, −2 s for one
    not needed, −5 s and Udon for a thing not ready, a drag onto a tool;
    a clear table opens level 5); 5: more land as you go, more than ten on
    the table and it is lost. The page's clock is Playwright's, run ahead."""
    print('phanloai_lv')
    db.rows.clear(); db.info.clear()
    db.rows['live'] = {
        'v': 1, 'bg': {'src': 'images/studio/bg/strip-tron.webp', 'w': 5792, 'h': 1024},
        'items': [dict(src='images/studio/tagom/nhua-245.webp', x=900, y=420, w=180, h=256, rot=0, flip=False,
                       layer='back', frame=False, kind='zone', zone={'act': 'phanloai'})],
        'udon': {'x': 5200, 'y': 560, 'w': 128, 'h': 140}, 'start': 700,
    }
    state = "[document.querySelector('.pl').dataset.plView, +(document.querySelector('.pl-clock-s') || {}).textContent, (document.querySelector('.pl-count') || {}).textContent, (document.querySelector('.pl-say') || {}).textContent]"
    for name, w, h in (('mobile', 390, 844), ('desktop', 1440, 900)):
        pg = await page(browser, db, w, h, GUIDE_OFF + "localStorage.setItem('gem-studio-intro','1');localStorage.setItem('gem-studio-intro-touch','1');sessionStorage.setItem('gem-scene','in');"
                        "localStorage.setItem('gem-pl', JSON.stringify({lv: 2}));"
                        "(() => { let s = 7; Math.random = () => (s = (s * 16807) % 2147483647) / 2147483647; })();")
        await pg.clock.install()
        await pg.goto(f'{BASE}/studio.html')
        await pg.wait_for_timeout(2500)
        await js_click(pg, '[data-thing-label]')
        await pg.wait_for_timeout(1500)
        # the poster's "Chơi phân loại": the first level not done yet
        await js_click(pg, '.pl-acts [data-pl-go="up"]')
        await pg.wait_for_timeout(300)
        g = await pg.evaluate("[document.querySelector('.pl').dataset.plView, !document.querySelector('.pl-guide').hidden, document.querySelector('.pl-ready').hidden]")
        check(g == ['nhanh', True, True], f'{name}: two levels done, the poster\'s button opens level 3, on how to play ({g})')
        await js_click(pg, '.pl-g-go')
        await pg.wait_for_timeout(100)
        it = await pg.evaluate("(() => { const id = document.querySelector('.pl-one [data-pl-item]').dataset.plItem; return GemPhanLoai.ITEMS.filter(x => x.id === id)[0].bin; })()")
        await js_click(pg, f'[data-pl-bin="{it}"]')
        r = await pg.evaluate("[document.querySelector('.pl-ready').hidden, document.querySelector('.pl-ready b').textContent, document.querySelector('.pl-count').textContent]")
        check(r == [False, '3', 'Đúng 0 · Sai 0'], f'{name}: 3, 2, 1 first: a bag does nothing yet ({r})')
        await pg.wait_for_timeout(2700)
        # a wrong bag: −3 s, the right bag lights up
        s0 = await pg.evaluate(state)
        it = await pg.evaluate("(() => { const id = document.querySelector('.pl-one [data-pl-item]').dataset.plItem; return GemPhanLoai.ITEMS.filter(x => x.id === id)[0].bin; })()")
        await js_click(pg, '[data-pl-bin="%s"]' % ('nilon-mem' if it != 'nilon-mem' else 'nilon-cung'))
        await pg.wait_for_timeout(100)
        s1 = await pg.evaluate(state)
        lit = await pg.evaluate(f"[document.querySelector('[data-pl-bin=\"{it}\"]').classList.contains('is-right'), (document.querySelector('.pl-minus') || {{}}).textContent]")
        check(s0[1] == 60 and s0[1] - s1[1] >= 3 and lit == [True, '−3 giây'] and s1[2] == 'Đúng 0 · Sai 1',
              f'{name}: a wrong bag: −3 s, the right bag lights up ({s0[1]} -> {s1[1]}, {lit}, {s1[2]})')
        await pg.wait_for_timeout(1000)
        for i in range(3):
            it = await pg.evaluate("(() => { const id = document.querySelector('.pl-one [data-pl-item]').dataset.plItem; return GemPhanLoai.ITEMS.filter(x => x.id === id)[0].bin; })()")
            await js_click(pg, f'[data-pl-bin="{it}"]')
            await pg.wait_for_timeout(500)
        # the last ten seconds: red; at nought, the end
        for _ in range(70):
            if (await pg.evaluate(state))[1] <= 9:
                break
            await pg.clock.run_for(1000)
        low = await pg.evaluate("document.querySelector('.pl-clock').classList.contains('is-low')")
        await pg.clock.run_for(11000)
        await pg.wait_for_timeout(200)
        end = await pg.evaluate("[document.querySelector('.pl').dataset.plView, document.querySelector('h2').textContent, document.querySelector('.pl-best').textContent, !!document.querySelector('.pl-acts [data-pl-go=\"ban\"]'), JSON.parse(localStorage.getItem('gem-pl'))]")
        check(low and end[:4] == ['end', 'Hết giờ! Bạn phân loại đúng 3 món', 'Kỷ lục của bạn: 3 món', True] and end[4]['lv'] == 3 and end[4]['b3'] == 3,
              f'{name}: red in the last ten seconds; time up: 3 right, the best kept, level 4 open ({low}, {end})')
        # level 4: the party table
        await js_click(pg, '.pl-acts [data-pl-go="ban"]')
        await pg.wait_for_timeout(300)
        await js_click(pg, '.pl-g-go')
        await pg.clock.run_for(2700)
        await pg.wait_for_timeout(100)
        things = await pg.evaluate("[...document.querySelectorAll('.pl-thing')].map(b => [b.dataset.plItem, b.querySelector('.pl-tn').textContent, [...b.querySelectorAll('.pl-chips i')].map(i => i.textContent)])")
        tagged = [x for x in things if x[2]]
        bottle = [x for x in things if len(x[2]) == 3][0]   # the water bottle or the cooking-oil one
        check(len(things) == 8 and len(tagged) >= 4 and bottle[1] in ('Chai nước', 'Chai dầu ăn') and bottle[2] == ['Còn nắp', 'Còn tem', 'Chưa bóp bẹp']
              and all(x[2] for x in things if x[1].startswith('Chai')),
              f'{name}: level 4: eight things, four or more to get ready (every bottle), the bottle three times ({[(x[1], x[2]) for x in things]})')
        k = bottle[0]
        tall = await pg.evaluate(f"""(() => {{ const b = document.querySelector('.pl-thing[data-pl-item="{k}"]').getBoundingClientRect(),
            o = [...document.querySelectorAll('.pl-thing:not(.is-bottle)')][0].getBoundingClientRect(); return b.height > o.height * 1.6; }})()""")
        async def tap(f):   # a point on the bottle's picture, f of its height down
            await pg.mouse.click(*(await pg.evaluate(f"""(() => {{ const r = document.querySelector('.pl-thing[data-pl-item="{k}"] .pl-pic img').getBoundingClientRect();
                return [r.left + r.width / 2, r.top + r.height * {f}]; }})()""")))
        await tap(0.9)   # below the label, the cap still on: picked, nothing done
        s0 = await pg.evaluate(state)
        await js_click(pg, '[data-pl-tool="rua"]')
        s1 = await pg.evaluate(state)
        await js_click(pg, '[data-pl-bin="nhua-1-de"]')
        await pg.wait_for_timeout(100)
        s3 = await pg.evaluate(state)
        tug = await pg.evaluate("[!document.querySelector('.pl-tug').hidden, document.querySelector('.pl-tug-say').textContent]")
        check(tall and s0[1] - s1[1] == 2 and 'không cần "Làm sạch"' in s1[3]
              and s1[1] - s3[1] == 5 and 'Chai còn nắp' in s3[3] and tug[0] and 'Chưa sửa soạn' in tug[1] and 'nhầm 2' in s3[2],
              f'{name}: the bottle two rows tall; a tool not needed −2 s, into a bag not ready −5 s and Udon ({tall}, {s0[1]}, {s1}, {s3}, {tug})')
        await pg.clock.run_for(3000)
        await tap(0.08)
        cap = await pg.evaluate("[...document.querySelectorAll('.pl-thing')].map(b => [b.querySelector('.pl-tn').textContent, b.classList.contains('is-sel')])")
        check(['Nắp chai', True] in cap and len(cap) == 9, f'{name}: the cap tapped off is a thing of its own on the table, picked ({cap})')
        await tap(0.5)
        left = await pg.evaluate(f"[[...document.querySelectorAll('.pl-thing[data-pl-item=\"{k}\"] .pl-chips i')].map(i => i.textContent), [...document.querySelectorAll('.pl-tn')].map(t => t.textContent).includes('Tem nhãn')]")
        check(left == [['Chưa bóp bẹp'], True], f'{name}: the label tapped off ({left})')
        # a drag onto a tool: a thing that needs one (a cup, a cushion, a bag)
        one = await pg.evaluate("""(() => { const T = {'Còn trà': 'rua', 'Còn vụn bánh': 'rua', 'Còn thức ăn': 'rua', 'Còn hơi': 'xep', 'Chưa gấp': 'gap'};
            const b = [...document.querySelectorAll('.pl-thing')].find(b => b.querySelector('.pl-chips i') && T[b.querySelector('.pl-chips i').textContent]);
            return [b.dataset.plItem, T[b.querySelector('.pl-chips i').textContent], b.querySelectorAll('.pl-chips i').length]; })()""")
        a = await center(pg, f'.pl-thing[data-pl-item="{one[0]}"] img')
        b = await center(pg, f'[data-pl-tool="{one[1]}"]')
        await pg.mouse.move(*a)
        await pg.mouse.down()
        await pg.mouse.move(a[0] + 20, a[1] + 20, steps=3)
        await pg.mouse.move(*b, steps=10)
        await pg.mouse.up()
        await pg.wait_for_timeout(200)
        done1 = await pg.evaluate(f"document.querySelectorAll('.pl-thing[data-pl-item=\"{one[0]}\"] .pl-chips i').length")
        # one step done per tool: the snack bag is cleaned first and still has to be folded
        check(done1 == one[2] - 1, f'{name}: a thing dragged onto its tool ({one}): that step done ({done1} left)')
        if name == 'mobile':
            await pg.screenshot(path=OUT / 'phanloai-ban-mobile.png')
        # the rest done right (the bottle's own steps: a tap on it)
        # food things come dirty about half the time: the food drawn on the
        # picture until "Làm sạch"; a clean one goes straight in
        food = await pg.evaluate("""[...document.querySelectorAll('.pl-thing')].filter(b => GemPhanLoai.DIRTY[b.querySelector('img').getAttribute('src').split('/').pop().replace('.webp', '')])
            .map(b => [b.dataset.plItem, [...b.querySelectorAll('.pl-chips i')].map(i => i.textContent).join(), !!b.querySelector('.pl-smear')])""")
        dirty = [f for f in food if f[1]]
        check(food and all((f[1] in ('Còn thức ăn', 'Còn vụn bánh')) == f[2] for f in food),
              f'{name}: food things on the table: the dirty ones tagged and drawn so, the rest clean ({food})')
        if dirty:
            await js_click(pg, f'.pl-thing[data-pl-item="{dirty[0][0]}"]')
            await js_click(pg, '[data-pl-tool="rua"]')
            after = await pg.evaluate(f"[!!document.querySelector('.pl-thing[data-pl-item=\"{dirty[0][0]}\"] .pl-smear'), document.querySelectorAll('.pl-thing[data-pl-item=\"{dirty[0][0]}\"] .pl-chips i').length]")
            check(after == [False, 0], f'{name}: "Làm sạch" on a dirty one: the food gone, nothing left to do ({after})')
        tools = {'Còn nắp': None, 'Còn tem': None, 'Chưa bóp bẹp': None, 'Còn trà': 'rua', 'Còn vụn bánh': 'rua', 'Còn thức ăn': 'rua', 'Còn hơi': 'xep', 'Chưa gấp': 'gap'}
        for _ in range(40):
            th = await pg.evaluate("""(() => { const b = document.querySelector('.pl-thing:not(.is-in)'); if (!b) return null;
                const src = b.querySelector('img').getAttribute('src').split('/').pop().replace('.webp', '');
                return [b.dataset.plItem, [...b.querySelectorAll('.pl-chips i')].map(i => i.textContent), src]; })()""")
            if not th:
                break
            await js_click(pg, f'.pl-thing[data-pl-item="{th[0]}"]')
            if th[1]:
                if tools[th[1][0]]:
                    await js_click(pg, f'[data-pl-tool="{tools[th[1][0]]}"]')
                await pg.wait_for_timeout(300)
                continue
            to = {'chai-bep': 'nhua-1-de', 'nap': 'nhua-245', 'tem': 'nilon-cung', 'tui-khi-xep': 'nilon-mem', 'goi-snack-gap': 'nilon-cung'}.get(th[2]) or \
                await pg.evaluate(f"GemPhanLoai.ITEMS.filter(i => i.id === '{th[2]}')[0].bin")
            await js_click(pg, f'[data-pl-bin="{to}"]')
            await pg.wait_for_timeout(350)
        await pg.clock.run_for(800)
        await pg.wait_for_timeout(200)
        won = await pg.evaluate("[document.querySelector('h2').textContent, document.querySelectorAll('.pl-end-stars svg.is-on').length, document.querySelector('.pl-end-p').textContent, !!document.querySelector('.pl-acts [data-pl-go=\"tiec\"]'), JSON.parse(localStorage.getItem('gem-pl'))]")
        check(won[0] == 'Bàn sạch bong!' and won[1] == 2 and 'nhầm 2 lần' in won[2] and won[3] and won[4]['lv'] == 4 and won[4]['b4']['s'] == 2,
              f'{name}: the table clear: two stars for two slips, level 5 open ({won})')
        # level 5: more land, each with its own time (the bar under it); too
        # late, into the bin (food scraps: no harm); five there and it overflows
        await js_click(pg, '.pl-acts [data-pl-go="tiec"]')
        await pg.wait_for_timeout(300)
        await js_click(pg, '.pl-g-go')
        await pg.clock.run_for(2700)
        n0 = await pg.evaluate("[document.querySelectorAll('.pl-thing').length, document.querySelectorAll('.pl-thing .pl-life i').length]")
        await pg.clock.run_for(9200)   # the first lands after 9 s
        n1 = await pg.evaluate("[document.querySelectorAll('.pl-thing').length, document.querySelector('.pl-count').textContent]")
        first = None
        for _ in range(90):
            v = await pg.evaluate(state)
            if v[0] != 'tiec':
                break
            if first is None and 'Không kịp' in v[3]:
                first = await pg.evaluate("[document.querySelector('.pl-say').textContent, +document.querySelector('.pl-meter-fill').getAttribute('height'), document.querySelector('.pl-count').textContent]")
                if name == 'mobile':
                    await pg.screenshot(path=OUT / 'phanloai-tiec-mobile.png')
            await pg.clock.run_for(1000)
        await pg.clock.run_for(1200)
        await pg.wait_for_timeout(100)
        lost = await pg.evaluate("[document.querySelector('h2').textContent, (document.querySelector('.pl-end-thung img') || {}).src || '', document.querySelectorAll('.pl-miss li').length, JSON.parse(localStorage.getItem('gem-pl')).b5 || null]")
        check(n0 == [6, 6] and n1[0] == 7 and 'Thùng rác 0/5' in n1[1] and 'sắp tới 9' in n1[1],
              f'{name}: level 5: six, each with its bar, then one more lands ({n0}, {n1})')
        check(first and 'chôn lấp' in first[0] and first[1] > 0 and 'Thùng rác 1/5' in first[2],
              f'{name}: too late: into the bin, the bin beside Udon fills ({first})')
        check(lost[0] == 'Thùng rác đầy ắp rồi!' and lost[1].endswith('thung-day.webp') and lost[2] >= 4 and lost[3] is None,
              f'{name}: left alone, the bin overflows: the picture, what went to landfill ({lost})')
        await js_click(pg, '.pl-acts [data-pl-go="hub"]')
        hub = await pg.evaluate("[...document.querySelectorAll('.pl-lv')].map(b => [b.disabled, b.querySelectorAll('.pl-stars svg.is-on').length, b.querySelector('.pl-lv-s') ? b.querySelector('.pl-lv-s').textContent : ''])")
        check([x[0] for x in hub] == [False] * 5 and hub[2][2] == 'Kỷ lục: 3 món' and hub[3][1] == 2,
              f'{name}: the hub: all open, the best of level 3, level 4\'s stars ({hub})')
        if name == 'desktop':
            await js_click(pg, '[data-pl-go="ban"]')
            await pg.clock.run_for(2700)
            await pg.screenshot(path=OUT / 'phanloai-ban-desktop.png')
        check(not pg.errors, f'{name}: no script errors {pg.errors}')
        await pg.context.close()
    # a table with food things both dirty and clean (seed 8): the dirty ones
    # tagged and drawn so; "Làm sạch" takes the food off
    pg = await page(browser, db, 390, 844, GUIDE_OFF + "localStorage.setItem('gem-studio-intro','1');localStorage.setItem('gem-studio-intro-touch','1');sessionStorage.setItem('gem-scene','in');"
                    "localStorage.setItem('gem-pl', JSON.stringify({lv: 4, chai: 1, sort: 1, nhanh: 1, ban: 1, tiec: 1}));"
                    "(() => { let s = 8; Math.random = () => (s = (s * 16807) % 2147483647) / 2147483647; })();")
    await pg.goto(f'{BASE}/studio.html')
    await pg.wait_for_timeout(2500)
    await js_click(pg, '[data-thing-label]')
    await pg.wait_for_timeout(1200)
    await js_click(pg, '.pl-back')
    await js_click(pg, '[data-pl-go="ban"]')
    await pg.wait_for_timeout(3300)
    food = await pg.evaluate("""[...document.querySelectorAll('.pl-thing')].filter(b => GemPhanLoai.DIRTY[b.querySelector('img').getAttribute('src').split('/').pop().replace('.webp', '')])
        .map(b => [b.dataset.plItem, [...b.querySelectorAll('.pl-chips i')].map(i => i.textContent).join(), !!b.querySelector('.pl-smear')])""")
    dirty = [f for f in food if f[2]]
    ok = bool(dirty) and len(dirty) < len(food) and all((f[1] in ('Còn thức ăn', 'Còn vụn bánh')) == f[2] for f in food)
    if dirty:
        await js_click(pg, f'.pl-thing[data-pl-item="{dirty[0][0]}"]')
        await js_click(pg, '[data-pl-tool="rua"]')
        after = await pg.evaluate(f"[!!document.querySelector('.pl-thing[data-pl-item=\"{dirty[0][0]}\"] .pl-smear'), document.querySelectorAll('.pl-thing[data-pl-item=\"{dirty[0][0]}\"] .pl-chips i').length]")
        ok = ok and after == [False, 0]
    check(ok, f'party food things: some dirty (tagged, food drawn on), some clean; "Làm sạch" takes the food off ({food})')
    check(not pg.errors, f'no script errors {pg.errors}')
    await pg.context.close()


async def racroi(browser, db):
    """Bất ngờ ngoài phố: litter falls on the street (js/racroi.js)."""
    print('racroi')
    SOON = "sessionStorage.setItem('gem-scene','out');sessionStorage.setItem('gem-bn', JSON.stringify({n: 0, left: 2}));"
    ON = GUIDE_OFF + "localStorage.setItem('gem-batngo','1');localStorage.setItem('gem-lang','vi');"
    BOXES = """[...document.querySelectorAll('.rr-item:not(.is-up)')].map(e => { const r = e.getBoundingClientRect();
        return [r.left, r.top, r.right, r.bottom]; })"""
    PX = "parseFloat(document.querySelector('.st-player').style.left)"
    STORE = "[JSON.parse(localStorage.getItem('gem-rac') || 'null'), JSON.parse(sessionStorage.getItem('gem-bn') || 'null')]"

    # A. a phone: it falls in view, clear of the corner buttons; a tap picks
    #    it up (not a walk), and the card has a message with a linked source
    pg = await page(browser, db, 393, 852, ON + SOON)
    await pg.goto(f'{BASE}/studio.html')
    await pg.wait_for_timeout(3800)
    boxes = await pg.evaluate(BOXES)
    bar = await pg.evaluate("(document.querySelector('.rr-bar') || {}).textContent || ''")
    check(boxes and 'rác' in bar, f'phone: litter falls on the street and the strip says so ({len(boxes)} · {bar!r})')
    cart = await pg.evaluate("(() => { const e = document.querySelector('.gb-widget'); if (!e) return null; const r = e.getBoundingClientRect(); return [r.left, r.top]; })()")
    check(all(b[0] >= 0 and b[2] <= 393 and b[3] <= 852 for b in boxes) and
          (not cart or all(b[2] <= cart[0] for b in boxes)) and all(b[0] >= 64 for b in boxes),
          f'phone: every piece in view, clear of the cart and "?" ({[[round(v) for v in b] for b in boxes]}, cart {cart})')
    apart = all(abs((a[0] + a[2]) / 2 - (b[0] + b[2]) / 2) >= 0.8 * min(a[3] - a[1], b[3] - b[1])
                for i, a in enumerate(boxes) for b in boxes[i + 1:])
    check(apart, 'phone: the pieces do not lie on top of each other')
    check(all(b[3] - b[1] >= 40 for b in boxes), f'phone: big enough for a finger ({[round(b[3] - b[1]) for b in boxes]})')
    x0 = await pg.evaluate(PX)
    for _ in range(len(boxes)):
        b = (await pg.evaluate(BOXES))[0]
        await pg.touchscreen.tap((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
        await pg.wait_for_timeout(250)
    await pg.wait_for_timeout(500)
    check(abs(await pg.evaluate(PX) - x0) < 2, 'phone: tapping litter does not walk the character')
    card = await pg.evaluate("""(() => { const c = document.querySelector('.rr-card'); if (!c) return null; const a = c.querySelector('.rr-src a');
        return [c.querySelector('.rr-text') && c.querySelector('.rr-text').textContent, a && a.href, a && a.target, a && a.rel, c.querySelector('.rr-count').textContent]; })()""")
    check(card and card[0] and card[1].startswith('https://') and card[2] == '_blank' and 'noopener' in card[3] and str(len(boxes)) in card[4],
          f'phone: all picked → a message with its source linked, and the count ({card})')
    rac, bnst = await pg.evaluate(STORE)
    check(rac and rac['n'] == len(boxes) and len(rac['seen']) == 1 and bnst['n'] == 1 and 50 <= bnst['left'] <= 120,
          f'phone: the count is kept; the next one is 1–2 min away ({rac}, {bnst})')
    check(10 <= bnst.get('max', 0) <= 15, f'phone: this visit has room for 10–15 falls ({bnst})')
    await pg.screenshot(path=OUT / 'racroi-phone-card.png')
    await js_click(pg, '.rr-close')
    await pg.wait_for_timeout(300)
    check(await pg.evaluate("document.querySelectorAll('.rr-card,.rr-bar,.rr-item').length") == 0, 'phone: closing the card tidies it all away')
    check(not pg.errors, f'phone: no script errors {pg.errors}')
    await pg.context.close()

    # B. a desktop, too slow: Udon runs in, tugs, the character is pulled
    #    back to the litter; Udon waits there till it is picked
    pg = await page(browser, db, 1440, 900, ON + SOON)
    await pg.goto(f'{BASE}/studio.html')
    await pg.wait_for_timeout(3800)
    n = len(await pg.evaluate(BOXES))
    x0 = await pg.evaluate(PX)
    await pg.wait_for_function("document.querySelector('.rr-tug')", timeout=(11 + 3 * n) * 1000)
    say = await pg.evaluate("document.querySelector('.rr-tug-say').textContent")
    check(n and say and '{' not in say, f'desktop: time up → Udon tugs, with a line ({say!r})')
    await pg.screenshot(path=OUT / 'racroi-desktop-tug.png')
    await pg.wait_for_timeout(3400)
    st = await pg.evaluate("[(document.querySelector('.rr-udon') || {}).className, document.querySelector('.rr-bar').classList.contains('is-late'), !!document.querySelector('.rr-tug')]")
    x1 = await pg.evaluate(PX)
    check('is-sit' in (st[0] or '') and st[1] and not st[2], f'desktop: then he sits by the litter, the strip says he waits ({st})')
    check(abs(x1 - x0) > 20, f'desktop: the character was pulled ({x0:.0f} → {x1:.0f})')
    await pg.screenshot(path=OUT / 'racroi-desktop-wait.png')
    for _ in range(n):
        await js_click(pg, '.rr-item:not(.is-up)')
        await pg.wait_for_timeout(200)
    await pg.wait_for_timeout(400)
    check(await pg.evaluate("!!document.querySelector('.rr-card .rr-src a')"), 'desktop: picked late still gives a message')
    check(not pg.errors, f'desktop: no script errors {pg.errors}')
    await pg.context.close()

    # C. going in while it lies there: gone, nothing counted, it comes again later
    pg = await page(browser, db, 1440, 900, ON + SOON)
    await pg.goto(f'{BASE}/studio.html')
    await pg.wait_for_timeout(3800)
    check(await pg.evaluate("document.querySelectorAll('.rr-item').length") > 0, 'in: litter is down before going in')
    await js_click(pg, '.st-hot[data-hot="enter"]')
    await pg.wait_for_timeout(3000)
    rac, bnst = await pg.evaluate(STORE)
    check(await pg.evaluate("document.querySelectorAll('.rr-item,.rr-bar,.rr-udon,.rr-tug').length") == 0 and bnst['n'] == 0 and not rac,
          f'in: going in clears it, nothing counted ({rac}, {bnst})')
    await pg.wait_for_timeout(2500)
    check(await pg.evaluate("document.querySelectorAll('.rr-item').length") == 0, 'in: nothing falls indoors')
    await pg.context.close()

    # D. "Bất ngờ ngoài phố" off (in the "?" sheet): nothing falls
    pg = await page(browser, db, 1440, 900, ON + "sessionStorage.setItem('gem-scene','out');sessionStorage.setItem('gem-bn', JSON.stringify({n: 0, left: 4}));")
    await pg.goto(f'{BASE}/studio.html')
    await pg.wait_for_timeout(1200)
    await pg.click('.st-help-b')
    await pg.wait_for_timeout(400)
    sw = await pg.evaluate("(() => { const b = document.querySelector('[data-bn-toggle]'); return b && [b.closest('.st-bn').textContent, b.getAttribute('aria-checked')]; })()")
    check(sw and 'Bất ngờ ngoài phố' in sw[0] and sw[1] == 'true', f'off: the "?" sheet has the switch, on ({sw})')
    await js_click(pg, '[data-bn-toggle]')
    sw = await pg.evaluate("[document.querySelector('[data-bn-toggle]').getAttribute('aria-checked'), localStorage.getItem('gem-batngo')]")
    check(sw == ['false', '0'], f'off: one tap turns it off, and it is kept ({sw})')
    await pg.keyboard.press('Escape')
    await pg.wait_for_timeout(6000)
    check(await pg.evaluate("document.querySelectorAll('.rr-item,.rr-bar').length") == 0, 'off: nothing falls')
    await pg.context.close()

    # E. the hundredth piece: a badge on the card, and the book in Tủ sưu tầm
    pg = await page(browser, db, 1440, 900, ON + SOON +
                    "if (!sessionStorage.getItem('rr-t')) { sessionStorage.setItem('rr-t','1'); localStorage.setItem('gem-rac', JSON.stringify({n: 99, seen: ['tg-01'], badges: []})); }")
    await pg.goto(f'{BASE}/studio.html')
    # two pieces fall this time (Math.random held low while it falls): the
    # badge comes with the first piece and must still be on the card
    await pg.evaluate("window.__rnd = Math.random; Math.random = () => 0.1")
    await pg.wait_for_function("document.querySelector('.rr-item')", timeout=8000)
    await pg.evaluate("Math.random = window.__rnd")
    await pg.wait_for_timeout(1500)
    n = len(await pg.evaluate(BOXES))
    check(n == 2, f'badge: two pieces fell ({n})')
    for _ in range(n):
        await js_click(pg, '.rr-item:not(.is-up)')
        await pg.wait_for_timeout(200)
    await pg.wait_for_timeout(400)
    c = await pg.evaluate("(() => { const c = document.querySelector('.rr-card'); return c && [!!c.querySelector('.rr-card-badge svg'), c.textContent]; })()")
    check(c and c[0] and 'Lá non' in c[1], f'badge: 100 picked → "Lá non" on the card ({c and c[1][:80]!r})')
    rac = (await pg.evaluate(STORE))[0]
    check(rac['badges'] == [100] and 'tg-01' in rac['seen'] and len(rac['seen']) == 2, f'badge: kept, and a new message (unseen first) ({rac})')
    await js_click(pg, '.rr-close')
    await js_click(pg, '[data-go="tu"]')
    await pg.wait_for_timeout(3500)
    tu = await pg.evaluate("(document.querySelector('.tu-rac') || {}).textContent || ''")
    check(str(99 + n) in tu, f'Tủ: the count shows ({tu!r})')
    await js_click(pg, '[data-tu-book]')
    await pg.wait_for_timeout(1200)
    book = await pg.evaluate("[document.querySelectorAll('.rr-list li').length, document.querySelectorAll('.rr-badges li').length, [...document.querySelectorAll('.rr-list a')].every(a => a.href.startsWith('https://') && a.target === '_blank')]")
    check(book == [2, 1, True], f'Tủ: the book lists both messages with sources, and the badge ({book})')
    # every message: both languages, a source to open, a category with a name
    msgs = await pg.evaluate("window.GemRacRoi.MSGS.map(m => [m.id, m.cat, !!(m.vi && m.en && m.source), m.url])")
    src = (ROOT / 'js' / 'racroi.js').read_text(encoding='utf-8')
    bad = [m[0] for m in msgs if not m[2] or not m[3].startswith('https://') or f"'rr.cat.{m[1]}'" not in src]
    check(len(msgs) >= 40 and not bad and len({m[0] for m in msgs}) == len(msgs),
          f'messages: {len(msgs)}, each with VI + EN, an https source and a named category, ids unique ({bad})')
    await pg.screenshot(path=OUT / 'racroi-tu.png')
    check(not pg.errors, f'badge: no script errors {pg.errors}')
    await pg.context.close()


async def home_video(browser, db):
    """The home page (18/11/2026): the Studio 2D block right under the hero, with
    the preview video tools/studio-trailer.py makes. A phone gets the portrait one,
    a computer the landscape one, in the page's language; it plays muted on screen,
    pauses off it and on its button; asked for less motion: the first frame and a
    play button, nothing fetched until the button."""
    print('homevideo')
    files = [f'video/studio-2d-{s}-{l}.mp4' for s in ('doc', 'ngang') for l in ('vi', 'en')]
    files += [f'images/studio/studio-2d-{s}-{l}.webp' for s in ('doc', 'ngang') for l in ('vi', 'en')]
    big = [f for f in files if not (ROOT / f).exists() or (ROOT / f).stat().st_size > 3_500_000]
    check(not big, f'the four videos and their first frames are there, each video under 3.5 MB ({big})')
    STATE = """() => { const b = document.querySelector('.studio-teaser-media'), v = b.querySelector('video');
      return [v.getAttribute('src'), v.paused, b.classList.contains('is-on'), document.querySelector('.studio-teaser-play').getAttribute('aria-label')]; }"""
    TO = "scrollTo({top: document.querySelector('.studio-teaser').getBoundingClientRect().top + scrollY - 80, behavior: 'instant'})"
    for lang, w, h, shape in (('vi', 390, 844, 'doc'), ('en', 1440, 900, 'ngang')):
        pg = await page(browser, db, w, h, f"localStorage.setItem('gem-lang','{lang}');localStorage.setItem('gem-lang-hint','dismissed');")
        await pg.goto(f'{BASE}/index.html')
        await pg.wait_for_timeout(500)
        first = await pg.evaluate("[...document.querySelectorAll('main > section, body > section')].slice(0, 3).map(s => s.querySelector('.hero-grid, .studio-teaser, .season-banner') ? s.querySelector('.hero-grid, .studio-teaser, .season-banner').className : s.className)")
        check(first[:3] == ['hero-grid', 'studio-teaser', 'season-banner'], f'{lang} {w}: the hero, then Studio 2D, then Season 02 ({first})')
        before = await pg.evaluate(STATE)
        check(before[0] is None, f'{lang} {w}: nothing fetched while the block is far below ({before[0]})')
        await pg.evaluate(TO)
        try:
            await pg.wait_for_function("document.querySelector('.studio-teaser-media').classList.contains('is-on')", timeout=15000)
        except Exception:
            pass
        on = await pg.evaluate(STATE)
        check(on[0] == f'video/studio-2d-{shape}-{lang}.mp4' and not on[1] and on[2], f'{lang} {w}: on screen its own video plays ({on})')
        await pg.screenshot(path=OUT / f'home-video-{lang}-{w}.png')
        await pg.click('.studio-teaser-play')
        await pg.wait_for_timeout(200)
        paused = await pg.evaluate(STATE)
        await pg.click('.studio-teaser-play')
        await pg.wait_for_timeout(400)
        again = await pg.evaluate(STATE)
        check(paused[1] and paused[3] != on[3] and not again[1], f'{lang} {w}: the button pauses it and plays it again ({paused[3]!r})')
        await pg.evaluate("scrollTo({top: document.body.scrollHeight, behavior: 'instant'})")
        await pg.wait_for_timeout(500)
        check((await pg.evaluate(STATE))[1], f'{lang} {w}: scrolled away, it pauses')
        check(not pg.errors, f'{lang} {w}: no script errors {pg.errors}')
        await pg.context.close()
    ctx = await browser.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, reduced_motion='reduce')
    await ctx.add_init_script("localStorage.setItem('gem-lang','vi');localStorage.setItem('gem-lang-hint','dismissed');")
    pg = await ctx.new_page()
    await pg.goto(f'{BASE}/index.html')
    await pg.evaluate(TO)
    await pg.wait_for_timeout(1200)
    calm = await pg.evaluate(STATE)
    shown = await pg.evaluate("document.querySelector('.studio-teaser-media img').currentSrc")
    check(calm[0] is None and calm[1] and calm[3] == 'Phát video' and shown.endswith('studio-2d-doc-vi.webp'),
          f'less motion: the first frame and a play button, no video fetched ({calm}, {shown})')
    big = await pg.evaluate("""(() => { const b = document.querySelector('.studio-teaser-play').getBoundingClientRect(), m = document.querySelector('.studio-teaser-media').getBoundingClientRect();
        return [Math.round(b.width), Math.abs(b.left + b.width / 2 - m.left - m.width / 2) < 2 && Math.abs(b.top + b.height / 2 - m.top - m.height / 2) < 2]; })()""")
    check(big[0] >= 80 and big[1], f'less motion: the play button is big, in the middle (Anna 18/11: the corner one was hard to find) ({big})')
    await ctx.close()


async def main(which):
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')   # a Windows console's code page has no Vietnamese
    OUT.mkdir(exist_ok=True)
    srv = serve()
    db = FakeDB()
    async with async_playwright() as p:
        browser = await launch(p)
        for name, fn in (('street', street), ('wear', wear), ('shop', shop), ('spots', spots), ('editor', editor),
                         ('library', library), ('product', product), ('prodlib', prodlib), ('workshop', workshop), ('design', design), ('catalog', catalog), ('kinds', kinds),
                         ('layers', layers), ('zones', zones), ('cart', cart), ('choices', choices), ('kitlevel', kit_levels), ('kittabs', kit_tabs), ('zither', zither), ('guide', guide), ('vai', vai), ('tui', tui), ('kho', kho), ('guidance', guidance), ('onefab', onefab), ('mau', mau), ('phoi', phoi), ('thudo', thudo), ('taggroup', taggroup), ('phanloai', phanloai), ('phanloai_lv', phanloai_lv), ('racroi', racroi), ('plphone', plphone), ('order', order_form), ('tien', tien), ('slow', slow), ('launch', launch_bits), ('topbar', topbar), ('motion', motion),
                         ('phone', phone), ('taps', taps), ('homevideo', home_video)):
            if which in (None, name):
                await fn(browser, db)
        await browser.close()
    srv.shutdown()
    print(f'\nscreenshots: {OUT}')
    if failures:
        sys.exit(f'{len(failures)} failed')
    print('all ok')


if __name__ == '__main__':
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else None))

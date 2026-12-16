// Edge Function `notify` — mails every staff member when a new order,
// workshop booking or memo-board note comes in; for Việc (tasks) it mails the
// person a task was given to (kind 'task') and sends the 8:00 reminder
// (kind 'digest', one call per staff member, see tasks_digest_kick()).
//
// Called by the database (triggers notify_new / tasks_notify_assign, pg_cron
// → pg_net), never by the site.
// Deployed with verify_jwt = false; instead:
//   - header x-notify-secret must match the secret kept in Vault
//     (public.notify_secret(), service_role only)
//   - public.notify_payload() hands out each record once (notify_log) and
//     only if it is less than an hour old; it is also the only way this
//     function reads data — no table grants for service_role.
//
// Secrets (Supabase → Edge Functions → Secrets), set by hand, never in repo:
//   GMAIL_USER          the Gmail address that sends
//   GMAIL_APP_PASSWORD  a Gmail "App password" (16 letters), not the login
//   NOTIFY_TO           optional, comma-separated: overrides the staff list
//                       (order / booking / note only; Việc mails always go
//                       to the one person they are about)
// SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY are provided by Supabase.

import { SMTPClient } from 'https://deno.land/x/denomailer@1.6.0/mod.ts';

const BASE = Deno.env.get('SUPABASE_URL')!;
const KEY = Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!;
const ADMIN = 'https://gemchamsac.com/admin.html';
const TZ = 'Asia/Ho_Chi_Minh';

async function rpc(name: string, args: Record<string, unknown> = {}) {
  const r = await fetch(`${BASE}/rest/v1/rpc/${name}`, {
    method: 'POST',
    headers: { apikey: KEY, Authorization: `Bearer ${KEY}`, 'Content-Type': 'application/json' },
    body: JSON.stringify(args),
  });
  const text = await r.text();
  if (!r.ok) throw new Error(`${name}: ${r.status} ${text}`);
  return text ? JSON.parse(text) : null;
}

const esc = (s: unknown) => String(s ?? '')
  .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const vnd = (n: number | null) => n == null ? 'Liên hệ' : Number(n).toLocaleString('vi-VN') + 'đ';
const when = (iso: string) => new Date(iso).toLocaleString('vi-VN', {
  timeZone: TZ, weekday: 'long', day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit',
});

type Section = { head: string; items: string[] };
type Mail = {
  subject: string; lines: [string, string][]; body?: string;
  sections?: Section[]; link?: string; linkText?: string;
};

const STATUS: Record<string, string> = {
  todo: 'Chưa làm', doing: 'Đang làm', waiting: 'Chờ người khác', done: 'Xong',
};
const GRP: Record<string, string> = {
  event: 'Sự kiện', product: 'Sản phẩm', media: 'Truyền thông', partner: 'Đối tác', ops: 'Vận hành',
};
const VIEC = ADMIN + '#viec';
// '2026-12-20' → '20/12/2026' (dates come from the database as plain days).
const day = (d: string | null) => d ? d.split('-').reverse().join('/') : '';
const dm = (d: string) => day(d).slice(0, 5);

function addDays(d: string, n: number) {
  const t = new Date(d + 'T00:00:00Z');
  t.setUTCDate(t.getUTCDate() + n);
  return t.toISOString().slice(0, 10);
}

function composeTask(d: any): Mail {
  return {
    subject: `[Gem] Việc mới: ${d.title}${d.due_on ? ' · hạn ' + dm(d.due_on) : ''}`,
    lines: [
      ['Việc', d.title],
      ['Người giao', d.by || 'không rõ'],
      ['Hạn', d.due_on ? day(d.due_on) : 'Chưa có hạn'],
      ['Trạng thái', STATUS[d.status] || d.status],
      ...(d.grp ? [['Nhóm', GRP[d.grp] || d.grp] as [string, string]] : []),
      ...(d.link ? [['Link', d.link] as [string, string]] : []),
    ],
    body: d.note || '',
    link: VIEC, linkText: 'Mở tab Việc',
  };
}

function composeDigest(d: any): Mail {
  const today: string = d.today, tomorrow = addDays(today, 1);
  const items: any[] = d.items || [];
  const all = d.mode === 'all';
  const line = (t: any) => {
    const bits = [t.title];
    if (all || t.who == null) bits.push(t.who || 'chưa giao');
    bits.push(STATUS[t.status] || t.status);
    if (t.late > 0) bits.push(`trễ ${t.late} ngày (hạn ${dm(t.due_on)})`);
    else if (t.due_on && t.due_on > tomorrow) bits.push('hạn ' + dm(t.due_on));
    return bits.join(' · ');
  };
  const pick = (f: (t: any) => boolean) => items.filter(f).map(line);
  const groups: Section[] = [
    { head: 'Quá hạn', items: pick((t) => t.late > 0) },
    { head: 'Hạn hôm nay', items: pick((t) => t.due_on === today) },
    { head: 'Hạn ngày mai', items: pick((t) => t.due_on === tomorrow) },
    ...(all ? [
      { head: 'Sắp tới', items: pick((t) => t.due_on && t.due_on > tomorrow) },
      { head: 'Chưa có hạn', items: pick((t) => !t.due_on) },
    ] : []),
  ].filter((g) => g.items.length);

  const late = items.filter((t) => t.late > 0).length;
  const parts = all
    ? [`${items.length} việc chưa xong`, late ? `${late} quá hạn` : '']
    : [late ? `${late} quá hạn` : '',
       groups.find((g) => g.head === 'Hạn hôm nay') ? `${pick((t) => t.due_on === today).length} hôm nay` : '',
       groups.find((g) => g.head === 'Hạn ngày mai') ? `${pick((t) => t.due_on === tomorrow).length} ngày mai` : ''];
  return {
    subject: `[Gem] ${all ? 'Tổng việc' : 'Việc'} ${dm(today)}: ${parts.filter(Boolean).join(' · ')}`,
    lines: [],
    sections: groups,
    link: VIEC, linkText: 'Mở tab Việc',
  };
}

function compose(kind: string, d: any): Mail {
  if (kind === 'task') return composeTask(d);
  if (kind === 'digest') return composeDigest(d);
  if (kind === 'order') {
    const items = d.items || [];
    const n = items.reduce((s: number, it: any) => s + it.qty, 0);
    const pay = ({ cod: 'Trả khi nhận (COD)', qr: 'Chuyển khoản QR' } as Record<string, string>)[d.payment_method]
      || 'Chưa chọn / chờ duyệt thiết kế';
    return {
      subject: `[Gem] Đơn mới ${d.code} · ${d.name} · ${n} món`,
      lines: [
        ['Mã đơn', d.code], ['Khách', d.name], ['SĐT', d.phone], ['Địa chỉ', d.address || '—'],
        ['Thanh toán', pay],
        ['Tạm tính', vnd(d.subtotal) + (d.has_unpriced ? ' (+ món "Liên hệ")' : '')],
        ['Món', items.map((it: any) => `${it.name}${it.option ? ' · ' + it.option : ''} × ${it.qty} — ${it.price == null ? 'Liên hệ' : vnd(it.price * it.qty)}`).join('\n')],
      ],
      body: d.note || '',
    };
  }
  if (kind === 'booking') {
    const at = d.starts_at ? when(d.starts_at) : '—';
    return {
      subject: `[Gem] Đặt workshop: ${d.workshop || 'Workshop'} · ${at} · ${d.name} (${d.seats} người)`,
      lines: [
        ['Mã', d.code], ['Workshop', d.workshop || '—'], ['Buổi', at],
        ['Khách', d.name], ['SĐT', d.phone], ['Email', d.email || '—'], ['Số người', String(d.seats)],
      ],
      body: d.note || '',
    };
  }
  return {
    subject: `[Gem] Lời nhắn mới chờ duyệt${d.name ? ' · ' + d.name : ''}`,
    lines: [['Tên', d.name || 'Không ghi tên']],
    body: d.body,
  };
}

function render(m: Mail) {
  const link = m.link || ADMIN, linkText = m.linkText || 'Mở trang quản trị';
  const secText = (m.sections || []).map((g) => `${g.head}:\n` + g.items.map((i) => `• ${i}`).join('\n')).join('\n\n');
  const text = m.lines.map(([k, v]) => `${k}: ${v}`).join('\n') +
    (secText ? (m.lines.length ? '\n\n' : '') + secText : '') +
    (m.body ? `\n\nGhi chú / nội dung:\n${m.body}` : '') + `\n\n${linkText}: ${link}\n`;
  // Customer-typed text: escaped, never raw HTML.
  const html = '<div style="font-family:Arial,sans-serif;font-size:15px;color:#3D4A2E;line-height:1.5">' +
    (m.lines.length ? '<table cellpadding="4" style="border-collapse:collapse">' +
      m.lines.map(([k, v]) => `<tr><td style="color:#8A8674;vertical-align:top">${esc(k)}</td>` +
        `<td style="white-space:pre-line">${esc(v)}</td></tr>`).join('') + '</table>' : '') +
    (m.sections || []).map((g) => `<p style="margin:16px 0 4px;font-weight:bold">${esc(g.head)}</p>` +
      '<ul style="margin:0;padding-left:20px">' + g.items.map((i) => `<li>${esc(i)}</li>`).join('') + '</ul>').join('') +
    (m.body ? `<p style="white-space:pre-line;background:#FBF6EE;padding:12px;border-radius:8px">${esc(m.body)}</p>` : '') +
    `<p><a href="${link}" style="background:#87965A;color:#fff;padding:10px 16px;border-radius:999px;text-decoration:none">${esc(linkText)}</a></p></div>`;
  // denomailer's quoted-printable breaks long lines in the middle of a UTF-8
  // character ("Mở trang quản trị" arrived as "que1�£n"), so every non-ASCII
  // character in the HTML part goes out as a numeric entity: plain ASCII
  // can't be split wrong.
  return { text, html: asciiHtml(html) };
}

// denomailer turns a non-ASCII subject into one quoted-printable word and
// breaks it with "=\r\n" after 74 characters: in a header that ends the
// header block, so a long Vietnamese subject ("[Gem] Việc mới: ...") arrived
// broken with the headers spilled into the body. It leaves a plain-ASCII
// subject alone, so we encode it ourselves: RFC 2047 base64 words of at most
// 36 bytes (header lines stay under 78), folded with "\r\n " (a valid header
// fold), after an ASCII lead so the result never starts with "=?".
function encodeSubject(s: string) {
  s = s.replace(/[\r\n\t]+/g, ' ').trim();
  const lead = '[Gem] ';
  const rest = s.startsWith(lead) ? s.slice(lead.length) : s;
  if (!/[^\x20-\x7e]/.test(rest)) return lead + rest;
  const enc = new TextEncoder();
  const words: string[] = [];
  let chunk: number[] = [];
  const flush = () => {
    if (chunk.length) words.push(`=?utf-8?B?${btoa(String.fromCharCode(...chunk))}?=`);
    chunk = [];
  };
  for (const ch of rest) {
    const b = enc.encode(ch);
    if (chunk.length + b.length > 36) flush();
    chunk.push(...b);
  }
  flush();
  return lead + words.join('\r\n ');
}

function asciiHtml(s: string) {
  let out = '';
  for (const ch of s) {
    const cp = ch.codePointAt(0)!;
    out += cp < 128 ? ch : `&#${cp};`;
  }
  return out;
}

Deno.serve(async (req) => {
  if (req.method !== 'POST') return new Response('method', { status: 405 });

  const secret = await rpc('notify_secret').catch(() => null);
  if (!secret || req.headers.get('x-notify-secret') !== secret) return new Response('forbidden', { status: 403 });

  let kind = '', id = '';
  try { ({ kind, id } = await req.json()); } catch { /* checked below */ }
  if (!['order', 'booking', 'note', 'task', 'digest'].includes(kind) || !/^[0-9a-f-]{36}$/.test(id)) {
    return new Response('bad input', { status: 400 });
  }

  const user = Deno.env.get('GMAIL_USER'), pass = Deno.env.get('GMAIL_APP_PASSWORD');
  if (!user || !pass) {
    console.warn('notify: GMAIL_USER / GMAIL_APP_PASSWORD not set, skipping', kind, id);
    return new Response('not configured');
  }

  const p = await rpc('notify_payload', { p_kind: kind, p_id: id });
  if (!p || !p.data) return new Response(JSON.stringify(p));   // dup / old / not_found

  // NOTIFY_TO only replaces the shop-wide list; a Việc mail is for one person.
  const shopWide = ['order', 'booking', 'note'].includes(kind);
  const fixed = shopWide ? (Deno.env.get('NOTIFY_TO') || '').split(',').map((s) => s.trim()).filter(Boolean) : [];
  const to: string[] = fixed.length ? fixed : (p.to || []);
  if (!to.length) { console.warn('notify: no recipients'); return new Response('no recipients'); }

  const mail = compose(kind, p.data);
  const { text, html } = render(mail);
  const client = new SMTPClient({
    connection: { hostname: 'smtp.gmail.com', port: 465, tls: true, auth: { username: user, password: pass } },
  });
  try {
    await client.send({ from: `Gem Chạm Sắc <${user}>`, to, subject: encodeSubject(mail.subject), content: text, html });
  } catch (e) {
    console.error('notify: send failed', kind, id, String(e));
    await rpc('notify_unclaim', { p_kind: kind, p_id: p.ref || id }).catch(() => {});   // digest claims a per-day ref
    return new Response('send failed', { status: 502 });
  } finally {
    try { await client.close(); } catch { /* ignore */ }
  }
  return new Response('sent');
});

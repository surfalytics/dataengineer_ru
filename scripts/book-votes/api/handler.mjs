// API оценок книг dataengineer.ru.
// В облаке это Yandex Cloud Function за API Gateway, локально: dev-server.mjs.
// Хранилище передаётся снаружи: store-memory.mjs (локально и в тестах) или YDB (в облаке).
//
// Защита от ботов, по порядку проверки:
// 1. Origin: запросы только со страниц сайта.
// 2. Proof-of-work (ALTCHA): браузер решает задачу, на каждую оценку новая задача.
// 3. Задача одноразовая и живёт 10 минут. Голос не раньше чем через 1 с после выдачи задачи.
// 4. Лимит по IP: не больше 30 оценок в сутки.
// 5. Лимит по сети (/24 для IPv4, /56 для IPv6): не больше 3 разных браузеров на одну книгу.
// 6. Книга должна быть в каталоге сайта (isBook, список /books.json), иначе боты засоряют базу.
// IP не хранится: только HMAC-хеш с секретом. Хеш IP живёт сутки, хеш сети хранится с голосом.
import { createHmac } from 'node:crypto';
import { isIP } from 'node:net';
import { createChallenge, randomInt, verifySolution } from 'altcha-lib';
import { deriveKey } from 'altcha-lib/algorithms/sha';

export const RULES = {
  challengeTtlSec: 600, // задача действует 10 минут
  minAgeMs: 1000, // голос принимаем не раньше чем через 1 с после выдачи задачи
  counterMin: 20_000, // сложность proof-of-work: столько хешей перебирает браузер (~0,1 с на ноутбуке)
  counterMax: 50_000,
  ipVotesPerDay: 30, // оценок в сутки с одного IP
  votersPerNetBook: 3, // разных браузеров на одну книгу из одной сети
  maxBodyBytes: 4096,
};

const BOOK_RE = /^[a-z0-9][a-z0-9-]{1,80}$/;
const VOTER_RE = /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/;

// isBook(slug): есть ли книга на сайте (createBookCheck). Без него принимаем любой slug по формату.
export function createHandler({ store, secret, origins, isBook, now = () => Date.now() }) {
  if (!secret || secret.length < 32) throw new Error('VOTES_SECRET: нужен секрет не короче 32 символов');
  const allowed = new Set(origins);
  // Из одного секрета получаем отдельные ключи для задач и для хешей.
  const hmac = (label, value) => createHmac('sha256', secret).update(`${label}\n${value}`).digest('hex');
  const powSecret = hmac('pow', 'v1');

  async function challenge() {
    const t = now();
    return createChallenge({
      algorithm: 'SHA-256',
      cost: 1,
      counter: randomInt(RULES.counterMax, RULES.counterMin),
      deriveKey,
      hmacSignatureSecret: powSecret,
      expiresAt: Math.floor(t / 1000) + RULES.challengeTtlSec,
      data: { t },
    });
  }

  // Возвращает null, если задача решена честно, иначе код ошибки.
  async function checkPow(pow) {
    const challenge = pow?.challenge;
    const solution = pow?.solution;
    if (!challenge?.parameters || !challenge.signature || !solution) return 'pow_missing';
    const p = challenge.parameters;
    if (!(Number(p.expiresAt) * 1000 > now())) return 'pow_expired';
    const r = await verifySolution({ challenge, solution, deriveKey, hmacSignatureSecret: powSecret });
    if (r.expired) return 'pow_expired';
    if (!r.verified) return 'pow_invalid';
    // Подпись верна, значит время выдачи t задал сервер.
    if (!(now() - Number(p.data?.t) >= RULES.minAgeMs)) return 'too_fast';
    if (!(await store.useNonce(p.nonce, Number(p.expiresAt)))) return 'pow_reused';
    return null;
  }

  async function vote(event) {
    const raw = bodyText(event);
    if (Buffer.byteLength(raw) > RULES.maxBodyBytes) return [413, { error: 'too_large' }];
    let input;
    try {
      input = JSON.parse(raw);
    } catch {
      return [400, { error: 'bad_json' }];
    }
    const { book, stars, voter, pow } = input ?? {};
    if (
      typeof book !== 'string' || !BOOK_RE.test(book) ||
      !Number.isInteger(stars) || stars < 1 || stars > 5 ||
      typeof voter !== 'string' || !VOTER_RE.test(voter)
    ) {
      return [400, { error: 'bad_input' }];
    }
    if (isBook && !(await isBook(book))) return [400, { error: 'unknown_book' }];

    const powError = await checkPow(pow);
    if (powError) return [403, { error: powError }];

    const ip = sourceIp(event);
    if (!ip) return [400, { error: 'no_ip' }];
    const day = new Date(now()).toISOString().slice(0, 10);
    const ipKey = `ip:${day}:${hmac('ip', `${day}\n${ip}`).slice(0, 32)}`;
    if ((await store.hit(ipKey, 2 * 86400)) > RULES.ipVotesPerDay) return [429, { error: 'ip_limit' }];

    // Повторная оценка из того же браузера заменяет старую и лимит сети не тратит.
    const net = hmac('net', netPrefix(ip)).slice(0, 32);
    const prev = await store.getVote(book, voter);
    if (!prev && (await store.netVoters(book, net)) >= RULES.votersPerNetBook) {
      return [429, { error: 'net_limit' }];
    }
    const agg = await store.putVote({ book, voter, stars, net, at: now() });
    return [200, { ok: true, book, stars, votes: agg.votes, sum: agg.sum }];
  }

  return async function handler(event) {
    const origin = header(event, 'origin');
    const okOrigin = allowed.has(origin);
    const headers = {
      'Content-Type': 'application/json; charset=utf-8',
      'Cache-Control': 'no-store',
      ...(okOrigin ? { 'Access-Control-Allow-Origin': origin, Vary: 'Origin' } : {}),
    };
    const reply = (statusCode, body) => ({ statusCode, headers, body: JSON.stringify(body) });
    const method = String(event.httpMethod || '').toUpperCase();
    const route = '/' + String(event.path || event.url || '').split('?')[0].split('/').filter(Boolean).pop();

    try {
      // Сводка открыта: её забирает сборка сайта (без Origin).
      if (method === 'GET' && route === '/stats') return reply(200, { books: await store.stats() });
      if (!okOrigin) return reply(403, { error: 'origin' });
      if (method === 'OPTIONS') {
        return { statusCode: 204, headers: { ...headers, 'Access-Control-Allow-Methods': 'GET, POST', 'Access-Control-Max-Age': '86400' }, body: '' };
      }
      if (method === 'GET' && route === '/challenge') return reply(200, await challenge());
      if (method === 'POST' && route === '/vote') return reply(...(await vote(event)));
      return reply(404, { error: 'not_found' });
    } catch (err) {
      console.error(err);
      return reply(500, { error: 'server' });
    }
  };
}

// Проверка «книга есть на сайте». Список берём с сайта ({ books: [slug, ...] }) и держим 5 минут,
// так новые книги можно оценить сразу после деплоя сайта, без новой версии функции.
// Если список не загрузился, голос не блокируем: остальные проверки работают, через минуту пробуем снова.
export function createBookCheck(url, { fetchJson = getJson, ttlMs = 5 * 60_000, now = () => Date.now() } = {}) {
  if (!url) return undefined;
  let books = null;
  let nextLoad = 0;
  let loading = null;
  async function load() {
    try {
      const data = await fetchJson(url);
      if (!Array.isArray(data?.books) || data.books.length === 0) throw new Error('пустой список');
      books = new Set(data.books);
      nextLoad = now() + ttlMs;
    } catch (err) {
      console.warn(`Список книг ${url} недоступен: ${err.message}`);
      nextLoad = now() + 60_000;
    }
  }
  return async (slug) => {
    if (now() >= nextLoad) {
      loading ??= load().finally(() => (loading = null));
      await loading;
    }
    return books ? books.has(slug) : true;
  };
}

async function getJson(url) {
  const res = await fetch(url, { signal: AbortSignal.timeout(3000) });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}

function header(event, name) {
  const h = event.headers || {};
  const key = Object.keys(h).find((k) => k.toLowerCase() === name);
  return key ? String(h[key]) : '';
}

function bodyText(event) {
  const body = event.body || '';
  return event.isBase64Encoded ? Buffer.from(body, 'base64').toString('utf8') : body;
}

// API Gateway кладёт адрес клиента в requestContext.identity.sourceIp (берётся из соединения, не из заголовков).
function sourceIp(event) {
  const ip = String(event.requestContext?.identity?.sourceIp || '').replace(/^::ffff:(?=\d+\.)/, '');
  return isIP(ip) ? ip : '';
}

// Сеть клиента: /24 для IPv4, /56 для IPv6.
export function netPrefix(ip) {
  if (isIP(ip) === 4) return ip.split('.').slice(0, 3).join('.') + '.0/24';
  const [head, tail = ''] = ip.toLowerCase().split('::');
  const left = head ? head.split(':') : [];
  const right = tail ? tail.split(':') : [];
  const groups = [...left, ...Array(8 - left.length - right.length).fill('0'), ...right].map((g) => g.padStart(4, '0'));
  return `${groups.slice(0, 3).join(':')}:${groups[3].slice(0, 2)}00::/56`;
}


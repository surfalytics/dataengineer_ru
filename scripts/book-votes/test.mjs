// Тесты API оценок: честный голос и попытки накрутки.
//   node scripts/book-votes/test.mjs        хранилище в памяти, без сети и облака
//   node scripts/book-votes/test.mjs --ydb  те же проверки на YDB во временных таблицах test_<время>_*,
//                                           в конце таблицы удаляются. Подключение: README.md
import { randomUUID } from 'node:crypto';
import { solveChallenge } from 'altcha-lib';
import { deriveKey } from 'altcha-lib/algorithms/sha';
import { createBookCheck, createHandler, netPrefix, RULES } from './api/handler.mjs';
import { createMemoryStore } from './api/store-memory.mjs';

let store = createMemoryStore();
let cleanup = async () => {};
if (process.argv.includes('--ydb')) {
  const { connectYdb, createSchema, createYdbStore, dropSchema } = await import('./api/store-ydb.mjs');
  const { driver, sql } = connectYdb(process.env.YDB_CONNECTION_STRING);
  const prefix = `test_${Date.now()}_`;
  await createSchema(sql, prefix);
  store = createYdbStore(sql, { prefix });
  cleanup = async () => {
    await dropSchema(sql, prefix);
    driver.close();
  };
  console.log(`YDB: временные таблицы ${prefix}*\n`);
}

const SITE = 'https://dataengineer.ru';
const SECRET = 'test-secret-test-secret-test-secret-42';
let clock = Date.now();
const handler = createHandler({ store, secret: SECRET, origins: [SITE], now: () => clock });

const call = async (method, path, { body, origin = SITE, ip = '1.2.3.4' } = {}) => {
  const r = await handler({
    httpMethod: method,
    path,
    headers: origin ? { Origin: origin } : {},
    body: body === undefined ? '' : typeof body === 'string' ? body : JSON.stringify(body),
    requestContext: { identity: { sourceIp: ip } },
  });
  return { status: r.statusCode, ...JSON.parse(r.body || '{}') };
};

// Как браузер: берём задачу, решаем, ждём, отправляем.
const solveTimes = [];
async function pow({ wait = 2000 } = {}) {
  const challenge = await call('GET', '/challenge').then(({ status, ...c }) => c);
  const solution = await solveChallenge({ challenge, deriveKey });
  solveTimes.push(solution.time);
  clock += wait;
  return { challenge, solution };
}
const vote = async (book, stars, voter, opts = {}) =>
  call('POST', '/vote', { body: { book, stars, voter, pow: opts.pow ?? (await pow(opts)) }, ...opts });

const results = [];
async function check(name, fn) {
  try {
    await fn();
    results.push(['ok', name]);
  } catch (err) {
    results.push(['FAIL', `${name}: ${err.message}`]);
  }
}
const expect = (r, status, extra = {}) => {
  const bad = r.status !== status || Object.entries(extra).some(([k, v]) => r[k] !== v);
  if (bad) throw new Error(`ждали ${status} ${JSON.stringify(extra)}, получили ${JSON.stringify(r)}`);
};

const A = 'fundamentals-of-data-engineering';
const me = randomUUID();
let reused;

await check('Честная оценка проходит', async () => expect(await vote(A, 4, me), 200, { votes: 1, sum: 4 }));
await check('Повторная оценка из того же браузера заменяет старую', async () => {
  reused = await pow();
  expect(await vote(A, 5, me, { pow: reused }), 200, { votes: 1, sum: 5 });
});
await check('Та же задача второй раз: отказ', async () => expect(await vote(A, 3, me, { pow: reused }), 403, { error: 'pow_reused' }));
await check('Голос быстрее 1 с после выдачи задачи: отказ', async () =>
  expect(await vote(A, 3, me, { wait: 100 }), 403, { error: 'too_fast' }));
await check('Без решения задачи: отказ', async () =>
  expect(await call('POST', '/vote', { body: { book: A, stars: 5, voter: me } }), 403, { error: 'pow_missing' }));
await check('Выдуманное решение: отказ', async () => {
  const { challenge } = await pow();
  expect(await vote(A, 5, me, { pow: { challenge, solution: { counter: 1, derivedKey: 'ab'.repeat(32) } } }), 403, { error: 'pow_invalid' });
});
await check('Подделанная задача (сдвинуто время выдачи): отказ', async () => {
  const p = await pow({ wait: 0 });
  p.challenge.parameters.data.t -= 60_000;
  expect(await vote(A, 5, me, { pow: p }), 403, { error: 'pow_invalid' });
});
await check('Просроченная задача (через 11 минут): отказ', async () =>
  expect(await vote(A, 5, me, { wait: 11 * 60_000 }), 403, { error: 'pow_expired' }));
await check('Запрос с чужого сайта: отказ', async () =>
  expect(await call('GET', '/challenge', { origin: 'https://evil.example' }), 403, { error: 'origin' }));
await check('Запрос без Origin (curl, скрипт): отказ', async () =>
  expect(await call('GET', '/challenge', { origin: '' }), 403, { error: 'origin' }));
await check('Неверные данные (6 звёзд, строка, чужой путь, плохой id): отказ', async () => {
  for (const body of [
    { book: A, stars: 6, voter: me },
    { book: A, stars: '5', voter: me },
    { book: '../etc', stars: 5, voter: me },
    { book: A, stars: 5, voter: 'abc' },
  ]) expect(await call('POST', '/vote', { body }), 400, { error: 'bad_input' });
  expect(await call('POST', '/vote', { body: '{oops' }), 400, { error: 'bad_json' });
  expect(await call('POST', '/vote', { body: 'x'.repeat(5000) }), 413, { error: 'too_large' });
});
await check(`Накрутка одной книги из одной сети: ${RULES.votersPerNetBook}-й браузер проходит, следующий нет`, async () => {
  expect(await vote(A, 5, randomUUID(), { ip: '1.2.3.77' }), 200, { votes: 2 });
  expect(await vote(A, 5, randomUUID(), { ip: '1.2.3.200' }), 200, { votes: 3 });
  expect(await vote(A, 5, randomUUID(), { ip: '1.2.3.9' }), 429, { error: 'net_limit' });
});
await check('Своя оценка в той же сети всё равно меняется', async () => expect(await vote(A, 2, me), 200, { votes: 3 }));
await check('Читатель из другой сети голосует', async () => expect(await vote(A, 4, randomUUID(), { ip: '5.6.7.8' }), 200, { votes: 4 }));
await check(`С одного IP не больше ${RULES.ipVotesPerDay} оценок в сутки`, async () => {
  for (let i = 0; i < RULES.ipVotesPerDay; i++) expect(await vote(`book-${i}`, 5, randomUUID(), { ip: '9.9.9.9' }), 200);
  expect(await vote('book-x', 5, randomUUID(), { ip: '9.9.9.9' }), 429, { error: 'ip_limit' });
});
await check('Через сутки лимит IP обнуляется', async () => {
  clock += 86_400_000;
  expect(await vote('book-y', 5, randomUUID(), { ip: '9.9.9.9' }), 200);
});
await check('IPv6: одна сеть /56, соседняя сеть отдельно', async () => {
  const a = netPrefix('2001:db8:abcd:12ff::1');
  if (a !== netPrefix('2001:db8:abcd:1200:5::9') || a === netPrefix('2001:db8:abcd:13aa::1')) throw new Error(a);
});
await check('Сводка /stats открыта для сборки сайта', async () => {
  const r = await call('GET', '/stats', { origin: '' });
  expect(r, 200);
  if (r.books[A].votes !== 4) throw new Error(JSON.stringify(r.books[A]));
});
await check('Книги нет в каталоге сайта: отказ', async () => {
  const strict = createHandler({ store, secret: SECRET, origins: [SITE], isBook: async (slug) => slug === A });
  const post = async (book) => {
    const r = await strict({
      httpMethod: 'POST',
      path: '/vote',
      headers: { Origin: SITE },
      body: JSON.stringify({ book, stars: 5, voter: me }),
      requestContext: { identity: { sourceIp: '1.2.3.4' } },
    });
    return { status: r.statusCode, ...JSON.parse(r.body) };
  };
  expect(await post('no-such-book'), 400, { error: 'unknown_book' });
  expect(await post(A), 403, { error: 'pow_missing' }); // книга есть: дальше обычные проверки
});
await check('Список книг: берём с сайта, держим 5 минут; без списка голос не блокируем', async () => {
  let t = 0;
  let calls = 0;
  let down = false;
  const isBook = createBookCheck('https://example.test/books.json', {
    now: () => t,
    fetchJson: async () => {
      calls++;
      if (down) throw new Error('нет связи (так задумано в тесте)');
      return { books: [A] };
    },
  });
  if (!(await isBook(A)) || (await isBook('other-book')) || calls !== 1) throw new Error('список не работает');
  t += 4 * 60_000;
  await isBook(A);
  if (calls !== 1) throw new Error('список загружен повторно раньше 5 минут');
  t += 2 * 60_000;
  down = true;
  if (!(await isBook(A)) || (await isBook('other-book')) || calls !== 2) throw new Error('при ошибке пропал старый список');
  const noList = createBookCheck('https://example.test/books.json', { fetchJson: async () => ({ books: [] }) });
  if (!(await noList('any-book'))) throw new Error('без списка голос заблокирован');
});

await cleanup();
for (const [status, name] of results) console.log(`${status === 'ok' ? '✓' : '✗'} ${name}`);
const avg = solveTimes.reduce((a, b) => a + b, 0) / solveTimes.length;
console.log(`\nЗадач решено: ${solveTimes.length}, среднее время в Node: ${avg.toFixed(0)} мс`);
process.exit(results.some(([s]) => s !== 'ok') ? 1 : 0);

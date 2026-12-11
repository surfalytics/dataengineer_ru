// Проверка живого API после деплоя. Без --vote ничего не записывает в базу.
//   node scripts/book-votes/smoke.mjs <адрес API>
//   node scripts/book-votes/smoke.mjs <адрес API> --vote <slug книги> [--stars 5]   настоящая оценка
// Адрес API печатает deploy.sh. Запросы идут с заголовком Origin сайта, как из браузера.
import { randomUUID } from 'node:crypto';
import { setTimeout as sleep } from 'node:timers/promises';
import { parseArgs } from 'node:util';
import { solveChallenge } from 'altcha-lib';
import { deriveKey } from 'altcha-lib/algorithms/sha';

const { positionals, values } = parseArgs({
  allowPositionals: true,
  options: { vote: { type: 'string' }, stars: { type: 'string', default: '5' } },
});
const api = String(positionals[0] || process.env.PUBLIC_BOOK_VOTES_API || '').replace(/\/$/, '');
if (!api) throw new Error('Укажите адрес API: node scripts/book-votes/smoke.mjs https://...apigw.yandexcloud.net');
const SITE = 'https://dataengineer.ru';

async function call(method, path, { origin = SITE, body } = {}) {
  const t = performance.now();
  const res = await fetch(api + path, {
    method,
    headers: { ...(origin ? { Origin: origin } : {}), ...(body ? { 'Content-Type': 'text/plain' } : {}) },
    body: body && JSON.stringify(body),
  });
  const json = await res.json().catch(() => ({}));
  return { status: res.status, cors: res.headers.get('access-control-allow-origin'), ms: Math.round(performance.now() - t), ...json };
}

let failed = 0;
function check(name, ok, r) {
  if (!ok) failed++;
  console.log(`${ok ? '✓' : '✗'} ${name} (${r.ms} мс)${ok ? '' : `: ${JSON.stringify(r)}`}`);
}

const stats = await call('GET', '/stats', { origin: '' });
check(`/stats открыт, книг с оценками: ${Object.keys(stats.books ?? {}).length}`, stats.status === 200 && typeof stats.books === 'object', stats);
const ch = await call('GET', '/challenge');
check('/challenge с сайта: задача выдана, CORS для сайта', ch.status === 200 && ch.signature && ch.cors === SITE, ch);
const again = await call('GET', '/challenge');
check('/challenge второй раз (экземпляр функции уже тёплый)', again.status === 200, again);
const evil = await call('GET', '/challenge', { origin: 'https://evil.example' });
check('/challenge с чужого сайта: 403', evil.status === 403 && evil.error === 'origin', evil);
const voter = randomUUID();
const bad = await call('POST', '/vote', { body: { book: 'x', stars: 9, voter } });
check('/vote с неверными данными: 400', bad.status === 400 && bad.error === 'bad_input', bad);
const nopow = await call('POST', '/vote', { body: { book: values.vote || 'fundamentals-of-data-engineering', stars: 5, voter } });
check('/vote без решения задачи: 403', nopow.status === 403 && nopow.error === 'pow_missing', nopow);

if (values.vote) {
  const challenge = (({ status, cors, ms, ...c }) => c)(await call('GET', '/challenge'));
  const solution = await solveChallenge({ challenge, deriveKey });
  await sleep(1100); // сервер не принимает оценку раньше чем через 1 с после выдачи задачи
  const body = { book: values.vote, stars: Number(values.stars), voter, pow: { challenge, solution } };
  const ok = await call('POST', '/vote', { body });
  check(`/vote: оценка ${values.stars} за ${values.vote} сохранена, оценок у книги: ${ok.votes}`, ok.status === 200 && ok.ok, ok);
  const reuse = await call('POST', '/vote', { body });
  check('/vote с той же задачей второй раз: 403', reuse.status === 403 && reuse.error === 'pow_reused', reuse);
}

process.exit(failed ? 1 : 0);

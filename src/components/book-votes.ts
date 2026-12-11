// Оценки книг в браузере (каталог /book-summaries/). Сервер: scripts/book-votes/.
// Перед оценкой браузер решает задачу proof-of-work (ALTCHA). Задачу берём заранее,
// когда читатель наводит мышь на звёзды, поэтому ждать почти не нужно.
// В localStorage: случайный id браузера и свои оценки. Ни логина, ни cookies.
import { solveChallenge } from 'altcha-lib';
import { deriveKey } from 'altcha-lib/algorithms/web/sha';

const VOTER_KEY = 'de:book-voter';
const MINE_KEY = 'de:book-votes';
// Сервер принимает оценку не раньше чем через 1 с после выдачи задачи. Берём с запасом.
const MIN_AGE_MS = 1100;

type Pow = { challenge: unknown; solution: unknown; readyAt: number };
export type VoteResult = { ok: true; votes: number; sum: number } | { ok: false; error: string };

function load<T>(key: string, fallback: T): T {
  try {
    const v = localStorage.getItem(key);
    return v ? (JSON.parse(v) as T) : fallback;
  } catch {
    return fallback;
  }
}

function save(key: string, value: unknown) {
  try {
    localStorage.setItem(key, JSON.stringify(value));
  } catch {
    // Приватный режим или запрет хранилища: оценка всё равно уйдёт на сервер.
  }
}

export function myVotes(): Record<string, number> {
  return load<Record<string, number>>(MINE_KEY, {});
}

function voterId(): string {
  let id = load<string | null>(VOTER_KEY, null);
  if (!id) {
    id = crypto.randomUUID();
    save(VOTER_KEY, id);
  }
  return id;
}

export function createVoting(api: string) {
  let next: Promise<Pow> | null = null;

  // Берёт задачу и решает её. Повторный вызов возвращает ту же задачу, пока её не потратили.
  function prepare(): Promise<Pow> {
    if (next) return next;
    const p = (async () => {
      const res = await fetch(`${api}/challenge`, { credentials: 'omit' });
      if (!res.ok) throw new Error(`challenge ${res.status}`);
      const challenge = await res.json();
      const readyAt = Date.now() + MIN_AGE_MS;
      const solution = await solveChallenge({ challenge, deriveKey, timeout: 60_000 });
      if (!solution) throw new Error('solve timeout');
      return { challenge, solution, readyAt };
    })();
    next = p;
    // Ошибка сети: следующая попытка возьмёт новую задачу.
    p.catch(() => {
      if (next === p) next = null;
    });
    return p;
  }

  async function vote(book: string, stars: number, retry = true): Promise<VoteResult> {
    const pending = prepare();
    next = null; // задача одноразовая: следующая оценка возьмёт новую
    let pow: Pow;
    try {
      pow = await pending;
    } catch {
      return { ok: false, error: 'network' };
    }
    const wait = pow.readyAt - Date.now();
    if (wait > 0) await new Promise((r) => setTimeout(r, wait));

    let res: Response;
    try {
      res = await fetch(`${api}/vote`, {
        method: 'POST',
        credentials: 'omit',
        // text/plain: простой запрос без предварительного OPTIONS.
        headers: { 'Content-Type': 'text/plain;charset=UTF-8' },
        body: JSON.stringify({ book, stars, voter: voterId(), pow: { challenge: pow.challenge, solution: pow.solution } }),
      });
    } catch {
      return { ok: false, error: 'network' };
    }
    const data = await res.json().catch(() => ({}));
    if (res.ok && data.ok) {
      save(MINE_KEY, { ...myVotes(), [book]: stars });
      return { ok: true, votes: data.votes, sum: data.sum };
    }
    // Вкладка была открыта долго и задача устарела: один раз пробуем с новой.
    if (retry && ['pow_expired', 'pow_reused', 'too_fast'].includes(data.error)) return vote(book, stars, false);
    return { ok: false, error: data.error || `http_${res.status}` };
  }

  return { prepare, vote };
}

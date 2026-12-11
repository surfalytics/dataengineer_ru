// Хранилище в памяти для локального API и тестов. Те же методы, что у хранилища в YDB.
// seed: { slug: { votes, sum } } — стартовые суммы, чтобы локальный сайт показывал оценки.
export function createMemoryStore({ seed = {} } = {}) {
  const votes = new Map(); // `${book}\n${voter}` -> { stars, net, at }
  const stats = new Map(Object.entries(seed).map(([book, s]) => [book, { votes: s.votes, sum: s.sum }]));
  const nonces = new Map(); // nonce -> expiresAt (секунды)
  const hits = new Map(); // key -> { count, until }

  return {
    // false, если задача уже использована.
    async useNonce(nonce, expiresAt) {
      if (nonces.has(nonce)) return false;
      nonces.set(nonce, expiresAt);
      return true;
    },
    // Счётчик с временем жизни. Возвращает значение после увеличения.
    async hit(key, ttlSec) {
      const t = Date.now();
      const cur = hits.get(key);
      const next = cur && cur.until > t ? { count: cur.count + 1, until: cur.until } : { count: 1, until: t + ttlSec * 1000 };
      hits.set(key, next);
      return next.count;
    },
    async getVote(book, voter) {
      return votes.get(`${book}\n${voter}`) ?? null;
    },
    // Сколько разных браузеров из этой сети оценили книгу.
    async netVoters(book, net) {
      let n = 0;
      for (const [k, v] of votes) if (k.startsWith(`${book}\n`) && v.net === net) n++;
      return n;
    },
    // Записывает или заменяет оценку и возвращает новую сводку по книге.
    async putVote({ book, voter, stars, net, at }) {
      const key = `${book}\n${voter}`;
      const prev = votes.get(key);
      votes.set(key, { stars, net: prev?.net ?? net, at });
      const s = stats.get(book) ?? { votes: 0, sum: 0 };
      const next = prev ? { votes: s.votes, sum: s.sum - prev.stars + stars } : { votes: s.votes + 1, sum: s.sum + stars };
      stats.set(book, next);
      return next;
    },
    async stats() {
      return Object.fromEntries(stats);
    },
  };
}

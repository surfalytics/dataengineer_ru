// Хранилище оценок в YDB (Yandex Cloud). Те же методы, что у store-memory.mjs.
//
// Таблицы (prefix нужен тестам: они работают в своих таблицах и потом их удаляют):
//   votes       оценка одного браузера: (book, voter) -> stars, net (хеш сети), voted_at
//   book_stats  сводка по книге: votes (число оценок) и total (сумма звёзд)
//   nonces      использованные задачи proof-of-work, YDB удаляет их по TTL
//   hits        счётчики лимитов (оценок с IP за сутки), YDB удаляет их по TTL
import { EnvironCredentialsProvider } from '@ydbjs/auth/environ';
import { Driver } from '@ydbjs/core';
import { identifier, query } from '@ydbjs/query';

// Строка подключения: grpcs://ydb.serverless.yandexcloud.net:2135/?database=/ru-central1/...
// Способ входа берётся из окружения: в функции YDB_METADATA_CREDENTIALS=1 (сервисный аккаунт),
// на ноутбуке YDB_ACCESS_TOKEN_CREDENTIALS=$(yc iam create-token).
export function connectYdb(connectionString) {
  if (!connectionString) throw new Error('YDB_CONNECTION_STRING не задан');
  const creds = new EnvironCredentialsProvider(connectionString);
  const driver = new Driver(connectionString, { credentialsProvider: creds, secureOptions: creds.secureOptions });
  return { driver, sql: query(driver) };
}

const tables = (prefix) => ({
  votes: identifier(`${prefix}votes`),
  stats: identifier(`${prefix}book_stats`),
  nonces: identifier(`${prefix}nonces`),
  hits: identifier(`${prefix}hits`),
});

export async function createSchema(sql, prefix = '') {
  const t = tables(prefix);
  await sql`CREATE TABLE IF NOT EXISTS ${t.votes} (
    book Utf8 NOT NULL,
    voter Utf8 NOT NULL,
    stars Int32 NOT NULL,
    net Utf8 NOT NULL,
    voted_at Datetime NOT NULL,
    PRIMARY KEY (book, voter),
    INDEX by_net GLOBAL SYNC ON (book, net)
  )`;
  await sql`CREATE TABLE IF NOT EXISTS ${t.stats} (
    book Utf8 NOT NULL,
    votes Int32 NOT NULL,
    total Int32 NOT NULL,
    PRIMARY KEY (book)
  )`;
  await sql`CREATE TABLE IF NOT EXISTS ${t.nonces} (
    nonce Utf8 NOT NULL,
    expires_at Datetime NOT NULL,
    PRIMARY KEY (nonce)
  ) WITH (TTL = Interval("PT0S") ON expires_at)`;
  await sql`CREATE TABLE IF NOT EXISTS ${t.hits} (
    id Utf8 NOT NULL,
    n Int32 NOT NULL,
    expires_at Datetime NOT NULL,
    PRIMARY KEY (id)
  ) WITH (TTL = Interval("PT0S") ON expires_at)`;
}

export async function dropSchema(sql, prefix = '') {
  for (const table of Object.values(tables(prefix))) await sql`DROP TABLE IF EXISTS ${table}`;
}

export function createYdbStore(sql, { prefix = '' } = {}) {
  const t = tables(prefix);
  return {
    // false, если задача уже использована. Чтение и запись в одной транзакции:
    // из двух одновременных запросов с одной задачей YDB пропустит только один.
    async useNonce(nonce, expiresAt) {
      const [[{ used }]] = await sql`
        SELECT COUNT(*) AS used FROM ${t.nonces} WHERE nonce = ${nonce};
        UPSERT INTO ${t.nonces} (nonce, expires_at) VALUES (${nonce}, ${new Date(expiresAt * 1000)});
      `.isolation('serializableReadWrite');
      return used === 0n;
    },
    // Счётчик с временем жизни. Возвращает значение после увеличения.
    async hit(id, ttlSec) {
      return sql.begin(async (tx) => {
        const [[row]] = await tx`SELECT n, expires_at FROM ${t.hits} WHERE id = ${id}`;
        const now = Date.now();
        const alive = row && row.expires_at.getTime() > now;
        const n = alive ? row.n + 1 : 1;
        const expires = alive ? row.expires_at : new Date(now + ttlSec * 1000);
        await tx`UPSERT INTO ${t.hits} (id, n, expires_at) VALUES (${id}, ${n}, ${expires})`;
        return n;
      });
    },
    async getVote(book, voter) {
      const [[row]] = await sql`SELECT stars, net FROM ${t.votes} WHERE book = ${book} AND voter = ${voter}`;
      return row ?? null;
    },
    // Сколько разных браузеров из этой сети оценили книгу (индекс by_net).
    async netVoters(book, net) {
      const [[{ n }]] = await sql`SELECT COUNT(*) AS n FROM ${t.votes} VIEW by_net WHERE book = ${book} AND net = ${net}`;
      return Number(n);
    },
    // Записывает или заменяет оценку и возвращает новую сводку по книге. Одна транзакция:
    // при одновременных оценках YDB повторит её, и сумма не собьётся.
    async putVote({ book, voter, stars, net, at }) {
      return sql.begin(async (tx) => {
        const [[prev], [agg]] = await tx`
          SELECT stars, net FROM ${t.votes} WHERE book = ${book} AND voter = ${voter};
          SELECT votes, total FROM ${t.stats} WHERE book = ${book};
        `;
        const s = agg ?? { votes: 0, total: 0 };
        const next = prev ? { votes: s.votes, sum: s.total - prev.stars + stars } : { votes: s.votes + 1, sum: s.total + stars };
        await tx`
          UPSERT INTO ${t.votes} (book, voter, stars, net, voted_at) VALUES (${book}, ${voter}, ${stars}, ${prev?.net ?? net}, ${new Date(at)});
          UPSERT INTO ${t.stats} (book, votes, total) VALUES (${book}, ${next.votes}, ${next.sum});
        `;
        return next;
      });
    },
    async stats() {
      const [rows] = await sql`SELECT book, votes, total FROM ${t.stats}`;
      return Object.fromEntries(rows.map((r) => [r.book, { votes: r.votes, sum: r.total }]));
    },
  };
}

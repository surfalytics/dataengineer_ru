// Создаёт таблицы API оценок в YDB, если их ещё нет. Запускает deploy.sh.
//   YDB_CONNECTION_STRING=... YDB_ACCESS_TOKEN_CREDENTIALS=$(yc iam create-token) node scripts/book-votes/ydb-schema.mjs
import { connectYdb, createSchema } from './api/store-ydb.mjs';

const { driver, sql } = connectYdb(process.env.YDB_CONNECTION_STRING);
await createSchema(sql);
driver.close();
console.log('YDB: таблицы votes, book_stats, nonces, hits на месте.');

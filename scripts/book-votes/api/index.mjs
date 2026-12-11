// Точка входа Yandex Cloud Function: API Gateway -> handler.mjs -> YDB.
// deploy.sh собирает этот файл с зависимостями в один index.js.
//
// Настройки из окружения функции (их задаёт deploy.sh):
//   YDB_CONNECTION_STRING     адрес базы book-votes
//   YDB_METADATA_CREDENTIALS  1: вход в YDB от сервисного аккаунта функции
//   VOTES_SECRET              секрет для подписи задач и хешей IP, не короче 32 символов
//   ALLOWED_ORIGINS           сайты, с которых принимаем оценки, через запятую
//   BOOKS_URL                 список книг сайта (/books.json): оценки только за эти книги
import { createBookCheck, createHandler } from './handler.mjs';
import { connectYdb, createYdbStore } from './store-ydb.mjs';

// Один обработчик на экземпляр функции: соединение с YDB живёт между вызовами.
// /challenge не ждёт YDB, поэтому первый запрос после холодного старта отвечает быстро.
let handle;

export async function handler(event) {
  if (!handle) {
    const env = process.env;
    handle = createHandler({
      store: createYdbStore(connectYdb(env.YDB_CONNECTION_STRING).sql),
      secret: env.VOTES_SECRET,
      origins: String(env.ALLOWED_ORIGINS || '').split(',').map((s) => s.trim()).filter(Boolean),
      isBook: createBookCheck(env.BOOKS_URL),
    });
  }
  return handle(event);
}

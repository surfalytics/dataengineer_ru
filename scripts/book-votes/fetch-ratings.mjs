// Перед сборкой сайта: свежие оценки книг из API в src/data/book-ratings.json (файл не в git).
// Каталог /book-summaries/ (BookCatalog.astro) берёт из него средние оценки и места книг.
// Без PUBLIC_BOOK_VOTES_API ничего не делает. Если API не ответил, сборка идёт дальше без свежих оценок:
// тогда страница сама возьмёт их из API в браузере (см. data-ratings-at в BookCatalog.astro).
import { mkdirSync, writeFileSync } from 'node:fs';

const OUT = 'src/data/book-ratings.json';
const api = String(process.env.PUBLIC_BOOK_VOTES_API || '').replace(/\/$/, '');
if (!api) {
  console.log('Оценки книг: PUBLIC_BOOK_VOTES_API не задан, пропускаем.');
  process.exit(0);
}

try {
  const res = await fetch(`${api}/stats`, { signal: AbortSignal.timeout(20_000) });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  const { books } = await res.json();
  // Берём только понятные записи: slug книги и целые числа.
  const clean = {};
  for (const [slug, s] of Object.entries(books ?? {})) {
    const ok = /^[a-z0-9-]+$/.test(slug) && Number.isInteger(s?.votes) && Number.isInteger(s?.sum) && s.votes > 0;
    if (ok) clean[slug] = { votes: s.votes, sum: s.sum };
  }
  mkdirSync('src/data', { recursive: true });
  writeFileSync(OUT, JSON.stringify({ updatedAt: new Date().toISOString(), books: clean }, null, 2) + '\n');
  const votes = Object.values(clean).reduce((a, s) => a + s.votes, 0);
  console.log(`Оценки книг: ${Object.keys(clean).length} книг, ${votes} оценок -> ${OUT}`);
} catch (err) {
  console.log(`::warning::Оценки книг: API не ответил (${err.message}). Собираем сайт без свежих оценок.`);
}

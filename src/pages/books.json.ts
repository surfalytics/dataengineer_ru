// /books.json: книги, за которые можно голосовать. API оценок (scripts/book-votes/) берёт отсюда
// список и отклоняет оценки за другие slug, чтобы боты не засоряли базу.
import { getCollection } from 'astro:content';
import { bookGroups } from '../book-list';

export async function GET() {
  const ids = new Set((await getCollection('docs')).map((d) => d.id));
  const books = bookGroups()
    .flatMap((g) => g.books)
    .filter((b) => ids.has(b.dir))
    .map((b) => b.slug);
  return new Response(JSON.stringify({ books }), { headers: { 'Content-Type': 'application/json' } });
}

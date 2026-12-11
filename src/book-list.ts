// Книги раздела «Конспекты книг» из src/nav.mjs: группы, названия, папки и slug.
// Одно правило для каталога /book-summaries/ (BookCatalog.astro) и списка /books.json для API оценок.
import { topics } from './nav.mjs';

export type BookEntry = { label: string; dir: string; slug: string };

export function bookGroups(): { label: string; books: BookEntry[] }[] {
  const topic = topics.find((t: any) => t.link === '/book-summaries/');
  const groups: { label: string; books: BookEntry[] }[] = [];
  for (const g of topic?.items ?? []) {
    if (!g.items) continue; // пропускаем «Обзор»
    const books: BookEntry[] = [];
    for (const b of g.items) {
      const dir: string | undefined = b.items?.[0]?.autogenerate?.directory;
      if (dir) books.push({ label: b.label, dir, slug: dir.split('/').pop()! });
    }
    groups.push({ label: g.label, books });
  }
  return groups;
}

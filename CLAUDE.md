# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Russian-language educational portal about data engineering (**dataengineer.ru**). A curated collection of learning resources for data engineers, BI developers, and data analysts. Built with Astro + Starlight and hosted on GitHub Pages.

## Development Commands

```bash
npm install        # Install dependencies (Node 22+)
npm run dev        # Local dev server (http://localhost:4321)
npm run build      # Build static site to dist/
npm run preview    # Preview the built site
npm run epub       # Build EPUB files of book summaries into public/downloads/
```

No test suite exists — verify changes by running `npm run dev` locally and checking the site in a browser, and `npm run build` to catch schema/build errors.

## Architecture

- **Framework**: [Astro](https://astro.build/) 6 with the [Starlight](https://starlight.astro.build/) docs theme
- **Search**: [Pagefind](https://pagefind.app/) (built-in to Starlight), runs at build time with Russian-language stemming (activated by the `ru` locale)
- **Deployment**: Push to `main` triggers `.github/workflows/deploy.yml` (GitHub Actions → GitHub Pages). Custom domain via `public/CNAME`.

## Content Structure

All content is Markdown (`.md`) or MDX (`.mdx`, when a page imports Starlight components) in `src/content/docs/`. Each header tab (topic) has its own sidebar. Topics are defined in `src/nav.mjs`.

| Header tab | Folders |
|---|---|
| Старт | `start/`, `about/` |
| База знаний | `processing/`, `tools/` |
| Практика | `practice/` (`sql/`, `cli/`, `python/`, `stats/`, `git/`, `docker/`) |
| AI | `ai/` |
| Карьера | `career/` |
| Конспекты книг | `book-summaries/` (`engineering/`, `business/`) |
| Конспекты лекций | `lecture-summaries/` (`ai/`, `cs/`) |
| Библиотека | `resources/`, `community/` |

`src/content/docs/index.mdx` is the home page (Starlight `splash` template).

## Content Types

We make four kinds of new content. Each has a project skill in `.claude/skills/`. Load the skill before you start.

| Type | Where | Skill |
|---|---|---|
| Book summary: one page per chapter, in Russian | `book-summaries/<group>/<book>/` | `book-summary` |
| Diagram: Excalidraw for flows and architecture, Mermaid only for ER (tables) | `public/assets/<section>/` | `diagrams` |
| Practice course: lessons with tasks on DuckDB (SQL) and Python | `practice/<course>/` | `practice-lesson` |
| Lecture summary: a university course from YouTube (Stanford, Harvard...), one page per lecture, in Russian | `lecture-summaries/<group>/<course>/` | `lecture-summary` |

A whole book runs as two saved workflows: `book-prep` (split the PDF, glossary), then `book-summary` (all chapters in parallel, then overview, EPUB, build). They are in `.claude/workflows/`. How to run them: the `book-summary` skill.

A whole lecture course runs the same way: `lecture-prep` (YouTube transcripts with `scripts/lecture-tools/fetch_transcripts.py`, slides, glossary), then `lecture-summary`. How to run them: the `lecture-summary` skill. Course status: `scripts/lecture-tools/status.md`.

Other pages (not book summaries) get the same Russian review through the saved workflow `page-proofread`. How to run it: the `ru-proofread` skill.

Status of every book summary (done, needs review, in progress, date of last revision, PR, what is left): `scripts/book-tools/status.md`. Read it before you start book work. Update it with `scripts/book-tools/status.py`.

What to do next, with the plan of lecture courses: `TODO.md`. Read it at the start of a new piece of work.

The `book-summary` skill ends with the `book-epub` skill. It builds and checks the EPUB download of the book.

Shared rules for all four:

- **Own words, not translation.** Retell the source. Do not copy text or pictures.
- **Simple Russian.** Short sentences. Tables and lists instead of long paragraphs. English terms stay in English: `grain`, `fact table`, `SCD`. Lecture summaries show each term in two languages at its first mention: «токенизация (`tokenization`)», «`embedding` (векторное представление)». See the `lecture-summary` skill.
- **Proofread before commit.** Load the `ru-proofread` skill and run `python3 -I scripts/ru-proofread/check.py <page.md>`. It finds calques, missing dashes (`X — это Y`), straight quotes, term drift and choppy paragraphs. Then fresh agents review correctness and flow. How it works: `scripts/ru-proofread/README.md`. Optional: if `.env` has `YANDEX_GPT_KEY`, the review also takes spelling hints from YandexGPT (`scripts/yandex-proofread/`); with no key it is skipped.
- **Every code block must run.** Check SQL with DuckDB and Python with `python3` before commit. Write the real answers into the page.
- **Data is generated or open.** Build data in SQL (`VALUES`, `generate_series`) or with a script in `scripts/<name>/` with a fixed seed.
- **Diagram sources live in git** under `scripts/<name>/`, so anyone can rebuild the images.

### EPUB downloads

`scripts/epub/build.mjs` builds one EPUB per book summary and per lecture course. It runs as the first step of `npm run build`.

- Output: `public/downloads/<book-slug>.epub` (not in git). The site serves it as `/downloads/<book-slug>.epub`.
- Each book overview page (`index.md`) has the link `📥 [Скачать конспект в EPUB](/downloads/<book-slug>.epub)`.
- Each chapter in the EPUB starts and ends with the credits line: dataengineer.ru and t.me/rockyourdata.
- In `npm run dev` the link works only after `npm run epub`.
- Steps and checks: the `book-epub` skill.

### Front Matter Format

```yaml
---
title: Название страницы
# SEO-заголовок для поиска (вкладка браузера). H1 и сайдбар берут title.
head:
  - tag: title
    content: "Как выучить SQL: лучшие курсы и тренажёры | Инжиниринг Данных"
description: Краткое описание для поиска и SEO.
sidebar:
  order: 10          # position within the section (lower = higher)
  label: API         # optional, overrides title in the sidebar
tags:
  - sql              # custom field (see src/content.config.ts)
---
```

The content schema is extended in `src/content.config.ts` with optional `tags`, `track`, `author`, `pubDate` fields. Knowledge-base and library pages are mostly curated resource lists with links, using emoji flags (🇷🇺/🇬🇧) for language and ⭐ for recommendations.

## Key Configuration

- **`src/nav.mjs`**: header tabs and their sidebars (`starlight-sidebar-topics` plugin). Add a new folder or book here.
- **`astro.config.mjs`**: site URL, `ru` locale, GA4, Yandex Metrika, SEO `head` tags (OG, JSON-LD, `yandex-verification`), sitemap with `lastmod` from git, lazy-loading of Markdown images, and `redirects` (legacy Jekyll URLs → new paths). When adding/renaming a page that has an old Jekyll URL, add a redirect entry here.
- **`src/content.config.ts`**: Starlight docs collection + schema extension.
- **`public/`**: static files served as-is. Images go in `public/assets/` and are referenced as `/assets/<file>`. Contains `CNAME` (custom domain) and `favicon.png`.
- **`src/assets/`**: imported/optimized images (the logo `surf2.svg`).
- **`src/styles/custom.css`**: brand CSS overrides.
- **`scripts/book-votes/`**: reader ratings for books on `/book-summaries/` (API in Yandex Cloud, `PUBLIC_BOOK_VOTES_API` in `deploy.yml`). New books get votes automatically through `/books.json`. How to deploy and test: its `README.md`.

### Image paths
Reference body images with root-absolute paths: `![alt](/assets/file.png)` (files live in `public/assets/`). Do **not** use relative `../assets/` paths.

## SEO Rules (Yandex + Google)

Follow these for every new or edited page.

### Pages
- **`title`**: short. It is the H1 and the sidebar name.
- **`head` title**: required. Format: `<search phrase> | Инжиниринг Данных`. Max 70 characters in total. Use the words people search for in Russian: "как выучить", "курс", "для инженера данных". See the example above.
- **`description`**: required. Unique. 70–160 characters. Russian. Include the main keywords.
- **One H1 per page.** The `title` is the H1. Start body headings at `##`. Never use `#` in the body.
- **Renamed or moved page**: add an entry to `redirects` in `astro.config.mjs`.
- **Internal links**: root-absolute with a trailing slash: `/processing/sql/`.

### Images
- Put files in `public/assets/<section>/`. Name them in lowercase Latin with hyphens: `kafka-architecture.png`.
- **Always write `alt` in Russian.** Describe what the image shows. Never leave `alt` empty.
- **Size limits:**
  - Content images (screenshots, diagrams): max 1600px wide, under 200 KB.
  - `<Resource image="...">` thumbnails: 480px wide, JPEG, under 30 KB. They are shown at 176px.
- Format: JPEG for screenshots and photos, PNG only for diagrams with flat colors, SVG when possible.
- Compress before commit. Use `sharp` (already installed) or any image optimizer.
- Lazy loading is automatic for Markdown images. Do not add it by hand.

### Do not touch
- `public/robots.txt`, `public/yandex_*.html` (Yandex verification), `public/og-image.png`.
- `public/favicon.png` (120×120) and `public/favicon.ico` (16 + 32). Yandex accepts only these sizes.
- `public/<32 hex>.txt`: the IndexNow key. The file name must equal its content.
- The sitemap is generated at build time. Do not add one by hand.

### Automatic (no action needed)
- **Page date**: `src/routeData.ts` adds `article:published_time` from the first git commit of each page.
- **IndexNow**: after each deploy, `scripts/indexnow.mjs` sends changed page URLs to Yandex (job `indexnow` in `deploy.yml`).

### Check
- `npm run build` must pass.
- Optional speed check: `npx lighthouse <url> --only-categories=performance,seo`. Target: performance ≥ 90, SEO 100.

## Navigation & Ordering

- Tab and section order: the `topics` array in `src/nav.mjs`.
- Page order within a section: `sidebar.order` in front matter.
- Prev/Next pagination is automatic from sidebar order.

## Content Language

All content is in Russian. Maintain Russian language throughout when adding or editing content. The Starlight UI is localized via the `ru` locale.

## Contributing

Resources are added via Pull Requests. The PR template (`.github/pull_request_template.md`) asks for changed sections and whether local testing is needed before merge.

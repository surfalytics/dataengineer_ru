// Optional Russian check with a Yandex model (default: aliceai-llm-flash).
//
// Run from the repo root:
//   node scripts/yandex-proofread/proofread.mjs <page.md> [more.md ...]   # report only
//   node scripts/yandex-proofread/proofread.mjs --write <page.md>         # apply the fixes
//   node scripts/yandex-proofread/proofread.mjs --model yandexgpt-5.1/latest <page.md>
//   node scripts/yandex-proofread/proofread.mjs                           # home page files
//
// The check is optional. It never fails a workflow:
// no key, no balance, no network, or an API error -> it prints "SKIP: ..." and exits 0.
//
// Key: YANDEX_GPT_KEY in .env (repo root) or in the environment.
// Only prose goes to the model: front matter and code blocks are cut out.
// A fix is kept only if its "original" text appears in the file exactly once.

import fs from 'node:fs';
import path from 'node:path';

const FOLDER = 'b1g81e3sjge17t45ovek';
const URL = 'https://llm.api.cloud.yandex.net/v1/chat/completions';
const CHUNK = 6000; // characters per request
const TIMEOUT_MS = 60000;

const DEFAULT_FILES = [
  'src/content/docs/index.mdx',
  'src/components/Roadmap.astro',
  'src/components/SectionGrid.astro',
  'src/components/RecentChanges.astro',
  'src/components/BookCarousel.astro',
];

const INSTRUCTIONS = `Ты корректор русского технического текста. Найди только явные ошибки:
орфография, грамматика (согласование, падежи), пунктуация, опечатки, слитное и раздельное написание.
Правила:
- Английские термины (pipeline, grain, consumer, DuckDB и т.п.) не переводи и не исправляй.
- Названия брендов и сайта (например «Инжиниринг Данных») не трогай.
- Не меняй стиль, порядок слов и смысл. Если ошибки нет, ничего не предлагай.
- "original" — точная подстрока из текста (символ в символ), 2–8 слов, чтобы она была уникальной.
- "fixed" — та же подстрока с исправлением.
Ответь только JSON без пояснений и без \`\`\`:
{"fixes":[{"original":"...","fixed":"...","reason":"..."}]}
Если ошибок нет, ответь {"fixes":[]}.`;

// ---------- args ----------
const args = process.argv.slice(2);
let model = 'aliceai-llm-flash/latest';
let write = false;
const files = [];
for (let i = 0; i < args.length; i++) {
  if (args[i] === '--write') write = true;
  else if (args[i] === '--model') model = args[++i];
  else if (args[i] === '-h' || args[i] === '--help') {
    console.log('usage: proofread.mjs [--write] [--model <name>/latest] [files...]');
    process.exit(0);
  } else files.push(args[i]);
}
const targets = files.length ? files : DEFAULT_FILES;
const root = path.resolve(import.meta.dirname, '../..');

function skip(reason) {
  console.log(`SKIP: ${reason}. The Yandex check is optional; go on without it.`);
  process.exit(0);
}

// ---------- key ----------
function loadEnv(file) {
  if (!fs.existsSync(file)) return {};
  const env = {};
  for (const line of fs.readFileSync(file, 'utf8').split('\n')) {
    const i = line.indexOf('=');
    if (i < 1 || line.trim().startsWith('#')) continue;
    env[line.slice(0, i).trim()] = line.slice(i + 1).trim().replace(/^["']|["']$/g, '');
  }
  return env;
}
const key = process.env.YANDEX_GPT_KEY || loadEnv(path.join(root, '.env')).YANDEX_GPT_KEY;
if (!key) skip('no YANDEX_GPT_KEY in .env');

// ---------- prose only ----------
// Cut front matter, fenced code, imports and <style>/<script> blocks. Keep the rest.
function prose(src) {
  let s = src.replace(/^---\n[\s\S]*?\n---\n/, '');
  s = s.replace(/^(```|~~~)[\s\S]*?^\1\s*$/gm, '');
  s = s.replace(/<(style|script)[\s\S]*?<\/\1>/g, '');
  s = s.replace(/^import .*$/gm, '');
  return s.replace(/\n{3,}/g, '\n\n').trim();
}

function chunks(text) {
  const out = [];
  let cur = '';
  for (const para of text.split(/\n\n/)) {
    if (cur && cur.length + para.length > CHUNK) {
      out.push(cur);
      cur = '';
    }
    cur += (cur ? '\n\n' : '') + para;
  }
  if (cur) out.push(cur);
  return out;
}

// ---------- API ----------
class Skip extends Error {}

async function ask(text, attempt = 1) {
  try {
    return await askOnce(text);
  } catch (e) {
    // 429 = too many requests at once (the folder allows 10). Wait and retry.
    if (e instanceof Skip && e.message.includes('HTTP 429') && attempt < 5) {
      await new Promise((r) => setTimeout(r, 2000 * attempt));
      return ask(text, attempt + 1);
    }
    throw e;
  }
}

async function askOnce(text) {
  let res;
  try {
    res = await fetch(URL, {
      method: 'POST',
      signal: AbortSignal.timeout(TIMEOUT_MS),
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Api-Key ${key}`,
        'OpenAI-Project': FOLDER,
      },
      body: JSON.stringify({
        model: `gpt://${FOLDER}/${model}`,
        temperature: 0,
        max_tokens: 2000,
        messages: [
          { role: 'system', content: INSTRUCTIONS },
          { role: 'user', content: text },
        ],
      }),
    });
  } catch (e) {
    throw new Skip(`network error (${e.name})`);
  }
  const body = await res.text();
  // 401/403: bad key or no access. 402: no money. 429: limits. 5xx: Yandex is down.
  if ([401, 402, 403, 429].includes(res.status) || res.status >= 500) {
    throw new Skip(`Yandex API returned HTTP ${res.status}: ${body.slice(0, 160).replace(/\s+/g, ' ')}`);
  }
  if (!res.ok) throw new Error(`HTTP ${res.status}: ${body.slice(0, 300)}`);
  const data = JSON.parse(body);
  return { text: data.choices?.[0]?.message?.content ?? '', usage: data.usage };
}

function parseFixes(raw) {
  const s = raw.replace(/<think>[\s\S]*?<\/think>/g, '');
  const start = s.indexOf('{');
  const end = s.lastIndexOf('}');
  if (start < 0 || end < 0) return [];
  try {
    return JSON.parse(s.slice(start, end + 1)).fixes ?? [];
  } catch {
    return [];
  }
}

// ---------- hints we never take ----------
// Learned on 1,243 site, book and lecture pages (Dec 2026): these hints were always wrong.
function dropReason(o, n, src) {
  const i = src.indexOf(o);
  const line = src.slice(src.lastIndexOf('\n', i) + 1, src.indexOf('\n', i) === -1 ? undefined : src.indexOf('\n', i));
  const strip = (s, re) => s.replace(re, '');
  if (/^\s*#/.test(line)) return 'heading';
  if (/https?:|\]\(|`|#|<|>|\{|\}|\|/.test(o + n)) return 'link, code or table syntax';
  const digits = (s) => (s.match(/\d/g) || []).sort().join('');
  if (digits(o) !== digits(n)) return 'changes a number';
  if (/\d,\d/.test(o) && !/\d,\d/.test(n)) return 'decimal comma';
  if (strip(o, /[^A-Za-z]/g) !== strip(n, /[^A-Za-z]/g)) return 'changes Latin text';
  if (strip(o, /[«»"„“”]/g) === strip(n, /[«»"„“”]/g)) return 'quotes only';
  if (strip(o, /\s/g) === strip(n, /\s/g)) return 'spaces only';
  if (o.includes('ё') && o.replace(/ё/g, 'е') === n) return 'removes ё';
  if (o.replace(/кэш/gi, 'кеш') === n.replace(/кэш/gi, 'кеш')) return 'кеш/кэш (both correct)';
  return null;
}

// ---------- main ----------
let applied = 0;
let suggested = 0;
let tokens = 0;
console.log(`Yandex check, model ${model}${write ? ', --write' : ', report only'}`);

for (const rel of targets) {
  const file = path.resolve(root, rel);
  if (!fs.existsSync(file)) {
    console.log(`\n=== ${rel}\n  no such file`);
    process.exitCode = 1;
    continue;
  }
  let src = fs.readFileSync(file, 'utf8');
  const text = prose(src);
  console.log(`\n=== ${rel}`);

  const fixes = [];
  try {
    for (const part of chunks(text)) {
      const r = await ask(part);
      tokens += r.usage?.total_tokens ?? 0;
      fixes.push(...parseFixes(r.text));
    }
  } catch (e) {
    if (e instanceof Skip) skip(e.message);
    console.log(`  error: ${e.message}`);
    process.exitCode = 1;
    continue;
  }

  const shown = fixes.filter((f) => f.original && f.fixed && f.original !== f.fixed);
  if (!shown.length) {
    console.log('  no errors found');
    continue;
  }
  for (const f of shown) {
    const count = src.split(f.original).length - 1;
    let status;
    if (count === 0) status = 'SKIPPED: not in the file';
    else if (count > 1) status = `SKIPPED: found ${count} times`;
    else if (dropReason(f.original, f.fixed, src)) status = `SKIPPED: ${dropReason(f.original, f.fixed, src)}`;
    else if (write) {
      src = src.replace(f.original, f.fixed);
      status = 'applied';
      applied++;
    } else {
      status = 'hint';
      suggested++;
    }
    console.log(`  - [${status}] ${f.reason ?? ''}\n      было:  ${f.original}\n      стало: ${f.fixed}`);
  }
  if (write) fs.writeFileSync(file, src);
}

console.log(
  `\n${write ? `Applied: ${applied}` : `Hints: ${suggested}`}. Tokens used: ${tokens}.` +
    (write ? '' : ' Hints are from a small model: check each one before you apply it.'),
);

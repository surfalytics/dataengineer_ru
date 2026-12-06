# book-tools

Helpers for book summaries (`book-summary` skill) and the `book-prep` / `book-summary` workflows in `.claude/workflows/`. Lecture summaries use them too, with lecture flags: `words.py --target 30-40`, `pipeline_state.py --unit lec`, `status.py --kind lecture` (see `scripts/lecture-tools/README.md`).

| Script | What it does |
|---|---|
| `split_source.py` | PDF (by page ranges) or EPUB → `chNN.txt` text files, so agents read text, not PDF pages |
| `words.py` | Prose words of a page or source; with `--source`, page size in % (target 20-40%, or `--target 30-40` for lectures) |
| `pipeline_state.py` | Stage markers and page size per chapter, as JSON, for the workflow's Status step |
| `status.py` | Updates one row of `status.md` (books) or, with `--kind lecture`, of `scripts/lecture-tools/status.md` |
| `same_output.py` | Runs a script 6 times, prints `same x6` or the first difference. Takes `.py`, `.c` and `.js` |
| `run_code.py` | Runs `.py`, `.c` (compiled with `clang`) and `.js` (`node`) files as the page check does, twice each, and prints their real output to paste on the page |
| `check_code.py` | Runs every python, C, JavaScript and SQL block of a page (python through `--runner`, C through `clang`, JS through `node`) and compares outputs with the page. Directive lines in a file (`// stdin: 3`, `// args: Alice`, `// output: varies`) set how it runs. Agents get only the flagged blocks |
| `merge_registers.py` | Merges the per-chapter glossary, figures and code README parts into the registers |
| `contact_sheet.mjs` | Up to 12 PNGs on one image with file names, for one `Read` |
| `token_usage.py` | Tokens and estimated API cost per agent and phase of a workflow run |

Book text from `split_source.py` stays in the scratchpad. Never commit it.

## Codex

Open Codex in the repository. Use [$book-prep](../../.agents/skills/book-prep/SKILL.md)
with a local PDF or EPUB. It produces a chapter plan and glossary for review.
Pass the approved `book-plan.json` to [$book-summary](../../.agents/skills/book-summary/SKILL.md).
Use `only: [1]` to check one chapter before running the whole book.

### Excalidraw for Codex

From the repository root, run `npm ci` for the existing diagram builders and
install the renderer alongside the repository if it is unavailable:

```sh
npm install --prefix ../excalidraw-canvas --save-exact mcp-excalidraw-server@2.2.0
```

Start the renderer in its own terminal from the repository root:

```sh
canvas_dir="$(cd ../excalidraw-canvas && pwd)"
mkdir -p "$canvas_dir/state"
HOST=127.0.0.1 PORT=3457 EXCALIDRAW_DATA_DIR="$canvas_dir/state" \
  LOG_FILE_PATH="$canvas_dir/canvas.log" node "$canvas_dir/node_modules/mcp-excalidraw-server/dist/server.js"
```

Run the adapter in a second terminal:

```sh
python3 scripts/book-tools/excalidraw_adapter.py
```

`curl -fsS http://127.0.0.1:3456/health` checks that the renderer is reachable.
The diagram builders use port 3456 as usual. The adapter maps scene creation,
opening and saving to named snapshots in the renderer. They persist in
`EXCALIDRAW_DATA_DIR`. PNG export runs headlessly. Stop both processes with
Ctrl+C when you finish drawing.

## Measured cost

First test: "Redefining Data Engineering with AI" (Early Release, 2 chapters, 18,300 source words), 2026-11-14.
List API prices. On a subscription this shows which steps cost the most, not a bill.

| Step | Model | Agents | Est. $ | Note |
|---|---|---|---|---|
| Split | sonnet | 1 | 0.16 | |
| Glossary | opus | 1 | 1.10 | Now sonnet with 30-60 terms |
| Status | sonnet → haiku | 2 | 0.13 | Haiku run: $0.01 |
| Write ch1 (7.4K words) | opus/high | 1 | 2.19 | 23 turns |
| Write ch2 (10.9K words) | opus/high | 1 | 3.64 | 45 turns. Rebuilt the book's DuckDB RAG demo as practice (the book's repo is not public) |
| Review | sonnet/medium | 2 | 0.47 | 2 and 4 changes |
| Flow | opus/medium | 0 | 0 | Not needed: `--stats` ok |
| Book (registers, overview, nav, cover) | opus/high | 1 | 1.29 | |
| Build (EPUB, `npm run build`) | sonnet | 1 | 0.14 | |
| **Total** | | **10** | **9.12** | 29 minutes |

Second test: "Claude Code: Up and Running" (Early Release, chapters 1-4, 17,300 source words), 2026-11-14. Glossary on sonnet, status on haiku.

| Step | Model | Agents | Est. $ | Note |
|---|---|---|---|---|
| Split + glossary (39 terms) | sonnet | 2 | 0.53 | Was 1.26 with the opus glossary |
| Status | haiku | 1 | 0.01 | |
| Write ch1-ch4 | opus/high | 4 | 8.05 | 20-34 turns each. Drafts too long: ch3 was 58% before cuts |
| Review | sonnet/medium | 4 | 0.59 | 0-6 changes per chapter |
| Book + build | opus + sonnet | 2 | 1.44 | |
| **Total** | | **13** | **10.61** | 15 minutes for Part 2 (4 chapters in parallel) |

Found after the run and fixed in the workflow: a duplicate diagram in two chapters, arrow labels hiding short arrows (`excb.py` now fails on this), a draft Russian title that no step checked, first drafts far above 40% (`words.py --sections` now gives a budget per section).

Third run: "Claude AI Bible" (22 chapters, 94,000 source words), 2026-11-14. First full-size book.

| Step | Model | Agents | Est. $ | Note |
|---|---|---|---|---|
| Split + glossary (66 terms) | sonnet | 2 | 0.49 | |
| Status | haiku | 1 | 0.01 | |
| Write 22 chapters | opus/high | 22 | 34.63 | $0.37 per 1,000 source words |
| Review | sonnet/medium | 22 | 2.95 | 0-7 changes per chapter |
| Flow | opus/medium | 2 | 0.68 | Only ch4 and ch6 were LOW |
| Book + build | opus + sonnet | 2 | 2.85 | Aligned 14 chapter titles, removed 1 duplicate diagram, settled glossary clashes |
| **Total** | | **51** | **41.61** | 19 minutes for Part 2 |

Section budgets did not stop long drafts: 6 writers report first drafts of 53-74%. All final pages are 36-40%.

Clarity pass added later (from #103), run on the finished 22 chapters, 2026-11-15:

| Step | Model | Agents | Est. $ | Note |
|---|---|---|---|---|
| Clarity | opus/high | 22 | 10.93 | $0.50 per chapter. 319 changes (8-23 per chapter), 0 deletions. Pages grew 2-8% |
| Status | haiku | 1 | 0.01 | |

The review had made 0-7 changes per chapter. The clarity pass found 8-23 more: vague sentences, unclear «это», slang and calques the script did not know. 12 repeatable ones went to `calques.tsv`.

What we learned:

- Writers are 64% of the cost. In a writer, output is about 43% of the cost, cache writes 29%, cache reads 28%.
- Cost grows with turns: every turn re-reads the whole context. Ch2 had 45 turns and 6M cache-read tokens.
- Every agent starts with about 45K tokens of base context (system prompt, tools, CLAUDE.md). That alone is $0.01 on haiku, $0.12 on sonnet.
- Rough estimate: about $0.35 per 1,000 source words for chapters, plus $2-3 per book for prep and book steps.

How to measure a run:

```bash
python3 -I scripts/book-tools/token_usage.py ~/.claude/projects/<project>/<session>/subagents/workflows/wf_<id>
```

Fourth run: "Designing Data-Intensive Applications, 2nd Edition" (14 chapters, 200,000 source words without reference lists), 2026-11-15. Full rewrite of the 1st-edition summary, old images reused. `checkCode` on.

| Step | Model | Agents | Est. $ | Note |
|---|---|---|---|---|
| Split + glossary (51 terms) | sonnet | 2 | 0.55 | Word counts included reference lists (229K). Cut them before the run |
| Write 14 chapters | opus/high | 14 | 44.98 | $0.22 per 1,000 source words. Pages 30-40% |
| Review | sonnet/medium | 14 | 2.77 | 3-7 changes per chapter |
| Clarity | opus/high | 14 | 10.89 | 12-22 changes per chapter |
| Code | sonnet/medium | 14 | 1.57 | 1 output fixed |
| Book + build | opus + sonnet | 2 | 2.98 | New book map, 2nd-edition cover, 333 glossary rows merged |
| **Total** | | **61** | **63.75** | 28 minutes for Part 2 |

Lesson: cut the reference list from each `chNN.txt` before you count words. DDIA has long reference lists, and they would raise every size target by 10-20%.

"Learning Spark, 2nd Edition" (12 chapters, 84,600 source words, `checkCode`, code in Docker), 2026-11-24. Old workflow (writer draws diagrams, LLM code check).

| Step | Model | Agents | Est. $ | Note |
|---|---|---|---|---|
| Split + glossary (54 terms) | sonnet | 2 | 0.59 | |
| Write 12 chapters | sonnet/high | 12 | 14.58 | 26-48 turns, 100-200K context per turn. 11-31 tool calls per writer went to diagrams |
| Review + clarity + flow | sonnet + opus | 25 | 9.46 | |
| Code check | sonnet/medium | 12 | 2.26 | Missed 2 hand-written DuckDB outputs in ch09; `check_code.py` found them |
| Book + build + status | opus + sonnet | 6 | 2.78 | |
| **Total** | | **57** | **~29.7** | ~76M tokens with the lead session (70.5M of them cache reads) |

Test of the new workflow on ch04 (same chapter, same args, `redo`): Diagrams stage, `check_code.py`, registers by script.

| | Old ch04 | New ch04 |
|---|---|---|
| Writer | 28 turns, 2.95M context | 31 turns, 3.91M (0.41M on reading other pages and tool sources: the book was already done) |
| Diagrams | inside the writer, 0.42M | own stage, 0.25M |
| Code check | 0.49M, $0.20 | 0.10M, $0.13 (script, no fixes needed) |
| Flow pass | not needed | needed (`--stats` LOW), 0.41M |
| Total | $1.96 | $3.09 |
| Blind Opus judge | 39.5 / 50 | 40 / 50 (more runnable code; slightly thinner option lists) |

After the test, the writer prompt forbids reading other pages, registers and tool sources, and asks for all fixes in one turn. One chapter is a noisy sample: compare on the next whole book.

First clean run of the new workflow on whole technical books, 2026-12-04: 4 books in parallel, `checkCode` on, a venv or Docker runner per book, ch01 as a test first. Writers on sonnet/high; Diagrams stage, `check_code.py` and `merge_registers.py` as described above. Trino SQL ran in Trino 484 through the new `--sql-runner` option.

| Book | Chapters | Source words | Agents | Tokens | M tokens per 1,000 words | Est. $ | $ per 1,000 words |
|---|---|---|---|---|---|---|---|
| Data Contracts | 12 | 101K | 69 | 52M | 0.52 | 28.81 | 0.28 |
| Trino: The Definitive Guide | 13 | 77K | 80 | 63M | 0.82 | 32.90 | 0.43 |
| Reinforcement Learning | 11 | 125K | 65 | 61M | 0.49 | 31.39 | 0.25 |
| Data Engineering for Multimodal AI | 12 | 129K | 75 | 75M | 0.58 | 39.60 | 0.31 |
| **Total** | **48** | **432K** | **289** | **251M** | **0.58** | **132.70** | **0.31** |

Tokens without the lead session. Learning Spark took about 0.9M tokens per 1,000 words, so this is about 35% less. Trino costs more per word: its source prose is small (much of the chapter is SQL), and every SQL block runs in Trino.

What we learned:

- All 48 chapters ended at 31-42% (except Trino ch09: 90% of a small prose count, the chapter is mostly SQL). The code check fixed outputs in only 4 chapters.
- Writers guessed the URLs of other chapters. Pass the exact URL list in `notes`.
- The Trino CLI writes status lines (`CREATE TABLE: 5 rows`) to stderr. `trino-sql` merges stderr into stdout, so the page and the check see the same output.
- Some writers drew far more than 3-4 diagrams (Multimodal ch12: 13). The writer prompt does not cap the number.
- Parallel books collide in the build step: the first books failed `npm run build` because the last book was not in `nav.mjs` yet. Run the build once after all books finish.

Batch 6: 10 data engineering books, 2026-12-06. 3 waves of 3-4 books, a one-chapter test first for books with new code setups (Kafka, 97 Things, dbt, Practical).

| Book | Chapters | Source words | Est. $ | $ per 1,000 words |
|---|---|---|---|---|
| Deciphering Data Architectures | 16 | 79K | 29.87 | 0.38 |
| Kafka for Architects | 12 | 119K | 27.74 | 0.23 |
| Architecting an Apache Iceberg Lakehouse | 11 | 113K | 27.05 | 0.24 |
| 97 Things Every Data Engineer Should Know | 11 | 50K | 20.81 | 0.42 |
| Unlocking dbt, 2nd ed. | 13 | 142K | 31.03 | 0.22 |
| Data Engineering for Beginners | 13 | 99K | 31.49 | 0.32 |
| Data Management at Scale, 2nd ed. | 12 | 129K | 26.58 | 0.21 |
| Data Engineering with AWS, 2nd ed. | 17 | 181K | 37.51 | 0.21 |
| Data Engineering Best Practices | 18 | 209K | 40.38 | 0.19 |
| Practical DE with Apache Projects | 10 | 35K | 23.33 | 0.67 |
| **Total** | **133** | **1.16M** | **295.79** | **0.26** |

What we learned:

- The estimate ($0.31 per 1,000 words) was 18% too high for long books. Short books with much code cost more per word: Practical cost twice its estimate.
- Add the wave's books to `nav.mjs` before the wave starts. Then parallel builds pass.
- Book leads add calque rules and glossary bans that also hit normal Russian. Count each new rule's hits on the whole site, and drop bans on normal words with `relax_bans.py`.
- A fix agent per book on the collected agent notes (`doubts.md`) found real errors in most books, for about 0.1M tokens each.
- Check code folders for the book's sample data (names, emails). Replace it with our own data.

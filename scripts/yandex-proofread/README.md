# yandex-proofread: optional Russian check with YandexGPT

A second opinion on spelling, grammar and punctuation from a Russian model in Yandex AI Studio.

- Default model: `aliceai-llm-flash` (cheapest, about 0.5 ₽ per 2,000 words).
- Node 22+, no packages.
- It is an **optional** step of the correctness review in the `ru-proofread` skill and in the `page-proofread`, `book-summary` and `lecture-summary` workflows.
- It never blocks a workflow. No key, no balance, no network or an API error: it prints `SKIP` and exits 0.

## Run

From the repo root:

```bash
node scripts/yandex-proofread/proofread.mjs <page.md>                 # report only (hints)
node scripts/yandex-proofread/proofread.mjs --write <page.md>         # apply the fixes
node scripts/yandex-proofread/proofread.mjs --model yandexgpt-5.1/latest <page.md>
node scripts/yandex-proofread/proofread.mjs                           # home page files
```

## How it works

1. It cuts front matter, code blocks, imports and `<style>`/`<script>` out of the page. Only prose goes to the model.
2. It sends the prose in chunks of about 6,000 characters.
3. The model returns fixes: `было`, `стало`, reason.
4. A fix counts only if `было` is in the file exactly once. Otherwise it is `SKIPPED`.
5. Without `--write` nothing changes. The output lines are `hint`.

## The hints are often wrong

A small model, tested on real pages:

| It got right | It got wrong |
|---|---|
| «не смотря» → «несмотря» | Put the dash in the wrong place: «это — человек» |
| «обьём» → «объём» | "Fixed" a correct case: «переход в инжиниринг данных» |
| Missing commas | Wanted to change the brand «Инжиниринг Данных» |

Results, December 2026:

| Pages | Hints | Applied | Yandex cost |
|---|---|---|---|
| 377 site pages | 181 | 44 (1 in 4) | about 60 ₽ |
| 866 book and lecture pages (already reviewed by `ru-proofread`) | 1,997 | 42 (1 in 50) | about 500 ₽ |

So use it on new pages, inside the review. A second run on reviewed pages costs much and finds little.

The script drops (`SKIPPED: <reason>`) hints that were always wrong: headings, links, code, table syntax, a changed number, a decimal comma (`3,20` → `3.20`), changed Latin text, quotes only, spaces only, removed «ё», `кеш` ↔ `кэш` (both are correct). The reviewer also never takes a hint that changes a fact, a name or the style.

Often the error is real and the fix is wrong. Then write your own fix.

It misses calques. `check.py` and the review agent catch those. So the review agent takes a hint only if it is a real error by `.claude/skills/ru-proofread/references/rules.md`. It never takes a hint that changes a term, a name or the style.

## Models

Tested on one text with 6 known errors. Prices from the AI Studio pricing page, December 2026, VAT included.

| Model | Errors fixed | Time | ₽ per 1K tokens, in / out |
|---|---|---|---|
| `aliceai-llm-flash` (default) | 4/6 | 4 s | 0.1 / 0.2 |
| `yandexgpt-5.1` | 5/6 | 1 s | 0.8 / 0.8 |
| `aliceai-llm` | 4/6 | 5 s | 0.5 / 1.2 |
| `yandexgpt-5-pro` | 4/6 | 4 s | 1.2 / 1.2 |
| `deepseek-v4.1-flash` | 5/6 | 8 s | 0.3 / 0.5 |

DeepSeek, Qwen and GLM also work, but they think before they answer: slow and many output tokens.

## Yandex Cloud access

| What | Value |
|---|---|
| Cloud | `cloud-thunder-258` (`b1gbplbq543b6j4jlt2f`) |
| Folder | `default` (`b1g81e3sjge17t45ovek`) |
| Service account | `ai-studio-dcd416` |
| Role on the folder | `ai.editor` |
| Key scopes | `yc.ai.languageModels.execute`, `yc.ai.foundationModels.execute` |

The key is in `.env` in the repo root:

```
YANDEX_GPT_KEY=AQVN...
```

`.env` is in `.gitignore`. Never commit the key.

### New key with the CLI

```bash
curl -sSL https://storage.yandexcloud.net/yandexcloud-yc/install.sh | bash
source ~/.zshrc
yc init    # browser login, cloud cloud-thunder-258, folder default

yc iam api-key create --service-account-name ai-studio-dcd416 \
  --scopes yc.ai.languageModels.execute,yc.ai.foundationModels.execute
```

Copy `secret` from the output into `.env`. Delete the old key: `yc iam api-key list --service-account-name ai-studio-dcd416`, then `yc iam api-key delete <id>`.

## Error 403

`Permission EXEC denied` or `PermissionDenied` is an access problem, not a script problem.

- The default AI Studio key did not work. A new key with the two scopes above fixed it.
- Or the account has no `ai.editor` role on the folder.

Check that the cloud and billing work, with your own login instead of the key:

```bash
curl -s https://llm.api.cloud.yandex.net/foundationModels/v1/completion \
  -H "Authorization: Bearer $(yc iam create-token)" \
  -H "Content-Type: application/json" \
  -d '{"modelUri":"gpt://b1g81e3sjge17t45ovek/aliceai-llm-flash/latest","messages":[{"role":"user","text":"Привет"}]}'
```

If this works and the script does not, make a new key.

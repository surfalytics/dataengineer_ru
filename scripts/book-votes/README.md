# book-votes: reader ratings for books

Readers rate books on `/book-summaries/` with 1–5 stars. There are no accounts. The API runs in Yandex Cloud.

## Parts

| Part | Files | What it does |
|---|---|---|
| Catalog page | `src/components/BookCatalog.astro`, `book-votes.ts` | Covers, scores and stars. The browser solves a proof-of-work task before each vote |
| API | `api/handler.mjs` | Checks each vote: site origin, proof-of-work, book list, IP and network limits |
| Storage | `api/store-ydb.mjs` (cloud), `api/store-memory.mjs` (local, tests) | Same methods in both |
| Function | `api/index.mjs` | Yandex Cloud Function entry. `deploy.sh` bundles it into one `index.js` |
| Book list | `src/pages/books.json.ts` | `/books.json`. The API takes votes only for these books |
| Ratings in the build | `fetch-ratings.mjs` | Before each build, saves `/stats` to `src/data/book-ratings.json` (not in git) |

The site rebuilds every night (cron in `deploy.yml`). So ranks and averages change once a day.

The page loads fresh numbers from `/stats` in two cases:

- The reader has voted in this browser. They see fresh numbers at once.
- The numbers in the page are older than 24 hours, or missing. This happens when GitHub skips the nightly run, or the API did not answer during the build. So, while the API works, readers never see numbers older than one day.

## Bot protection

1. Requests only from `https://dataengineer.ru` (Origin check).
2. Proof-of-work (ALTCHA): about 0.1 s of browser work per vote. Each task works once, expires in 10 minutes, and the vote must come at least 1 s after the task.
3. At most 30 votes per IP per day.
4. At most 3 browsers per book from one network (/24 for IPv4, /56 for IPv6).
5. Only books from `/books.json`.
6. No raw IPs are stored, only HMAC hashes. The gateway request log is off.

A second vote from the same browser replaces the first one.

## Yandex Cloud

Folder `default`. All resources are named `book-votes`.

| Resource | Settings |
|---|---|
| API Gateway | `https://d5d2gvvolrk4blr8mups.fovt0b64.apigw.yandexcloud.net`: `/challenge`, `/vote`, `/stats` |
| Cloud Function | Node.js 22, 128 MB, 10 s timeout, at most 2 instances per zone |
| YDB Serverless | At most 1 GB and 10 RU/s. Tables `votes`, `book_stats`, `nonces`, `hits` |
| Service account | `ydb.editor` on the database, `functions.functionInvoker` on the function |
| Budget | `book-votes`: 500 ₽ a month, email at 50%, 80% and 100% |

- The secret `VOTES_SECRET` is in `.env` (not in git) and in the function settings. If you change it, the IP and network limits reset.
- Function logs: Yandex closed Cloud Logging to new accounts on 2026-10-22. Look in Monium.

## Alerts

`.github/workflows/book-votes-check.yml` runs `smoke.mjs --site` every 6 hours. It tries up to 3 times, one minute apart. If all tries fail, the run fails and GitHub sends an email.

- The email goes to the person who last changed the schedule in that file. They need this setting in GitHub: Settings → Notifications → Actions → Email, "Only notify for failed workflows".
- To test the email: Actions → Check book votes → Run workflow, and enter a wrong API address.
- The nightly site build does not fail when the API is down. It only prints a warning.
- GitHub turns off scheduled runs after 60 days with no repository activity. Then there are no checks and no emails.

## Commands

```bash
# Deploy or update. Safe to run again.
bash scripts/book-votes/deploy.sh

# Check the live API. Writes nothing. With --site, also checks the catalog page and /books.json.
node scripts/book-votes/smoke.mjs https://d5d2gvvolrk4blr8mups.fovt0b64.apigw.yandexcloud.net --site

# Tests in memory
node scripts/book-votes/test.mjs

# The same tests on YDB, in temporary tables that are dropped at the end
npm ci --prefix scripts/book-votes/api
YDB_CONNECTION_STRING=$(yc ydb database get book-votes --format json | jq -r .endpoint | sed 's|/?database=/|/|') \
YDB_ACCESS_TOKEN_CREDENTIALS=$(yc iam create-token) node scripts/book-votes/test.mjs --ydb

# Local preview with a local API. Votes stay in memory.
node scripts/book-votes/dev-server.mjs
PUBLIC_BOOK_VOTES_API=http://localhost:8787 npm run dev
```

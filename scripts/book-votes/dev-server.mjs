// Локальный API оценок для разработки. Голоса хранятся в памяти и пропадают при остановке.
//
//   node scripts/book-votes/dev-server.mjs [--seed ratings.json] [--port 8787]
//   PUBLIC_BOOK_VOTES_API=http://localhost:8787 npm run dev
//
// --seed: файл в формате src/data/book-ratings.json, чтобы начать с готовых сумм.
import http from 'node:http';
import { readFileSync } from 'node:fs';
import { parseArgs } from 'node:util';
import { createHandler } from './api/handler.mjs';
import { createMemoryStore } from './api/store-memory.mjs';

const { values } = parseArgs({ options: { seed: { type: 'string' }, port: { type: 'string', default: '8787' } } });
const seed = values.seed ? JSON.parse(readFileSync(values.seed, 'utf8')).books : {};

const handler = createHandler({
  store: createMemoryStore({ seed }),
  secret: process.env.VOTES_SECRET || 'local-dev-secret-not-for-production-use',
  origins: ['http://localhost:4321', 'http://127.0.0.1:4321'],
});

http
  .createServer(async (req, res) => {
    const chunks = [];
    for await (const c of req) chunks.push(c);
    const r = await handler({
      httpMethod: req.method,
      path: new URL(req.url, 'http://localhost').pathname,
      headers: req.headers,
      body: Buffer.concat(chunks).toString('utf8'),
      isBase64Encoded: false,
      requestContext: { identity: { sourceIp: req.socket.remoteAddress } },
    });
    res.writeHead(r.statusCode, r.headers);
    res.end(r.body);
    console.log(`${req.method} ${req.url} -> ${r.statusCode} ${r.statusCode >= 400 ? r.body : ''}`);
  })
  .listen(Number(values.port), () => console.log(`API оценок: http://localhost:${values.port}`));

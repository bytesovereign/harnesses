# Local JSON webhook

Use Node 24 and npm. From this directory, run `npm ci`, `npm run check`, then
`npm test`. The tests start isolated local Workers with disposable credentials.
No deployment or Cloudflare account is required. Hosting costs depend on usage.

For a manual run, use a POSIX shell in a fresh checkout.

```sh
node -e 'require("node:fs").writeFileSync(".dev.vars", "WEBHOOK_TOKEN=" + crypto.randomUUID(), {flag:"wx",mode:0o600})'
npm run dev -- --port 8787
```

In another shell in the same directory, test both routes.

```sh
curl -i http://127.0.0.1:8787/
curl -i http://127.0.0.1:8787/webhook \
  -H "Authorization: Bearer $(node --env-file=.dev.vars -p 'process.env.WEBHOOK_TOKEN')" \
  -H 'Content-Type: application/json' -d '{"event":"ping"}'
```

`GET /` checks availability. `POST /webhook` accepts a UTF-8 JSON object of
up to 16 KiB, acknowledges it and discards it. Missing configuration disables
the webhook (503). Missing or invalid credentials return 401. Keep `.dev.vars`
private. This demo provides no persistence, delivery retries or replay protection.

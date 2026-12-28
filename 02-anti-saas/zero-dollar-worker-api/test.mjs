import assert from "node:assert/strict";
import test from "node:test";
import { unstable_dev } from "wrangler";

const token = crypto.randomUUID();
const headers = { authorization: "Bearer " + token, "content-type": "application/json" };
const post = { method: "POST", headers, body: '{"event":"demo"}' };

async function start(t, secret) {
  const worker = await unstable_dev("src/index.ts", {
    local: true,
    logLevel: "error",
    vars: { WEBHOOK_TOKEN: secret },
    experimental: { disableExperimentalWarning: true },
  });
  t.after(() => worker.stop());
  return worker;
}

test("a missing secret disables the webhook", async t => {
  const worker = await start(t, "");
  assert.equal((await worker.fetch("/webhook", post)).status, 503);
});

test("public health check and protected webhook", async t => {
  const worker = await start(t, token);
  const cases = [
    ["/", {}, 200],
    ["/missing", {}, 404],
    ["/webhook", {}, 405],
    ["/webhook", { ...post, headers: {} }, 401],
    ["/webhook", { ...post, headers: { ...headers, authorization: "Bearer wrong" } }, 401],
    ["/webhook", { ...post, headers: { ...headers, "content-type": "text/plain" } }, 415],
    ["/webhook", { ...post, body: "{" }, 400],
    ["/webhook", { ...post, body: "[]" }, 400],
    ["/webhook", { ...post, body: "x".repeat(16385) }, 413],
    ["/webhook", post, 200],
  ];
  for (const [path, init, status] of cases) {
    await t.test((init.method ?? "GET") + " " + path + " -> " + status, async () => {
      const response = await worker.fetch(path, init);
      assert.equal(response.status, status);
      assert.equal((await response.json()).ok, status === 200);
    });
  }
});

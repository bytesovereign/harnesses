const maxBytes = 16 * 1024;

function error(status: number, message: string, headers?: HeadersInit) {
  return Response.json({ ok: false, error: message }, { status, headers });
}

async function authorized(header: string, token: string) {
  const digest = (s: string) => crypto.subtle.digest("SHA-256", new TextEncoder().encode(s));
  const [actual, expected] = await Promise.all([digest(header), digest("Bearer " + token)]);
  return crypto.subtle.timingSafeEqual(actual, expected);
}

export default {
  async fetch(request: Request, env: { WEBHOOK_TOKEN?: string }): Promise<Response> {
    const path = new URL(request.url).pathname;
    if (path !== "/" && path !== "/webhook") return error(404, "Not found");
    const method = path === "/" ? "GET" : "POST";
    if (request.method !== method) return error(405, "Method not allowed", { Allow: method });
    if (path === "/") return Response.json({ ok: true });

    if (!env.WEBHOOK_TOKEN) return error(503, "Webhook disabled");
    if (!await authorized(request.headers.get("Authorization") ?? "", env.WEBHOOK_TOKEN)) {
      return error(401, "Unauthorized", { "WWW-Authenticate": "Bearer" });
    }
    const type = request.headers.get("Content-Type")?.split(";")[0].trim().toLowerCase();
    if (type !== "application/json") return error(415, "Expected application/json");
    if (!request.body) return error(400, "Missing body");

    // Count the actual stream, including requests without a Content-Length header.
    const bytes = new Uint8Array(maxBytes);
    let size = 0;
    for await (const chunk of request.body) {
      if (size + chunk.length > maxBytes) return error(413, "Body exceeds 16 KiB");
      bytes.set(chunk, size);
      size += chunk.length;
    }
    try {
      const event: unknown = JSON.parse(new TextDecoder("utf-8", { fatal: true }).decode(bytes.subarray(0, size)));
      if (event && typeof event === "object" && !Array.isArray(event)) {
        return Response.json({ ok: true });
      }
    } catch {
      return error(400, "Invalid UTF-8 or JSON");
    }
    return error(400, "Expected a JSON object");
  },
};

import { readFile } from "node:fs/promises";
import { createServer, type IncomingMessage, type Server, type ServerResponse } from "node:http";
import { extname, join, normalize } from "node:path";
import { fileURLToPath } from "node:url";
import type { MessagesClient } from "./ai.js";
import { createClient } from "./client.js";
import { analyze } from "./matcher.js";

const ROOT = fileURLToPath(new URL("..", import.meta.url));
const PUBLIC_DIR = join(ROOT, "public");
const SAMPLES_DIR = join(ROOT, "samples");
const MAX_BODY = 100_000; // characters; a CV plus a job post fits easily
const TYPES: Record<string, string> = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".svg": "image/svg+xml",
};

function sendJson(res: ServerResponse, status: number, body: unknown): void {
  res.writeHead(status, { "content-type": "application/json; charset=utf-8" });
  res.end(JSON.stringify(body));
}

async function readBody(req: IncomingMessage): Promise<string> {
  let body = "";
  for await (const chunk of req) {
    body += chunk;
    if (body.length > MAX_BODY) throw Object.assign(new Error("Request is too large."), { status: 413 });
  }
  return body;
}

async function serveStatic(pathname: string, res: ServerResponse): Promise<void> {
  const file = normalize(join(PUBLIC_DIR, pathname === "/" ? "index.html" : pathname));
  if (!file.startsWith(PUBLIC_DIR)) return sendJson(res, 403, { error: "Forbidden" });
  try {
    const data = await readFile(file);
    res.writeHead(200, { "content-type": TYPES[extname(file)] ?? "application/octet-stream" });
    res.end(data);
  } catch {
    sendJson(res, 404, { error: "Not found" });
  }
}

/** Builds the HTTP server. Pass a client to use the AI review, or null for offline mode. */
export function createApp(client: MessagesClient | null = createClient()): Server {
  return createServer(async (req, res) => {
    const { pathname } = new URL(req.url ?? "/", "http://localhost");
    try {
      if (req.method === "GET" && pathname === "/api/status") {
        return sendJson(res, 200, { mode: client ? "ai" : "offline" });
      }
      if (req.method === "GET" && pathname === "/api/sample") {
        const [cv, jd] = await Promise.all([
          readFile(join(SAMPLES_DIR, "cv-junior-developer.md"), "utf8"),
          readFile(join(SAMPLES_DIR, "jd-backend-intern.md"), "utf8"),
        ]);
        return sendJson(res, 200, { cv, jd });
      }
      if (req.method === "POST" && pathname === "/api/match") {
        let input: { cv?: unknown; jd?: unknown };
        try {
          input = JSON.parse(await readBody(req));
        } catch (err) {
          const status = (err as { status?: number }).status ?? 400;
          return sendJson(res, status, { error: status === 413 ? "Request is too large." : "Body must be JSON." });
        }
        if (typeof input.cv !== "string" || typeof input.jd !== "string" || !input.cv.trim() || !input.jd.trim()) {
          return sendJson(res, 400, { error: "Send both 'cv' and 'jd' as non-empty text." });
        }
        return sendJson(res, 200, await analyze(input.cv, input.jd, { client }));
      }
      if (req.method === "GET") return serveStatic(pathname, res);
      sendJson(res, 405, { error: "Method not allowed" });
    } catch (err) {
      sendJson(res, 500, { error: (err as Error).message });
    }
  });
}

if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) {
  const port = Number(process.env.PORT ?? 3000);
  const client = createClient();
  createApp(client).listen(port, () => {
    console.log(`Resume matcher running at http://localhost:${port} (${client ? "AI" : "offline"} mode)`);
  });
}

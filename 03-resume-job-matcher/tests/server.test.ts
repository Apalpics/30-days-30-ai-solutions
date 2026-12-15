import type { AddressInfo } from "node:net";
import type { Server } from "node:http";
import { afterAll, beforeAll, describe, expect, it } from "vitest";
import { createApp } from "../src/server.js";

let server: Server;
let base: string;

beforeAll(async () => {
  server = createApp(null);
  await new Promise<void>((resolve) => server.listen(0, resolve));
  base = `http://127.0.0.1:${(server.address() as AddressInfo).port}`;
});

afterAll(() => new Promise<void>((resolve) => server.close(() => resolve())));

describe("HTTP API", () => {
  it("reports offline mode without a client", async () => {
    expect(await (await fetch(`${base}/api/status`)).json()).toEqual({ mode: "offline" });
  });

  it("matches the sample end to end", async () => {
    const sample = await (await fetch(`${base}/api/sample`)).json();
    const res = await fetch(`${base}/api/match`, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify(sample),
    });
    expect(res.status).toBe(200);
    const report = await res.json();
    expect(report.score).toBeGreaterThan(0);
    expect(report.mode).toBe("offline");
  });

  it("returns 400 for missing fields and bad JSON", async () => {
    const post = (body: string) => fetch(`${base}/api/match`, { method: "POST", body });
    expect((await post(JSON.stringify({ cv: "x" }))).status).toBe(400);
    expect((await post("{not json")).status).toBe(400);
  });

  it("serves the UI and blocks path traversal", async () => {
    const page = await fetch(`${base}/`);
    expect(page.headers.get("content-type")).toContain("text/html");
    expect((await fetch(`${base}/..%2fpackage.json`)).status).not.toBe(200);
  });
});

import { readFileSync } from "node:fs";
import { describe, expect, it, vi } from "vitest";
import { buildPrompt, MODEL, parseReply, type MessagesClient } from "../src/ai.js";
import { toMarkdown } from "../src/format.js";
import { analyze } from "../src/matcher.js";

const cv = readFileSync(new URL("../samples/cv-junior-developer.md", import.meta.url), "utf8");
const jd = readFileSync(new URL("../samples/jd-backend-intern.md", import.meta.url), "utf8");

function fakeClient(reply: string | Error): MessagesClient & { calls: unknown[] } {
  const calls: unknown[] = [];
  return {
    calls,
    messages: {
      create: vi.fn(async (params) => {
        calls.push(params);
        if (reply instanceof Error) throw reply;
        return { content: [{ type: "text", text: reply }] };
      }),
    },
  };
}

describe("analyze", () => {
  it("works offline on the sample files", async () => {
    const r = await analyze(cv, jd, { currentYear: 2026 });
    expect(r.mode).toBe("offline");
    expect(r.jobTitle).toBe("Junior Backend Developer (Internship)");
    expect(r.missingRequired).toContain("Node.js");
    expect(r.matchedPreferred).toEqual(["Python"]);
    expect(r.bullets.length).toBeGreaterThan(0);
    expect(r.summary).toContain(`${r.score}/100`);
  });

  it("uses Claude's summary and bullets when a client is given", async () => {
    const client = fakeClient(
      'Sure:\n{"summary": "Good base.", "bullets": [{"original": "a", "suggestion": "b", "why": "c"}]}',
    );
    const r = await analyze(cv, jd, { client });
    expect(r.mode).toBe("ai");
    expect(r.summary).toBe("Good base.");
    expect(r.bullets).toEqual([{ original: "a", suggestion: "b", why: "c" }]);
    expect((client.calls[0] as { model: string }).model).toBe(MODEL);
  });

  it("falls back to offline results when the AI call fails", async () => {
    const r = await analyze(cv, jd, { client: fakeClient(new Error("network down")) });
    expect(r.mode).toBe("offline");
    expect(r.warning).toContain("network down");
  });

  it("rejects empty input", async () => {
    await expect(analyze(" ", jd)).rejects.toThrow("Both the CV and the job post");
  });
});

describe("ai helpers", () => {
  it("puts the skill gaps and both documents in the prompt", async () => {
    const r = await analyze(cv, jd);
    const prompt = buildPrompt(cv, jd, r, ["Worked on the club website"]);
    expect(prompt).toContain("Required skills missing from the CV: Node.js");
    expect(prompt).toContain("<cv>");
    expect(prompt).toContain("- Worked on the club website");
  });

  it("throws on a reply with no JSON", () => {
    expect(() => parseReply("no json here")).toThrow();
  });
});

describe("toMarkdown", () => {
  it("renders the score, skills and bullets", async () => {
    const md = toMarkdown(await analyze(cv, jd));
    expect(md).toMatch(/\*\*Score:\*\* \d+\/100/);
    expect(md).toContain("## Stronger bullet points");
    expect(md).toContain("Missing (required): Node.js");
  });
});

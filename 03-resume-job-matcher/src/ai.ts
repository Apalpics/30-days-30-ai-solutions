import type { MatchScore } from "./score.js";

export const MODEL = "claude-sonnet-5-5";

export interface AiReview {
  summary: string;
  bullets: { original: string; suggestion: string; why: string }[];
}

/** The small part of the Anthropic client this app uses, so tests can pass a fake. */
export interface MessagesClient {
  messages: {
    create(params: {
      model: string;
      max_tokens: number;
      system?: string;
      messages: { role: "user" | "assistant"; content: string }[];
    }): Promise<{ content: { type: string; text?: string }[] }>;
  };
}

export const SYSTEM_PROMPT =
  "You are a careful CV coach for students and junior developers. " +
  "You only use facts that are already in the CV. Never invent employers, numbers, tools or skills. " +
  "Where a number would help but is not in the CV, write a placeholder in square brackets, e.g. [number of users].";

export function buildPrompt(cv: string, jd: string, match: MatchScore, bullets: string[]): string {
  return [
    "Compare this CV with the job post.",
    "",
    `Keyword match score: ${match.score}/100 (${match.verdict}).`,
    `Required skills found in the CV: ${match.matchedRequired.join(", ") || "none"}.`,
    `Required skills missing from the CV: ${match.missingRequired.join(", ") || "none"}.`,
    `Preferred skills missing: ${match.missingPreferred.join(", ") || "none"}.`,
    "",
    "<job_post>",
    jd.trim(),
    "</job_post>",
    "",
    "<cv>",
    cv.trim(),
    "</cv>",
    "",
    "Rewrite up to 4 of these CV bullets so they fit the job better. Keep each one true to the CV:",
    ...bullets.map((b) => `- ${b}`),
    "",
    "Reply with JSON only, in this shape:",
    '{"summary": "3 short sentences: overall fit, the biggest gap, and the one thing to do first",',
    ' "bullets": [{"original": "...", "suggestion": "...", "why": "one short reason"}]}',
  ].join("\n");
}

export function parseReply(reply: string): AiReview {
  const match = /\{[\s\S]*\}/.exec(reply);
  if (!match) throw new Error("The model reply had no JSON object.");
  const data = JSON.parse(match[0]) as Partial<AiReview>;
  return {
    summary: String(data.summary ?? "").trim(),
    bullets: Array.isArray(data.bullets)
      ? data.bullets
          .filter((b) => b && typeof b.suggestion === "string")
          .map((b) => ({ original: String(b.original ?? ""), suggestion: b.suggestion.trim(), why: String(b.why ?? "") }))
      : [],
  };
}

export async function aiReview(
  client: MessagesClient,
  cv: string,
  jd: string,
  match: MatchScore,
  bullets: string[],
): Promise<AiReview> {
  const response = await client.messages.create({
    model: MODEL,
    max_tokens: 1200,
    system: SYSTEM_PROMPT,
    messages: [{ role: "user", content: buildPrompt(cv, jd, match, bullets) }],
  });
  const text = response.content
    .map((block) => (block.type === "text" ? block.text ?? "" : ""))
    .join("");
  return parseReply(text);
}

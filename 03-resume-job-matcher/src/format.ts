import type { MatchReport } from "./matcher.js";

const list = (items: string[]) => (items.length ? items.join(", ") : "none");

/** Renders a report as Markdown, for the terminal and for saving to a file. */
export function toMarkdown(r: MatchReport): string {
  const lines = [
    `# Match report${r.jobTitle ? `: ${r.jobTitle}` : ""}`,
    "",
    `**Score:** ${r.score}/100 (${r.verdict})  `,
    `**Mode:** ${r.mode === "ai" ? "AI review (Claude)" : "offline rules"}  `,
    `**Wording overlap:** ${r.keywordSimilarity}`,
    "",
    r.summary,
    "",
    "## Skills",
    "",
    `- Matched (required): ${list(r.matchedRequired)}`,
    `- Matched (nice to have): ${list(r.matchedPreferred)}`,
    `- Missing (required): ${list(r.missingRequired)}`,
    `- Missing (nice to have): ${list(r.missingPreferred)}`,
    `- On the CV but not asked for: ${list(r.extraSkills)}`,
  ];
  if (r.experienceNote) lines.push("", `> ${r.experienceNote}`);
  if (r.warning) lines.push("", `> ${r.warning}`);
  lines.push("", "## Stronger bullet points", "");
  if (!r.bullets.length) lines.push("Your bullets already read well.");
  r.bullets.forEach((b, i) => {
    lines.push(`${i + 1}. Before: ${b.original}`, `   After:  ${b.suggestion}`, `   Why:    ${b.why}`, "");
  });
  return lines.join("\n").trimEnd() + "\n";
}

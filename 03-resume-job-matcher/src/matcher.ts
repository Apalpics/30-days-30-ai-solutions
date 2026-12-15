import { aiReview, type MessagesClient } from "./ai.js";
import { reviewBullets } from "./bullets.js";
import { parseJobPost } from "./jobPost.js";
import { parseResume } from "./resume.js";
import { scoreMatch, type MatchScore } from "./score.js";

export interface BulletSuggestion {
  original: string;
  suggestion: string;
  why: string;
}

export interface MatchReport extends MatchScore {
  jobTitle: string;
  mode: "ai" | "offline";
  summary: string;
  bullets: BulletSuggestion[];
  warning?: string;
}

export interface AnalyzeOptions {
  client?: MessagesClient | null;
  currentYear?: number;
}

/** Plain-language summary used in offline mode. */
export function offlineSummary(m: MatchScore, jobTitle: string): string {
  const parts = [`${m.score}/100${jobTitle ? ` for ${jobTitle}` : ""}.`];
  const total = m.matchedRequired.length + m.missingRequired.length;
  parts.push(`The CV covers ${m.matchedRequired.length} of ${total} required skills.`);
  if (m.missingRequired.length) {
    parts.push(
      `If you have used ${m.missingRequired.slice(0, 3).join(", ")}, say so in a project bullet; if not, they are the first gaps to close.`,
    );
  } else if (m.missingPreferred.length) {
    parts.push(`All required skills are there. ${m.missingPreferred[0]} would make it stronger.`);
  } else {
    parts.push("Every listed skill is covered, so focus on adding numbers to your bullets.");
  }
  return parts.join(" ");
}

/**
 * Runs the full comparison. The score and skill lists always come from the
 * deterministic rules, so they are the same with or without a key. With a
 * client, Claude writes the summary and the bullet rewrites; if that call
 * fails, the report falls back to the offline text and says why.
 */
export async function analyze(cv: string, jd: string, options: AnalyzeOptions = {}): Promise<MatchReport> {
  if (!cv.trim() || !jd.trim()) throw new Error("Both the CV and the job post are needed.");
  const resume = parseResume(cv, undefined, options.currentYear);
  const job = parseJobPost(jd);
  const match = scoreMatch(resume, job, cv, jd);
  const offline = reviewBullets(resume.bullets).map((r) => ({
    original: r.original,
    suggestion: r.suggestion,
    why: r.issues.join(" "),
  }));
  const base = { ...match, jobTitle: job.title, summary: offlineSummary(match, job.title), bullets: offline };

  if (!options.client) return { ...base, mode: "offline" };
  try {
    const review = await aiReview(options.client, cv, jd, match, resume.bullets.slice(0, 8));
    return {
      ...base,
      mode: "ai",
      summary: review.summary || base.summary,
      bullets: review.bullets.length ? review.bullets : offline,
    };
  } catch (err) {
    return { ...base, mode: "offline", warning: `AI review failed, showing offline results (${(err as Error).message}).` };
  }
}

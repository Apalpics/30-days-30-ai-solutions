import type { JobPost } from "./jobPost.js";
import type { Resume } from "./resume.js";

export interface MatchScore {
  score: number;
  verdict: "Strong match" | "Good partial match" | "Stretch role";
  matchedRequired: string[];
  matchedPreferred: string[];
  missingRequired: string[];
  missingPreferred: string[];
  extraSkills: string[];
  keywordSimilarity: number;
  experienceNote: string | null;
}

const STOPWORDS = new Set(
  (
    "a an and are as at be by for from has have in is it its of on or our that the this to we will with you your " +
    "who what which when where how all any can able also about into using use used work working role team " +
    "experience years year strong good great plus must nice skills skill ability knowledge etc i my me am"
  ).split(" "),
);

/** Lowercase content words (3+ letters, no stopwords). */
export function contentWords(text: string): string[] {
  return (text.toLowerCase().match(/[a-z][a-z+#.]*[a-z+#]|[a-z]/g) ?? []).filter(
    (w) => w.length >= 3 && !STOPWORDS.has(w),
  );
}

/** Cosine similarity of two texts' word-count vectors, from 0 to 1. */
export function cosineSimilarity(a: string, b: string): number {
  const count = (words: string[]) => {
    const m = new Map<string, number>();
    for (const w of words) m.set(w, (m.get(w) ?? 0) + 1);
    return m;
  };
  const va = count(contentWords(a));
  const vb = count(contentWords(b));
  let dot = 0;
  for (const [w, n] of va) dot += n * (vb.get(w) ?? 0);
  const norm = (v: Map<string, number>) => Math.sqrt([...v.values()].reduce((s, n) => s + n * n, 0));
  const denom = norm(va) * norm(vb);
  return denom === 0 ? 0 : dot / denom;
}

function verdictFor(score: number): MatchScore["verdict"] {
  if (score >= 75) return "Strong match";
  if (score >= 50) return "Good partial match";
  return "Stretch role";
}

/**
 * Score out of 100:
 *   65% required-skill coverage, 15% preferred-skill coverage and 20% general
 *   wording overlap (cosine similarity). When a post lists no preferred skills,
 *   their weight moves to the required skills. Falling short on the stated
 *   years of experience costs 5 points and adds a note, rather than ruling the
 *   candidate out, because students often meet the bar through projects.
 */
export function scoreMatch(resume: Resume, job: JobPost, cvText: string, jdText: string): MatchScore {
  const have = new Set(resume.skills);
  const matchedRequired = job.required.filter((s) => have.has(s));
  const matchedPreferred = job.preferred.filter((s) => have.has(s));
  const wanted = new Set([...job.required, ...job.preferred]);

  const reqCov = job.required.length ? matchedRequired.length / job.required.length : 1;
  const prefCov = job.preferred.length ? matchedPreferred.length / job.preferred.length : 0;
  const similarity = cosineSimilarity(cvText, jdText);
  // Wording overlap between two real documents rarely passes ~0.5, so scale it up and cap at 1.
  const simPart = Math.min(similarity * 2, 1);

  let raw = job.preferred.length
    ? 0.65 * reqCov + 0.15 * prefCov + 0.2 * simPart
    : 0.8 * reqCov + 0.2 * simPart;
  let experienceNote: string | null = null;
  if (job.minYears !== null && resume.years < job.minYears) {
    raw -= 0.05;
    experienceNote =
      `The post asks for ${job.minYears}+ years; the CV shows about ${resume.years} from its dates. ` +
      "Point to projects, internships or part-time work that cover the gap.";
  }
  const score = Math.max(0, Math.min(100, Math.round(raw * 100)));

  return {
    score,
    verdict: verdictFor(score),
    matchedRequired,
    matchedPreferred,
    missingRequired: job.required.filter((s) => !have.has(s)),
    missingPreferred: job.preferred.filter((s) => !have.has(s)),
    extraSkills: resume.skills.filter((s) => !wanted.has(s)),
    keywordSimilarity: Math.round(similarity * 100) / 100,
    experienceNote,
  };
}

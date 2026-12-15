export interface BulletReview {
  original: string;
  issues: string[];
  suggestion: string;
}

const IRREGULAR: Record<string, string> = {
  build: "built", write: "wrote", lead: "led", make: "made", run: "ran", teach: "taught",
  set: "set", get: "got", give: "gave", take: "took", find: "found", bring: "brought",
  hold: "held", keep: "kept", begin: "began", do: "did", draw: "drew", grow: "grew",
};

/**
 * Turns "building" into "built" and "managing" into "managed". Adding "ed" to
 * the stem works for regular verbs whether or not they end in "e"
 * (creat-ed, manag-ed, us-ed), so only irregular verbs need a lookup.
 */
export function gerundToPast(word: string): string {
  const w = word.toLowerCase();
  if (!w.endsWith("ing") || w.length < 5) return word;
  const stem = w.slice(0, -3);
  const doubled = /([b-df-hj-np-tv-z])\1$/.test(stem) && !/(ll|ss|ff|zz)$/.test(stem);
  const irregular = IRREGULAR[stem] ?? IRREGULAR[stem + "e"] ?? (doubled ? IRREGULAR[stem.slice(0, -1)] : undefined);
  if (irregular) return irregular;
  if (/[^aeiou]y$/.test(stem)) return stem.slice(0, -1) + "ied";
  return stem + "ed";
}

const capitalize = (s: string) => s.charAt(0).toUpperCase() + s.slice(1);

interface Rewrite {
  pattern: RegExp;
  issue: string;
  rewrite: (rest: string, m: RegExpExecArray) => string;
}

const WEAK_OPENERS: Rewrite[] = [
  {
    pattern: /^(?:i\s+was\s+|was\s+)?responsible\s+for\s+(\w+ing)\b\s*/i,
    issue: '"Responsible for" describes a duty, not an achievement.',
    rewrite: (rest, m) => `${capitalize(gerundToPast(m[1]))} ${rest}`,
  },
  {
    pattern: /^(?:i\s+was\s+|was\s+)?responsible\s+for\s+/i,
    issue: '"Responsible for" describes a duty, not an achievement.',
    rewrite: (rest) => `Owned ${rest}`,
  },
  {
    pattern: /^(?:i\s+)?(?:was\s+)?(?:involved|participated)\s+in\s+/i,
    issue: "Vague opener: say what you did, not that you were there.",
    rewrite: (rest) => `Contributed to ${rest}`,
  },
  {
    pattern: /^(?:i\s+)?(?:helped|assisted)\s+(?:with|in|to)?\s*/i,
    issue: '"Helped" hides your own part. Name the piece you did.',
    rewrite: (rest) => `Supported ${rest}`,
  },
  {
    pattern: /^(?:i\s+)?worked\s+(?:on|with)\s+/i,
    issue: '"Worked on" is vague. Start with a specific action verb.',
    rewrite: (rest) => `Developed ${rest}`,
  },
  {
    pattern: /^(?:my\s+)?(?:duties|tasks)\s+(?:included|were)\s+/i,
    issue: "Lists duties instead of results.",
    rewrite: (rest) => capitalize(rest),
  },
  {
    pattern: /^([a-z]+ing)\s+/i,
    issue: "Starts with an -ing word. Past-tense verbs read as finished results.",
    rewrite: (rest, m) => `${capitalize(gerundToPast(m[1]))} ${rest}`,
  },
  {
    pattern: /^i\s+/i,
    issue: 'CV bullets usually drop "I" and start with the verb.',
    rewrite: (rest) => capitalize(rest),
  },
];

const HAS_NUMBER = /\d|\b(one|two|three|four|five|six|seven|eight|nine|ten|dozens?|hundreds?)\b/i;

/** Rule-based review of one CV bullet: flags weak openers, missing numbers and long lines. */
export function reviewBullet(bullet: string): BulletReview {
  const original = bullet.trim();
  const issues: string[] = [];
  let text = original.replace(/[.;]\s*$/, "");

  for (const rule of WEAK_OPENERS) {
    const m = rule.pattern.exec(text);
    if (m) {
      issues.push(rule.issue);
      text = rule.rewrite(text.slice(m[0].length), m).trim();
      break;
    }
  }

  const words = text.split(/\s+/).length;
  if (words > 28) issues.push(`Long bullet (${words} words). Aim for one line, under about 25 words.`);
  if (!HAS_NUMBER.test(text)) {
    issues.push("No number. Add a result: users, time saved, size, or a grade.");
    text += " [add a number: users, time saved or size]";
  }

  return { original, issues, suggestion: issues.length ? capitalize(text) : original };
}

/** Reviews every bullet and returns the ones that need work, weakest first. */
export function reviewBullets(bullets: string[], limit = 5): BulletReview[] {
  return bullets
    .map(reviewBullet)
    .filter((r) => r.issues.length > 0)
    .sort((a, b) => b.issues.length - a.issues.length)
    .slice(0, limit);
}

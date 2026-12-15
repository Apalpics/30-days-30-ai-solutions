import { findSkills, type Skill, loadSkills } from "./skills.js";

export interface JobPost {
  title: string;
  required: string[];
  preferred: string[];
  minYears: number | null;
}

const PREFERRED_HEADING =
  /\b(nice[\s-]to[\s-]have|preferred|bonus|good[\s-]to[\s-]have|plus(es)?|desirable|optional)\b/i;
const REQUIRED_HEADING =
  /\b(requirements?|required|must[\s-]have|qualifications?|what you('|’)ll need|what we('|’)re looking for|you have|skills)\b/i;
const OTHER_HEADING = /\b(about (us|the (role|company))|benefits|what we offer|perks|how to apply)\b/i;
const INLINE_PREFERRED = /\b(is a plus|a plus|nice to have|bonus|preferred|is an advantage|advantageous)\b/i;

type Section = "required" | "preferred" | "other";

/**
 * Returns the section a heading line starts, or null when the line is content.
 * A heading is a short, non-bullet line (or one ending in ":" or starting
 * with "#"). An unmarked short line that names a skill, such as
 * "Strong SQL skills", is content, not a heading. Unknown marked headings such
 * as "Responsibilities:" count as required.
 */
export function headingKind(line: string, skills: Skill[] = loadSkills()): Section | null {
  const t = line.trim();
  if (!t || /^[-*•]/.test(t)) return null;
  const marked = t.endsWith(":") || /^#{1,6}\s/.test(t);
  if (!marked && (t.split(/\s+/).length > 6 || /[.!?]$/.test(t) || findSkills(t, skills).length > 0)) return null;
  if (PREFERRED_HEADING.test(t)) return "preferred";
  if (REQUIRED_HEADING.test(t)) return "required";
  if (OTHER_HEADING.test(t)) return "other";
  return marked ? "required" : null;
}

/** Extracts the minimum years of experience, e.g. "2+ years" or "at least 3 yrs". */
export function parseMinYears(text: string): number | null {
  const m = /(\d{1,2})\s*\+?\s*(?:-\s*\d{1,2}\s*)?(?:years?|yrs?)\b/i.exec(text);
  return m ? Number(m[1]) : null;
}

/**
 * Splits a job post into required and preferred skills. Each heading switches
 * the current section; text under "Nice to have" or "Bonus" is preferred, and
 * so is any single line that says "is a plus". Everything else counts as
 * required, because most posts list the essentials first without a heading.
 */
export function parseJobPost(text: string, skills: Skill[] = loadSkills()): JobPost {
  const lines = text.split(/\r?\n/);
  const titleIndex = lines.findIndex((l) => l.trim());
  const title = titleIndex === -1 ? "" : lines[titleIndex].replace(/^#+\s*/, "").trim();
  const required = new Set<string>();
  const preferred = new Set<string>();
  let section: Section = "required";

  for (const line of lines.slice(titleIndex + 1)) {
    const kind = headingKind(line, skills);
    if (kind) {
      section = kind;
      continue;
    }
    if (section === "other") continue;
    const target = section === "preferred" || INLINE_PREFERRED.test(line) ? preferred : required;
    for (const s of findSkills(line, skills)) target.add(s);
  }

  for (const s of required) preferred.delete(s);
  return { title, required: [...required], preferred: [...preferred], minYears: parseMinYears(text) };
}

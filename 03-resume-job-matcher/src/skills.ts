import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

export interface Skill {
  name: string;
  category: string;
  aliases: string[];
}

const SKILLS_PATH = fileURLToPath(new URL("../data/skills.json", import.meta.url));

let cached: Skill[] | undefined;

/** Loads the skill taxonomy from data/skills.json (cached after the first call). */
export function loadSkills(path = SKILLS_PATH): Skill[] {
  if (path === SKILLS_PATH && cached) return cached;
  const skills = (JSON.parse(readFileSync(path, "utf8")) as { skills: Skill[] }).skills;
  if (path === SKILLS_PATH) cached = skills;
  return skills;
}

function escapeRegExp(s: string): string {
  return s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

/**
 * A matcher for one alias. Plain \b does not work for names such as "C++",
 * "C#" or "Node.js", so the boundaries are written out by hand: the alias may
 * not touch a letter, digit, "+" or "#", and a trailing "." only counts as the
 * end of a sentence, so "Python." matches but "node.ts" does not match "node".
 */
function aliasPattern(alias: string): RegExp {
  const body = escapeRegExp(alias.toLowerCase()).replace(/\\?[ -]/g, "[\\s-]+");
  return new RegExp(`(?<![a-z0-9+#.])${body}(?![a-z0-9+#]|\\.[a-z0-9])`, "i");
}

const patternCache = new Map<string, RegExp>();

function patternFor(alias: string): RegExp {
  let re = patternCache.get(alias);
  if (!re) {
    re = aliasPattern(alias);
    patternCache.set(alias, re);
  }
  return re;
}

/** Returns the canonical skill names found in the text, in order of first appearance. */
export function findSkills(text: string, skills: Skill[] = loadSkills()): string[] {
  const hits: { name: string; index: number }[] = [];
  for (const skill of skills) {
    let first = -1;
    for (const alias of skill.aliases) {
      const m = patternFor(alias).exec(text);
      if (m && (first === -1 || m.index < first)) first = m.index;
    }
    if (first !== -1) hits.push({ name: skill.name, index: first });
  }
  return hits.sort((a, b) => a.index - b.index).map((h) => h.name);
}

export function categoryOf(name: string, skills: Skill[] = loadSkills()): string {
  return skills.find((s) => s.name === name)?.category ?? "other";
}

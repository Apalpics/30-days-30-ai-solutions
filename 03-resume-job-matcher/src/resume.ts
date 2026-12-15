import { findSkills, type Skill, loadSkills } from "./skills.js";

export interface Resume {
  skills: string[];
  bullets: string[];
  years: number;
}

const BULLET = /^\s*(?:[-*•▪◦]|\d+[.)])\s+(.*\S)\s*$/;
const RANGE =
  /\b((?:19|20)\d{2})\s*(?:-|–|—|to)\s*((?:19|20)\d{2}|present|now|current)\b/gi;

export function extractBullets(text: string): string[] {
  return text
    .split(/\r?\n/)
    .map((l) => BULLET.exec(l)?.[1])
    .filter((b): b is string => Boolean(b) && b!.split(/\s+/).length >= 4);
}

/**
 * Rough years of experience from date ranges such as "2024 - Present".
 * Overlapping ranges are merged so two jobs in the same year are not double counted.
 */
export function estimateYears(text: string, currentYear = new Date().getFullYear()): number {
  const ranges: [number, number][] = [];
  for (const m of text.matchAll(RANGE)) {
    const start = Number(m[1]);
    const end = /^\d/.test(m[2]) ? Number(m[2]) : currentYear;
    if (end >= start) ranges.push([start, end]);
  }
  ranges.sort((a, b) => a[0] - b[0]);
  let total = 0;
  let cur: [number, number] | null = null;
  for (const r of ranges) {
    if (cur && r[0] <= cur[1]) cur[1] = Math.max(cur[1], r[1]);
    else {
      if (cur) total += Math.max(cur[1] - cur[0], 0.5);
      cur = [...r];
    }
  }
  if (cur) total += Math.max(cur[1] - cur[0], 0.5);
  return total;
}

export function parseResume(text: string, skills: Skill[] = loadSkills(), currentYear?: number): Resume {
  return { skills: findSkills(text, skills), bullets: extractBullets(text), years: estimateYears(text, currentYear) };
}

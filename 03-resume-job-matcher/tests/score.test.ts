import { describe, expect, it } from "vitest";
import { cosineSimilarity, scoreMatch } from "../src/score.js";

const job = { title: "Dev", required: ["Python", "SQL"], preferred: ["Docker"], minYears: null };

describe("scoreMatch", () => {
  it("gives a strong match when all required skills are present", () => {
    const resume = { skills: ["Python", "SQL", "Docker"], bullets: [], years: 1 };
    const m = scoreMatch(resume, job, "python sql docker", "python sql docker");
    expect(m.score).toBe(100);
    expect(m.verdict).toBe("Strong match");
    expect(m.missingRequired).toEqual([]);
  });

  it("lists missing and extra skills", () => {
    const resume = { skills: ["Python", "Excel"], bullets: [], years: 1 };
    const m = scoreMatch(resume, job, "python excel", "python sql docker");
    expect(m.matchedRequired).toEqual(["Python"]);
    expect(m.missingRequired).toEqual(["SQL"]);
    expect(m.missingPreferred).toEqual(["Docker"]);
    expect(m.extraSkills).toEqual(["Excel"]);
    // 0.65 * 1/2 required + 0.2 * min(2 * 0.41, 1) wording overlap = 0.49
    expect(m.score).toBe(49);
    expect(m.verdict).toBe("Stretch role");
  });

  it("moves preferred weight to required when the post has no preferred skills", () => {
    const resume = { skills: ["Python", "SQL"], bullets: [], years: 0 };
    const m = scoreMatch(resume, { ...job, preferred: [] }, "a", "b");
    expect(m.score).toBe(80);
  });

  it("takes 5 points off and explains when experience is short", () => {
    const resume = { skills: ["Python", "SQL"], bullets: [], years: 1 };
    const m = scoreMatch(resume, { ...job, preferred: [], minYears: 3 }, "a", "b");
    expect(m.score).toBe(75);
    expect(m.experienceNote).toContain("3+ years");
  });
});

describe("cosineSimilarity", () => {
  it("is 1 for the same words and 0 for no shared words", () => {
    expect(cosineSimilarity("build python apis", "python apis build")).toBeCloseTo(1);
    expect(cosineSimilarity("python", "gardening")).toBe(0);
  });
});

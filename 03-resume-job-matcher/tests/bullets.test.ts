import { describe, expect, it } from "vitest";
import { gerundToPast, reviewBullet, reviewBullets } from "../src/bullets.js";

describe("gerundToPast", () => {
  it.each([
    ["building", "built"],
    ["managing", "managed"],
    ["creating", "created"],
    ["planning", "planned"],
    ["running", "ran"],
    ["setting", "set"],
    ["studying", "studied"],
    ["testing", "tested"],
  ])("%s -> %s", (input, expected) => {
    expect(gerundToPast(input)).toBe(expected);
  });
});

describe("reviewBullet", () => {
  it("rewrites 'Responsible for' + -ing into a past-tense verb", () => {
    const r = reviewBullet("Responsible for managing a team of 4 volunteers.");
    expect(r.suggestion).toBe("Managed a team of 4 volunteers");
    expect(r.issues).toHaveLength(1);
  });

  it("asks for a number when there is none", () => {
    const r = reviewBullet("Worked on the faculty website");
    expect(r.suggestion).toMatch(/^Developed the faculty website \[add a number/);
    expect(r.issues.some((i) => i.includes("No number"))).toBe(true);
  });

  it("leaves a strong bullet alone", () => {
    const strong = "Cut report time from 3 hours to 20 minutes with a Python script";
    expect(reviewBullet(strong)).toEqual({ original: strong, issues: [], suggestion: strong });
  });

  it("returns only bullets that need work, weakest first", () => {
    const out = reviewBullets(["Built 3 apps used by 200 students", "I helped with the club events", "Wrote 12 tests"]);
    expect(out).toHaveLength(1);
    expect(out[0].suggestion.startsWith("Supported the club events")).toBe(true);
  });
});

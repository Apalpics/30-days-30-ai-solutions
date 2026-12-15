import { describe, expect, it } from "vitest";
import { estimateYears, extractBullets, parseResume } from "../src/resume.js";

describe("resume parsing", () => {
  it("extracts bullet lines with at least four words", () => {
    const text = "Skills\n- Python\n• Built a Flask app for students\n1. Wrote tests for the API\nPlain line";
    expect(extractBullets(text)).toEqual(["Built a Flask app for students", "Wrote tests for the API"]);
  });

  it("merges overlapping date ranges and counts Present as this year", () => {
    expect(estimateYears("2022 - 2024 and 2023 – Present", 2026)).toBe(4);
    expect(estimateYears("Intern, 2025 - 2025", 2026)).toBe(0.5);
    expect(estimateYears("no dates here")).toBe(0);
  });

  it("returns skills, bullets and years together", () => {
    const r = parseResume("Skills: Java, SQL\n- Developed a library app in Java\n2024 - 2026", undefined, 2026);
    expect(r).toEqual({ skills: ["Java", "SQL"], bullets: ["Developed a library app in Java"], years: 2 });
  });
});

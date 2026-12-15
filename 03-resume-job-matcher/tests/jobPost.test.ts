import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { headingKind, parseJobPost, parseMinYears } from "../src/jobPost.js";

const sample = readFileSync(new URL("../samples/jd-backend-intern.md", import.meta.url), "utf8");

describe("parseJobPost", () => {
  it("splits the sample post into required and nice-to-have skills", () => {
    const job = parseJobPost(sample);
    expect(job.title).toBe("Junior Backend Developer (Internship)");
    expect(job.required).toEqual(
      expect.arrayContaining(["Node.js", "TypeScript", "REST APIs", "SQL", "PostgreSQL", "Git", "English"]),
    );
    expect(job.preferred).toEqual(["Docker", "AWS", "Python", "CI/CD"]);
  });

  it("treats a line saying 'is a plus' as preferred", () => {
    const job = parseJobPost("Data Intern\nYou know SQL.\nKnowing Power BI is a plus.");
    expect(job.required).toEqual(["SQL"]);
    expect(job.preferred).toEqual(["Power BI"]);
  });

  it("keeps a skill required when it appears in both sections", () => {
    const job = parseJobPost("Dev\nRequirements:\n- Python\nNice to have:\n- Python and Docker");
    expect(job.required).toEqual(["Python"]);
    expect(job.preferred).toEqual(["Docker"]);
  });

  it("ignores skills mentioned in the benefits section", () => {
    const job = parseJobPost("Dev\n- Java\nWhat we offer:\n- Free AWS training");
    expect(job.required).toEqual(["Java"]);
    expect(job.preferred).toEqual([]);
  });
});

describe("headingKind", () => {
  it("reads short lines as headings but not short skill lines", () => {
    expect(headingKind("Nice to have")).toBe("preferred");
    expect(headingKind("## Requirements")).toBe("required");
    expect(headingKind("Responsibilities:")).toBe("required");
    expect(headingKind("Strong SQL skills")).toBeNull();
    expect(headingKind("- Bonus points for Rust")).toBeNull();
  });
});

describe("parseMinYears", () => {
  it("finds the first years requirement", () => {
    expect(parseMinYears("At least 3+ years of experience")).toBe(3);
    expect(parseMinYears("2-4 yrs in backend")).toBe(2);
    expect(parseMinYears("No experience needed")).toBeNull();
  });
});

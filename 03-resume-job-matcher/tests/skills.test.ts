import { describe, expect, it } from "vitest";
import { findSkills } from "../src/skills.js";

describe("findSkills", () => {
  it("maps aliases to canonical names in order of appearance", () => {
    expect(findSkills("Built with NodeJS, postgres and JS")).toEqual(["Node.js", "PostgreSQL", "JavaScript"]);
  });

  it("handles symbols and sentence-ending dots", () => {
    expect(findSkills("I know C++ and C#. Also Python.")).toEqual(["C++", "C#", "Python"]);
  });

  it("does not match inside other words or file names", () => {
    expect(findSkills("javascripting, pythonic, script.node.ts")).toEqual([]);
  });

  it("matches multi-word aliases across spaces or hyphens", () => {
    expect(findSkills("Some machine-learning and problem solving")).toEqual(["Machine Learning", "Problem Solving"]);
  });
});

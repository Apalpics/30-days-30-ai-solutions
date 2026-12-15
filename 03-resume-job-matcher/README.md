# Resume vs Job Description Matcher

Day 3 of my 30-day project challenge.

Paste a CV and a job post, and this small web app gives a match score out of 100, the required and nice-to-have skills you are missing, and stronger versions of your weakest CV bullet points. It also has a command line version that writes a Markdown report.

![Screenshot of the matcher](demo/screenshot.png)

## Why I built it

I'm applying for internships, and every job post asks for a slightly different mix of skills. Reading a post line by line against my CV is slow, and it is easy to miss that a post wants PostgreSQL when my CV only says MySQL, or that a skill I do have is never mentioned in my bullets. I wanted a quick, honest check: which skills match, which are missing, and which bullets read as duties instead of results.

## Features

- Match score out of 100 with a plain verdict: strong match, good partial match or stretch role
- Required vs nice-to-have skills, read from the post's sections ("Requirements", "Nice to have", "Bonus", or a line that says "is a plus")
- A skill list of about 55 skills with aliases, so *NodeJS*, *node* and *Node.js* count as the same thing
- Years of experience: compares "2+ years" in the post with the date ranges on the CV
- Bullet review: flags weak openers ("Responsible for", "Helped with", "Worked on"), missing numbers and long bullets, and suggests a rewrite
- Optional AI review with Claude for a short summary and bullet rewrites that only use facts already in the CV
- Works fully offline with no API key; the score is always rule-based, so it is the same in both modes
- Web UI and CLI (`--json` for machine-readable output)

## How it works

```
CV text ──► parseResume()  ──► skills, bullets, years
                                      │
Job post ─► parseJobPost() ──► required / preferred skills, min years
                                      │
                               scoreMatch() ──► score, gaps, extra skills
                                      │
             ┌────────────────────────┴────────────────────────┐
     no API key: reviewBullets() rules          API key: Claude (claude-sonnet-5-5)
     + template summary                         JSON summary + bullet rewrites
```

The score is:

- **65%** share of required skills found in the CV
- **15%** share of nice-to-have skills found (moves to required when the post has none)
- **20%** wording overlap: cosine similarity of the two texts' word counts, after removing stop words
- **−5 points** if the CV's dates show fewer years than the post asks for, with a note instead of a hard fail, because students often cover it with projects

Main files:

- `src/skills.ts`: skill matching with hand-written word boundaries, so `C++`, `C#` and `Node.js` work and `node.ts` or `javascripting` do not match
- `src/jobPost.ts`: splits a post into sections by its headings
- `src/resume.ts`: bullets and years of experience (overlapping date ranges are merged)
- `src/score.ts`: the score and the skill gaps
- `src/bullets.ts`: the bullet rules, including turning "building" into "built"
- `src/ai.ts`, `src/client.ts`: the Claude prompt, reply parsing and the optional client
- `src/server.ts`, `public/`: a small `node:http` server and the UI (no framework)
- `src/cli.ts`: the command line tool

## Setup

Needs Node.js 20 or newer.

```bash
cd 03-resume-job-matcher
npm install
cp .env.example .env    # optional: add ANTHROPIC_API_KEY for the AI review
npm start
```

Open http://localhost:3000, click **Load sample**, then **Match**. Without a key, the badge shows **Offline mode**.

Command line:

```bash
npm run cli -- --cv samples/cv-junior-developer.md --jd samples/jd-backend-intern.md
npm run cli -- --cv my-cv.txt --jd post.txt --json
```

## Example

Matching the sample CV against the sample internship post:

```
# Match report: Junior Backend Developer (Internship)

**Score:** 40/100 (Stretch role)

- Matched (required): REST APIs, JavaScript, SQL, Git, English
- Missing (required): Node.js, TypeScript, Unit Testing, Agile, PostgreSQL, Teamwork
- Missing (nice to have): Docker, AWS, CI/CD

1. Before: Helped with moving the inventory spreadsheet to a MySQL database
   After:  Supported moving the inventory spreadsheet to a MySQL database [add a number: users, time saved or size]
```

The CV and the job post in `samples/` are made up for this project. The person, the companies and the university are fictional.

## Demo

- [demo/screenshot.png](demo/screenshot.png): the web app after matching the sample, in offline mode
- [demo/sample-report.md](demo/sample-report.md): the full Markdown report from the CLI
- [demo/cli-json-output.txt](demo/cli-json-output.txt): the same report with `--json`

## Tests

```bash
npm test          # vitest
npm run typecheck # tsc --noEmit
```

41 tests cover skill matching and its edge cases, job post sections, years from date ranges, the score formula, the bullet rules and verb forms, the AI path with a fake client (no key or network needed), the fallback when the AI call fails, and the HTTP API.

## What I learned

- Regex word boundaries (`\b`) break on skill names with symbols. `C++` and `Node.js` needed custom lookarounds, and a trailing dot had to count as the end of a sentence but not as part of a file name.
- Section detection is the hard part of reading a job post. A short line like "Strong SQL skills" looks like a heading, so a line that names a skill is treated as content, not as a heading.
- Keeping the score fully rule-based and only using the model for wording means the number is repeatable and testable, and the app still works without an API key.

## Next steps

- Upload a PDF or DOCX CV instead of pasting text
- Let users add their own skills and aliases in the UI
- Highlight the matched skills inside the job post

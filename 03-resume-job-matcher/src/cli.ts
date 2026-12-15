import { readFileSync } from "node:fs";
import { parseArgs } from "node:util";
import { createClient } from "./client.js";
import { toMarkdown } from "./format.js";
import { analyze } from "./matcher.js";

const USAGE = `Usage: npm run cli -- --cv <file> --jd <file> [--json] [--offline]

  --cv       Path to the CV as plain text or Markdown
  --jd       Path to the job post as plain text or Markdown
  --json     Print the full report as JSON
  --offline  Skip the AI review even if ANTHROPIC_API_KEY is set`;

async function main(): Promise<void> {
  const { values } = parseArgs({
    options: {
      cv: { type: "string" },
      jd: { type: "string" },
      json: { type: "boolean", default: false },
      offline: { type: "boolean", default: false },
      help: { type: "boolean", short: "h", default: false },
    },
  });
  if (values.help || !values.cv || !values.jd) {
    console.log(USAGE);
    process.exitCode = values.help ? 0 : 1;
    return;
  }
  const report = await analyze(readFileSync(values.cv, "utf8"), readFileSync(values.jd, "utf8"), {
    client: values.offline ? null : createClient(),
  });
  console.log(values.json ? JSON.stringify(report, null, 2) : toMarkdown(report));
}

main().catch((err: Error) => {
  console.error(`Error: ${err.message}`);
  process.exitCode = 1;
});

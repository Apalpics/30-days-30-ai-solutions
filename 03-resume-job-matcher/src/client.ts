import Anthropic from "@anthropic-ai/sdk";
import { config } from "dotenv";
import { fileURLToPath } from "node:url";
import type { MessagesClient } from "./ai.js";

config({ path: fileURLToPath(new URL("../.env", import.meta.url)), quiet: true });

/** Returns an Anthropic client when ANTHROPIC_API_KEY is set, otherwise null (offline mode). */
export function createClient(): MessagesClient | null {
  const apiKey = process.env.ANTHROPIC_API_KEY?.trim();
  return apiKey ? (new Anthropic({ apiKey }) as unknown as MessagesClient) : null;
}

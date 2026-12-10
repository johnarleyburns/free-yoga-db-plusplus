/**
 * Browser-safe entry point for Free Yoga DB++.
 *
 * Code is MIT; database content is CC BY-SA 4.0. The package does not embed
 * the database, keeping the MIT code package separate from the share-alike data.
 */

export {
  BODY_POSITIONS,
  CONFIDENCES,
  Database,
  ExpandedStep,
  Flow,
  INTENSITIES,
  LOADS,
  MEDIA_STATUSES,
  PLANES,
  Pose,
  REVIEW_STATUSES,
  Routine,
  SAFETY_FLAGS,
  SIDES,
  SYMMETRIES,
  localeChain,
} from "./database.js";
export { localeCandidates, normalizeLocale, searchable } from "./localization.js";

import { Database } from "./database.js";

/**
 * Load a database from an object, JSON text, URL/string, Response, or Blob.
 * Strings beginning with `{` are treated as JSON; other strings are fetched.
 */
export async function loadDatabase(input, { fetch: fetchImpl = globalThis.fetch } = {}) {
  if (input instanceof Database) return input;
  if (input instanceof ArrayBuffer) return Database.fromJSON(new TextDecoder().decode(input));
  if (ArrayBuffer.isView(input)) {
    return Database.fromJSON(new TextDecoder().decode(input));
  }
  if (input instanceof URL) {
    if (typeof fetchImpl !== "function") {
      throw new TypeError("fetch is not available; pass a database object or JSON text");
    }
    const response = await fetchImpl(input);
    if (!response.ok) throw new Error(`failed to load database: HTTP ${response.status}`);
    return new Database(await response.json());
  }
  if (input && typeof input === "object") {
    if (typeof input.json === "function") return new Database(await input.json());
    if (typeof input.text === "function") return Database.fromJSON(await input.text());
    if (typeof input.arrayBuffer === "function") return Database.fromJSON(new TextDecoder().decode(await input.arrayBuffer()));
    return new Database(input);
  }
  if (typeof input === "string") {
    const trimmed = input.trim();
    if (trimmed.startsWith("{")) return Database.fromJSON(trimmed);
    if (typeof fetchImpl !== "function") {
      throw new TypeError("fetch is not available; pass a database object or JSON text");
    }
    const response = await fetchImpl(input);
    if (!response.ok) throw new Error(`failed to load database: HTTP ${response.status}`);
    return new Database(await response.json());
  }
  throw new TypeError("unsupported database input");
}

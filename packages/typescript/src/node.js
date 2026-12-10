/** Node-only file loader. Import from `@fydbpp/core/node`. */

import { readFile } from "node:fs/promises";
import { Database } from "./database.js";

export { Database } from "./database.js";
export { localeCandidates, normalizeLocale, searchable } from "./localization.js";

export async function loadDatabaseFromFile(path, encoding = "utf8") {
  return Database.fromJSON(await readFile(path, encoding));
}

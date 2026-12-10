export { Database } from "./index.js";
export { localeCandidates, normalizeLocale, searchable } from "./index.js";
export type { DatabaseDocument, MediaRecord, PoseRecord, RoutineRecord } from "./index.js";
import type { Database } from "./index.js";

export function loadDatabaseFromFile(path: string, encoding?: string): Promise<Database>;

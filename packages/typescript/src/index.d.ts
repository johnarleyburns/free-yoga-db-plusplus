export type Locale = string;

export interface LocalizedName {
  preferred: string;
  aliases?: string[];
  sourceRefs: string[];
  reviewStatus: string;
  [key: string]: unknown;
}

export interface LocalizedInstructions {
  description?: string;
  alignmentCues?: string[];
  modifications?: string[];
  avoidIf?: string[];
  breathCue?: string;
  sourceRefs: string[];
  reviewStatus: string;
  [key: string]: unknown;
}

export interface LocalizedRoutine {
  title: string;
  summary?: string;
  sourceRefs: string[];
  reviewStatus: string;
  [key: string]: unknown;
}

export interface PoseSource {
  name: string;
  sanskrit?: string;
  altNames?: string[];
  category?: string;
  description: string;
  goodFor?: string;
  breathCue?: string;
  props?: string[];
  modifications?: string[];
  deepen?: string[];
  avoidIf?: string[];
  commonMistakes?: string[];
  alignmentCues?: string[];
  defaultHoldSec: number;
  sourceRefs: string[];
  license: "CC-BY-4.0" | "CC-BY-SA-4.0";
  provenance?: string;
  [key: string]: unknown;
}

export interface PoseClassification {
  bodyPosition: string;
  movementPatterns: string[];
  plane: "sagittal" | "frontal" | "transverse" | "multi";
  symmetry: "bilateral" | "unilateral" | "alternating";
  intensity: "gentle" | "moderate" | "vigorous";
  load: "bodyweight" | "prop_supported" | "chair_supported";
  props?: string[];
  status?: "provisional" | "reviewed" | "pending";
  [key: string]: unknown;
}

export interface PoseAnnotation {
  directMuscles: string[];
  indirectMuscles: string[];
  stabilizers: string[];
  confidence: "none" | "low" | "medium" | "high";
  evidenceRefs?: string[];
  safetyFlags: string[];
  reviewStatus: string;
  unmappedSourceLabels?: string[];
  [key: string]: unknown;
}

export interface PoseMedia {
  primaryMediaId: string | null;
  mediaIds: string[];
  status: "no-media" | "queued" | "approved";
  note?: string;
  [key: string]: unknown;
}

export interface PoseRecord {
  poseId: string;
  source: PoseSource;
  classification: PoseClassification;
  annotation: PoseAnnotation;
  media: PoseMedia;
  localizedNames?: Record<string, LocalizedName>;
  localizedInstructions?: Record<string, LocalizedInstructions>;
  variantOf?: string;
  variantNote?: string;
  [key: string]: unknown;
}

export interface FlowStep {
  poseId: string;
  holdSec: number;
  side?: "none" | "right" | "left";
  cue: string;
  section?: string;
  [key: string]: unknown;
}

export interface FlowRecord {
  flowId: string;
  title: string;
  estimatedSec: number;
  source: string;
  license: string;
  steps: FlowStep[];
  [key: string]: unknown;
}

export interface RoutineStep {
  section: string;
  poseId?: string;
  flowId?: string;
  holdSec: number;
  rounds?: number;
  side?: "none" | "right" | "left";
  cue: string;
  [key: string]: unknown;
}

export interface EvidenceReference {
  id: string;
  title: string;
  authors?: string;
  year: number;
  journal?: string;
  doi?: string;
  pmid?: string;
  pmcid?: string;
  url?: string;
  type: string;
  claimScope?: string;
  license?: string;
  [key: string]: unknown;
}

export interface RoutineRecord {
  routineId: string;
  title: string;
  minutes: number;
  level: string;
  intent: string[];
  provenance: Record<string, unknown>;
  evidence: {
    level: string;
    scienceCitationIDs: string[];
    safetyCitationIDs: string[];
    note?: string;
    [key: string]: unknown;
  };
  steps: RoutineStep[];
  localizedRoutines?: Record<string, LocalizedRoutine>;
  [key: string]: unknown;
}

export interface MediaRecord {
  mediaId: string;
  poseId: string;
  type: "photo" | "illustration" | "render";
  source: "wikimedia-commons" | "yoga-for-all" | "original" | "open-yoga-poses";
  filePageUrl: string;
  sourceUrl: string;
  author: string;
  license: string;
  licenseUrl: string;
  attributionText: string;
  sha256: string;
  width: number;
  height: number;
  mimeType: string;
  altText: string;
  modelReleaseStatus: "not-applicable" | "unknown" | "reviewed";
  reviewStatus: "candidate" | "approved" | "rejected";
  status: "no-media" | "queued" | "approved";
  [key: string]: unknown;
}

export interface DatabaseDocument {
  metadata: {
    schemaVersion: string;
    releaseStatus?: string;
    generatedAt?: string;
    upstream?: Record<string, unknown>;
    counts?: Record<string, number>;
    licenses?: Record<string, string>;
    localization?: {
      defaultLocale?: string;
      supportedLocales?: string[];
      fallbackPolicy?: string;
      [key: string]: unknown;
    };
    [key: string]: unknown;
  };
  muscleOntology: string[];
  movementPatterns: string[];
  evidence: { references: Record<string, EvidenceReference>; claims: Record<string, unknown> };
  poses: Record<string, PoseRecord>;
  flows: Record<string, FlowRecord>;
  routines: Record<string, RoutineRecord>;
  media: Record<string, MediaRecord>;
  translations: Record<string, unknown>;
  [key: string]: unknown;
}

export const BODY_POSITIONS: Set<string>;
export const CONFIDENCES: Set<string>;
export const INTENSITIES: Set<string>;
export const LOADS: Set<string>;
export const MEDIA_STATUSES: Set<string>;
export const PLANES: Set<string>;
export const REVIEW_STATUSES: Set<string>;
export const SAFETY_FLAGS: Set<string>;
export const SIDES: Set<string>;
export const SYMMETRIES: Set<string>;

export class Pose {
  constructor(poseId: string, data: PoseRecord);
  readonly poseId: string;
  readonly data: PoseRecord;
  readonly source: PoseSource;
  readonly classification: PoseClassification;
  readonly annotation: PoseAnnotation;
  readonly media: PoseMedia;
  readonly sanskrit: string;
  readonly category: string;
  readonly directMuscles: string[];
  readonly indirectMuscles: string[];
  readonly stabilizers: string[];
  readonly safetyFlags: string[];
  readonly movementPatterns: string[];
  readonly reviewStatus: string;
  readonly localizationStatus: string;
  localizedNameEntry(locale?: string): LocalizedName | null;
  preferredName(locale?: string): string;
  aliases(locale?: string): string[];
  description(locale?: string): string;
  alignmentCues(locale?: string): string[];
  modifications(locale?: string): string[];
  avoidIf(locale?: string): string[];
  breathCue(locale?: string): string;
  goodFor(): string;
  toJSON(): PoseRecord;
}

export class Flow {
  constructor(flowId: string, data: FlowRecord);
  readonly flowId: string;
  readonly data: FlowRecord;
  readonly title: string;
  readonly estimatedSec: number;
  readonly steps: FlowStep[];
  readonly totalSec: number;
  readonly durationMatches: boolean;
}

export class ExpandedStep {
  constructor(init: {
    index: number;
    section: string;
    pose: Pose;
    holdSec: number;
    side: string;
    cue: string;
    routineStepIndex: number;
    roundIndex: number;
    flowId?: string | null;
    flowStepIndex?: number | null;
    scaled?: boolean;
  });
  index: number;
  section: string;
  pose: Pose;
  holdSec: number;
  side: string;
  cue: string;
  routineStepIndex: number;
  roundIndex: number;
  flowId: string | null;
  flowStepIndex: number | null;
  scaled: boolean;
}

export class Routine {
  constructor(routineId: string, data: RoutineRecord);
  readonly routineId: string;
  readonly data: RoutineRecord;
  readonly title: string;
  readonly minutes: number;
  readonly level: string;
  readonly intent: string[];
  readonly steps: RoutineStep[];
  readonly totalSec: number;
  readonly declaredSec: number;
  readonly durationMatches: boolean;
  readonly evidence: RoutineRecord["evidence"];
  localizedEntry(locale?: string): LocalizedRoutine | null;
  localizedTitle(locale?: string): string;
  localizedSummary(locale?: string): string;
  expand(database: Database): ExpandedStep[];
}

export class Database {
  constructor(document: DatabaseDocument);
  static fromDocument(document: DatabaseDocument): Database;
  static fromJSON(text: string): Database;
  readonly document: DatabaseDocument;
  readonly poses: Map<string, Pose>;
  readonly routines: Map<string, Routine>;
  readonly flows: Map<string, Flow>;
  readonly metadata: DatabaseDocument["metadata"];
  readonly schemaVersion: string;
  readonly releaseStatus: string;
  readonly licenses: Record<string, string>;
  readonly defaultLocale: string;
  readonly locales: string[];
  readonly muscleOntology: string[];
  readonly movementPatterns: string[];
  readonly evidenceReferences: Record<string, EvidenceReference>;
  readonly media: Record<string, MediaRecord>;
  readonly translations: Record<string, unknown>;
  pose(poseId: string): Pose;
  routine(routineId: string): Routine;
  flow(flowId: string): Flow;
  evidence(referenceId: string): EvidenceReference;
  mediaEntry(mediaId: string): MediaRecord;
  searchPoses(query?: string, locale?: string, options?: {
    muscle?: string | null;
    pattern?: string | null;
    limit?: number | null;
  }): Pose[];
  searchRoutines(query?: string, locale?: string, options?: {
    intent?: string | null;
    level?: string | null;
    limit?: number | null;
  }): Routine[];
  posesForMuscle(muscle: string): Pose[];
  posesForPattern(pattern: string): Pose[];
  routinesForIntent(intent: string): Routine[];
  validate(): string[];
}

export function localeChain(locale?: string): string[];
export function localeCandidates(locale?: string): string[];
export function normalizeLocale(locale?: string): string;
export function searchable(value: unknown): string;

export function loadDatabase(
  input: DatabaseDocument | string | URL | Response | Blob | ArrayBuffer | ArrayBufferView,
  options?: { fetch?: typeof fetch },
): Promise<Database>;

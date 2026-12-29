/**
 * Read-only access to a Free Yoga DB++ document.
 *
 * This module is browser-safe: it has no Node built-ins. Use the `./node`
 * subpath for file loading.
 */

import { localeCandidates, normalizeLocale, searchable } from "./localization.js";

export const BODY_POSITIONS = new Set([
  "standing", "seated", "supine", "prone", "kneeling", "floor", "inverted",
  "arm_balance", "chair", "transition", "breath",
]);
export const PLANES = new Set(["sagittal", "frontal", "transverse", "multi"]);
export const SYMMETRIES = new Set(["bilateral", "unilateral", "alternating"]);
export const INTENSITIES = new Set(["gentle", "moderate", "vigorous"]);
export const LOADS = new Set(["bodyweight", "prop_supported", "chair_supported"]);
export const CONFIDENCES = new Set(["none", "low", "medium", "high"]);
export const SAFETY_FLAGS = new Set([
  "wrist_load", "knee_tracking", "neck_extension", "inversion", "heat",
  "balance_risk", "pregnancy_caution", "osteoporosis_caution",
  "recent_surgery_caution",
]);
export const REVIEW_STATUSES = new Set([
  "reviewed", "provisional", "machineTranslated", "unresolved", "unreviewed",
  "pending",
]);
export const MEDIA_STATUSES = new Set(["no-media", "queued", "approved"]);
export const SIDES = new Set(["none", "right", "left"]);

const POSE_ID_RE = /^[a-z0-9][a-z0-9-]*$/;
const DISALLOWED_MEDIA_LICENSES = ["NC", "ND", "GFDL"];

function asArray(value) {
  return Array.isArray(value) ? value : [];
}

function requiredString(record, field) {
  return typeof record?.[field] === "string" && record[field].trim() !== "";
}

function allocateHolds(total, holds) {
  if (!holds.length) return [];
  const sourceTotal = holds.reduce((sum, value) => sum + value, 0);
  if (sourceTotal === total) return holds.slice();
  if (sourceTotal <= 0) return [total, ...holds.slice(1).map(() => 0)];
  const raw = holds.map((hold) => (hold * total) / sourceTotal);
  const allocated = raw.map((value) => Math.floor(value));
  let remainder = total - allocated.reduce((sum, value) => sum + value, 0);
  const order = raw
    .map((value, index) => ({ index, fraction: value - allocated[index] }))
    .sort((a, b) => b.fraction - a.fraction || a.index - b.index);
  for (const item of order) {
    if (remainder <= 0) break;
    allocated[item.index] += 1;
    remainder -= 1;
  }
  return allocated;
}

export class Pose {
  constructor(poseId, data) {
    this.poseId = poseId;
    this.data = data;
  }

  get source() { return this.data.source ?? {}; }
  get classification() { return this.data.classification ?? {}; }
  get annotation() { return this.data.annotation ?? {}; }
  get media() { return this.data.media ?? {}; }
  get sanskrit() { return String(this.source.sanskrit ?? ""); }
  get category() { return String(this.source.category ?? ""); }
  get directMuscles() { return asArray(this.annotation.directMuscles); }
  get indirectMuscles() { return asArray(this.annotation.indirectMuscles); }
  get stabilizers() { return asArray(this.annotation.stabilizers); }
  get safetyFlags() { return asArray(this.annotation.safetyFlags); }
  get movementPatterns() { return asArray(this.classification.movementPatterns); }
  get reviewStatus() { return String(this.annotation.reviewStatus ?? "unreviewed"); }
  get localizationStatus() { return String(this.classification.status ?? "pending"); }

  localizedNameEntry(locale = "en") {
    const names = this.data.localizedNames ?? {};
    for (const candidate of localeCandidates(locale)) {
      const entry = names[candidate];
      if (entry && typeof entry === "object") return entry;
    }
    return null;
  }

  preferredName(locale = "en") {
    const entry = this.localizedNameEntry(locale);
    if (entry && typeof entry.preferred === "string" && entry.preferred.trim()) {
      return entry.preferred;
    }
    return String(this.source.name || this.poseId);
  }

  aliases(locale = "en") {
    const entry = this.localizedNameEntry(locale);
    return entry ? asArray(entry.aliases) : [];
  }

  _instructionValue(locale, field) {
    const instructions = this.data.localizedInstructions ?? {};
    for (const candidate of localeCandidates(locale)) {
      const entry = instructions[candidate];
      if (!entry || typeof entry !== "object") continue;
      const value = entry[field];
      if (value !== undefined && value !== null && value !== "" && !(Array.isArray(value) && value.length === 0)) {
        return value;
      }
    }
    return null;
  }

  description(locale = "en") {
    const value = this._instructionValue(locale, "description");
    return typeof value === "string" && value.trim() ? value : String(this.source.description ?? "");
  }

  alignmentCues(locale = "en") {
    const value = this._instructionValue(locale, "alignmentCues");
    return Array.isArray(value) && value.length ? value.map(String) : asArray(this.source.alignmentCues).map(String);
  }

  modifications(locale = "en") {
    const value = this._instructionValue(locale, "modifications");
    return Array.isArray(value) && value.length ? value.map(String) : asArray(this.source.modifications).map(String);
  }

  avoidIf(locale = "en") {
    const value = this._instructionValue(locale, "avoidIf");
    return Array.isArray(value) && value.length ? value.map(String) : asArray(this.source.avoidIf).map(String);
  }

  breathCue(locale = "en") {
    const value = this._instructionValue(locale, "breathCue");
    return typeof value === "string" && value.trim() ? value : String(this.source.breathCue ?? "");
  }

  goodFor() { return String(this.source.goodFor ?? ""); }
  toJSON() { return this.data; }
}

export class Flow {
  constructor(flowId, data) {
    this.flowId = flowId;
    this.data = data;
  }

  get title() { return String(this.data.title || this.flowId); }
  get estimatedSec() { return Number(this.data.estimatedSec ?? 0); }
  get steps() { return asArray(this.data.steps).filter((step) => step && typeof step === "object"); }
  get totalSec() { return this.steps.reduce((sum, step) => sum + Number(step.holdSec ?? 0), 0); }
  get durationMatches() { return this.totalSec === this.estimatedSec; }
}

export class ExpandedStep {
  constructor({
    index, section, pose, holdSec, side, cue, routineStepIndex,
    roundIndex, flowId = null, flowStepIndex = null, scaled = false,
  }) {
    Object.assign(this, {
      index, section, pose, holdSec, side, cue, routineStepIndex,
      roundIndex, flowId, flowStepIndex, scaled,
    });
  }
}

export class Routine {
  constructor(routineId, data) {
    this.routineId = routineId;
    this.data = data;
  }

  get title() { return String(this.data.title || this.routineId); }
  get minutes() { return Number(this.data.minutes ?? 0); }
  get level() { return String(this.data.level ?? ""); }
  get intent() { return asArray(this.data.intent); }
  get steps() { return asArray(this.data.steps).filter((step) => step && typeof step === "object"); }
  get totalSec() {
    return this.steps.reduce(
      (sum, step) => sum + Number(step.holdSec ?? 0) * Number(step.rounds ?? 1),
      0,
    );
  }
  get declaredSec() { return this.minutes * 60; }
  get durationMatches() { return this.totalSec === this.declaredSec; }
  get evidence() { return this.data.evidence ?? {}; }

  localizedEntry(locale = "en") {
    const routines = this.data.localizedRoutines ?? {};
    for (const candidate of localeCandidates(locale)) {
      const entry = routines[candidate];
      if (entry && typeof entry === "object") return entry;
    }
    return null;
  }

  localizedTitle(locale = "en") {
    const entry = this.localizedEntry(locale);
    return entry && typeof entry.title === "string" && entry.title.trim() ? entry.title : this.title;
  }

  localizedSummary(locale = "en") {
    const entry = this.localizedEntry(locale);
    return entry && typeof entry.summary === "string" ? entry.summary : "";
  }

  expand(database) {
    const expanded = [];
    this.steps.forEach((step, stepIndex) => {
      const rounds = Number(step.rounds ?? 1);
      const section = String(step.section ?? "");
      const cue = String(step.cue ?? "");
      const side = String(step.side ?? "none");
      if (step.poseId) {
        const pose = database.pose(step.poseId);
        for (let roundIndex = 1; roundIndex <= rounds; roundIndex += 1) {
          expanded.push(new ExpandedStep({
            index: expanded.length + 1,
            section,
            pose,
            holdSec: Number(step.holdSec ?? 0),
            side,
            cue,
            routineStepIndex: stepIndex + 1,
            roundIndex,
          }));
        }
        return;
      }
      const flow = database.flow(step.flowId);
      const blockSec = Number(step.holdSec ?? flow.totalSec);
      const holds = allocateHolds(blockSec, flow.steps.map((item) => Number(item.holdSec ?? 0)));
      const scaled = blockSec !== flow.totalSec;
      for (let roundIndex = 1; roundIndex <= rounds; roundIndex += 1) {
        flow.steps.forEach((flowStep, flowIndex) => {
          expanded.push(new ExpandedStep({
            index: expanded.length + 1,
            section: String(flowStep.section ?? section),
            pose: database.pose(flowStep.poseId),
            holdSec: holds[flowIndex],
            side: String(flowStep.side ?? "none"),
            cue: String(flowStep.cue ?? cue),
            routineStepIndex: stepIndex + 1,
            roundIndex,
            flowId: flow.flowId,
            flowStepIndex: flowIndex + 1,
            scaled,
          }));
        });
      }
    });
    return expanded;
  }
}

export class Database {
  constructor(document) {
    if (!document || typeof document !== "object" || Array.isArray(document)) {
      throw new TypeError("database document must be a JSON object");
    }
    for (const key of ["poses", "routines", "flows"]) {
      if (!document[key] || typeof document[key] !== "object" || Array.isArray(document[key])) {
        throw new TypeError(`database document must contain a ${key} object`);
      }
    }
    this.document = document;
    this.poses = new Map(
      Object.entries(document.poses).filter(([, value]) => value && typeof value === "object")
        .map(([key, value]) => [key, new Pose(key, value)]),
    );
    this.routines = new Map(
      Object.entries(document.routines).filter(([, value]) => value && typeof value === "object")
        .map(([key, value]) => [key, new Routine(key, value)]),
    );
    this.flows = new Map(
      Object.entries(document.flows).filter(([, value]) => value && typeof value === "object")
        .map(([key, value]) => [key, new Flow(key, value)]),
    );
  }

  static fromDocument(document) {
    return new Database(document);
  }

  static fromJSON(text) {
    return new Database(JSON.parse(String(text)));
  }

  get metadata() { return this.document.metadata ?? {}; }
  get schemaVersion() { return String(this.metadata.schemaVersion ?? ""); }
  get releaseStatus() { return String(this.metadata.releaseStatus ?? ""); }
  get licenses() { return this.metadata.licenses ?? {}; }
  get defaultLocale() { return String(this.metadata.localization?.defaultLocale ?? "en"); }
  get locales() { return asArray(this.metadata.localization?.supportedLocales); }
  get muscleOntology() { return asArray(this.document.muscleOntology); }
  get movementPatterns() { return asArray(this.document.movementPatterns); }
  get evidenceReferences() { return this.document.evidence?.references ?? {}; }
  get media() { return this.document.media ?? {}; }
  get translations() { return this.document.translations ?? {}; }

  pose(poseId) {
    const value = this.poses.get(poseId);
    if (!value) throw new Error(`unknown poseId: ${poseId}`);
    return value;
  }

  routine(routineId) {
    const value = this.routines.get(routineId);
    if (!value) throw new Error(`unknown routineId: ${routineId}`);
    return value;
  }

  flow(flowId) {
    const value = this.flows.get(flowId);
    if (!value) throw new Error(`unknown flowId: ${flowId}`);
    return value;
  }

  evidence(referenceId) {
    const value = this.evidenceReferences[referenceId];
    if (!value || typeof value !== "object") throw new Error(`unknown evidenceId: ${referenceId}`);
    return value;
  }

  mediaEntry(mediaId) {
    const value = this.media[mediaId];
    if (!value || typeof value !== "object") throw new Error(`unknown mediaId: ${mediaId}`);
    return value;
  }

  searchPoses(query = "", locale = "en", { muscle = null, pattern = null, limit = null } = {}) {
    const needle = searchable(query);
    const results = [];
    for (const pose of this.poses.values()) {
      if (muscle && ![...pose.directMuscles, ...pose.indirectMuscles, ...pose.stabilizers].includes(muscle)) continue;
      if (pattern && !pose.movementPatterns.includes(pattern)) continue;
      const values = [
        pose.poseId,
        pose.source.name ?? "",
        pose.sanskrit,
        pose.preferredName(locale),
        ...pose.aliases(locale),
        ...asArray(pose.source.altNames),
        pose.source.goodFor ?? "",
      ];
      if (!needle || values.some((value) => searchable(value).includes(needle))) results.push(pose);
    }
    results.sort((a, b) => a.preferredName(locale).localeCompare(b.preferredName(locale)) || a.poseId.localeCompare(b.poseId));
    return limit == null ? results : results.slice(0, limit);
  }

  searchRoutines(query = "", locale = "en", { intent = null, level = null, limit = null } = {}) {
    const needle = searchable(query);
    const results = [];
    for (const routine of this.routines.values()) {
      if (intent && !routine.intent.includes(intent)) continue;
      if (level && routine.level !== level) continue;
      const values = [
        routine.routineId, routine.title, routine.localizedTitle(locale),
        routine.localizedSummary(locale), ...routine.intent,
      ];
      if (!needle || values.some((value) => searchable(value).includes(needle))) results.push(routine);
    }
    results.sort((a, b) => a.routineId.localeCompare(b.routineId));
    return limit == null ? results : results.slice(0, limit);
  }

  posesForMuscle(muscle) {
    return [...this.poses.values()].filter((pose) => pose.directMuscles.includes(muscle));
  }

  posesForPattern(pattern) {
    return [...this.poses.values()].filter((pose) => pose.movementPatterns.includes(pattern));
  }

  routinesForIntent(intent) {
    return [...this.routines.values()].filter((routine) => routine.intent.includes(intent));
  }

  validate() {
    const errors = [];
    const error = (message) => errors.push(message);
    const metadata = this.metadata;
    const locales = new Set(this.locales);
    const muscles = new Set(this.muscleOntology);
    const patterns = new Set(this.movementPatterns);
    const evidence = this.evidenceReferences;
    const media = this.media;

    if (!requiredString(metadata, "schemaVersion")) error("metadata: missing schemaVersion");
    const counts = metadata.counts ?? {};
    for (const [field, actual] of Object.entries({
      poses: this.poses.size, routines: this.routines.size, flows: this.flows.size, media: Object.keys(media).length,
    })) {
      if (counts[field] !== actual) error(`metadata.counts.${field}: expected ${actual}, found ${counts[field]}`);
    }
    if (!metadata.licenses || typeof metadata.licenses !== "object") error("metadata.licenses: missing");
    if (!this.defaultLocale || !locales.has(this.defaultLocale)) error("metadata.localization.defaultLocale is not supported");
    if (!locales.size) error("metadata.localization.supportedLocales: empty");
    if (!requiredString(metadata.localization ?? {}, "fallbackPolicy")) error("metadata.localization.fallbackPolicy: missing");

    for (const [poseId, pose] of this.poses) {
      const prefix = `poses.${poseId}`;
      if (pose.data.poseId !== poseId) error(`${prefix}: poseId/key mismatch`);
      if (!POSE_ID_RE.test(poseId)) error(`${prefix}: invalid poseId format`);
      const source = pose.source;
      for (const field of ["name", "description", "license"]) {
        if (!requiredString(source, field)) error(`${prefix}.source: missing ${field}`);
      }
      if (!["CC-BY-4.0", "CC-BY-SA-4.0"].includes(source.license)) error(`${prefix}.source: unexpected license`);
      if (!asArray(source.sourceRefs).length) error(`${prefix}.source.sourceRefs: empty`);
      if (source.license === "CC-BY-SA-4.0" && !asArray(source.sourceRefs).some((ref) => String(ref).startsWith("open-yoga-poses:"))) {
        error(`${prefix}.source: OYP license without OYP sourceRef`);
      }
      if (source.license === "CC-BY-4.0" && !asArray(source.sourceRefs).some((ref) => String(ref).startsWith("fydb:authored:"))) {
        error(`${prefix}.source: authored license without authored sourceRef`);
      }
      if (!Number.isInteger(source.defaultHoldSec) || source.defaultHoldSec < 1) error(`${prefix}.source: invalid defaultHoldSec`);
      if (!BODY_POSITIONS.has(pose.classification.bodyPosition)) error(`${prefix}.classification: invalid bodyPosition`);
      for (const pattern of pose.movementPatterns) {
        if (!patterns.has(pattern)) error(`${prefix}.classification: unknown movement pattern ${pattern}`);
      }
      if (!PLANES.has(pose.classification.plane)) error(`${prefix}.classification: invalid plane`);
      if (!SYMMETRIES.has(pose.classification.symmetry)) error(`${prefix}.classification: invalid symmetry`);
      if (!INTENSITIES.has(pose.classification.intensity)) error(`${prefix}.classification: invalid intensity`);
      if (!LOADS.has(pose.classification.load)) error(`${prefix}.classification: invalid load`);
      for (const group of ["directMuscles", "indirectMuscles", "stabilizers"]) {
        for (const muscle of asArray(pose.annotation[group])) {
          if (!muscles.has(muscle)) error(`${prefix}.annotation: unknown ${group} muscle ${muscle}`);
        }
      }
      if (!CONFIDENCES.has(pose.annotation.confidence)) error(`${prefix}.annotation: invalid confidence`);
      if (!REVIEW_STATUSES.has(pose.annotation.reviewStatus)) error(`${prefix}.annotation: invalid reviewStatus`);
      for (const flag of pose.safetyFlags) {
        if (!SAFETY_FLAGS.has(flag)) error(`${prefix}.annotation: unknown safety flag ${flag}`);
      }
      for (const referenceId of asArray(pose.annotation.evidenceRefs)) {
        if (!(referenceId in evidence)) error(`${prefix}.annotation: unknown evidence ${referenceId}`);
      }
      if (!MEDIA_STATUSES.has(pose.media.status)) error(`${prefix}.media: invalid status`);
      for (const mediaId of asArray(pose.media.mediaIds)) {
        if (!(mediaId in media)) error(`${prefix}.media: unknown mediaId ${mediaId}`);
      }
      if (pose.data.variantOf && !this.poses.has(pose.data.variantOf)) {
        error(`${prefix}: unknown variantOf ${pose.data.variantOf}`);
      }
      this._validateLocalized(prefix, "localizedNames", pose.data.localizedNames, locales, error);
      this._validateLocalized(prefix, "localizedInstructions", pose.data.localizedInstructions, locales, error);
    }

    for (const [flowId, flow] of this.flows) {
      const prefix = `flows.${flowId}`;
      if (flow.data.flowId !== flowId) error(`${prefix}: flowId/key mismatch`);
      if (!requiredString(flow.data, "title")) error(`${prefix}: missing title`);
      if (!Number.isInteger(flow.estimatedSec) || flow.estimatedSec < 1) error(`${prefix}: invalid estimatedSec`);
      if (!requiredString(flow.data, "source")) error(`${prefix}: missing source`);
      if (!requiredString(flow.data, "license")) error(`${prefix}: missing license`);
      if (!flow.steps.length) error(`${prefix}: empty steps`);
      flow.steps.forEach((step, index) => {
        if (!this.poses.has(step.poseId)) error(`${prefix}.steps[${index + 1}]: unknown poseId ${step.poseId}`);
        if (!Number.isInteger(step.holdSec) || step.holdSec < 1) error(`${prefix}.steps[${index + 1}]: invalid holdSec`);
        if (!SIDES.has(step.side)) error(`${prefix}.steps[${index + 1}]: invalid side`);
        if (!requiredString(step, "cue")) error(`${prefix}.steps[${index + 1}]: missing cue`);
      });
      if (!flow.durationMatches) error(`${prefix}: step total ${flow.totalSec}s != estimatedSec ${flow.estimatedSec}s`);
    }

    for (const [routineId, routine] of this.routines) {
      const prefix = `routines.${routineId}`;
      if (routine.data.routineId !== routineId) error(`${prefix}: routineId/key mismatch`);
      if (!requiredString(routine.data, "title")) error(`${prefix}: missing title`);
      if (!Number.isInteger(routine.minutes) || routine.minutes < 1) error(`${prefix}: invalid minutes`);
      if (!requiredString(routine.data, "level")) error(`${prefix}: missing level`);
      if (!Array.isArray(routine.data.intent)) error(`${prefix}: intent must be an array`);
      if (!routine.data.provenance || typeof routine.data.provenance !== "object") error(`${prefix}: provenance must be an object`);
      const evidenceBlock = routine.evidence;
      if (!requiredString(evidenceBlock, "level")) error(`${prefix}: evidence.level missing`);
      for (const field of ["scienceCitationIDs", "safetyCitationIDs"]) {
        for (const referenceId of asArray(evidenceBlock[field])) {
          if (!(referenceId in evidence)) error(`${prefix}: unknown ${field} ${referenceId}`);
        }
      }
      if (!routine.steps.length) error(`${prefix}: empty steps`);
      routine.steps.forEach((step, index) => {
        const hasPose = "poseId" in step;
        const hasFlow = "flowId" in step;
        if (hasPose === hasFlow) error(`${prefix}.steps[${index + 1}]: must have exactly one of poseId/flowId`);
        if (hasPose && !this.poses.has(step.poseId)) error(`${prefix}.steps[${index + 1}]: unknown poseId ${step.poseId}`);
        if (hasFlow && !this.flows.has(step.flowId)) error(`${prefix}.steps[${index + 1}]: unknown flowId ${step.flowId}`);
        if (!Number.isInteger(step.holdSec) || step.holdSec < 1) error(`${prefix}.steps[${index + 1}]: invalid holdSec`);
        if (!Number.isInteger(step.rounds ?? 1) || (step.rounds ?? 1) < 1) error(`${prefix}.steps[${index + 1}]: invalid rounds`);
        if (!SIDES.has(step.side)) error(`${prefix}.steps[${index + 1}]: invalid side`);
        if (!requiredString(step, "section")) error(`${prefix}.steps[${index + 1}]: missing section`);
        if (!requiredString(step, "cue")) error(`${prefix}.steps[${index + 1}]: missing cue`);
      });
      if (!routine.durationMatches) error(`${prefix}: step total ${routine.totalSec}s != minutes ${routine.minutes}min`);
      this._validateLocalized(prefix, "localizedRoutines", routine.data.localizedRoutines, locales, error);
    }

    if (!this.document.evidence || typeof this.document.evidence !== "object") {
      error("evidence: missing");
    } else {
      if (!this.document.evidence.claims || typeof this.document.evidence.claims !== "object") error("evidence.claims: must be an object");
      Object.entries(evidence).forEach(([referenceId, reference]) => {
        const prefix = `evidence.references.${referenceId}`;
        if (!reference || typeof reference !== "object") {
          error(`${prefix}: must be an object`);
          return;
        }
        if (reference.id !== referenceId) error(`${prefix}: id/key mismatch`);
        if (!requiredString(reference, "title")) error(`${prefix}: missing title`);
        if (!Number.isInteger(reference.year)) error(`${prefix}: missing year`);
        if (!requiredString(reference, "type")) error(`${prefix}: missing type`);
        if (!["doi", "pmid", "url"].some((field) => requiredString(reference, field))) {
          error(`${prefix}: needs a DOI, PMID, or URL`);
        }
      });
    }

    Object.entries(media).forEach(([mediaId, entry]) => {
      const prefix = `media.${mediaId}`;
      if (!entry || typeof entry !== "object") {
        error(`${prefix}: must be an object`);
        return;
      }
      if (entry.mediaId !== mediaId) error(`${prefix}: mediaId/key mismatch`);
      // A record belongs to a pose, or is the cover of a routine.
      if ("routineId" in entry) {
        if ("poseId" in entry) error(`${prefix}: has both poseId and routineId`);
        if (!this.routines.has(entry.routineId)) error(`${prefix}: unknown routineId ${entry.routineId}`);
      } else if (!this.poses.has(entry.poseId)) error(`${prefix}: unknown poseId ${entry.poseId}`);
      for (const field of [
        "type", "source", "filePageUrl", "sourceUrl", "author", "license",
        "licenseUrl", "attributionText", "sha256", "mimeType", "altText",
        "modelReleaseStatus", "reviewStatus", "status",
      ]) {
        if (!requiredString(entry, field)) error(`${prefix}: missing ${field}`);
      }
      if (DISALLOWED_MEDIA_LICENSES.some((token) => String(entry.license ?? "").toUpperCase().includes(token))) {
        error(`${prefix}: disallowed media license ${entry.license}`);
      }
      if (!MEDIA_STATUSES.has(entry.status)) error(`${prefix}: invalid status`);
    });

    for (const field of ["catalogs", "instructionCatalogs"]) {
      const catalogs = this.translations[field] ?? {};
      if (typeof catalogs !== "object" || Array.isArray(catalogs)) {
        error(`translations.${field}: must be an object`);
        continue;
      }
      for (const locale of Object.keys(catalogs)) {
        if (!locales.has(locale)) error(`translations.${field}: unsupported locale ${locale}`);
      }
    }
    return errors;
  }

  _validateLocalized(prefix, field, entries, locales, error) {
    if (entries === undefined || entries === null) return;
    if (typeof entries !== "object" || Array.isArray(entries)) {
      error(`${prefix}.${field}: must be an object`);
      return;
    }
    for (const [locale, entry] of Object.entries(entries)) {
      if (!locales.has(locale)) error(`${prefix}.${field}: unsupported locale ${locale}`);
      if (!entry || typeof entry !== "object") {
        error(`${prefix}.${field}.${locale}: must be an object`);
        continue;
      }
      if (!REVIEW_STATUSES.has(entry.reviewStatus)) error(`${prefix}.${field}.${locale}: invalid reviewStatus`);
      if (!asArray(entry.sourceRefs).length) error(`${prefix}.${field}.${locale}: missing sourceRefs`);
    }
  }
}

export function localeChain(locale = "en") {
  return localeCandidates(normalizeLocale(locale));
}

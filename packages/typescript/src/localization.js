/**
 * Locale normalization and deterministic fallback helpers.
 * Fallback order: requested locale -> base language -> en.
 */

export function normalizeLocale(locale = "en") {
  const raw = String(locale || "en").trim().replaceAll("_", "-");
  if (!raw) return "en";
  const parts = raw.split("-");
  const normalized = [parts[0].toLowerCase()];
  for (const part of parts.slice(1)) {
    if (part.length === 2) normalized.push(part.toUpperCase());
    else if (part.length === 4) normalized.push(part[0].toUpperCase() + part.slice(1).toLowerCase());
    else normalized.push(part);
  }
  return normalized.join("-");
}

export function localeCandidates(locale = "en") {
  const requested = normalizeLocale(locale);
  const parts = requested.split("-");
  const base = parts[0];
  const candidates = [requested];

  if (base === "zh") {
    const script = parts.slice(1).find((part) => part === "Hans" || part === "Hant");
    const region = parts.slice(1).find((part) => part.length === 2);
    if (script) {
      const tag = `zh-${script}`;
      if (!candidates.includes(tag)) candidates.push(tag);
    } else if (["CN", "SG", "MY"].includes(region)) {
      candidates.push("zh-Hans");
    } else if (["TW", "HK", "MO"].includes(region)) {
      candidates.push("zh-Hant");
    }
  }

  if (!candidates.includes(base)) candidates.push(base);
  if (!candidates.includes("en")) candidates.push("en");
  return candidates;
}

export function searchable(value) {
  return String(value)
    .normalize("NFKD")
    .toLowerCase()
    .replace(/\p{M}/gu, "")
    .replace(/\s+/g, " ")
    .trim();
}

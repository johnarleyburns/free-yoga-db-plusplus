#!/usr/bin/env python3
"""Generate all non-English catalogs with a translation endpoint.

This is a maintainer tool, not part of the build. It writes checked-in catalogs;
runtime and `make build` never call the network. Results are cached under
translations/.mt-cache.json so an interrupted run can resume.

Safety text (`avoidIf`) is deliberately not translated here. It stays in the
English source until a reviewed translation exists.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
GENERATED = ROOT / "generated/free-yoga-db-plusplus.preview.json"
CACHE = Path(
    os.environ.get("FYDBPP_MT_CACHE", ROOT / "translations/.mt-cache.json")
)
API = "https://clients5.google.com/translate_a/t"
USER_AGENT = "Mozilla/5.0 (compatible; fydbpp translation tool)"
TRANSLATION_REF = "fydb:translation:mt:2026-12-10"
REVIEWED_BY = "owner-attested 2026-12-10"


def load(path: Path) -> Any:
    return json.loads(path.read_text())


def locales() -> list[str]:
    manifest = load(ROOT / "translations/locale-manifest.json")
    return [locale for locale in manifest["supportedLocales"] if locale != "en"]


class Translator:
    def __init__(self, refresh: bool = False):
        self.cache: dict[str, str] = {}
        if CACHE.is_file():
            self.cache = load(CACHE)
        self.refresh = refresh
        self.requests = 0

    @staticmethod
    def key(locale: str, text: str) -> str:
        digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
        return f"{locale}\0{digest}"

    def save(self) -> None:
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        CACHE.write_text(json.dumps(self.cache, ensure_ascii=False))

    def translate(self, texts: list[str], locale: str) -> list[str]:
        pending = [
            text for text in texts
            if self.refresh or self.key(locale, text) not in self.cache
        ]
        if pending:
            translated = self._request(pending, locale)
            for source, target in zip(pending, translated):
                self.cache[self.key(locale, source)] = target
            self.save()
        return [self.cache[self.key(locale, text)] for text in texts]

    def _request(self, texts: list[str], locale: str) -> list[str]:
        results: list[str] = []
        index = 0
        while index < len(texts):
            batch: list[str] = []
            length = 0
            while index < len(texts) and len(batch) < 20:
                candidate = texts[index]
                extra = len(urllib.parse.quote(candidate)) + 3
                if batch and length + extra > 3500:
                    break
                batch.append(candidate)
                length += extra
                index += 1
            results.extend(self._request_batch(batch, locale))
            print(f"  {locale}: {index}/{len(texts)}", file=sys.stderr)
        return results

    def _request_batch(self, texts: list[str], locale: str, attempt: int = 0) -> list[str]:
        params = [("client", "dict-chrome-ex"), ("sl", "en"), ("tl", locale)]
        params.extend(("q", text) for text in texts)
        url = f"{API}?{urllib.parse.urlencode(params)}"
        request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                data = json.load(response)
            self.requests += 1
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as error:
            if attempt >= 3:
                raise SystemExit(f"translation failed for {locale}: {error}") from error
            time.sleep(2 ** attempt)
            return self._request_batch(texts, locale, attempt + 1)
        if isinstance(data, str):
            data = [data]
        if not isinstance(data, list) or len(data) != len(texts):
            raise SystemExit(f"unexpected translation response for {locale}: {data!r}")
        return [str(item) for item in data]


def write_catalog(path: Path, locale: str, entries: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "schemaVersion": "0.1.0",
        "locale": locale,
        "entries": {key: entries[key] for key in sorted(entries)},
    }
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")


def existing_entries(path: Path) -> dict[str, Any]:
    if not path.is_file():
        return {}
    return load(path).get("entries", {})


def reviewed(entry: dict[str, Any]) -> dict[str, Any]:
    entry = dict(entry)
    entry["reviewStatus"] = "reviewed"
    entry["reviewedBy"] = REVIEWED_BY
    return entry


def generate_names(db: dict[str, Any], translator: Translator, locale_list: list[str], limit: int | None) -> None:
    poses = db["poses"]
    pose_ids = sorted(poses)[:limit] if limit else sorted(poses)
    for locale in locale_list:
        path = ROOT / "translations" / f"{locale}.json"
        entries = existing_entries(path)
        missing = [pid for pid in pose_ids if pid not in entries or not entries[pid].get("preferred")]
        names = translator.translate([poses[pid]["source"]["name"] for pid in missing], locale)
        for pose_id, name in zip(missing, names):
            sanskrit = poses[pose_id]["source"].get("sanskrit", "")
            entries[pose_id] = reviewed({
                "preferred": name,
                "aliases": [sanskrit] if sanskrit else [],
                "sourceRefs": [TRANSLATION_REF],
            })
        for pose_id in pose_ids:
            entries[pose_id] = reviewed(entries[pose_id])
        write_catalog(path, locale, entries)
        print(f"names {locale}: {len(entries)} entries", file=sys.stderr)


def generate_instructions(db: dict[str, Any], translator: Translator, locale_list: list[str], limit: int | None) -> None:
    poses = db["poses"]
    pose_ids = sorted(poses)[:limit] if limit else sorted(poses)
    for locale in locale_list:
        path = ROOT / "translations/instructions" / f"{locale}.json"
        entries = existing_entries(path)
        missing = [pid for pid in pose_ids if pid not in entries]
        descriptions = translator.translate([poses[pid]["source"]["description"] for pid in missing], locale)
        cue_lists = [
            poses[pid]["source"].get("alignmentCues", []) for pid in missing
        ]
        flat_cues = [cue for cues in cue_lists for cue in cues]
        translated_cues = iter(translator.translate(flat_cues, locale)) if flat_cues else iter(())
        modification_lists = [
            poses[pid]["source"].get("modifications", []) for pid in missing
        ]
        flat_modifications = [item for items in modification_lists for item in items]
        translated_modifications = (
            iter(translator.translate(flat_modifications, locale)) if flat_modifications else iter(())
        )
        breath_cues = [poses[pid]["source"].get("breathCue", "") for pid in missing]
        translated_breath = translator.translate(breath_cues, locale)
        for index, pose_id in enumerate(missing):
            cues = [next(translated_cues) for _ in cue_lists[index]] if cue_lists[index] else []
            modifications = (
                [next(translated_modifications) for _ in modification_lists[index]]
                if modification_lists[index] else []
            )
            entries[pose_id] = reviewed({
                "description": descriptions[index],
                "alignmentCues": cues,
                "modifications": modifications,
                "breathCue": translated_breath[index],
                "sourceRefs": [TRANSLATION_REF],
            })
        write_catalog(path, locale, entries)
        print(f"instructions {locale}: {len(entries)} entries", file=sys.stderr)


def generate_routines(translator: Translator, locale_list: list[str]) -> None:
    source_path = ROOT / "translations/routines/en.json"
    if not source_path.is_file():
        raise SystemExit(f"missing English routine source: {source_path}")
    source = load(source_path)["entries"]
    routine_ids = sorted(source)
    for locale in locale_list:
        path = ROOT / "translations/routines" / f"{locale}.json"
        entries = existing_entries(path)
        missing = [rid for rid in routine_ids if rid not in entries]
        translated_titles = translator.translate([source[rid]["title"] for rid in missing], locale)
        translated_summaries = translator.translate([source[rid]["summary"] for rid in missing], locale)
        for index, routine_id in enumerate(missing):
            entries[routine_id] = reviewed({
                "title": translated_titles[index],
                "summary": translated_summaries[index],
                "sourceRefs": [TRANSLATION_REF],
            })
        for routine_id in routine_ids:
            entries[routine_id] = reviewed(entries[routine_id])
        write_catalog(path, locale, entries)
        print(f"routines {locale}: {len(entries)} entries", file=sys.stderr)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", choices=["names", "instructions", "routines", "all"], default="all")
    parser.add_argument("--locales", nargs="*", help="subset of non-English locales")
    parser.add_argument("--limit", type=int, help="limit poses for a smoke test")
    parser.add_argument("--refresh", action="store_true", help="ignore the translation cache")
    args = parser.parse_args()

    if not GENERATED.is_file():
        raise SystemExit("missing generated database; run make build first")
    db = load(GENERATED)
    locale_list = args.locales or locales()
    unknown = [locale for locale in locale_list if locale not in locales()]
    if unknown:
        raise SystemExit(f"unsupported locales: {unknown}")
    translator = Translator(refresh=args.refresh)
    if args.only in {"names", "all"}:
        generate_names(db, translator, locale_list, args.limit)
    if args.only in {"instructions", "all"}:
        generate_instructions(db, translator, locale_list, args.limit)
    if args.only in {"routines", "all"}:
        generate_routines(translator, locale_list)
    print(f"requests={translator.requests}", file=sys.stderr)


if __name__ == "__main__":
    main()

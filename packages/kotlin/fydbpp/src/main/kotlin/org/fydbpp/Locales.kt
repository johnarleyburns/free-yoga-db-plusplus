package org.fydbpp

import java.text.Normalizer
import java.util.Locale

/** Locale normalization and deterministic fallback helpers. */
object Locales {
    fun normalize(locale: String?): String {
        val raw = (locale ?: "en").trim().replace('_', '-')
        if (raw.isEmpty()) return "en"
        val parts = raw.split('-')
        val normalized = mutableListOf(parts.first().lowercase(Locale.ROOT))
        for (part in parts.drop(1)) {
            when (part.length) {
                2 -> normalized.add(part.uppercase(Locale.ROOT))
                4 -> normalized.add(part.first().uppercaseChar() + part.drop(1).lowercase(Locale.ROOT))
                else -> normalized.add(part)
            }
        }
        return normalized.joinToString("-")
    }

    fun candidates(locale: String?): List<String> {
        val requested = normalize(locale)
        val parts = requested.split('-')
        val base = parts.first()
        val candidates = mutableListOf(requested)
        if (base == "zh") {
            val script = parts.drop(1).firstOrNull { it == "Hans" || it == "Hant" }
            val region = parts.drop(1).firstOrNull { it.length == 2 }
            if (script != null) {
                val tag = "zh-$script"
                if (tag !in candidates) candidates.add(tag)
            } else if (region in listOf("CN", "SG", "MY")) {
                candidates.add("zh-Hans")
            } else if (region in listOf("TW", "HK", "MO")) {
                candidates.add("zh-Hant")
            }
        }
        if (base !in candidates) candidates.add(base)
        if ("en" !in candidates) candidates.add("en")
        return candidates
    }

    fun searchable(value: String): String =
        Normalizer.normalize(value, Normalizer.Form.NFKD)
            .lowercase(Locale.ROOT)
            .replace(Regex("\\p{M}+"), "")
            .replace(Regex("\\s+"), " ")
            .trim()
}

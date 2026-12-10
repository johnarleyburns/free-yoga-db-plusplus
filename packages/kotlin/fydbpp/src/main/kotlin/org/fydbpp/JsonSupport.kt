package org.fydbpp

import kotlinx.serialization.json.JsonArray
import kotlinx.serialization.json.JsonElement
import kotlinx.serialization.json.JsonNull
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.JsonPrimitive
import kotlinx.serialization.json.booleanOrNull
import kotlinx.serialization.json.contentOrNull
import kotlinx.serialization.json.intOrNull

internal fun JsonElement?.asObjectOrEmpty(): JsonObject = this as? JsonObject ?: JsonObject(emptyMap())

internal fun JsonObject.objectAt(key: String): JsonObject = this[key] as? JsonObject ?: JsonObject(emptyMap())

internal fun JsonObject.arrayAt(key: String): JsonArray = this[key] as? JsonArray ?: JsonArray(emptyList())

internal fun JsonObject.stringAt(key: String): String {
    val value = this[key] as? JsonPrimitive ?: return ""
    return value.contentOrNull ?: ""
}

internal fun JsonObject.intAt(key: String, default: Int = 0): Int =
    (this[key] as? JsonPrimitive)?.intOrNull ?: default

internal fun JsonObject.boolAt(key: String, default: Boolean = false): Boolean =
    (this[key] as? JsonPrimitive)?.booleanOrNull ?: default

internal fun JsonObject.stringsAt(key: String): List<String> =
    arrayAt(key).mapNotNull { (it as? JsonPrimitive)?.contentOrNull }

internal fun JsonObject.objectsAt(key: String): List<JsonObject> =
    arrayAt(key).mapNotNull { it as? JsonObject }

internal fun JsonArray.stringValues(): List<String> =
    mapNotNull { (it as? JsonPrimitive)?.contentOrNull }

internal fun JsonElement.isNullOrEmptyValue(): Boolean = when (this) {
    is JsonNull -> true
    is JsonPrimitive -> isString && content.isEmpty()
    is JsonArray -> isEmpty()
    else -> false
}

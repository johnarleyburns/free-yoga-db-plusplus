# Free Yoga DB++ R integration.
#
# Code is MIT; database content is CC BY-SA 4.0 and is not embedded here.

`%||%` <- function(value, fallback) {
  if (is.null(value) || length(value) == 0) fallback else value
}

is_blank <- function(value) {
  if (is.null(value) || length(value) == 0) return(TRUE)
  if (length(value) == 1) {
    return(is.na(value) || !nzchar(as.character(value)))
  }
  FALSE
}

normalize_locale <- function(locale = "en") {
  raw <- trimws(gsub("_", "-", as.character(locale %||% "en")))
  if (!nzchar(raw)) return("en")
  parts <- strsplit(raw, "-", fixed = TRUE)[[1]]
  normalized <- tolower(parts[1])
  for (part in parts[-1]) {
    if (nchar(part) == 2) {
      part <- toupper(part)
    } else if (nchar(part) == 4) {
      part <- paste0(toupper(substr(part, 1, 1)), tolower(substr(part, 2, nchar(part))))
    }
    normalized <- paste(normalized, part, sep = "-")
  }
  normalized
}

locale_candidates <- function(locale = "en") {
  requested <- normalize_locale(locale)
  parts <- strsplit(requested, "-", fixed = TRUE)[[1]]
  base <- parts[1]
  candidates <- requested
  if (base == "zh") {
    script <- parts[-1][parts[-1] %in% c("Hans", "Hant")]
    region <- parts[-1][nchar(parts[-1]) == 2]
    if (length(script) > 0) {
      tag <- paste0("zh-", script[1])
      if (!(tag %in% candidates)) candidates <- c(candidates, tag)
    } else if (length(region) > 0 && region[1] %in% c("CN", "SG", "MY")) {
      candidates <- c(candidates, "zh-Hans")
    } else if (length(region) > 0 && region[1] %in% c("TW", "HK", "MO")) {
      candidates <- c(candidates, "zh-Hant")
    }
  }
  if (!(base %in% candidates)) candidates <- c(candidates, base)
  if (!("en" %in% candidates)) candidates <- c(candidates, "en")
  candidates
}

searchable <- function(value) {
  value <- as.character(value %||% "")
  value <- iconv(value, from = "UTF-8", to = "ASCII//TRANSLIT", sub = "")
  value[is.na(value)] <- ""
  value <- tolower(value)
  value <- gsub("[[:space:]]+", " ", value)
  trimws(value)
}

load_database <- function(path = NULL) {
  if (is.null(path)) {
    path <- Sys.getenv("FYDBPP_DB", unset = "")
    if (!nzchar(path)) {
      candidates <- c(
        "free-yoga-db-plusplus.json",
        file.path("generated", "free-yoga-db-plusplus.preview.json")
      )
      existing <- candidates[file.exists(candidates)]
      if (length(existing) == 0) {
        stop("no database found; pass path, set FYDBPP_DB, or place free-yoga-db-plusplus.json in the working directory")
      }
      path <- existing[1]
    }
  }
  if (!file.exists(path)) stop("database not found: ", path)
  document <- jsonlite::fromJSON(path, simplifyVector = FALSE)
  if (!is.list(document) || is.null(document$poses) || is.null(document$routines) || is.null(document$flows)) {
    stop("database document must contain poses, routines, and flows objects")
  }
  structure(document, class = c("fydbpp_database", "list"))
}

fydb_pose <- function(db, pose_id) {
  pose <- db$poses[[pose_id]]
  if (is.null(pose)) stop("unknown poseId: ", pose_id)
  pose
}

fydb_routine <- function(db, routine_id) {
  routine <- db$routines[[routine_id]]
  if (is.null(routine)) stop("unknown routineId: ", routine_id)
  routine
}

fydb_flow <- function(db, flow_id) {
  flow <- db$flows[[flow_id]]
  if (is.null(flow)) stop("unknown flowId: ", flow_id)
  flow
}

fydb_evidence <- function(db, reference_id) {
  reference <- db$evidence$references[[reference_id]]
  if (is.null(reference)) stop("unknown evidenceId: ", reference_id)
  reference
}

localized_name_entry <- function(pose, locale = "en") {
  entries <- pose$localizedNames %||% list()
  for (candidate in locale_candidates(locale)) {
    entry <- entries[[candidate]]
    if (!is.null(entry)) return(entry)
  }
  NULL
}

localized_instruction <- function(pose, field, locale = "en") {
  entries <- pose$localizedInstructions %||% list()
  for (candidate in locale_candidates(locale)) {
    entry <- entries[[candidate]]
    if (is.null(entry)) next
    value <- entry[[field]]
    if (!is_blank(value)) return(value)
  }
  NULL
}

pose_name <- function(pose, locale = "en") {
  entry <- localized_name_entry(pose, locale)
  preferred <- entry$preferred %||% ""
  if (!is_blank(preferred)) return(as.character(preferred))
  as.character(pose$source$name %||% pose$poseId %||% "")
}

pose_aliases <- function(pose, locale = "en") {
  entry <- localized_name_entry(pose, locale)
  as.character(unlist(entry$aliases %||% character(0)))
}

pose_description <- function(pose, locale = "en") {
  value <- localized_instruction(pose, "description", locale)
  if (!is_blank(value)) return(as.character(value))
  as.character(pose$source$description %||% "")
}

pose_alignment_cues <- function(pose, locale = "en") {
  value <- localized_instruction(pose, "alignmentCues", locale)
  if (!is_blank(value)) return(as.character(unlist(value)))
  as.character(unlist(pose$source$alignmentCues %||% character(0)))
}

pose_modifications <- function(pose, locale = "en") {
  value <- localized_instruction(pose, "modifications", locale)
  if (!is_blank(value)) return(as.character(unlist(value)))
  as.character(unlist(pose$source$modifications %||% character(0)))
}

pose_avoid_if <- function(pose, locale = "en") {
  value <- localized_instruction(pose, "avoidIf", locale)
  if (!is_blank(value)) return(as.character(unlist(value)))
  as.character(unlist(pose$source$avoidIf %||% character(0)))
}

pose_breath_cue <- function(pose, locale = "en") {
  value <- localized_instruction(pose, "breathCue", locale)
  if (!is_blank(value)) return(as.character(value))
  as.character(pose$source$breathCue %||% "")
}

pose_direct_muscles <- function(pose) {
  as.character(unlist(pose$annotation$directMuscles %||% character(0)))
}

pose_safety_flags <- function(pose) {
  as.character(unlist(pose$annotation$safetyFlags %||% character(0)))
}

localized_routine_entry <- function(routine, locale = "en") {
  entries <- routine$localizedRoutines %||% list()
  for (candidate in locale_candidates(locale)) {
    entry <- entries[[candidate]]
    if (!is.null(entry)) return(entry)
  }
  NULL
}

routine_title <- function(routine, locale = "en") {
  entry <- localized_routine_entry(routine, locale)
  title <- entry$title %||% ""
  if (!is_blank(title)) return(as.character(title))
  as.character(routine$title %||% routine$routineId %||% "")
}

routine_summary <- function(routine, locale = "en") {
  entry <- localized_routine_entry(routine, locale)
  value <- entry$summary %||% ""
  as.character(value)
}

search_poses <- function(db, query = "", locale = "en", muscle = NULL, pattern = NULL, limit = NULL) {
  needle <- searchable(query)
  keep <- vapply(db$poses, function(pose) {
    if (!is.null(muscle) && !(muscle %in% pose_direct_muscles(pose))) return(FALSE)
    if (!is.null(pattern) && !(pattern %in% as.character(unlist(pose$classification$movementPatterns %||% character(0))))) {
      return(FALSE)
    }
    if (!nzchar(needle)) return(TRUE)
    values <- c(
      pose$poseId %||% "",
      pose$source$name %||% "",
      pose$source$sanskrit %||% "",
      pose_name(pose, locale),
      pose_aliases(pose, locale),
      as.character(unlist(pose$source$altNames %||% character(0))),
      pose$source$goodFor %||% ""
    )
    any(grepl(needle, searchable(values), fixed = TRUE))
  }, logical(1))
  result <- db$poses[keep]
  if (length(result) > 0) {
    ordering <- order(
      tolower(vapply(result, pose_name, character(1), locale = locale)),
      names(result)
    )
    result <- result[ordering]
  }
  if (!is.null(limit)) result <- head(result, limit)
  result
}

search_routines <- function(db, query = "", locale = "en", intent = NULL, level = NULL, limit = NULL) {
  needle <- searchable(query)
  keep <- vapply(db$routines, function(routine) {
    if (!is.null(intent) && !(intent %in% as.character(unlist(routine$intent %||% character(0))))) return(FALSE)
    if (!is.null(level) && !identical(routine$level, level)) return(FALSE)
    if (!nzchar(needle)) return(TRUE)
    values <- c(
      routine$routineId %||% "",
      routine_title(routine, locale),
      routine_summary(routine, locale),
      as.character(unlist(routine$intent %||% character(0)))
    )
    any(grepl(needle, searchable(values), fixed = TRUE))
  }, logical(1))
  result <- db$routines[keep]
  if (length(result) > 0) result <- result[order(names(result))]
  if (!is.null(limit)) result <- head(result, limit)
  result
}

poses_for_muscle <- function(db, muscle) {
  db$poses[vapply(db$poses, function(pose) muscle %in% pose_direct_muscles(pose), logical(1))]
}

poses_for_pattern <- function(db, pattern) {
  db$poses[vapply(db$poses, function(pose) {
    pattern %in% as.character(unlist(pose$classification$movementPatterns %||% character(0)))
  }, logical(1))]
}

routines_for_intent <- function(db, intent) {
  db$routines[vapply(db$routines, function(routine) {
    intent %in% as.character(unlist(routine$intent %||% character(0)))
  }, logical(1))]
}

routine_total_sec <- function(routine) {
  sum(vapply(routine$steps %||% list(), function(step) {
    (step$holdSec %||% 0) * (step$rounds %||% 1)
  }, numeric(1)))
}

routine_duration_matches <- function(routine) {
  routine_total_sec(routine) == (routine$minutes %||% 0) * 60
}

allocate_holds <- function(total, holds) {
  if (length(holds) == 0) return(numeric(0))
  source_total <- sum(holds)
  if (source_total == total) return(holds)
  if (source_total <= 0) return(c(total, rep(0, length(holds) - 1)))
  raw <- holds * total / source_total
  allocated <- floor(raw)
  remainder <- total - sum(allocated)
  ordering <- order(-(raw - allocated), seq_along(raw))
  for (index in ordering) {
    if (remainder <= 0) break
    allocated[index] <- allocated[index] + 1
    remainder <- remainder - 1
  }
  allocated
}

routine_expand <- function(routine, db) {
  rows <- list()
  steps <- routine$steps %||% list()
  for (step_index in seq_along(steps)) {
    step <- steps[[step_index]]
    rounds <- step$rounds %||% 1
    section <- step$section %||% ""
    cue <- step$cue %||% ""
    side <- step$side %||% "none"
    if (!is.null(step$poseId)) {
      pose <- fydb_pose(db, step$poseId)
      for (round_index in seq_len(rounds)) {
        rows[[length(rows) + 1]] <- data.frame(
          index = length(rows) + 1,
          section = section,
          poseId = pose$poseId,
          poseName = pose_name(pose),
          holdSec = step$holdSec %||% 0,
          side = side,
          cue = cue,
          round = round_index,
          flowId = NA_character_,
          scaled = FALSE,
          stringsAsFactors = FALSE
        )
      }
      next
    }
    flow <- fydb_flow(db, step$flowId)
    flow_steps <- flow$steps %||% list()
    block <- step$holdSec %||% sum(vapply(flow_steps, function(item) item$holdSec %||% 0, numeric(1)))
    holds <- allocate_holds(
      block,
      vapply(flow_steps, function(item) item$holdSec %||% 0, numeric(1))
    )
    scaled <- block != sum(vapply(flow_steps, function(item) item$holdSec %||% 0, numeric(1)))
    for (round_index in seq_len(rounds)) {
      for (flow_index in seq_along(flow_steps)) {
        flow_step <- flow_steps[[flow_index]]
        pose <- fydb_pose(db, flow_step$poseId)
        rows[[length(rows) + 1]] <- data.frame(
          index = length(rows) + 1,
          section = flow_step$section %||% section,
          poseId = pose$poseId,
          poseName = pose_name(pose),
          holdSec = holds[flow_index],
          side = flow_step$side %||% "none",
          cue = flow_step$cue %||% cue,
          round = round_index,
          flowId = flow$flowId,
          scaled = scaled,
          stringsAsFactors = FALSE
        )
      }
    }
  }
  if (length(rows) == 0) {
    return(data.frame(
      index = integer(0), section = character(0), poseId = character(0),
      poseName = character(0), holdSec = numeric(0), side = character(0),
      cue = character(0), round = integer(0), flowId = character(0),
      scaled = logical(0), stringsAsFactors = FALSE
    ))
  }
  do.call(rbind, rows)
}

validate_database <- function(db) {
  errors <- character(0)
  add <- function(message) errors <<- c(errors, message)

  metadata <- db$metadata %||% list()
  locales <- as.character(unlist(metadata$localization$supportedLocales %||% character(0)))
  muscles <- as.character(unlist(db$muscleOntology %||% character(0)))
  patterns <- as.character(unlist(db$movementPatterns %||% character(0)))
  evidence <- db$evidence$references %||% list()
  media <- db$media %||% list()
  body_positions <- c(
    "standing", "seated", "supine", "prone", "kneeling", "floor", "inverted",
    "arm_balance", "chair", "transition", "breath"
  )
  safety_flags <- c(
    "wrist_load", "knee_tracking", "neck_extension", "inversion", "heat",
    "balance_risk", "pregnancy_caution", "osteoporosis_caution",
    "recent_surgery_caution"
  )

  if (is_blank(metadata$schemaVersion)) add("metadata: missing schemaVersion")
  counts <- metadata$counts %||% list()
  if (!identical(as.integer(counts$poses), as.integer(length(db$poses)))) add("metadata.counts.poses mismatch")
  if (!identical(as.integer(counts$routines), as.integer(length(db$routines)))) add("metadata.counts.routines mismatch")
  if (!identical(as.integer(counts$flows), as.integer(length(db$flows)))) add("metadata.counts.flows mismatch")
  if (!identical(as.integer(counts$media), as.integer(length(media)))) add("metadata.counts.media mismatch")
  if (is.null(metadata$licenses)) add("metadata.licenses: missing")
  default_locale <- metadata$localization$defaultLocale %||% "en"
  if (!(default_locale %in% locales)) add("metadata.localization.defaultLocale is not supported")
  if (length(locales) == 0) add("metadata.localization.supportedLocales: empty")
  if (is_blank(metadata$localization$fallbackPolicy)) add("metadata.localization.fallbackPolicy: missing")

  for (pose_id in names(db$poses)) {
    pose <- db$poses[[pose_id]]
    prefix <- paste0("poses.", pose_id)
    if (!identical(pose$poseId, pose_id)) add(paste0(prefix, ": poseId/key mismatch"))
    source <- pose$source %||% list()
    for (field in c("name", "description", "license")) {
      if (is_blank(source[[field]])) add(paste0(prefix, ".source: missing ", field))
    }
    if (!(source$license %||% "") %in% c("CC-BY-4.0", "CC-BY-SA-4.0")) {
      add(paste0(prefix, ".source: unexpected license"))
    }
    source_refs <- as.character(unlist(source$sourceRefs %||% character(0)))
    if (length(source_refs) == 0) add(paste0(prefix, ".source.sourceRefs: empty"))
    if (identical(source$license, "CC-BY-SA-4.0") && !any(grepl("^open-yoga-poses:", source_refs))) {
      add(paste0(prefix, ".source: OYP license without OYP sourceRef"))
    }
    if (identical(source$license, "CC-BY-4.0") && !any(grepl("^fydb:authored:", source_refs))) {
      add(paste0(prefix, ".source: authored license without authored sourceRef"))
    }
    if (is_blank(source$defaultHoldSec) || source$defaultHoldSec < 1) {
      add(paste0(prefix, ".source: invalid defaultHoldSec"))
    }

    classification <- pose$classification %||% list()
    if (!(classification$bodyPosition %||% "") %in% body_positions) {
      add(paste0(prefix, ".classification: invalid bodyPosition"))
    }
    for (pattern in as.character(unlist(classification$movementPatterns %||% character(0)))) {
      if (!(pattern %in% patterns)) add(paste0(prefix, ".classification: unknown movement pattern ", pattern))
    }
    for (muscle in pose_direct_muscles(pose)) {
      if (!(muscle %in% muscles)) add(paste0(prefix, ".annotation: unknown directMuscles muscle ", muscle))
    }
    for (flag in pose_safety_flags(pose)) {
      if (!(flag %in% safety_flags)) add(paste0(prefix, ".annotation: unknown safety flag ", flag))
    }
    for (reference_id in as.character(unlist(pose$annotation$evidenceRefs %||% character(0)))) {
      if (is.null(evidence[[reference_id]])) add(paste0(prefix, ".annotation: unknown evidence ", reference_id))
    }
    media_status <- pose$media$status %||% ""
    if (!(media_status %in% c("no-media", "queued", "approved"))) {
      add(paste0(prefix, ".media: invalid status"))
    }
  }

  for (flow_id in names(db$flows)) {
    flow <- db$flows[[flow_id]]
    prefix <- paste0("flows.", flow_id)
    if (!identical(flow$flowId, flow_id)) add(paste0(prefix, ": flowId/key mismatch"))
    if (is_blank(flow$title)) add(paste0(prefix, ": missing title"))
    if (is.null(flow$estimatedSec) || flow$estimatedSec < 1) add(paste0(prefix, ": invalid estimatedSec"))
    steps <- flow$steps %||% list()
    total <- sum(vapply(steps, function(step) step$holdSec %||% 0, numeric(1)))
    if (!identical(as.integer(total), as.integer(flow$estimatedSec))) {
      add(paste0(prefix, ": step total ", total, "s != estimatedSec ", flow$estimatedSec, "s"))
    }
    for (index in seq_along(steps)) {
      step <- steps[[index]]
      if (is.null(db$poses[[step$poseId %||% ""]])) {
        add(paste0(prefix, ".steps[", index, "]: unknown poseId"))
      }
      if (is.null(step$holdSec) || step$holdSec < 1) add(paste0(prefix, ".steps[", index, "]: invalid holdSec"))
      if (!(step$side %||% "") %in% c("none", "right", "left")) add(paste0(prefix, ".steps[", index, "]: invalid side"))
    }
  }

  for (routine_id in names(db$routines)) {
    routine <- db$routines[[routine_id]]
    prefix <- paste0("routines.", routine_id)
    if (!identical(routine$routineId, routine_id)) add(paste0(prefix, ": routineId/key mismatch"))
    if (is_blank(routine$title)) add(paste0(prefix, ": missing title"))
    if (is.null(routine$minutes) || routine$minutes < 1) add(paste0(prefix, ": invalid minutes"))
    steps <- routine$steps %||% list()
    total <- routine_total_sec(routine)
    if (!identical(as.integer(total), as.integer((routine$minutes %||% 0) * 60))) {
      add(paste0(prefix, ": step total ", total, "s != minutes ", routine$minutes %||% 0, "min"))
    }
    for (index in seq_along(steps)) {
      step <- steps[[index]]
      has_pose <- !is.null(step$poseId)
      has_flow <- !is.null(step$flowId)
      if (has_pose == has_flow) add(paste0(prefix, ".steps[", index, "]: must have exactly one of poseId/flowId"))
      if (has_pose && is.null(db$poses[[step$poseId]])) add(paste0(prefix, ".steps[", index, "]: unknown poseId"))
      if (has_flow && is.null(db$flows[[step$flowId]])) add(paste0(prefix, ".steps[", index, "]: unknown flowId"))
      if (is.null(step$holdSec) || step$holdSec < 1) add(paste0(prefix, ".steps[", index, "]: invalid holdSec"))
      if (!is.null(step$rounds) && step$rounds < 1) add(paste0(prefix, ".steps[", index, "]: invalid rounds"))
    }
    for (reference_id in as.character(unlist(routine$evidence$scienceCitationIDs %||% character(0)))) {
      if (is.null(evidence[[reference_id]])) add(paste0(prefix, ": unknown scienceCitationIDs ", reference_id))
    }
    for (reference_id in as.character(unlist(routine$evidence$safetyCitationIDs %||% character(0)))) {
      if (is.null(evidence[[reference_id]])) add(paste0(prefix, ": unknown safetyCitationIDs ", reference_id))
    }
  }

  for (reference_id in names(evidence)) {
    reference <- evidence[[reference_id]]
    prefix <- paste0("evidence.references.", reference_id)
    if (!identical(reference$id, reference_id)) add(paste0(prefix, ": id/key mismatch"))
    if (is_blank(reference$title)) add(paste0(prefix, ": missing title"))
    if (is.null(reference$year)) add(paste0(prefix, ": missing year"))
    if (!any(vapply(c("doi", "pmid", "url"), function(field) !is_blank(reference[[field]]), logical(1)))) {
      add(paste0(prefix, ": needs a DOI, PMID, or URL"))
    }
  }

  for (media_id in names(media)) {
    entry <- media[[media_id]]
    prefix <- paste0("media.", media_id)
    if (!identical(entry$mediaId, media_id)) add(paste0(prefix, ": mediaId/key mismatch"))
    # A record belongs to a pose, or is the cover of a routine.
    if (!is.null(entry$routineId)) {
      if (!is.null(entry$poseId)) add(paste0(prefix, ": has both poseId and routineId"))
      if (is.null(db$routines[[entry$routineId]])) add(paste0(prefix, ": unknown routineId"))
    } else if (is.null(db$poses[[entry$poseId %||% ""]])) add(paste0(prefix, ": unknown poseId"))
    license_name <- toupper(entry$license %||% "")
    if (grepl("NC|ND|GFDL", license_name)) add(paste0(prefix, ": disallowed media license"))
  }

  errors
}

poses_data_frame <- function(db) {
  rows <- lapply(db$poses, function(pose) {
    data.frame(
      pose_id = pose$poseId %||% "",
      name = pose$source$name %||% "",
      sanskrit = pose$source$sanskrit %||% "",
      category = pose$source$category %||% "",
      description = pose$source$description %||% "",
      body_position = pose$classification$bodyPosition %||% "",
      movement_patterns = paste(as.character(unlist(pose$classification$movementPatterns %||% character(0))), collapse = "|"),
      direct_muscles = paste(pose_direct_muscles(pose), collapse = "|"),
      safety_flags = paste(pose_safety_flags(pose), collapse = "|"),
      review_status = pose$annotation$reviewStatus %||% "",
      license = pose$source$license %||% "",
      stringsAsFactors = FALSE
    )
  })
  if (length(rows) == 0) return(data.frame())
  do.call(rbind, rows)
}

routines_data_frame <- function(db) {
  rows <- lapply(db$routines, function(routine) {
    data.frame(
      routine_id = routine$routineId %||% "",
      title = routine$title %||% "",
      minutes = routine$minutes %||% 0,
      level = routine$level %||% "",
      intent = paste(as.character(unlist(routine$intent %||% character(0))), collapse = "|"),
      evidence_level = routine$evidence$level %||% "",
      science_citation_ids = paste(as.character(unlist(routine$evidence$scienceCitationIDs %||% character(0))), collapse = "|"),
      safety_citation_ids = paste(as.character(unlist(routine$evidence$safetyCitationIDs %||% character(0))), collapse = "|"),
      stringsAsFactors = FALSE
    )
  })
  if (length(rows) == 0) return(data.frame())
  do.call(rbind, rows)
}

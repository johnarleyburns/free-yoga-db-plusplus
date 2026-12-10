find_up <- function(relative) {
  directory <- normalizePath(getwd())
  for (index in seq_len(10)) {
    candidate <- file.path(directory, relative)
    if (file.exists(candidate)) return(normalizePath(candidate))
    parent <- dirname(directory)
    if (identical(parent, directory)) break
    directory <- parent
  }
  ""
}

preview_path <- function() {
  configured <- Sys.getenv("FYDBPP_PREVIEW", unset = "")
  if (nzchar(configured) && file.exists(configured)) return(normalizePath(configured))
  found <- find_up("generated/free-yoga-db-plusplus.preview.json")
  if (!nzchar(found)) testthat::skip("preview database not found")
  found
}

parity_path <- function() {
  configured <- Sys.getenv("FYDBPP_PARITY", unset = "")
  if (nzchar(configured) && file.exists(configured)) return(normalizePath(configured))
  found <- find_up("fixtures/parity.json")
  if (!nzchar(found)) testthat::skip("parity fixture not found")
  found
}

test_that("loads the preview database", {
  db <- load_database(preview_path())
  expect_equal(length(db$poses), 340)
  expect_equal(length(db$routines), 8)
  expect_equal(length(db$flows), 3)
  expect_equal(db$metadata$schemaVersion, "0.1.0")
  expect_equal(db$metadata$releaseStatus, "preview")
  expect_equal(db$metadata$licenses$database, "CC-BY-SA-4.0")
  expect_equal(db$metadata$licenses$code, "MIT")
  expect_equal(length(db$metadata$localization$supportedLocales), 15)
})

test_that("semantic validation is clean", {
  db <- load_database(preview_path())
  expect_length(validate_database(db), 0)
})

test_that("required routines have exact durations", {
  db <- load_database(preview_path())
  expected <- c(
    "sunrise-salute" = 600,
    "evening-yin" = 1800,
    "power-vinyasa" = 2700,
    "ashtanga-primary" = 5400,
    "hot-26" = 5400,
    "restorative-sleep" = 2700,
    "spine-breath-reset" = 1200,
    "chair-yoga" = 1800
  )
  expect_setequal(names(db$routines), names(expected))
  for (routine_id in names(expected)) {
    routine <- fydb_routine(db, routine_id)
    expect_equal(routine_total_sec(routine), unname(expected[[routine_id]]), info = routine_id)
    expect_true(routine_duration_matches(routine), info = routine_id)
  }
})

test_that("flows resolve and total their estimates", {
  db <- load_database(preview_path())
  for (flow in db$flows) {
    expect_true(length(flow$steps) > 0, info = flow$flowId)
    total <- sum(vapply(flow$steps, function(step) {
      if (is.null(step$holdSec)) 0 else step$holdSec
    }, numeric(1)))
    expect_equal(total, flow$estimatedSec, info = flow$flowId)
  }
})

test_that("expands flows and rounds", {
  db <- load_database(preview_path())
  routine <- fydb_routine(db, "sunrise-salute")
  expanded <- routine_expand(routine, db)
  expect_equal(nrow(expanded), 60)
  expect_equal(sum(expanded$holdSec), 600)
  expect_true(all(!is.na(expanded$flowId)))
  expect_equal(expanded$poseId[1], "tadasana-namaskar")
  expect_equal(expanded$poseId[nrow(expanded)], "tadasana-namaskar")
  expect_equal(expanded$round[nrow(expanded)], 5)
})

test_that("scales Ashtanga flow blocks to the routine total", {
  db <- load_database(preview_path())
  routine <- fydb_routine(db, "ashtanga-primary")
  expanded <- routine_expand(routine, db)
  expect_gt(nrow(expanded), length(routine$steps))
  expect_equal(sum(expanded$holdSec), routine_total_sec(routine))
  expect_true(any(expanded$scaled))
})

test_that("locale normalization and fallback", {
  expect_equal(normalize_locale("pt_br"), "pt-BR")
  expect_equal(locale_candidates("es-MX"), c("es-MX", "es", "en"))
  expect_equal(locale_candidates("zh-TW"), c("zh-TW", "zh-Hant", "zh", "en"))
  expect_equal(locale_candidates("en-GB"), c("en-GB", "en"))
  expect_equal(locale_candidates("fr_CA"), c("fr-CA", "fr", "en"))
})

test_that("search folds diacritics", {
  db <- load_database(preview_path())
  expect_equal(searchable("Virabhadrāsana"), searchable("virabhadrasana"))
  poses <- search_poses(db, "warrior", limit = 5)
  expect_true(length(poses) > 0)
  expect_true(any(grepl("warrior", tolower(vapply(poses, pose_name, character(1))))))
  expect_true(length(search_routines(db, "sleep")) > 0)
})

test_that("muscle and pattern filters", {
  db <- load_database(preview_path())
  hamstrings <- poses_for_muscle(db, "hamstrings")
  expect_true(length(hamstrings) > 0)
  expect_true(all(vapply(hamstrings, function(pose) "hamstrings" %in% pose_direct_muscles(pose), logical(1))))
  folds <- poses_for_pattern(db, "forward_fold")
  expect_true(length(folds) > 0)
})

test_that("falls back to English text for a missing locale", {
  db <- load_database(preview_path())
  pose <- fydb_pose(db, "mountain")
  expect_equal(pose_name(pose, "ja"), pose$source$name)
  expect_equal(pose_description(pose, "ja"), pose$source$description)
  expect_equal(pose_alignment_cues(pose, "ja"), as.character(unlist(pose$source$alignmentCues)))
  routine <- fydb_routine(db, "sunrise-salute")
  expect_equal(routine_title(routine, "ja"), routine$title)
})

test_that("loads pilot localizations", {
  db <- load_database(preview_path())
  mountain <- fydb_pose(db, "mountain")
  expect_equal(pose_name(mountain, "es"), "Montaña")
  expect_equal(pose_name(mountain, "es-MX"), "Montaña")
  expect_equal(pose_name(mountain, "de"), "Berg")
  expect_equal(pose_name(mountain, "ja"), mountain$source$name)
  expect_true("Tadasana" %in% pose_aliases(mountain, "es"))
  routine <- fydb_routine(db, "sunrise-salute")
  expect_equal(routine_title(routine, "es"), "Saludo al Sol")
  expect_true(startsWith(routine_summary(routine, "de"), "Zehn Minut"))
  expect_equal(routine_title(routine, "ja"), routine$title)
})

test_that("evidence lookup and routine references", {
  db <- load_database(preview_path())
  expect_equal(fydb_evidence(db, "mustian2013YogasSleep")$year, 2013)
  for (routine in db$routines) {
    citations <- as.character(unlist(routine$evidence$scienceCitationIDs))
    for (reference_id in citations) {
      expect_false(is.null(db$evidence$references[[reference_id]]), info = reference_id)
    }
  }
})

test_that("validation detects broken references and durations", {
  db <- load_database(preview_path())
  broken <- db
  broken$routines[["sunrise-salute"]]$steps[[1]]$flowId <- "missing-flow"
  expect_true(any(grepl("unknown flowId", validate_database(broken))))

  wrong <- db
  wrong$routines[["sunrise-salute"]]$minutes <- 11
  expect_true(any(grepl("step total", validate_database(wrong))))
})

test_that("matches the cross-language parity fixture", {
  db <- load_database(preview_path())
  fixture <- jsonlite::fromJSON(parity_path(), simplifyVector = FALSE)
  expect_equal(fixture$counts$poses, length(db$poses))
  expect_equal(fixture$counts$routines, length(db$routines))
  expect_equal(fixture$counts$flows, length(db$flows))

  for (pose_id in names(fixture$poses)) {
    expected <- fixture$poses[[pose_id]]
    pose <- fydb_pose(db, pose_id)
    for (locale in names(expected$preferred)) {
      expect_equal(pose_name(pose, locale), expected$preferred[[locale]], info = pose_id)
    }
    expect_equal(
      as.character(unlist(pose$classification$movementPatterns)),
      as.character(unlist(expected$movementPatterns)),
      info = pose_id
    )
  }

  for (routine_id in names(fixture$routines)) {
    expected <- fixture$routines[[routine_id]]
    routine <- fydb_routine(db, routine_id)
    expect_equal(routine$minutes, expected$minutes, info = routine_id)
    expect_equal(routine_total_sec(routine), expected$totalSec, info = routine_id)
    expanded <- routine_expand(routine, db)
    expect_equal(nrow(expanded), expected$expandedSteps, info = routine_id)
    expect_equal(sum(expanded$holdSec), expected$expandedSec, info = routine_id)
    expect_equal(sum(expanded$scaled), expected$scaledSteps, info = routine_id)
  }

  expect_equal(
    locale_candidates("es-MX"),
    as.character(unlist(fixture$localeChains[["es-MX"]], use.names = FALSE))
  )
  expect_equal(
    locale_candidates("zh-TW"),
    as.character(unlist(fixture$localeChains[["zh-TW"]], use.names = FALSE))
  )
  expect_equal(fydb_evidence(db, "mustian2013YogasSleep")$year, fixture$evidence$mustian2013YogasSleep$year)
})

test_that("data-frame helpers preserve stable IDs", {
  db <- load_database(preview_path())
  poses <- poses_data_frame(db)
  routines <- routines_data_frame(db)
  expect_equal(nrow(poses), 340)
  expect_equal(nrow(routines), 8)
  expect_true("sunrise-salute" %in% routines$routine_id)
})

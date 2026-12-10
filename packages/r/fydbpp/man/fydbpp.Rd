\name{fydbpp}
\alias{fydbpp}
\alias{fydbpp-package}
\alias{load_database}
\alias{locale_candidates}
\alias{normalize_locale}
\alias{searchable}
\alias{pose_name}
\alias{pose_description}
\alias{pose_alignment_cues}
\alias{pose_modifications}
\alias{pose_avoid_if}
\alias{pose_breath_cue}
\alias{pose_aliases}
\alias{pose_direct_muscles}
\alias{pose_safety_flags}
\alias{search_poses}
\alias{search_routines}
\alias{poses_for_muscle}
\alias{poses_for_pattern}
\alias{routines_for_intent}
\alias{routine_title}
\alias{routine_summary}
\alias{routine_total_sec}
\alias{routine_duration_matches}
\alias{routine_expand}
\alias{fydb_pose}
\alias{fydb_routine}
\alias{fydb_flow}
\alias{fydb_evidence}
\alias{validate_database}
\alias{poses_data_frame}
\alias{routines_data_frame}
\docType{package}
\title{Free Yoga DB++ for R}
\description{
Native R access to Free Yoga DB++: load a database document, look up poses,
flows, routines, and evidence, apply locale fallback, expand routines into a
timeline, validate references, and build research data frames.

Code is MIT. Database content is CC BY-SA 4.0 and is not embedded in this
package. Pass the path to a pinned database artifact to \code{load_database()}.
}
\details{
Pose and routine IDs are the stable identity. Localized names and instructions
use \code{locale -> base language -> en} fallback and never replace the IDs.
Routine flow blocks are authoritative during \code{routine_expand()}: if a
block duration differs from the flow estimate, holds are distributed
proportionally so the routine total stays exact.
}
\keyword{package}

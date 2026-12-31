## Add your own just recipes here. This is imported by the main justfile.

# ARCHIVED pipeline: regenerate a schema from a raw schemauto dump of the EMOD 3.0 database.
# It does NOT write the schema in src/: that file is edited by hand from v0.1.0 on. The
# output goes to the archive folder (gitignored), to be compared with the schema and any
# wanted change carried over by hand. See archive/emod_3_0_curation_pipeline/README.md.
# Usage: just curate-from-emod-3-0 [date] [output]
# date format: MM-DD-YYYY (e.g. 04-02-2026)
emod_pipeline := "archive/emod_3_0_curation_pipeline"
curate-from-emod-3-0 date="09-18-2026" output=(emod_pipeline / "output/aop_emod_linkml_from_emod_3_0.yaml"):
    mkdir -p {{parent_directory(output)}}
    python3 {{emod_pipeline}}/curate_emod_linkml.py {{emod_pipeline}}/inputs/schemauto_generated_emod_linkml_{{date}}.yml {{output}}

term_validator := "uvx linkml-term-validator@0.4.5"
term_args := "--config oak_config.yaml --cache-dir term_cache"
example_dir := "src/data/examples/valid"

# Check ontology terms offline, against the labels and branch members recorded in
# term_cache/, so that `just test` needs no network. Three parts: each enum value's
# `meaning` names an existing term with the same label; each term an enum value maps to
# exists and is not obsolete; and each valid example record names terms that exist, carry
# the right label, and sit in the branch their field is bound to. After adding or
# changing a meaning, a mapping, or a term in an example, run `just refresh-term-cache`.
_test-terms:
    {{term_validator}} validate-schema --strict --offline {{term_args}} {{source_schema_path}}
    uv run python -m linkml_aop.checks.mapped_terms
    just _example-terms --offline

# Validate the terms of every valid example record as the class its file name gives
# (<Class>-<n>.yaml). Pass --offline to read only from term_cache/.
_example-terms *flags:
    #!/usr/bin/env bash
    set -euo pipefail
    for class in $(ls {{example_dir}} | sed 's/-.*//' | sort -u); do
        {{term_validator}} validate-data {{flags}} {{term_args}} -s {{source_schema_path}} -t "$class" {{example_dir}}/"$class"-*.yaml
    done

# Look up online any ontology term that is not yet in term_cache/ and add it. Terms
# already recorded are left as they are, so their rows and timestamps do not change.
refresh-term-cache:
    {{term_validator}} validate-schema --strict {{term_args}} {{source_schema_path}}
    uv run python -m linkml_aop.checks.mapped_terms --refresh
    just _example-terms

# Throw term_cache/ away and look every term up again. Use this when an ontology has
# changed a label or moved a term; it rewrites every row's timestamp.
rebuild-term-cache:
    rm -rf term_cache
    just refresh-term-cache

# Check the ontology terms of schema-shaped records online: each term exists, its label
# matches, and it sits in the branch its field is bound to (a cell term under CL "cell",
# and so on). Lookups are cached outside the repository, not in term_cache/.
# Usage: just validate-terms Event path/to/KE-1.yaml [more files]
validate-terms class +files:
    {{term_validator}} validate-data --config oak_config.yaml --cache-dir {{cache_directory() / "linkml-aop-terms"}} -s {{source_schema_path}} -t {{class}} {{files}}

# Screening report: each Event's level of biological organization against its own
# description. Reports, never fails. See src/docs/dev/checks.md.
# Usage: just check-event-levels path/to/events   (a file or a directory of YAML records)
check-event-levels +paths:
    uv run python -m linkml_aop.checks.event_level {{paths}}

# Rules on an AOP's Key Events: one Molecular Initiating Event, at the Molecular level;
# at most one Adverse Outcome per level. Fails if any AOP breaks a rule.
# Usage: just check-aops path/to/aops path/to/events
check-aops aops events:
    uv run python -m linkml_aop.checks.aop_rules {{aops}} {{events}}

# Quality score of each Event, from the criteria annotated in the schema
# (quality_points on the attributes of MinEvent). See src/docs/dev/quality_and_maturity.md.
# Usage: just score-events path/to/events   (a file or a directory of YAML records)
score-events +paths:
    uv run python -m linkml_aop.checks.quality {{paths}}

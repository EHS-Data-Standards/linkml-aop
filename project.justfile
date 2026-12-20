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

# Check that each enum value's `meaning` names an existing ontology term with the same
# label. Runs offline, against the labels recorded in term_cache/, so that `just test`
# needs no network. After adding or changing a meaning, run `just refresh-term-cache`.
_test-terms:
    uvx linkml-term-validator@0.4.5 validate-schema --strict --offline --config oak_config.yaml --cache-dir term_cache {{source_schema_path}}

# Look the ontology terms up again online and rewrite term_cache/.
refresh-term-cache:
    rm -rf term_cache
    uvx linkml-term-validator@0.4.5 validate-schema --strict --config oak_config.yaml --cache-dir term_cache {{source_schema_path}}

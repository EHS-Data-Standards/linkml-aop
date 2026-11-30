## Add your own just recipes here. This is imported by the main justfile.

# Curate the EMOD LinkML schema from a raw schemauto SQL-based input file.
# Runs via the venv Python directly to avoid uv rebuild on schema file changes.
# Usage: just curate [date] [output]
# date format: MM-DD-YYYY (e.g. 04-02-2026)
curate date="09-18-2026" output="src/linkml_aop/schema/aop_emod_linkml.yaml":
    .venv/bin/python -m linkml_aop.scripts.curate_emod_linkml inputs/schemauto_generated_emod_linkml_{{date}}.yml {{output}}

# Check that each enum value's `meaning` names an existing ontology term with the same
# label. Runs offline, against the labels recorded in term_cache/, so that `just test`
# needs no network. After adding or changing a meaning, run `just refresh-term-cache`.
_test-terms:
    uvx linkml-term-validator@0.4.5 validate-schema --strict --offline --config oak_config.yaml --cache-dir term_cache {{source_schema_path}}

# Look the ontology terms up again online and rewrite term_cache/.
refresh-term-cache:
    rm -rf term_cache
    uvx linkml-term-validator@0.4.5 validate-schema --strict --config oak_config.yaml --cache-dir term_cache {{source_schema_path}}

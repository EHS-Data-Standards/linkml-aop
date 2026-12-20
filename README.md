# linkml-aop

A LinkML schema for Adverse Outcome Pathways, with EMOD - Evidence Model - expansions.

## Website

* Schema documentation: <https://ehs-data-standards.github.io/linkml-aop/>
* AOP Repo records, which use this schema: <https://monarch-initiative.github.io/aop_repo/records/>

## Repository Structure

* [examples/](examples/) - example data
* [archive/](archive/) - retired material, kept for reference
  * [emod_3_0_curation_pipeline](archive/emod_3_0_curation_pipeline) -- the curation script, its helpers and the schemauto input dumps
* `project/` - generated schema artifacts, written by `just site` (gitignored; do not edit)
* [src/](src/) - source files (edit these)
  * [linkml_aop](src/linkml_aop)
    * [schema](src/linkml_aop/schema) -- LinkML schemas
    * [datamodel](src/linkml_aop/datamodel) -- generated Python datamodel
* [tests/](tests/) - Python tests

## Editing the schema

[`src/linkml_aop/schema/aop_emod_linkml.yaml`](src/linkml_aop/schema/aop_emod_linkml.yaml) is edited directly.

1. Edit the schema file.
2. If you added or changed the `meaning` of an enum value (an ontology term), or an ontology term in an
   example record, run `just refresh-term-cache` so that `just test` can check it. This needs network access.
3. Run `just test`.

## Checks that go with the schema

Besides validating a record against the schema, three checks take schema-shaped records:

* `just validate-terms Event <files>`: each ontology term exists, has the right label, and sits in the
  branch its field is bound to.
* `just check-aops <aops> <events>`: one Molecular Initiating Event, at the Molecular level; at most one
  Adverse Outcome per level.
* `just check-event-levels <events>`: a screening report on each Event's level of biological organization
  against its own description.

See [src/docs/dev/checks.md](src/docs/dev/checks.md).

### History: the EMOD 3.0 curation pipeline

Up to release `v0.1.0` the schema was not edited by hand. It was generated from a schemauto dump of the
AOP-Wiki EMOD 3.0 MySQL database by a curation script. That pipeline is retired and kept, still runnable,
in [archive/emod_3_0_curation_pipeline/](archive/emod_3_0_curation_pipeline/); `just curate-from-emod-3-0`
runs it without touching the schema. The workflow is described in
[src/docs/dev/curation_pipeline.md](src/docs/dev/curation_pipeline.md).

## Experiment Types

Experiment Types values used in EMOD versions 1.0, 2.0 and the M2AOP v1.0 prototype developed in support of the Methods2AOP collaborative:

* in vivo
* in vitro
* in silico
* ex vivo
* in situ
* cell-free
* biochemical

## Developer Documentation

<details>
<summary>Commands</summary>

This LinkML project uses the command runner [just](https://github.com/casey/just/).
To generate project artefacts, run:

* `just --list`: list all pre-defined tasks
* `just all`: make everything
* `just deploy`: deploys site

</details>

## Credits

This project was started from:
[linkml-project-cookiecutter](https://github.com/linkml/linkml-project-cookiecutter).

# Checks that go with the schema

The schema decides what a record must have. Three further checks go with it, for
what the schema alone cannot express. All of them take records that are already in
the schema's shape, one record per YAML file. Converting a record from another
source into that shape is the job of whatever holds the source, not of this
repository.

| Check | What it looks at | Outcome | Recipe |
| --- | --- | --- | --- |
| Ontology terms | A record's ontology terms | Fails on a problem | `just validate-terms` |
| AOP rules | An AOP's Key Events and their roles | Fails on a problem | `just check-aops` |
| Event level | An Event's level against its description | Report only | `just check-event-levels` |

## Ontology terms

```bash
just validate-terms Event path/to/KE-887.yaml
```

Uses [linkml-term-validator](https://linkml.io/linkml-term-validator/). For each
ontology term in a record it checks that:

- the term exists in its ontology;
- the label in the record is the ontology's label for that identifier;
- the term sits in the branch its field is bound to.

The bound fields are an Event's location terms:

| Field | Bound to |
| --- | --- |
| `cell_term` | Cell Ontology: "cell" (`CL:0000000`) or anything under it |
| `organ_term` | UBERON, under "anatomical entity" (`UBERON:0001062`), by subclass or part-of |
| `subcellular_term` | Gene Ontology, under "cellular component" (`GO:0005575`), by subclass or part-of |

So a cell term whose identifier is a real UBERON term fails, as does a
subcellular term that names a biological process.

Terms are looked up from the Ontology Lookup Service, as set in
`oak_config.yaml`, so this recipe needs network access. `just test` runs the same
check on the valid example records offline, from the lookups recorded in
`term_cache/`. After changing a term in an example, run `just refresh-term-cache`, which adds
the terms that are missing and leaves the rest alone. `just rebuild-term-cache`
looks every term up again.

### Terms that enum values map to

```bash
uv run python -m linkml_aop.checks.mapped_terms
```

The term validator checks an enum value's `meaning`, but not its mappings, and it does
not report a term that its ontology has made obsolete. This check covers the mappings:
every term a permissible value names in `related_mappings`, `exact_mappings` and the
other mapping slots must exist in its ontology and must not be obsolete. Today those are
the PATO terms behind the biological actions.

It runs offline in `just test`, reading `term_cache/mappings/terms.csv`.
`just refresh-term-cache` looks up any mapped term the file does not hold yet, and
`just rebuild-term-cache` looks every one up again, which is how a term that has become
obsolete since it was recorded is found.

## AOP rules

```bash
just check-aops path/to/aops path/to/events
```

Each path is one YAML file or a directory of them. The level of each Key Event is
read from its Event record. For every AOP:

- the AOP has at least one Key Event;
- every Key Event named has an Event record, and is named once;
- the AOP has exactly one Molecular Initiating Event, and it is at the Molecular
  level;
- the AOP has at most one Adverse Outcome at each level of biological
  organization.

The recipe lists every broken rule and fails if there is one. From Python:
`linkml_aop.checks.aop_rules.check_aops(aops, events)`.

## Event level

```bash
just check-event-levels path/to/events
```

Screens whether an Event's level of biological organization agrees with its own
description. The words it searches for are derived from the schema's definition
of each level in `BiologicalOrganizationEnum`, so refining a definition refines
the check.

This is a screening report, not a gate: the recipe never fails. It is a keyword
search over prose, and it cannot tell the level at which a change happens from
the level at which it is measured. Each finding has a severity:

| Severity | Meaning |
| --- | --- |
| `flag` | The description has cue words for other levels and none for the assigned one. A person should read the Event. |
| `note` | Weaker. One of three things, and the message says which: the description has no cue words at all; the cell term field holds a term that is not a cell type, such as an organ recorded in the wrong field; or a cell type is attached to an Event above the tissue level. |
| `unchecked` | The Event has no description, so nothing was compared. |

From Python: `linkml_aop.checks.event_level.check_events(events)`. To turn one
Event's findings into a [LoBO screening result](quality_and_maturity.md#lobo-screening-result)
for the record: `screen_level(event)`.

## Quality score

`just score-events path/to/events` scores each Event against the quality criteria
annotated in the schema. See [Quality and maturity](quality_and_maturity.md).

## Not here yet

- Filling the [validation marker](validation_levels.md) from a check of a record
  against the two levels.

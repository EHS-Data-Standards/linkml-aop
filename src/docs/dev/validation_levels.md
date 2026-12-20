# Two levels of validation

The schema checks a record at two levels. Both are part of one model: the stricter
level inherits from the minimal one and only adds requirements. A record that meets
neither level can still be held, as a candidate.

| Level | Meaning | Class for an Event |
| --- | --- | --- |
| Below minimal | The record meets neither level. It is held as a candidate, to be supplemented or corrected. | `CandidateEvent` |
| Minimal | The record meets the minimal requirements. | `MinEvent` |
| EMOD | The record counts as validated. | `Event` |

## Naming

The minimal-level class carries the prefix `Min`; the EMOD-level class keeps the
standard name and inherits from it (`Event` is a `MinEvent`). A class gets a `Min`
version only where its two levels differ. So far that is `Event` alone.

`CandidateEvent` defines every field and requires none. `MinEvent` inherits from it and
`Event` inherits from `MinEvent`; neither adds a field, and each states only what it
tightens, in `slot_usage`. A record at any level can therefore hold everything it has. Other classes refer to an Event with `range: CandidateEvent`, so
that they can point to any held Event, whatever level it has reached.

## What an Event must have

| Requirement | `CandidateEvent` | `MinEvent` | `Event` |
| --- | --- | --- | --- |
| `title` | | required | required |
| `level_of_biological_organization`, one of the values of `BiologicalOrganizationEnum` | | required | required |
| A method of measurement: `measurement_method` (free text) or at least one entry in `assays` | | required, either one | required |
| `description` | | | required |
| At least one entry in `assays` | | | required |

A `CandidateEvent` requires nothing, but what it does hold is still checked: a level
has to be one of the listed values, and a term has to carry its ontology's prefix.

The either-or requirement is a LinkML rule on `MinEvent`: if `measurement_method` is
absent, `assays` is required.

## Where an Event takes place

An Event can name an organ, a cell type and a location inside the cell. Each is an
ontology term given as an identifier and a label, with no database id:

| Field | Ontology | Example |
| --- | --- | --- |
| `organ_term` | UBERON | `id: UBERON:0002107`, `label: liver` |
| `cell_term` | Cell Ontology (CL) | `id: CL:0000255`, `label: eukaryotic cell` |
| `subcellular_term` | Gene Ontology, cellular component | `id: GO:0005739`, `label: mitochondrion` |

The identifier is required and must carry the prefix of the field's ontology. The schema
also binds each field to its branch of the ontology (as the DisMech schema does), but
`linkml-validate` checks only the prefix; whether the identifier exists in that branch,
and whether the label matches it, is checked by `just validate-terms` (see
[Checks that go with the schema](checks.md)).

None of the three is required at either level yet.

The EMOD level is being built up in stages. Not yet part of it:

- Tying an Event's location (organ, cell or subcellular term) to its level of
  biological organization.
- Event components.

## Checking a record

```bash
uv run linkml-validate -s src/linkml_aop/schema/aop_emod_linkml.yaml -C CandidateEvent record.yaml
uv run linkml-validate -s src/linkml_aop/schema/aop_emod_linkml.yaml -C MinEvent record.yaml
uv run linkml-validate -s src/linkml_aop/schema/aop_emod_linkml.yaml -C Event record.yaml
```

A record that fails as `MinEvent` but passes as `CandidateEvent` is below the minimal
level. A record that passes as `MinEvent` but fails as `Event` is at the minimal level.
Whether a store accepts records below the minimal level is the store's decision.

Two limits to know about:

- The requirements test whether a field is present, not whether it has content. A blank
  string or an empty list counts as present. Whatever prepares a record must leave
  empty fields out.
- The Python datamodel enforces required fields but not the either-or rule. Use the
  schema validator, as above and in `tests/test_event_levels.py`, to check the rule.

## The validation marker

The `validation` field of an Event holds a `ValidationResult`, the marker a record carries:

| Field | Meaning |
| --- | --- |
| `level_reached` | `BELOW_MINIMAL`, `MINIMAL` or `EMOD`: the highest level the record met, or `BELOW_MINIMAL` when it met none |
| `unmet_requirements` | the requirements of the next level up that the record did not meet; empty when `level_reached` is `EMOD` |
| `checked_on` | the date of the check |
| `schema_version` | the release of this schema the record was checked against |

The marker is written by a validation check, not by hand. That check does not exist in
this repository yet; the schema only defines where its result goes. The marker is
separate from any quality score or maturity status.

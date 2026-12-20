# Quality and maturity

A record is described by two separate measures, on top of the
[validation marker](validation_levels.md):

| Measure | What it is | Form |
| --- | --- | --- |
| Quality | How well the record meets criteria that can be read from the record | A number |
| Maturity | How established the record is in the field | Free text |

The two differ. An AOP can be used, established and regarded as mature without
meeting quality criteria, and a carefully documented new Event can score well
while nobody has used it yet.

## Quality score

`quality_score` on an Event is a percentage from 0 to 100: the points earned over
the points available. Run it with:

```bash
just score-events path/to/events
```

The criteria are written in the schema, not in code. Each is an attribute of
`MinEvent` that carries a `quality_points` annotation, so changing what counts,
or how much, is an edit to the schema.

| Criterion | Points | Met when |
| --- | --- | --- |
| Title | 1 | The Event has a title. |
| Level of biological organization | 1 | The Event has a level. |
| Measurement method | 2 | The Event has text on how it is measured. |
| Description | 1 | The Event has a description. |
| Location | 1 | The Event has an organ, cell or subcellular term. |
| LoBO screening | 2 | The Event was screened and its level fits its description. |
| Assays | 3 | The Event has at least one linked Assay. |

A blank string or an empty list does not count. Measurement method text carries 2
points, as it does in the EMOD 3.0 web app's Event scoring.

How this relates to the validation marker: the first three criteria are the
minimal level's requirements, and the description and Assays are what the EMOD
level adds. So an Event at the EMOD level scores at least 72.7, and the remaining
points come from its location and its level screening.

### Where the existing scores go

Three completeness scores exist today. The proposal is that the quality score
replaces them for schema-shaped records, taking completeness in as one aspect.

| Existing score | Where | Proposal |
| --- | --- | --- |
| Completion score | aop_wiki_cli | Stays in the CLI for now, applied to raw AOP-Wiki data. Moving it is deferred. |
| Event integration score | aop_wiki_cli | Split between quality and maturity; see below. |
| Compliance | AOP Repo (`compliance.py`) | Replaced by the quality score once AOP Repo updates. |

The event integration score mixes aspects of both measures:

| Aspect of the integration score | Belongs to | Why |
| --- | --- | --- |
| Percent complete | Quality | Read from the record itself. |
| Has measurement method text | Quality | Already a quality criterion. |
| AOP is in the OECD programme, or endorsed | Maturity | A review status, not a property of the record. |
| Only in AOPs that are open for adoption | Maturity | Says how developed the AOPs are. |
| Number of AOPs the Event is in | Maturity | Says how widely it is used. |
| Match to a search | Neither | Relevance to one task. |

## Maturity status

`maturity_status` is a free-text field on an Event and on an AOP. Maturity rests
on factors that are hard to quantify, so it is written, not scored. It can say,
for example, how widely the record is used and what review or endorsement the
AOPs involved have had.

## LoBO screening result

LoBO stands for level of biological organization. `lobo_screening` on an Event,
of class `KeyEventLoBOScreening`, records whether the Event's level of biological
organization has been checked against its own description, and what was found.

| Field | Holds |
| --- | --- |
| `outcome` | Required. One of the four values below. |
| `screened_on` | The date of the screen. |
| `method` | How the outcome was reached, in free text. |
| `note` | What a later reader needs to understand the outcome. |

| Outcome | Meaning |
| --- | --- |
| `NOT_SCREENED` | No screen has been made. |
| `LEVEL_FITS` | The description fits the assigned level. |
| `LEVEL_DISPUTED` | The description reads as another level, or spans levels. |
| `LEVEL_UNCONFIRMED` | The Event has no description, or the screen could not tell. |

The outcome is a reader's conclusion. The
[Event level check](checks.md#event-level) is a keyword screen that helps reach
it; it does not write the outcome itself.

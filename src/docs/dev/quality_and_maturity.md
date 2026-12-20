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

`quality_score` on an Event is a percentage of at most 100: the points earned over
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
| LoBO screening | 1 | The Event was screened and its level fits its description. |
| Assays | 1 | The Event has at least one linked Assay. |
| Completion score | 1 to 3 | 1 when the completion score is at least 25, 2 at 50, 3 at 80. |
| OECD standing | 2 or 3 | 2 when one of the Event's AOPs is in the OECD programme, 3 when one is endorsed. |
| Only open for adoption | minus 4 | Taken off when every one of the Event's AOPs is open for adoption. |

A blank string or an empty list does not count. The total available is 14 points.
The penalty adds nothing to that total, so it can take the score below 0, as it
does in the event integration score.

Measurement method text, the completion score, OECD standing and the
open-for-adoption penalty carry the same points as in the event integration
score, which is where they come from. Those four are everything the integration
score counts apart from the number of AOPs, which has no upper limit and so
cannot be part of a percentage. The other criteria are the quality score's own.

[Quality score and event integration score, compared](score_comparison.md) works
through three Events under both scores, side by side.

### Properties that come from an Event's AOPs

An Event has no OECD status or license of its own; it takes them from the AOPs
it is part of. One Event record does not hold its AOPs, so these properties
cannot be worked out here. They are worked out before the record is written (by
aop_wiki_cli, when it parses the AOP-Wiki export) and carried on the record in
fields that mirror that tool's output:

| Field | Holds |
| --- | --- |
| `aop_count` | How many AOPs the Event is part of. |
| `aop_ids` | Their ids. |
| `summary_oecd_statuses` | The AOPs' OECD statuses, and whether any is in the programme or endorsed. |
| `summary_licenses` | The AOPs' licenses, and whether all or any are open for adoption or all rights reserved. |

The completion score is carried the same way: it counts fields this record does
not hold, so it is worked out by aop_wiki_cli and read here as a number.

The quality score reads the two summaries. It does not recompute them.

How this relates to the validation marker: the first three criteria are the
minimal level's requirements, and the description and Assays are what the EMOD
level adds. So an Event at the EMOD level earns at least 6 of the 14 points, and
the rest come from its location, its level screening, its completion score and
its AOPs' OECD standing.

### Where the existing scores go

Three completeness scores exist today. The proposal is that the quality score
replaces them for schema-shaped records, taking completeness in as one aspect.

| Existing score | Where | Proposal |
| --- | --- | --- |
| Completion score | aop_wiki_cli | Stays in the CLI for now, applied to raw AOP-Wiki data. Moving it is deferred. |
| Event integration score | aop_wiki_cli | Its bounded criteria are quality criteria here; see below. |
| Compliance | AOP Repo (`compliance.py`) | Replaced by the quality score once AOP Repo updates. |

How each aspect of the event integration score is treated here:

| Aspect of the integration score | Belongs to | Why |
| --- | --- | --- |
| Percent complete | Quality | A quality criterion with the same points. The completion score itself is worked out in aop_wiki_cli. |
| Has measurement method text | Quality | A quality criterion with the same points. |
| AOP is in the OECD programme, or endorsed | Quality | A quality criterion with the same points. |
| Only in AOPs that are open for adoption | Quality | A quality penalty with the same points. |
| Number of AOPs the Event is in | Neither | Says how widely the Event is used, which does not make the Event itself mature or of high quality. Carried on the record as `aop_count`. |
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
| `method` | How the outcome was reached: `AUTOMATED_SCREEN` or `MANUAL_REVIEW`. |
| `note` | What a later reader needs to understand the outcome. |

| Outcome | Meaning |
| --- | --- |
| `NOT_SCREENED` | No screen has been made. |
| `LEVEL_FITS` | The description fits the assigned level. |
| `LEVEL_DISPUTED` | The description reads as another level, or spans levels. |
| `LEVEL_UNCONFIRMED` | The Event has no description, or the screen could not tell. |

The outcome can come from two places, and `method` says which:

- **`AUTOMATED_SCREEN`: the keyword screen alone.** `linkml_aop.checks.event_level.screen_level(event)`
  turns the Event level check's findings into an outcome: disputed when the check
  flags the description against the level, unconfirmed when it could not judge (no
  description, no cue words, or no valid level), and fits otherwise. aop_wiki_cli
  writes this onto every Event it converts.
- **`MANUAL_REVIEW`: a person.** Someone who has read the description can replace
  the screen's outcome with their own conclusion.

`LEVEL_FITS` from the automated screen means the screen found nothing against the
level, not that a person confirmed it. Either way it earns the quality point.

The keyword screen is the [Event level check](checks.md#event-level).

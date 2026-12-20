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

# Quality score and event integration score, compared

Two scores exist for a Key Event. This page shows, with worked examples, where
they agree and where they differ.

- The **event integration score** is calculated by aop_wiki_cli on the data it
  parses from the AOP-Wiki export (its JSON). It is the score shown in AOP-Wiki
  EMOD 3.0. The version compared here is aop_wiki_cli `main` as of 2026-12-20
  (commit `59ddd8e`).
- The **quality score** is calculated here, on the Event once it is converted to
  this schema's shape (its YAML). Its criteria are written in the schema; see
  [Quality and maturity](quality_and_maturity.md).

This repository is where the scoring is refined from here on. The integration
score in aop_wiki_cli is the starting point it is measured against.

## What each score counts

| | Integration score | Quality score |
| --- | --- | --- |
| Percent complete: 1 point at 25%, 2 at 50%, 3 at 80% | yes | yes, same points |
| OECD standing: 2 in the programme, 3 endorsed | yes | yes, same points |
| Method text: 2 points | yes | yes, same points |
| Only open for adoption: minus 4 | yes | yes, same points |
| Number of AOPs using the Event: 1 point each, no upper limit | yes | no |
| Title, level, description, location: 1 point each | no | yes |
| LoBO screening: 1 point when the level fits the description | no | yes |
| Linked Assays: 1 point | no | yes |
| Points available, apart from the AOP count | 8 | 14 |

The first four rows are shared. For those four, the two scores give every Event
the same points: this was checked for all 1,611 Key Events of the AOP-Wiki export
of 2026-12-20. Everything that differs comes from the rows below them.

The properties behind the shared rows (percent complete, OECD standing, open for
adoption) are worked out by aop_wiki_cli and carried on the record. They are read
here, not recomputed.

## Worked examples

All three are from the AOP-Wiki export of 2026-12-20.

### Event 3: a well-developed Event

*Reduction, 17beta-estradiol synthesis by ovarian granulosa cells*

| | Integration score | Quality score |
| --- | --- | --- |
| AOPs using the Event (9) | +9 | not counted |
| Percent complete (100%) | +3 | +3 |
| OECD-endorsed AOP | +3 | +3 |
| Method text | +2 | +2 |
| Only open for adoption (no) | 0 | 0 |
| Title, level, description, location | not counted | +4 |
| LoBO screening (level fits) | not counted | +1 |
| Assays (none linked) | not counted | 0 |
| **Total** | **17** | **13 of 14** |
| **As a percentage** | **100** (8 of 8, without the AOP count) | **92.9** |

The Event has everything the integration score asks for. The keyword screen finds
nothing against its Cellular level, so it earns the screening point. The one
point it lacks is for a linked Assay, which no Event in the export has yet.

### Event 9: points and penalty cancel

*Activation, 5HT2c*

| | Integration score | Quality score |
| --- | --- | --- |
| AOPs using the Event (1) | +1 | not counted |
| Percent complete (41.7%) | +1 | +1 |
| OECD status (none) | 0 | 0 |
| Method text (none) | 0 | 0 |
| Only open for adoption (yes) | −4 | −4 |
| Title, level, location | not counted | +3 |
| Description (none) | not counted | 0 |
| LoBO screening (unconfirmed: no description to screen) | not counted | 0 |
| Assays (none linked) | not counted | 0 |
| **Total** | **−2** | **0 of 14** |
| **As a percentage** | **−37.5** (−3 of 8, without the AOP count) | **0** |

Both scores apply the same penalty. The quality score also gives a point each for
the title, the level and the location term, which brings it back to exactly 0.

### Event 337: both scores below 0

*N/A, Impairment of reproductive capacity*

| | Integration score | Quality score |
| --- | --- | --- |
| AOPs using the Event (1) | +1 | not counted |
| Percent complete (36.4%) | +1 | +1 |
| OECD status (none) | 0 | 0 |
| Method text (none) | 0 | 0 |
| Only open for adoption (yes) | −4 | −4 |
| Title, level | not counted | +2 |
| Location, description (none) | not counted | 0 |
| LoBO screening (unconfirmed: no description to screen) | not counted | 0 |
| Assays (none linked) | not counted | 0 |
| **Total** | **−2** | **−1 of 14** |
| **As a percentage** | **−37.5** (−3 of 8, without the AOP count) | **−7.1** |

The same as Event 9 but with no location term, so the quality score's own points
do not cover the penalty.

## Across the whole export

Over the 1,611 Key Events of the 2026-12-20 export, comparing the quality score
with the integration score as a percentage (without the AOP count):

| | Integration score | Quality score |
| --- | --- | --- |
| Mean | 35.7 | 42.9 |
| Highest | 100 | 92.9 |
| Events below 0 | 126 | 103 |

The correlation between the two is 0.98. 138 Events are 25 or more percentage
points apart.

The LoBO screening behind these figures is the keyword screen alone, written by
aop_wiki_cli when it converts each Event: the level fits for 551 Events, is
disputed for 75, and is unconfirmed for 985, nearly all because the Event has no
description.

## Running the comparison

The comparison is a command in aop_wiki_cli, which holds both sides: the JSON
with the integration score, and the conversion that writes the YAML with the
quality score.

```bash
aop-wiki-cli convert-prod-key-event-to-emod-yml
aop-wiki-cli compare-event-scores
```

It writes one row per Key Event with both scores and the difference, widest gap
first.

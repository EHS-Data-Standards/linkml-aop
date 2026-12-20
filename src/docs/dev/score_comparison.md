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
| LoBO screening, linked Assays: 1 point each | no | yes |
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
| LoBO screening, Assays (neither) | not counted | 0 of 2 |
| **Total** | **17** | **12 of 14** |
| **As a percentage** | **100** (8 of 8, without the AOP count) | **85.7** |

The Event has everything the integration score asks for. The quality score is
lower because it also asks for a level screening and a linked Assay, which no
Event in the export has yet.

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
| Description, LoBO screening, Assays (none) | not counted | 0 of 3 |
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
| Location, description, LoBO screening, Assays (none) | not counted | 0 of 4 |
| **Total** | **−2** | **−1 of 14** |
| **As a percentage** | **−37.5** (−3 of 8, without the AOP count) | **−7.1** |

The same as Event 9 but with no location term, so the quality score's own points
do not cover the penalty.

## Across the whole export

Over the 1,611 Key Events of the 2026-12-20 export, comparing the quality score
with the integration score as a percentage (without the AOP count):

| | Integration score | Quality score |
| --- | --- | --- |
| Mean | 35.7 | 40.5 |
| Highest | 100 | 85.7 |
| Events below 0 | 126 | 103 |

The correlation between the two is 0.99. 124 Events are 25 or more percentage
points apart.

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

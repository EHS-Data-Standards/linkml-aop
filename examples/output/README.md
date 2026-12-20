## Aop-003
### Input
```yaml
authors: Anna Bal-Price, European Commission, Joint Research Centre (JRC), Ispra,
  Italy; Marcel Leist, University of Konstanz, Konstanz, Germany
id: 3
short_name: Mitochondrial dysfunction and Neurotoxicity
title: Inhibition of the mitochondrial complex I of nigro-striatal neurons leads to
  parkinsonian motor deficits

```
## MinEvent-1909
### Input
```yaml
description: Mucus is cleared more slowly from the trachea and the small airways.
id: 1909
level_of_biological_organization: Individual
lobo_screening:
  method: Read by a curator, starting from the Event level check's report.
  note: The description is about the airways, which reads as the Organ level.
  outcome: LEVEL_DISPUTED
  screened_on: '2026-12-20'
maturity_status: Used in two AOPs, neither of them endorsed.
measurement_method: Clearance is followed by imaging an inhaled radiolabelled tracer
  over time.
title: Decrease, Mucociliary clearance

```
## Event-887
### Input
```yaml
assays:
- 1
cell_term:
  id: CL:0000255
  label: eukaryotic cell
description: A decrease in the NADH:ubiquinone oxidoreductase activity of complex
  I of the mitochondrial electron transport chain, measured in mitochondria.
id: 887
level_of_biological_organization: Molecular
measurement_method: Complex I activity is measured spectrophotometrically as the rotenone-sensitive
  oxidation of NADH in isolated mitochondria or submitochondrial particles.
quality_score: 50.0
short_name: Inhibition, complex I
subcellular_term:
  id: GO:0005739
  label: mitochondrion
title: Inhibition, mitochondrial complex I
validation:
  checked_on: '2026-12-20'
  level_reached: EMOD
  schema_version: v0.2.0

```
## Aop-587
### Input
```yaml
events:
- event_id: 1542
  type: MolecularInitiatingEvent
- event_id: 177
  type: KeyEvent
- event_id: 890
  type: KeyEvent
- event_id: 896
  type: AdverseOutcome
id: 587
ke_relationships:
- directness_id:
    term: adjacent
  relationship_id: 3637
- directness_id:
    term: adjacent
  relationship_id: 908
- directness_id:
    term: adjacent
  relationship_id: 910
short_name: Mitochondrial dysfunction and Neurotoxicity (cIII)
title: Inhibition of the mitochondrial complex III of nigro-striatal neurons leads
  to parkinsonian motor deficits

```
## MinEvent-887
### Input
```yaml
id: 887
level_of_biological_organization: Molecular
measurement_method: Complex I activity is measured spectrophotometrically as the rotenone-sensitive
  oxidation of NADH in isolated mitochondria or submitochondrial particles.
short_name: Inhibition, complex I
title: Inhibition, mitochondrial complex I

```
## MinEvent-177
### Input
```yaml
assays:
- 1
id: 177
level_of_biological_organization: Cellular
title: Increase, Mitochondrial dysfunction

```
## KeRelationship-933
### Input
```yaml
downstream_event_id: 887
id: 933
upstream_event_id: 888

```
## MinEvent-459
### Input
```yaml
aop_count: 2
aop_ids:
- 34
- 58
id: 459
level_of_biological_organization: Tissue
measurement_method: Fat accumulation in liver tissue is scored on stained histological
  sections.
organ_term:
  id: UBERON:0002107
  label: liver
summary_licenses:
  any_all_rights_reserved: false
  any_open_for_adoption: true
  licenses:
  - BY-SA
  - Open for adoption
  only_all_rights_reserved: false
  only_open_for_adoption: false
summary_oecd_statuses:
  any_oecd_endorsed: true
  in_oecd_aop_program: true
  statuses:
  - WPHA/WNT Endorsed
title: Increase, Liver steatosis

```
## Aop-003
### Input
```yaml
id: three
title: Inhibition of the mitochondrial complex I of nigro-striatal neurons leads to
  parkinsonian motor deficits

```
## MinEvent-1909
### Input
```yaml
id: 1909
level_of_biological_organization: Individual
lobo_screening:
  outcome: WRONG_LEVEL
measurement_method: Clearance is followed by imaging an inhaled radiolabelled tracer
  over time.
title: Decrease, Mucociliary clearance

```
## Event-887
### Input
```yaml
id: 887
level_of_biological_organization: Molecular
measurement_method: Complex I activity is measured spectrophotometrically.
title: Inhibition, mitochondrial complex I

```
## Aop-587
### Input
```yaml
events:
- event_id: 1542
  type: MIE
id: 587

```
## MinEvent-887
### Input
```yaml
id: 887
measurement_method: Complex I activity is measured spectrophotometrically.
title: Inhibition, mitochondrial complex I

```

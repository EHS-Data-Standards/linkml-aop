# Definition rationale

Background, sources, and reasoning for the class and attribute definitions in
[`aop_definitions_and_enums.py`](../../../archive/emod_3_0_curation_pipeline/curation_helpers/aop_definitions_and_enums.py).
Up to v0.1.0 the Python file held the text that went into the schema; it is now archived,
and the definitions are edited in the schema itself. This file records why that text says
what it says.

A general aim of the schema is to give structure to what the AOP-Wiki holds as free text.
Where EMOD adds a typed attribute or an enum for something the AOP-Wiki records in prose,
that aim is the reason, and the sections below do not repeat it.

## Aop, KeRelationship, and Stressor

These descriptions came with the `join-classes` work. Aop and KeRelationship are quoted;
Stressor was written for EMOD. Checked against the
[AOP Developers' Handbook 2.8](https://aopwiki.org/handbooks/6) (released 2026-03-12) on
2026-09-21:

- **Aop:** verbatim from the handbook's introduction to AOPs, three sentences. The first
  sentence had been paraphrased ("starting with initial interaction(s) between a stressor
  and a biomolecule"); it now matches the handbook ("commencing with initial
  interaction(s) of a stressor with a biomolecule").
- **KeRelationship:** verbatim from the handbook's Table 1 definition of a Key Event
  Relationship.
- **Stressor:** written for EMOD, not quoted. The handbook has no formal stressor
  definition; its nearest statement is about prototypical stressors: "stressors for which
  responses at multiple KEs in addition to the MIE have been well documented."

## Event

**Definition** (`CLASS_DESCRIPTIONS["events"]`, revised 2026-09-21):

> An Event is a measurable biological change at a defined level of biological
> organization, described in the abstract so that it can be measured and supported by
> evidence. An Event may be described in the AOP-Wiki before it is used anywhere, and
> becomes a Key Event when it is incorporated into an Adverse Outcome Pathway. The AOP-Wiki
> defines a Key Event as "a change in biological or physiological state that is both
> measurable and essential to the progression of a defined biological perturbation leading
> to a specific adverse outcome." Within a pathway, the Key Events at the starting and ending positions are Molecular Initiating
> Events and Adverse Outcomes, and those between them are intermediate Key Events. These
> positions are recorded per pathway and rest on the mechanistic evidence available to the
> authors of that pathway, so one Event may serve as a Molecular Initiating Event in one
> Adverse Outcome Pathway and as an intermediate Key Event in another.
>
> Whether an Event's change can be measured experimentally depends on factors such as the
> level of biological organization and the species. Molecular and cellular changes can be
> tested and measured in model organisms in a laboratory context. Changes up to the
> population level can be observed in model organisms in a lab and in ecological indicator
> species. Changes at the individual or population level in humans are observed through
> epidemiological and clinical studies rather than tested.
>
> An Event is a type of change rather than a particular occurrence of one, and is
> therefore not an exposure event in an open system: the exposure of a population to a
> pollutant in air or water is not an Event. Such real-world exposures can rarely be
> observed at the molecular level, so the Molecular Initiating Event that follows one is
> not usually observable at the time of the exposure event. Describing Events in the
> abstract keeps supporting evidence separate from what is inferred.

**Rationale:**

- *The class is Event, not Key Event.* An Event can be described in the AOP-Wiki before it
  is used in any pathway, so defining the class as a Key Event would be false for every
  such record. The definition names when the transition happens instead: incorporation
  into an AOP.
- *Event > Key Event > MIE and AO is a real hierarchy, but not an inheritance one.* Each
  level is conferred by a relationship rather than by the Event itself:

  | Level | What confers it | Where it is recorded |
  |---|---|---|
  | Event | nothing - this is the class | `events` |
  | Key Event | membership in an AOP | an `aop_events` row exists |
  | MIE / intermediate KE / AO | position within that AOP | `aop_events.type` |

  `aop_events.type` takes `MolecularInitiatingEvent`, `KeyEvent`, or `AdverseOutcome`
  (see `EVENT_GROUP_BY_DB_TYPE` in the web app's `EventsTableForAopPage.tsx`;
  `main.py` defaults the column to `KeyEvent`). Because the value sits on the membership
  row, the same Event can be a Molecular Initiating Event in one AOP and an intermediate
  Key Event in another. LinkML `is_a` subclasses would fix the role to the Event
  permanently and could not express that, so the schema keeps one `Event` class and the
  definition states where each distinction lives. Nothing is lost: the hierarchy remains
  queryable through `aop_events`.
- *The AOP-Wiki's Key Event definition is quoted, not replaced.* It was the class
  description in the `join-classes` work, and it adds a criterion the rest of the
  definition does not state: a Key Event is *essential to the progression* toward an
  adverse outcome. It is quoted and attributed at the point where an Event becomes a Key
  Event, since that is what it defines.
- *Type, not occurrence.* A Key Event is an abstract, generalized description of a kind of
  biological change, not an individual happening. Without this, consumers of the schema
  can read `Event` in the everyday sense and conflate it with an exposure event occurring
  in an open system.
- *Exposure events are excluded explicitly.* Population-level exposure to a pollutant in
  air or water is the case most likely to be mistaken for an `Event`, so it is named
  outright rather than left to inference. Exposure is modelled elsewhere: `Stressor`, and
  `ExperimentSetup.causal_agent` for the controlled case.
- *Why the abstraction matters.* A Molecular Initiating Event triggered by a real-world
  exposure usually cannot be observed at the time of exposure. Describing Events in the
  abstract is what makes them measurable, and keeps evidence-supported claims distinct
  from inferred ones. The definition states this reason rather than only asserting the
  rule.
- *Measurable, but not necessarily in a laboratory.* An earlier draft said an Event is
  described so that it "can be tested in a laboratory", which is wrong at the upper levels
  of `BiologicalOrganizationEnum`. Lab testability is not a property of the level alone: a
  population-level change is measurable in the laboratory for a model organism or an
  ecological indicator species, and not for humans, where the same level is reached
  through epidemiological and clinical observation. The definition therefore names the
  level *and* the species as the factors, and keeps observational evidence inside the
  definition rather than treating it as an exception.
- *Three paragraphs.* Identity and hierarchy, then measurability, then what an Event is
  not. The definition is too long to read as one block. `description_lines` writes these
  as a folded block scalar with two blank lines between paragraphs, which YAML folds into
  the single blank line that keeps the paragraph break in the parsed value.

## EventComponent

**Definition** (`CLASS_DESCRIPTIONS["sub_events"]`, adopted 2026-10-31):

> One component of an Event: a combination of a biological action with a biological
> object, a biological process, or both, describing the change the Event records. An
> Event may have several. The id is required, so that one combination can be shared by
> the Events that use it. The AOP-Wiki XML export does not carry the database's ids, so a
> record written outside the EMOD database has to assign its own. EnviroMech does this
> with one record per combination, under data/event_components/, and an id such as
> enviromech:ec-0001 whose number is the component's id.

**Rationale:** `EventComponent` keeps a required `id`, unlike the term lookup classes in
`OPTIONAL_ID_TABLES` (PR #10), because an id names one combination of action, object
and process that several Events can share. The AOP-Wiki XML export, which is what records
written outside the database are usually built from, gives the terms but not the row id.
The definition says how to get one rather than leaving each project to invent a scheme.
[EnviroMech](https://github.com/monarch-initiative/enviromech) is the first project to
need it. Its rule, adopted 2026-10-31
([monarch-initiative/enviromech#18](https://github.com/monarch-initiative/enviromech/pull/18)):

- each combination has one record under
  [`data/event_components/`](https://github.com/monarch-initiative/enviromech/tree/main/data/event_components),
  with an EnviroMech id such as `enviromech:ec-0001`;
- the component's `id` is the number in that id (`enviromech:ec-0001` has `id: 1`);
- an Event that uses a combination already recorded reuses its id;
- a Key Event record still writes the component out in full, with that id.

The numbers are EnviroMech's own and may coincide with EMOD database row ids. The rule
is described in EnviroMech's
[`CLAUDE.md`](https://github.com/monarch-initiative/enviromech/blob/main/CLAUDE.md), under
"Ids", and checked by its `scripts/check_ids.py`.

## Assay

**Definition** (`CLASS_DESCRIPTIONS["assays"]`, adopted 2026-09-20):

> A defined experimental method for measuring a biological change, structured so that its
> elements - the biological object measured, the process it takes part in, the detection
> technology, and the taxa and biological target families it applies to - can be matched
> against the Key Events the assay can inform. Assays are how New Approach Methodologies
> (NAMs) connect to Adverse Outcome Pathways, and an assay may be specified by one or more
> test guidelines. Some assays have an inherent directionality, meaning they are designed
> to detect change in a specific direction, such as an agonist or an antagonist effect on
> a specific molecular target.

**Rationale:**

- *"Structured so that its elements … can be matched."* The EMOD 3.0 feature list describes
  the Assay class as one that "structures method elements for more computable integration
  between AOPs & NAMs". The elements named in the definition are the class's own
  attributes: `objects`, `processes`, `detection_technology`, `taxon_terms`, and
  `bio_target_families`. Naming them ties the definition to what the class actually holds.
- *"Key Events the assay can inform."* An assay measures a biological change that bears on
  a Key Event; it does not measure the Key Event itself, which is an abstraction (see the
  Event rationale above).
- *"One or more test guidelines."* The mouse local lymph node assay is covered by OECD TG
  429, 442A, and 442B, so the relationship is many-to-many in both directions.
- *Directionality.* Some assays detect change in one direction only, so a negative result
  means "no change in that direction" rather than "no effect". An agonist assay and an
  antagonist assay against the same target are different assays, and matching an assay to
  a Key Event has to respect that. The direction itself is carried by
  `Assay.biological_action_id`, whose enum includes `increased` and `decreased`; the
  definition says why that attribute matters rather than restating its values.

## HarmonizedEvent

**Definition** (`CLASS_DESCRIPTIONS["harmonized_events"]`, adopted 2026-09-21):

> A record that tracks the provenance of a harmonized Key Event back to the Key Event held
> in the AOP-Wiki that it was derived from. Each record pairs one source Event
> (source_event_id, with its label and identifier as found in the source) with the
> harmonized Event it maps to (harmonized_event_id), and carries the mapping status and the
> raw mapping value from the harmonization process. A harmonized Key Event is a
> consolidation of one or more conceptually similar or redundant AOP-Wiki Key Events; these
> records are what make that consolidation auditable.

**Rationale:**

- *Provenance is the point.* The class is a mapping table between a harmonized Event and
  its source Event, not a kind of Event. The definition says so first, so it is not read
  as a subclass of `Event`.
- *The attributes are named* (`source_event_id`, `harmonized_event_id`, mapping status,
  raw mapping value) because they are exactly the fields that carry the provenance.
- *"Conceptually similar or redundant"* follows the EMOD 3.0 feature description, which
  presents harmonized Events and candidate merger groups as the response to conceptually
  similar and redundant Key Events in the seizure and lung-fibrosis use cases.

## KeyEventTypeEnum (the role of an Event in an AOP)

**Values:** `MolecularInitiatingEvent`, `KeyEvent`, `AdverseOutcome`, exactly as the EMOD
database stores them in `aop_events.type` (`aopwiki_emod_web_app/app/pydantic_models.py`
lists the same three). The column was a free string; the enum makes the three values the
only ones a record may use.

**Definitions** (`key_event_type_enum_list`): drawn from the Aop description, which is
quoted from the AOP Developers' Handbook. The MolecularInitiatingEvent definition repeats
its wording ("initial interaction(s) of a stressor with a biomolecule within an organism
that causes a perturbation in its biology"), as does the AdverseOutcome definition
("relevant to risk assessment or regulatory decision-making"). KeyEvent is written for
EMOD from the same description's "measurable biological changes". The handbook's own
definitions of MIE, KE and AO have not yet been checked against these.

**Rationale:** the type belongs to the AOP's link to an Event, not to the Event, because
one Event can be the Molecular Initiating Event of one AOP and an intermediate Key Event
of another. The definitions therefore say "of the AOP".

## LevelOfBiologicalOrganization

*Since v0.3.0 this class no longer exists. An Event's `level_of_biological_organization`
is a plain value of `BiologicalOrganizationEnum`, and the definition below is that enum's
description.*

**Definition** (`CLASS_DESCRIPTIONS["biological_organizations"]`, adopted 2026-09-22):

> The scale of biological organisation at which a Key Event occurs, from molecular to
> population level. The AOP-Wiki records it as one structured term selected from a fixed
> list; the permitted values and their definitions are BiologicalOrganizationEnum. A Key
> Event is defined within a single level, and only a Key Event Relationship transitions
> from one level to another. The level selected also determines which structured terms
> are available for describing the Key Event's components. The AOP Developers' Handbook
> recommends that an AOP include at least one Key Event at each major level: molecular,
> cellular, tissue, organ, and individual.

**Rationale:** the first sentence frames the class as a scale, matching the enum value
definitions below. Everything after it is from the AOP Developers' Handbook 2.8: Section 2
("Level of Biological Organisation": structured terms from a drop-down; a KE defined within
one level; only KERs transition; the level determines the component terms available) and
the AOP-development guidance on including a KE at each major level. The pointer to the
enum is there so a reader of the class finds the six level definitions.

## BiologicalOrganizationEnum (levels of biological organization)

**Definitions** (`biological_organization_enum_list`, adopted 2026-09-22): one per value,
Molecular, Cellular, Tissue, Organ, Individual, Population. Written for EMOD; the AOP
Developers' Handbook does not define the levels.

**Rationale:**

- *A level is a scale, not a change.* The Key Event is the change; the level is the scale
  at which it happens. Each definition therefore names the kind of biological entity that
  is the unit at that level, then says what a Key Event at that level occurs in. An
  earlier draft defined each level as "a change in ..." and was corrected.
- *What the handbook does say* (v2.8, Section 2): a Key Event "should be defined within a
  particular level of biological organisation", only Key Event Relationships transition
  between levels, and an AOP should include a Key Event "at each major level of
  biological organisation (molecular, cellular, tissue, organ, individual)". That list
  stops at individual; Population is in the EMOD enum but is not among the handbook's
  major levels.
- *Source for the examples and boundaries: the AOP-Wiki itself.* In the XML export dated
  2026-09-15, Key Events per level are Cellular 542, Molecular 449, Tissue 222, Organ
  196, Individual 157, Population 36, and 2,542 with no level. The titles at each level
  supplied the examples and showed where the practical boundaries fall. The vocabulary
  in each definition was checked against those titles; working keyword lists used along
  the way were suggestions, not sources, and are not cited.
- *Level is where a change happens, not where it is measured* (the CLI's own framing).
  A draft of the Tissue definition said AOP-Wiki practice files serum and plasma
  concentrations at Tissue. Checked against the 2026-09-15 snapshot, the seven Key
  Events titled "in serum/plasma/blood" are spread over Molecular (2), Cellular (1),
  Tissue (2) and Organ (2); "Thyroxine (T4) in serum, Decreased" (KE 281) is Tissue while
  "Increased, Thyroxine (T4) in serum" (KE 1828) is Organ. That is inconsistent
  assignment, not practice, so the sentence was removed.
- *Population is scoped explicitly* because it is rarely used and a third of its Key
  Events concern bee colonies. The definition names the demographic scope and quotes the
  handbook's note that a wildlife Adverse Outcome "will most often be an outcome of
  demographic significance".

## TaxonTerm, SexTerm, and LifeStageTerm

**Definitions** (`CLASS_DESCRIPTIONS["taxon_terms"]`, `["sex_terms"]`,
`["life_stage_terms"]`, adopted 2026-09-22). Each defines the term as a descriptor of
biological context: what it states (the organisms, sex, or life stage an observation,
method, or claim applies to), the vocabulary it draws from, where in EMOD it can be
attached, and how an applicability statement may come about.

**Rationale:**

- *Defined as a descriptor, not as a property of a Key Event.* An earlier draft opened
  each definition with "named in the taxonomic applicability of an AOP, Key Event, or Key
  Event Relationship" and carried the handbook's applicability rules (empirical versus
  biologically plausible domain; an AOP takes the most restrictive of its parts). That
  flattened a distinction the handbook makes, since a term is chosen for a KE, carried to
  a KER by the same process, and derived for the AOP, and it over-emphasized those
  entities. In the schema each term is referenced equally by `EmpiricalEvidence`, by the three
  applicability join tables, and for taxa by `Assay`, so the definition names those
  attachment points as a list ("can be attached to ...") and no more. The handbook's
  applicability rules belong to the AOP and KER definitions, if anywhere.
- *EMOD's evidence link.* A line of `EmpiricalEvidence` carries its own taxon, sex, and life-stage
  terms, so an entity's applicability can be derived from cited Observations. EMOD is
  meant to address limitations of the handbook's model here, and the final sentence
  records that traceability.
- *Both development strategies are respected.* Some AOP development approaches assert
  taxa, sex, and life stage before citation; others require derivation from cited
  sources. The sentence therefore says an applicability statement "may be asserted
  during AOP development, or derived from ... cited evidence", and the traceability
  clause applies only "where evidence is cited". A draft that said applicability "is
  expected to be derived" from evidence was relaxed for this reason.
- *Vocabulary.* The sex list is the handbook's closed list ("male, female, mixed,
  asexual, third gender, hermaphrodite, or unspecific"), which matches `SexTermEnum`. The
  taxon detail (scientific or common name; genus, family, order, or class; NCBI Taxonomy
  ID) matches the `TaxonTerm` attributes. The existing `LifeStageTermEnum` mixes kinds
  of value (age bands, named stages, and entries such as "Human" and "Development", plus
  both "Foetal" and "Fetal"); the definition describes what a life-stage term is for and
  leaves tidying the list as a separate job.
- *"Observation" is capitalized* where it names the EMOD data class.

## SexTermEnum

**Definitions** (`sex_terms_enum_list`, adopted 2026-09-22): one per value. The AOP
Developers' Handbook lists the values twice ("male, female, mixed, asexual, hermaphrodite,
or unspecific"; "Male, female, mixed, asexual, third gender, hermaphrodite, or unspecific")
but defines none of them. Its only semantic guidance is the example that a KE measured in
ovarian tissue "would be restricted to females" and the KE-title rule "If the function is
equivalent in both sexes, do not restrict the context by sex."

**Rationale:**

- *Terms combine.* The handbook says authors "must select from one of the following", but
  the AOP-Wiki export of 2026-09-15 shows entities carrying several terms: Female + Male
  on 190 entities, and further combinations beyond that. The EMOD join tables are
  many-to-many, so the schema allows it too. A draft that defined Male and Female as
  "male organisms only" was therefore wrong; each term states one sex the entity applies
  to, and the definitions say terms may be combined.
- *Mixed versus Male + Female.* Mixed alone (227) and Female + Male (190) are used at
  similar rates for what appears to be the same meaning. The Mixed definition records the
  overlap as AOP-Wiki practice rather than resolving it; which form is preferred is an
  editorial question for the AOP-Wiki.
- *Unspecific* is the most used value (669 mentions) and the easiest to misread, so its
  definition says what it is not: it does not mean both sexes are covered.
- *Asexual and Third Gender* do not occur in the export. They are defined for what the
  words mean; nothing is removed from the list.

## LifeStageTermEnum

- *"Human" removed* (2026-09-22). It is a taxon, not a life stage. It was in the AOP-Wiki's
  life-stage list, but no AOP, Key Event, or Key Event Relationship in the export of
  2026-09-15 uses it as a life stage, so removing it invalidates no data.

**Definitions** (`life_stage_terms_enum_list`, adopted 2026-09-23): one per value, 31 in
all. The AOP Developers' Handbook says life stage is "described ... by selecting from
structured ontology terms" and that the terms "may still require further
description/development", but defines none of them. The list is four kinds of term, and
each definition follows its kind:

- *Named developmental stages* (Embryo, Fetal, Juvenile, Adult, Larvae, Perinatal, Old
  Age, ...) are defined by their boundaries, e.g. Embryo "from fertilisation to the end of
  major organogenesis", Juvenile "after birth or hatching and before sexual maturity".
- *Human age bands* (Birth to < 1 month through 16 to < 21 years) are each "from X up to
  but not including Y", matching the half-open form of the labels; they are the standard
  pediatric age groupings.
- *Reproductive states of the parent* (Pregnancy, Lactating Mother) say they apply to the
  parent, not the offspring, and Nursing Child says the reverse, because the labels alone
  leave that open.
- *Multi-stage windows* (During brain development; During development and at adulthood;
  During brain development, adulthood and aging) are described as the union of the stages
  they name. They come from neurotoxicity AOPs and are kept as used.
- *Broad or unspecified* (All life stages; Development; Not Otherwise Specified) are
  defined by what they leave open.

Unused values are kept (Lactating Mother, 2 to < 3 years, 11 to < 16 years, 16 to < 21
years have no uses in the 2026-09-15 export): they are valid stages that happen not to be
used yet, as with Asexual and Third Gender in `SexTermEnum`.

- *Duplicate spellings removed* (2026-09-22): "Foetal" (use "Fetal"), "Adults" (use
  "Adult"), "Larval development" (use "Larvae"). Each pair named one stage twice. The
  schema keeps one spelling per stage; AOP-Wiki data carrying the other spelling (in the
  2026-09-15 export: Foetal 41, Adults 62, Larval development 2) is a conformance
  question for a validator applied separately, not something the schema should persist.

## EmpiricalEvidence, concordance, and ConcordanceEnum

The AOP Developers' Handbook asks authors to assess the empirical support for a Key Event
Relationship against three expected patterns: dose, temporal, and incidence concordance.

- *The class name.* The EMOD database table is `evidences`; the schema renames the class
  to `EmpiricalEvidence`. The handbook uses "evidence" broadly: its section "Evidence
  Supporting this KER" covers biological plausibility, empirical evidence, and
  uncertainties. The class holds only the second of these, paired observations from a
  study, so it takes the handbook's narrower term. "Evidence" names the records and
  "support" the assessment drawn from them, hence `EmpiricalEvidence` beside
  `KeRelationship.empirical_support` and the `EmpiricalSupport` subset.
- *Where it is recorded.* EMOD records concordance for Key Event Relationships on
  the `EmpiricalEvidence` class. A line of `EmpiricalEvidence` supports a KER by pairing an upstream and a
  downstream `Observation`. `KeRelationship.empirical_support` stays as a narrative summary.
- *Three attributes, not one list.* One line of evidence can show more than one pattern;
  the handbook's Table 3 cites a single row for both temporal and dose concordance. Each
  pattern therefore has its own attribute.
- *Why "discordant" is a value.* The handbook asks authors to identify deviations from the
  expected patterns, and notes they "may be due to factors such as experimental design,
  the relative sensitivity of methods for measuring KEs, and other factors". Recording a
  deviation is as useful as recording support, and the description of `discordant`
  carries that caution.
- *A curator's judgement.* `Observation` holds no dose, time point, or incidence values,
  so the concordance values cannot be computed from the data; they record the curator's
  reading of the study. Quantitative detail for an `Observation` is deferred until it can
  be modelled on an ontology: ECTO (the Environmental Conditions, Treatments and
  Exposures Ontology) is the intended template for describing the exposure.
- *Concordance is not the response-response relationship.* The two are easy to blur
  because they usually draw on the same studies. The difference is the axis. Concordance
  places each Key Event in the KER against the stressor: its dose, the time-course of
  exposure, or the incidence in the exposed population. A response-response relationship takes the
  stressor out and expresses the downstream Key Event as a function of the upstream one.
  Concordance answers whether the relationship holds; the response-response relationship
  answers how much. The schema keeps them on different classes for this reason
  (concordance on `EmpiricalEvidence`; `response_relationship` and `time_scale` on
  `KeRelationship`), and each description names its counterpart: `dose_concordance`
  points to `response_relationship`, and `temporal_concordance` to `time_scale`. The
  `EmpiricalEvidence` class description states the distinction.
- *Other evidence.* The handbook's optional "Other Evidence" subsection has no attribute:
  it is a line of `EmpiricalEvidence` on which none of the three patterns is assessed.
- These attributes have no column in the EMOD database. They are added through
  `ADDED_ATTRIBUTES` in `sql_to_linkml_helpers.py`.

**Source:** AOP Developers' Handbook, "Evidence Supporting this KER", subsection
"Empirical Evidence".

## BiologicalActionEnum and EventComponentBiologicalActionEnum

- *Source of the terms.* The AOP-Wiki's action terms are derived from PATO, the
  Phenotype and Trait Ontology. The table "List of action terms derived from PATO" in
  [doi:10.1089/aivt.2017.0017](https://doi.org/10.1089/aivt.2017.0017) gives, for each
  action, the PATO terms it stands for: one for some (e.g. `delayed`), several for
  others (`decreased` groups nine, from "decreased amount" to "decreased speed").
- *Descriptions.* Neither that source nor the AOP Developers' Handbook defines the
  actions. The descriptions were written for EMOD from the labels of the PATO terms each
  action groups. They are not PATO's own definitions.
- *Meaning and mappings.* A PATO term with the same label as the action is the action's
  `meaning` (`abnormal`, `pathological`, `occurrence`, `disrupted`, `arrested`, `delayed`,
  `premature`, `decreased`, `increased`). The other PATO terms are `related_mappings`: the source says
  the actions are "derived from" these terms without stating the relation, so the weaker
  predicate was chosen. A permissible value can have only one `meaning`, so the actions
  that group several differently-labelled terms and have no PATO term of their own
  (`morphological change`, `functional change`) have mappings only.
- *Checked against PATO.* The 30 identifiers in the source table were compared with the
  PATO release of 2026-10-01. All exist and carry the labels the table gives. Three
  entries depart from the table as a result:
  - `decreased`: the table's PATO:0002301 "decreased quality" is obsolete. PATO replaces
    it with PATO:0102004 "decreased", which is now the action's `meaning`.
  - `abnormal`: the table's PATO:0000069 "deviation(from_normal)" is obsolete. PATO
    replaces it with PATO:0000460 "abnormal", which the action already had, so the
    obsolete term is dropped.
  - `premature`: the table gives only PATO:0001028 "acceleration", which PATO defines as
    a rate of change of velocity. PATO has a term for the concept, PATO:0000694
    "premature" ("A quality of a process which starts earlier than the natural start
    time or the reference process"), which is now the `meaning`. "acceleration" stays as
    a related mapping because the table lists it.
- *`increased` has a `meaning` the source table does not lead to.* The table lists six
  PATO terms for `increased`, none of them the general one. PATO:0102003 "increased" is
  that term, the counterpart of PATO:0102004 "decreased" (PATO relates the two as
  opposites), and it is the action's `meaning` so that the two actions are described
  alike. PATO notes that the term is meant to be combined with a characteristic through
  "has modifier" (as in "increased weight"), which is how an Event component uses an
  action: beside a biological object or process.
- *Descriptions follow PATO where there is a `meaning`.* `pathological`, `delayed`, and
  `premature` were reworded to agree with PATO's definitions.
- *Kept in check.* `just test` runs linkml-term-validator, which confirms that each
  `meaning` names an existing term whose label equals the value's name. It reads the
  labels from `term_cache/`, so it needs no network; `just refresh-term-cache` looks them
  up again through the Ontology Lookup Service (see `oak_config.yaml`). The validator
  does not check mappings and does not report obsolete terms, so the mapped identifiers
  have a check of their own, `linkml_aop.checks.mapped_terms`, which `just test` also
  runs: each mapped term must exist and must not be obsolete (see `checks.md`).

**Source:** [doi:10.1089/aivt.2017.0017](https://doi.org/10.1089/aivt.2017.0017), table
"List of action terms derived from PATO".

## Observation.biological_action_id and "no change"

- *The effect observed.* On an `Observation`, the biological action is the effect
  observed in the experiment, and the description says so.
- *Why "no change" was added.* The AOP-Wiki's list of biological actions describes
  changes only (increased, decreased, and so on), because it was made for Key Events,
  which are changes by definition. An `Observation` can also be a null result. The
  handbook's Table 3 has an effect Y/N column for each Key Event, and a study in which
  the upstream Key Event changed and the downstream one did not is the evidence that
  makes a line of `EmpiricalEvidence` discordant. Without a "no change" value that
  `Observation` could not be recorded.
- *Not allowed on an Event component.* A Key Event is a change, so "no change" cannot be
  the action of an `EventComponent`. `EventComponent.biological_action_id` therefore
  takes `EventComponentBiologicalAction`, a class with the attributes of
  `BiologicalAction` whose `term` is limited to `EventComponentBiologicalActionEnum`: the
  AOP-Wiki list without "no change". The class has no table in the EMOD database; it is
  added through `ADDED_CLASS_VARIANTS`.
- *Two classes and two enums, defined once.* The natural LinkML forms would be an `is_a`
  subclass and an enum with `inherits`. Both were tried on 2026-11-29 and both fail in
  the generated Python datamodel, although JSON Schema validation accepts them: the
  subclass rejects every action, and the inheriting enum rejects the inherited values.
  The schema therefore writes the class and the enum out in full twice. The source does
  not: the curation helpers define the attributes and the list of changes once and
  derive the second class and enum from them.
- *Assay.* `Assay.biological_action_id` keeps the full `BiologicalAction`, so "no change"
  is selectable there. This was left as it is.

## ResponseRelationshipTypeEnum and the two subsets

- *A typed form.* The handbook asks that "the general form of the relationship (e.g.,
  linear, exponential, sigmoidal, threshold, etc.) should be captured if possible". EMOD adds
  `KeRelationship.response_relationship_type` so that the quantitative side has a typed
  value, as `EmpiricalEvidence` has for concordance. It is added through `ADDED_ATTRIBUTES`.
- *The values.* The four the handbook names, plus `other` for its "etc.". The handbook
  does not define them; the definitions were written for EMOD.
- *Single-valued.* A relationship can have a threshold and a form above it. The attribute
  takes one value, and `threshold` is defined as the value to use where the threshold is
  the defining feature. This is a simplification, open to revision.
- *No "not specified" value.* An unknown form is recorded by omitting the attribute.
- *Subsets.* `EmpiricalSupport` and `QuantitativeUnderstanding` tag the attributes that
  answer each question, across `KeRelationship`, `EmpiricalEvidence`, and `AopToKeRelationship`,
  so the grouping can be read from the schema and not only from the descriptions.
  `modulating_factors` is in neither: the handbook gives it its own section, although it
  describes factors that alter the response-response function.

## TestGuideline

**Definition** (`CLASS_DESCRIPTIONS["test_guidelines"]`, adopted 2026-09-18):

> A standardized test method published by a regulatory or intergovernmental body, such as
> an OECD Test Guideline or an EPA OCSPP test guideline, that specifies how to carry out
> one or more assays so that the resulting data are accepted for regulatory hazard
> assessment of chemicals. In EMOD, a test guideline is linked to the Assays it covers and
> to the Key Events those Assays measure.

**Rationale:**

- *"Standardized test method … accepted for regulatory hazard assessment."* OECD
  describes its Guidelines for the Testing of Chemicals as a collection of internationally
  agreed testing methods used by government, industry, and independent laboratories to
  identify and characterise potential hazards of chemicals. Under the OECD Mutual
  Acceptance of Data (MAD) system, member countries accept studies performed to these
  guidelines in another member country. EPA states that its Endocrine Disruptor Screening
  Program test guidelines are "generally intended to meet testing requirements under
  TSCA, FIFRA and FFDCA". Regulatory acceptance is the feature common to both sources, and
  it is what separates a test guideline from an ordinary published assay protocol.
- *"Specifies how to carry out one or more assays."* Test guidelines and assays are
  many-to-many in EMOD data. In the skin-sensitisation use case,
  `OECD TG 442C` covers three assays (DPRA, ADRA, kDPRA), while the single mouse local
  lymph node assay (LLNA) is covered by `OECD TG 429`, `442A`, and `442B`. This is why
  `test_guideline_assays` is modelled as a bidirectional reference.
- *"Linked to … the Key Events those assays measure."* Describes the
  `test_guideline_events` relationship. OECD TGs 442C, 442D, and 442E are each titled
  after the skin-sensitisation AOP Key Event they address (covalent binding to proteins,
  keratinocyte activation via ARE-Nrf2, dendritic cell activation).
- *"such as" OECD or EPA.* The issuing bodies are examples, not a closed list, so
  guidelines from other bodies (e.g. ISO, ICH) fit without redefining the class.

**Attribute descriptions** (`test_guideline_definitions`):

- `short_title` is the uploader's lookup key for linking guidelines to assays and events,
  so the description states that it is unique and gives both the OECD and EPA number forms.
- `full_title` says "as published by the issuing body" because the source data is
  inconsistent: in `aleksic.json`, TG 442C and 442E use OECD's own `Test No. 442C: ...`
  form while 442D, 429, 442A, and 442B repeat the short title instead. The description
  states the intent; correcting the data is a separate change in the web app.
- `citation_id` points at the guideline document itself (e.g. OECD Guidelines for the
  Testing of Chemicals, Section 4, with a DOI), not at a paper that uses the guideline.

**Identifier conventions seen in the sources:**

- OECD: `Test No. <number><letter>`, grouped into five sections (1 Physical Chemical
  Properties; 2 Effects on Biotic Systems; 3 Environmental Fate and Behaviour; 4 Health
  Effects; 5 Other Test Guidelines). EMOD `short_title` values use the form `OECD TG 442C`.
- EPA OCSPP: series number and title, e.g. `890.1250 – Estrogen Receptor Binding`
  (series 890 is the EDSP).

**Sources:**

- [OECD Guidelines for the Testing of Chemicals](https://www.oecd.org/en/topics/sub-issues/testing-of-chemicals/test-guidelines.html)
  (returned HTTP 403 to automated fetches on 2026-09-18; OECD wording above was taken
  from OECD's section pages and search summaries of this page)
- [OECD Guidelines for the Testing of Chemicals, Section 4](https://www.oecd.org/en/publications/serials/oecd-guidelines-for-the-testing-of-chemicals-section-4_g1gha298.html)
- [EPA EDSP Test Guidelines and Guidance Document](https://www.epa.gov/test-guidelines-pesticides-and-toxic-substances/edsp-test-guidelines-and-guidance-document)
- EMOD example data: `aopwiki_emod_web_app/inputs/skin_sensitization/aleksic.json`

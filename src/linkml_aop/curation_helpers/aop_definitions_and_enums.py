# Attribute definitions for TestGuidelines, keyed by attribute name.
test_guideline_definitions = {
    "short_title": (
        "A short identifier for the test guideline, combining the issuing body and its "
        "guideline number (e.g. OECD TG 442C, EPA OCSPP 890.1250). Unique within EMOD and "
        "used to reference the guideline."
    ),
    "full_title": (
        "The official title of the test guideline as published by the issuing body "
        "(e.g. Test No. 442C: In Chemico Skin Sensitisation: Assays addressing the Adverse "
        "Outcome Pathway key event on covalent binding to proteins)."
    ),
    "citation_id": "The citation for the published test guideline document.",
}

event_definitions = {
    "title": "A descriptive phrase which defines a discrete biological change that can be measured.",
    "short_name": "A reasonable abbreviation of the Key Event title, used in labelling throughout AOP-Wiki.",
    "biological_organization_id": "The level of biological organization at which the Key Event occurs (e.g., molecular, cellular, tissue, organ, organism).",
    "how_it_works": "The mechanistic basis explaining how perturbation of this Key Event leads to downstream effects.",
    "measured_or_detected": "A description of the type(s) of measurements that can be employed to evaluate the Key Event and the relative level of scientific confidence in those measurements.",
    "supporting_tax_evidence": "Evidence describing the taxonomic applicability of the Key Event, using Latin or common names of species or broader taxonomic groupings.",
    "evidence_for_chemical_initiation": "Documentation of how specific prototypical stressors (generally chemicals) can trigger or perturb this Key Event.",
    "examples_using_ao": "Examples illustrating the regulatory significance of this Key Event when it serves as an adverse outcome.",
    "references": "Literature cited in support of this Key Event description.",
    "definition": "A description of the biological state being observed or measured, the biological compartment in which it is measured, and its general role in the biology.",
    "organ_term_id": "The organ or tissue in which the Key Event takes place.",
    "cell_term_id": "The cell type in which the Key Event takes place.",
    "completion_score": "Calculated metric indicating how complete the Key Event documentation is.",
    "integration_score": "Calculated metric for integration and priority assessment of the Key Event.",
    "has_method_text": "Indicates whether method text has been provided for this Key Event.",
    "onto_components": "The biological components (e.g., biological objects, actions, processes) that are involved in this Key Event.",
}

# Maps class name to the enum used for its controlled-vocabulary field (term, source, or name).
CLASS_TO_ENUM = {
    "BiologicalActions":       ("term",       "BiologicalActionEnum"),
    "BiologicalOrganizations": ("term",       "BiologicalOrganizationEnum"),
    "BiologicalObjects":       ("source",     "BiologicalObjectSourceEnum"),
    "BiologicalProcesses":     ("source",     "BiologicalProcessSourceEnum"),
    "SexTerms":                ("term",       "SexTermEnum"),
    "LifeStageTerms":          ("term",       "LifeStageTermEnum"),
    "TaxonTerms":              ("term_class", "TaxonTermClassEnum"),
    "ConfidenceLevels":        ("term",       "ConfidenceLevelEnum"),
    "Directnesses":            ("term",       "DirectnessEnum"),
    "OecdStatuses":            ("name",       "OecdStatusEnum"),
}

# The AOP-Wiki list of biological actions: kinds of change. Used as it stands for the
# components of an Event, which is a change by definition. Each action groups one or
# more PATO terms, from the table "List of action terms derived from PATO" in
# doi:10.1089/aivt.2017.0017. The source gives the PATO terms but no definitions of the
# actions; the descriptions were written for EMOD from those terms and from PATO's
# definitions. A PATO term with the same label as the action is the action's meaning,
# which linkml-term-validator checks in `just test`; the others are related mappings.
# The identifiers were checked against the PATO release of 2026-10-01, and three entries
# depart from the source table for that reason: see definition_rationale.md.
event_component_biological_action_enum_list = {
    "increased": {
        "description": (
            "An increase in a quality of a biological object or process, such as its "
            "amount, concentration, duration, or activity."
        ),
        "related_mappings": [
            "PATO:0002304",  # increased process quality
            "PATO:0002305",  # increased object quality
            "PATO:0000470",  # increased amount
            "PATO:0001162",  # increased concentration
            "PATO:0000498",  # increased duration
            "PATO:0000760",  # increased behavioural activity
        ],
    },
    "decreased": {
        "description": (
            "A decrease in a quality of a biological object or process, such as its "
            "amount, concentration, rate, speed, or thickness."
        ),
        # Replaces the source's PATO:0002301 (decreased quality), which PATO made obsolete.
        "meaning": "PATO:0102004",  # decreased
        "related_mappings": [
            "PATO:0002302",  # decreased process quality
            "PATO:0002303",  # decreased object quality
            "PATO:0001163",  # decreased concentration
            "PATO:0001696",  # decreased fecundity
            "PATO:0001997",  # decreased amount
            "PATO:0000911",  # decreased rate
            "PATO:0000592",  # decreased thickness
            "PATO:0000304",  # decreased speed
        ],
    },
    "functional change": {
        "description": (
            "A change in the function of a biological object or process, such as "
            "insufficient function, loss of function, or damage."
        ),
        "related_mappings": [
            "PATO:0001628",  # insufficient
            "PATO:0001511",  # non-functional
            "PATO:0001020",  # damage
        ],
    },
    "abnormal": {
        "description": (
            "A deviation from normal in a biological object or process, where the kind of "
            "deviation is not further specified."
        ),
        # The source also lists PATO:0000069 (deviation from normal), which PATO made
        # obsolete and replaced with this term.
        "meaning": "PATO:0000460",  # abnormal
    },
    "pathological": {
        "description": (
            "A change in a biological object or process that is abnormal and has a "
            "destructive effect on living tissue."
        ),
        "meaning": "PATO:0001869",  # pathological
    },
    "occurrence": {
        "description": (
            "The occurrence of a biological process or state, or a change in when or how "
            "often it occurs."
        ),
        "meaning": "PATO:0000057",             # occurrence
        "related_mappings": ["PATO:0002323"],  # temporal distribution quality
    },
    "disrupted": {
        "description": (
            "A disruption of a biological object or process, so that it is no longer "
            "organised or does not proceed as normal."
        ),
        "meaning": "PATO:0001507",  # disrupted
    },
    "morphological change": {
        "description": (
            "A change in the form or structure of a biological object, such as a "
            "deformation, a malformation, or an accumulation."
        ),
        "related_mappings": [
            "PATO:0001617",  # deformed
            "PATO:0002269",  # accumulation
            "PATO:0000646",  # malformed
        ],
    },
    "arrested": {
        "description": "A biological process that has stopped before its completion.",
        "meaning": "PATO:0000297",  # arrested
    },
    "delayed": {
        "description": "A biological process that starts later than normal.",
        "meaning": "PATO:0000502",  # delayed
    },
    "premature": {
        "description": "A biological process that starts earlier than normal.",
        # The source lists only PATO:0001028 (acceleration), which PATO defines as a rate
        # of change of velocity. PATO has a term for premature itself.
        "meaning": "PATO:0000694",             # premature
        "related_mappings": ["PATO:0001028"],  # acceleration
    },
}

# The same values with "no change", an EMOD addition for an Observation that the measured
# object or process did not change. It is not derived from PATO. The kinds of change are
# taken from the list above, so they are defined once here; the schema lists them under
# both enums, because gen-python does not apply a LinkML enum's `inherits`.
# Rationale: definition_rationale.md.
biological_action_enum_list = {
    **event_component_biological_action_enum_list,
    "no change": {
        "description": (
            "The biological object or process was measured and did not change. Used for "
            "an Observation, not for a component of an Event."
        ),
    },
}

# Levels of biological organization. The AOP Developers' Handbook does not define these;
# the definitions were written for EMOD. Rationale and sources: definition_rationale.md.
biological_organization_enum_list = {
    "Molecular": (
        "The level of molecules and molecular interactions: receptors, enzymes, proteins, "
        "genes and transcripts, and the binding, phosphorylation, and other reactions "
        "between them. A Key Event at this level occurs in the state, amount, or activity "
        "of a molecule, described without regard to the cell it occurs in. Examples: "
        "\"Binding of antagonist, PPAR alpha\"; \"Increase, Nuclear receptor E75b gene "
        "expression\". Molecular Initiating Events sit at this level."
    ),
    "Cellular": (
        "The level of the cell, or of cells of one type. A Key Event at this level occurs "
        "in the state or behaviour of cells, such as proliferation, differentiation, "
        "apoptosis or other cell death, or an intracellular process such as mitochondrial "
        "function, ion flux, or synaptic transmission. The cell is the unit whose state "
        "changes; the molecular events inside it are its mechanism, not the Key Event. "
        "Examples: \"Increase, Cell injury/death\"; \"Reduction, 17beta-estradiol synthesis "
        "by ovarian granulosa cells\"."
    ),
    "Tissue": (
        "The level of the tissue, an organised assembly of cells and extracellular matrix. "
        "A Key Event at this level occurs in a tissue's structure, composition, or "
        "function, such as hyperplasia, inflammation, fibrosis, a histopathological "
        "lesion, or the amount of a substance a tissue produces. Examples: \"Hyperplasia\"; "
        "\"Neuroinflammation\"."
    ),
    "Organ": (
        "The level of the whole organ or organ system, such as the liver, kidney, heart, "
        "lung, brain, or reproductive tract. A Key Event at this level occurs in an "
        "organ's structure or function: a malformation, a loss of function, or an "
        "organ-level physiological output such as heart rate, cochlear function, or "
        "neuronal network activity. Examples: \"Loss, Cochlear function\"; \"Malformation, "
        "Male reproductive tract\"."
    ),
    "Individual": (
        "The level of the whole organism. A Key Event at this level occurs in the state of "
        "an individual: survival, growth, body weight, behaviour, fertility or "
        "reproduction, or a clinical sign, symptom, or disease in a subject or patient. "
        "Endpoints at this level are typically the apical endpoints of regulatory toxicity "
        "tests, and most Adverse Outcomes sit here. Examples: \"Increase, Mortality\"; "
        "\"Parkinsonian motor deficits\"."
    ),
    "Population": (
        "The level of a group of organisms, considered as a group rather than as "
        "individuals. A Key Event at this level occurs in a property of the population: "
        "growth rate, abundance, recruitment, sex ratio, the incidence or prevalence of an "
        "outcome, or, in eusocial species, the state of a colony. Used mainly for wildlife "
        "and pollinator pathways, where, as the handbook says of Adverse Outcomes in "
        "wildlife, the outcome of concern \"will most often be an outcome of demographic "
        "significance, e.g., population sustainability\". Examples: \"Decrease, Population "
        "growth rate\"; \"Death/Failure, Colony\"."
    ),
}

# Source ontology enums: key = abbreviation, value = full name
biological_object_source_enum_list = {
    "GO":    "Gene Ontology",
    "CHEBI": "Chemical Entities of Biological Interest",
    "CL":    "Cell Ontology",
    "PR":    "Protein Ontology",
    "UBERON":"Uber-anatomy Ontology",
    "FMA":   "Foundational Model of Anatomy",
    "MESH":  "Medical Subject Headings",
    "PCO":   "Population and Community Ontology",
    "MP":    "Mammalian Phenotype Ontology",
    "TAIR":  "The Arabidopsis Information Resource",
    "N/A":   "Not applicable or not mapped to an ontology",
}

biological_process_source_enum_list = {
    "GO":   "Gene Ontology",
    "HP":   "Human Phenotype Ontology",
    "MP":   "Mammalian Phenotype Ontology",
    "NBO":  "Neurobehavior Ontology",
    "VT":   "Vertebrate Trait Ontology",
    "MESH": "Medical Subject Headings",
    "PCO":  "Population and Community Ontology",
    "MI":   "Molecular Interactions Ontology",
    "N/A":  "Not applicable or not mapped to an ontology",
    "IDO":  "Infectious Disease Ontology",
    "NCI":  "NCI Thesaurus",
    "RBO":  "Radiation Biology Ontology",
}

# Sex terms. The AOP Developers' Handbook lists these values but does not define them;
# the definitions were written for EMOD. Rationale: definition_rationale.md.
sex_terms_enum_list = {
    "Male": (
        "Applies to male organisms. May be combined with other sex terms; Male together "
        "with Female states applicability to both sexes."
    ),
    "Female": (
        "Applies to female organisms. May be combined with other sex terms; Female "
        "together with Male states applicability to both sexes."
    ),
    "Mixed": (
        "Applies to both males and females as a single term; the evidence or claim covers "
        "both sexes without distinguishing them. In AOP-Wiki practice, listing Male and "
        "Female together is used for the same purpose."
    ),
    "Asexual": (
        "Applies to organisms that reproduce without sexes, so a male/female distinction "
        "does not apply."
    ),
    "Third Gender": (
        "Applies to organisms with a sex or mating type other than male or female."
    ),
    "Hermaphrodite": (
        "Applies to organisms with both male and female reproductive organs, whether "
        "simultaneously or sequentially."
    ),
    "Unspecific": (
        "The sex is not specified: not reported, not determined, or not considered "
        "relevant. Distinct from Mixed, which states that both sexes are covered."
    ),
}

# Removed from the AOP-Wiki list on 2026-09-22: "Human" (a taxon, not a life stage) and
# the duplicate spellings "Foetal", "Adults", and "Larval development" (use "Fetal",
# "Adult", and "Larvae"). Data carrying a removed spelling is a validator's concern, not
# the schema's. The handbook does not define the stages; the definitions were written for
# EMOD. Rationale: definition_rationale.md.
life_stage_terms_enum_list = {
    "Birth to < 1 month": (
        "Human age band: from birth up to but not including 1 month of age. One of the "
        "standard pediatric age groupings used in clinical and regulatory contexts."
    ),
    "1 to < 3 months": (
        "Human age band: from 1 month up to but not including 3 months of age. One of the "
        "standard pediatric age groupings used in clinical and regulatory contexts."
    ),
    "3 to < 6 months": (
        "Human age band: from 3 months up to but not including 6 months of age. One of the "
        "standard pediatric age groupings used in clinical and regulatory contexts."
    ),
    "6 to < 12 months": (
        "Human age band: from 6 months up to but not including 12 months of age. One of "
        "the standard pediatric age groupings used in clinical and regulatory contexts."
    ),
    "1 to < 2 years": (
        "Human age band: from 1 year up to but not including 2 years of age. One of the "
        "standard pediatric age groupings used in clinical and regulatory contexts."
    ),
    "2 to < 3 years": (
        "Human age band: from 2 years up to but not including 3 years of age. One of the "
        "standard pediatric age groupings used in clinical and regulatory contexts."
    ),
    "3 to < 6 years": (
        "Human age band: from 3 years up to but not including 6 years of age. One of the "
        "standard pediatric age groupings used in clinical and regulatory contexts."
    ),
    "6 to < 11 years": (
        "Human age band: from 6 years up to but not including 11 years of age. One of the "
        "standard pediatric age groupings used in clinical and regulatory contexts."
    ),
    "11 to < 16 years": (
        "Human age band: from 11 years up to but not including 16 years of age. One of the "
        "standard pediatric age groupings used in clinical and regulatory contexts."
    ),
    "16 to < 21 years": (
        "Human age band: from 16 years up to but not including 21 years of age. One of the "
        "standard pediatric age groupings used in clinical and regulatory contexts."
    ),
    "Nursing Child": (
        "An infant or young animal that is being nursed. Applies to the offspring, not the "
        "nursing parent."
    ),
    "Pregnancy": (
        "A pregnant female. Applies to the pregnant parent, not to the embryo or fetus."
    ),
    "Old Age": (
        "The later part of adult life, when age-related decline is relevant."
    ),
    "Not Otherwise Specified": (
        "The life stage is not specified beyond what the free text says."
    ),
    "Lactating Mother": (
        "A lactating female. Applies to the nursing parent, not to the offspring."
    ),
    "Conception to < Fetal": (
        "From conception up to, but not including, the fetal stage: the embryonic period "
        "stated as an interval."
    ),
    "Fetal to Parturition": (
        "From the start of the fetal stage to birth."
    ),
    "Fetal": (
        "The fetal stage, from the end of major organogenesis to birth or hatching."
    ),
    "Embryo": (
        "The embryonic stage, from fertilisation to the end of major organogenesis."
    ),
    "Juvenile": (
        "After birth or hatching and before sexual maturity."
    ),
    "Prepubertal": (
        "The juvenile period before the onset of puberty, used where puberty is the "
        "relevant boundary."
    ),
    "Perinatal": (
        "The period immediately before and after birth."
    ),
    "Adult, reproductively mature": (
        "The adult stage, with reproductive maturity stated explicitly."
    ),
    "Adult": (
        "The mature stage, after growth and sexual maturity are complete."
    ),
    "During development and at adulthood": (
        "Both the developmental period and adulthood."
    ),
    "During brain development, adulthood and aging": (
        "Brain development, adulthood, and aging together: across the lifespan with "
        "respect to the brain."
    ),
    "During brain development": (
        "The period of brain development, from embryonic neurogenesis through postnatal "
        "maturation."
    ),
    "Development": (
        "The developmental period generally, from conception to maturity, without a finer "
        "stage."
    ),
    "All life stages": (
        "Applies across all life stages; no restriction."
    ),
    "Larvae": (
        "The larval stage of species with a larval form, such as fish, amphibians, and "
        "insects."
    ),
    "before or during gonadal sex differentiation": (
        "The developmental window in which the gonads differentiate into testes or "
        "ovaries, or the period before it."
    ),
}

taxon_term_classes_enum_list = [
    "scientific name",
    "common name",
    "synonym",
]

confidence_levels_enum_list = [
    "high",
    "moderate",
    "low",
    "not specified",
]

directnesses_enum_list = [
    "adjacent",
    "non-adjacent",
]

oecd_status_enum_list = [
    "Under development",
    "WPHA/WNT Endorsed",
    "ESCA Approved",
    "Under Review",
]

# The role of an Event within one AOP, as aop_events.type stores it. The role belongs
# to the AOP, not the Event: one Event can be the MIE of one AOP and a KE of another.
# Rationale and sources: definition_rationale.md.
key_event_type_enum_list = {
    "MolecularInitiatingEvent": (
        "The first Key Event of the AOP: the initial interaction of a stressor with a "
        "biomolecule within an organism that causes a perturbation in its biology."
    ),
    "KeyEvent": (
        "An intermediate Key Event: a measurable change in biological state between the "
        "Molecular Initiating Event and the Adverse Outcome."
    ),
    "AdverseOutcome": (
        "A final Key Event of the AOP: an adverse effect considered relevant to risk "
        "assessment or regulatory decision-making."
    ),
}

# Class-level descriptions. Aop and KeRelationship are quoted from the AOP Developers'
# Handbook; Stressor, Event, Assay, and TestGuideline were written for EMOD. Sources and
# reasoning for each are in src/docs/dev/definition_rationale.md.
# Keys are sql-based class names (pre-rename, pre-PascalCase).
CLASS_DESCRIPTIONS = {
    "aops": (
        "An AOP describes a sequence of events commencing with initial interaction(s) of a stressor with a"
        " biomolecule within an organism that causes a perturbation in its biology (i.e., molecular initiating"
        " event, MIE), which can progress through a dependent series of intermediate key events (KEs) and culminate"
        " in an adverse outcome (AO) considered relevant to risk assessment or regulatory decision-making. AOPs are"
        " composed of a causal sequence of upstream to downstream KEs, representing a cascading series of measurable"
        " biological changes that can be expected to occur if the perturbation is sufficiently severe (i.e., in terms"
        " of potency, duration, frequency) to drive the pathway all the way to the AO. Importantly, AOPs do not describe"
        " every detail of the biology but instead focus on describing critical steps or check-points along the path"
        " to adversity, which are both measurable and have potential predictive value for regulatory application."
    ),
    "events": (
        "An Event is a measurable biological change at a defined level of biological "
        "organization, described in the abstract so that it can be measured and supported "
        "by evidence. An Event may be described in the AOP-Wiki before it is used "
        "anywhere, and becomes a Key Event when it is incorporated into an Adverse Outcome "
        "Pathway. The AOP-Wiki defines a Key Event as \"a change in biological or "
        "physiological state that is both measurable and essential to the progression of a "
        "defined biological perturbation leading to a specific adverse outcome.\" Within a "
        "pathway, the Key Events at the starting and ending positions are Molecular "
        "Initiating Events and Adverse Outcomes, and those between them are intermediate "
        "Key Events. These positions are recorded per pathway and rest on the mechanistic "
        "evidence available to the authors of that pathway, so one Event may serve as a "
        "Molecular Initiating Event in one Adverse Outcome Pathway and as an intermediate "
        "Key Event in another."
        "\n\n"
        "Whether an Event's change can be measured experimentally depends on factors such "
        "as the level of biological organization and the species. Molecular and cellular "
        "changes can be tested and measured in model organisms in a laboratory context. "
        "Changes up to the population level can be observed in model organisms in a lab "
        "and in ecological indicator species. Changes at the individual or population "
        "level in humans are observed through epidemiological and clinical studies rather "
        "than tested."
        "\n\n"
        "An Event is a type of change rather than a particular occurrence of one, and is "
        "therefore not an exposure event in an open system: the exposure of a population "
        "to a pollutant in air or water is not an Event. Such real-world exposures can "
        "rarely be observed at the molecular level, so the Molecular Initiating Event that "
        "follows one is not usually observable at the time of the exposure event. "
        "Describing Events in the abstract keeps supporting evidence separate from what is "
        "inferred."
    ),
    "relationships": (
        "A scientifically-based relationship that connects one key event to another, defines a causal"
        " and predictive relationship between the upstream and downstream event, and thereby facilitates"
        " inference or extrapolation of the state of the downstream key event from the known, measured,"
        " or predicted state of the upstream key event."
    ),
    "stressors": (
        "An external or internal factor that induces a perturbation to a biological system, potentially"
        " initiating a molecular initiating event (MIE) but could also impact a biological process"
        " represented by a key event. Stressors may include chemical, physical, or biological agents"
        " capable of eliciting measurable changes in the biological system relevant to the AOP."
    ),
    "event_component_biological_actions": (
        "A biological action as used in a component of an Event: a kind of change in a "
        "biological object or process. It has the attributes of a BiologicalAction, but its "
        "term excludes the value no change, because an Event is a change by definition."
    ),
    "citations": (),
    # Keyed by the database table name; CLASS_RENAMES outputs it as EmpiricalEvidence.
    "evidences": (
        "One line of empirical evidence for a Key Event Relationship: a pair of Observations "
        "from one study, one of the upstream Key Event and one of the downstream Key Event, "
        "with the taxon, sex, and life stage in which they were made. Empirical evidence is anchored to "
        "the stressor. Each Key Event is compared against the dose, the time-course, or the "
        "incidence of response under exposure to the stressor, and the concordance attributes "
        "record whether the pair follows the pattern expected if the upstream Key Event causes "
        "the downstream Key Event. It therefore bears on whether the relationship holds. "
        "It does not state how much the downstream Key Event changes for a given change in the "
        "upstream Key Event: that function, which relates the two Key Events directly to each "
        "other without the stressor as a variable, is the response-response relationship "
        "recorded on the KeRelationship."
    ),
    "observations": (),
    "assays": (
        "A defined experimental method for measuring a biological change, structured so "
        "that its elements - the biological object measured, the process it takes part in, "
        "the detection technology, and the taxa and biological target families it applies "
        "to - can be matched against the Key Events the assay can inform. Assays are how "
        "New Approach Methodologies (NAMs) connect to Adverse Outcome Pathways, and an "
        "assay may be specified by one or more test guidelines. Some assays have an "
        "inherent directionality, meaning they are designed to detect change in a specific "
        "direction, such as an agonist or an antagonist effect on a specific molecular "
        "target."
    ),
    "harmonized_events": (
        "A record that tracks the provenance of a harmonized Key Event back to the Key "
        "Event held in the AOP-Wiki that it was derived from. Each record pairs one source "
        "Event (source_event_id, with its label and identifier as found in the source) "
        "with the harmonized Event it maps to (harmonized_event_id), and carries the "
        "mapping status and the raw mapping value from the harmonization process. A "
        "harmonized Key Event is a consolidation of one or more conceptually similar or "
        "redundant AOP-Wiki Key Events; these records are what make that consolidation "
        "auditable."
    ),
    "test_guidelines": (
        "A standardized test method published by a regulatory or intergovernmental body, "
        "such as an OECD Test Guideline or an EPA OCSPP test guideline, that specifies how "
        "to carry out one or more assays so that the resulting data are accepted for "
        "regulatory hazard assessment of chemicals. In EMOD, a test guideline is linked to "
        "the Assays it covers and to the Key Events those Assays measure."
    ),
    "chemicals": (),
    "biological_target_families": (),
    "biological_objects": (),
    "biological_processes": (),
    "biological_actions": (),
    "sub_events": (
        "One component of an Event: a combination of a biological action with a "
        "biological object, a biological process, or both, describing the change the "
        "Event records. An Event may have several. The id is required, so that one "
        "combination can be shared by the Events that use it. The AOP-Wiki XML export "
        "does not carry the database's ids, so a record written outside the EMOD "
        "database has to assign its own. EnviroMech does this with one record per "
        "combination, under data/event_components/, and an id such as "
        "enviromech:ec-0001 whose number is the component's id: "
        "https://github.com/monarch-initiative/enviromech/tree/main/data/event_components"
    ),
    "biological_organizations": (
        "The scale of biological organisation at which a Key Event occurs, from molecular "
        "to population level. The AOP-Wiki records it as one structured term selected from "
        "a fixed list; the permitted values and their definitions are "
        "BiologicalOrganizationEnum. A Key Event is defined within a single level, and "
        "only a Key Event Relationship transitions from one level to another. The level "
        "selected also determines which structured terms are available for describing the "
        "Key Event's components. The AOP Developers' Handbook recommends that an AOP "
        "include at least one Key Event at each major level: molecular, cellular, tissue, "
        "organ, and individual."
    ),
    "confidence_levels": (),
    "directnesses": (),
    "life_stage_terms": (
        "A term stating the life stage of the organisms to which a biological observation "
        "or claim applies, such as an embryonic, larval, juvenile, adult, or age-defined "
        "stage, drawn from the AOP-Wiki's list of life-stage terms. In EMOD a life-stage "
        "term can be attached to a line of evidence or to an applicability statement on an "
        "AOP, Key Event, or Key Event Relationship. An applicability statement may be "
        "asserted during AOP development, or derived from the life stages recorded on "
        "cited evidence; where evidence is cited, the life stage claimed can be traced to "
        "an Observation."
    ),
    "sex_terms": (
        "A term stating the sex of the organisms to which a biological observation or "
        "claim applies, from the AOP-Wiki's fixed list: male, female, mixed, asexual, "
        "third gender, hermaphrodite, or unspecific. In EMOD a sex term can be attached to "
        "a line of evidence or to an applicability statement on an AOP, Key Event, or Key "
        "Event Relationship. An applicability statement may be asserted during AOP "
        "development, or derived from the sexes recorded on cited evidence; where evidence "
        "is cited, the sex claimed can be traced to an Observation."
    ),
    "taxon_terms": (
        "A taxon used to state the organisms to which a biological observation, method, or "
        "claim applies: a species by its scientific or common name, or a broader grouping "
        "such as a genus, family, order, or class, identified by its NCBI Taxonomy ID "
        "where one exists. In EMOD a taxon term can be attached to a line of evidence, an "
        "assay, or an applicability statement on an AOP, Key Event, or Key Event "
        "Relationship. An applicability statement may be asserted during AOP development, "
        "or derived from the taxa recorded on cited evidence; where evidence is cited, the "
        "taxon claimed can be traced to an Observation."
    ),
    "organ_terms": (),
    "cell_terms": (),
    "oecd_statuses": (),
    "users": (),
}



# Evidence, modulating factor and quantitative understanding fields are defined from the
# AOP Developers' Handbook, sections "Evidence Supporting this KER", "KER Known Modulating
# Factors" and "Quantitative Understanding" of the KER description.
relationship_definitions = {
    "biological_plausibility": (
        "The biological rationale for a connection between the upstream and downstream Key "
        "Events: the structural or functional relationship between them, such as the "
        "functional relationship between an enzyme's activity and the product of the reaction "
        "it catalyses. The rationale is generally based on understanding of normal biological "
        "function, rather than response to a specific stressor, and is supported by contextual "
        "citations; review articles or text books may be cited where the relationship is "
        "canonical knowledge. The description can also hold mechanistic detail on the steps "
        "between the two Key Events that is not practical to represent as separate Key Events, "
        "to the extent that it enhances the predictive utility of the AOP for regulatory "
        "application, for example in considering differences across taxonomic groups."
    ),
    "empirical_support": (
        "A narrative summary of the evidence that a change in the upstream Key Event leads "
        "to, or is associated with, a predictable subsequent change in the downstream Key "
        "Event, in particular direct evidence that stressors that perturb the upstream Key "
        "Event also perturb the downstream Key Event. The individual lines of evidence, and "
        "whether each shows dose, temporal, or incidence concordance, are recorded as "
        "EmpiricalEvidence records that reference this relationship, not in this text. Empirical "
        "support is anchored to the stressor: it asks whether the two Key Events, each "
        "compared against the dose, duration, or incidence of exposure, follow the patterns "
        "expected if the relationship is causal. It answers whether the relationship holds, "
        "not how much; the size of the downstream change for a given upstream change is "
        "quantitative_understanding."
    ),
    "uncertainties": (
        "The inconsistencies and uncertainties in the relationship that have a direct bearing "
        "on confidence in it and on its use for inference or extrapolation in a regulatory "
        "setting. These include empirical evidence of changes in the upstream Key Event that "
        "did not elicit changes in the downstream Key Event, gaps in biological understanding "
        "of the structural or functional relationship between the two Key Events, and "
        "experimental details that may explain apparent deviations from the expected patterns "
        "of concordance, such as a method for measuring the upstream Key Event that is less "
        "sensitive than the method for the downstream Key Event. Uncertainties that would have "
        "little impact on regulatory application do not need to be described."
    ),
    "quantitative_understanding": (
        "A brief account, with supporting literature, of what is known about the quantitative "
        "relationship between the two Key Events: how much change in the upstream Key Event, "
        "and/or for how long, is needed to elicit a detectable and defined change in the "
        "downstream Key Event. Where empirical support addresses whether the data are "
        "consistent with the upstream event causing the downstream event, quantitative "
        "understanding defines the precision with which the state of the downstream Key Event "
        "can be predicted from the state of the upstream Key Event. The stressor is taken out "
        "of the comparison: the downstream Key Event is expressed as a function of the "
        "upstream Key Event, not of the stressor's dose. The relationship may be "
        "expressed as a correlation, a response-response relationship, a dose-dependent "
        "transition or a point of departure (a threshold of change in the upstream Key Event "
        "needed to elicit a change in the downstream Key Event), and may take the form of a "
        "simple mathematical equation or a biologically-based computational model that "
        "considers modulating factors. The toxicological and biological context in which the "
        "relationship was defined should be stated. The details are recorded in "
        "response_relationship, time_scale and known_loops."
    ),
    "response_relationship": (
        "The sources of data that define the response-response relationship between the two "
        "Key Events. A response-response relationship is a mathematical function that "
        "describes the magnitude, probability, or severity of change in the downstream Key "
        "Event as a function of the measured or predicted state of the upstream Key Event. "
        "The function relates the two Key Events directly to each other and the dose of the "
        "stressor is not a variable in it, which distinguishes it from dose concordance on "
        "EmpiricalEvidence, where each Key Event is compared against the dose of the stressor. "
        "Records the general form of the relationship (e.g., linear, exponential, sigmoidal, "
        "threshold) where known, any specific mathematical functions or computational models "
        "that have been defined, and the approximate range of certainty with which the state "
        "of the downstream Key Event can be predicted from the measured state of the upstream "
        "Key Event (e.g., within a factor of two, or within three orders of magnitude). Limits "
        "on where the relationship has been tested, such as a single species or steady state "
        "exposure conditions only, should be noted as uncertainties."
    ),
    "response_relationship_type": (
        "The general form of the response-response relationship: the shape of the function "
        "that gives the change in the downstream Key Event for a change in the upstream Key "
        "Event. The sources, the equations or models, and the certainty of prediction are "
        "recorded in response_relationship. "
        "Omitted where the form is not known."
    ),
    "time_scale": (
        "The approximate time-scale of changes in the downstream Key Event relative to changes "
        "in the upstream Key Event, i.e., whether effects on the downstream Key Event lag those "
        "on the upstream Key Event by seconds, minutes, hours, or days. This is the size of the "
        "lag between the two Key Events themselves; whether a given study observed the "
        "upstream Key Event before the downstream Key Event during exposure is temporal "
        "concordance on EmpiricalEvidence. This supports modelling "
        "of the relationship, identification of the critical or dominant paths through an AOP "
        "network, and assessment of temporal concordance: measuring both Key Events at a time "
        "point shorter than the time-scale of the transition can lead to incorrect conclusions "
        "about dose-response or temporal concordance."
    ),
    "modulating_factors": (
        "The modulating factors or variables known to alter quantitative aspects of the "
        "response-response function that describes the relationship between the two Key "
        "Events, such as age, genotype, diet, disease state, or previous exposure. For "
        "example, an iodine deficient diet may increase the sensitivity of the downstream Key "
        "Event to changes in the upstream Key Event, altering the slope of the relationship. "
        "Only modulating factors supported by solid evidence, with relevant data and "
        "literature, are listed, not all possible or plausible ones. A table is recommended, "
        "giving for each factor what it is, the details of the factor relevant to this "
        "relationship (e.g., over 55 years old, iodine deficient), its known effect on the "
        "relationship (e.g., increases the magnitude of effect on the downstream Key Event "
        "two-fold, delays onset of the downstream Key Event by 12-18 h), and the supporting "
        "references."
    ),
    "known_loops": (
        "The known positive (feedforward) or negative feedback loops that influence this "
        "relationship, and what is understood about their time-course and homeostatic limits. "
        "Recorded here are loops that act as compensatory or adaptive mechanisms, shaping the "
        "response-response relationship and time-course between the two Key Events and "
        "dictating how severely the upstream Key Event must be impacted to affect the "
        "downstream Key Event, without playing a direct causal role in the AOP. A feedback "
        "process that is measurable and causally linked to the adverse outcome is represented "
        "as a Key Event instead."
    ),
    "assays": (
        "Assays that measure both the upstream and the downstream Event of this relationship "
        "in the same test system, so that one assay can inform the relationship as a single module."
    ),
}

aop_relationship_definitions = {
    "quantitative_understanding_id": (
        "The classification of the extent of quantitative understanding of the Key Event "
        "Relationship as low, moderate, or high, made to aid assessment of whether the AOP is "
        "fit-for-purpose for various applications. The classification takes into account the "
        "accuracy and precision with which a change in the downstream Key Event can be "
        "predicted from the upstream Key Event, the precision with which uncertainty in that "
        "prediction can be quantified, the extent to which known modulating factors or "
        "feedback mechanisms are accounted for, and the extent to which the relationships "
        "described can be reliably generalised across the biological applicability domain of "
        "the relationship."
    ),
}

observation_definitions = {
    "biological_action_id": (
        "The effect observed in the experiment: the direction or kind of change measured in "
        "the biological object or process, such as increased or decreased. The value no "
        "change records that the object or process was measured and did not change, which is "
        "evidence too: an upstream Key Event that changed while the downstream Key Event did "
        "not is what makes a line of EmpiricalEvidence discordant."
    ),
}

# Concordance fields are EMOD additions. The patterns are defined from the AOP Developers'
# Handbook, section "Empirical Evidence". Rationale: definition_rationale.md.
evidence_definitions = {
    "dose_concordance": (
        "Whether this line of evidence shows dose concordance: the upstream Key Event is "
        "impacted at doses, concentrations, or stressor severities equal to or lower than "
        "those that impact the downstream Key Event. The comparison is between the two Key "
        "Events, at a defined level of response, not the dose-dependence of either one alone. "
        "Both Key Events are placed on the stressor's dose axis; the function relating one Key "
        "Event to the other is KeRelationship.response_relationship."
    ),
    "temporal_concordance": (
        "Whether this line of evidence shows temporal concordance: at a given dose of the "
        "stressor, the upstream Key Event is impacted earlier in the time-course of exposure "
        "than the downstream Key Event. Both Key Events are placed on the time axis of the "
        "exposure; the size of the lag between them is KeRelationship.time_scale."
    ),
    "incidence_concordance": (
        "Whether this line of evidence shows incidence concordance: at a given dose and "
        "duration of exposure to the stressor, the upstream Key Event is observed in an equal "
        "or greater proportion of the sample population than the downstream Key Event. Both "
        "Key Events are counted in the same exposed population at the same dose and time."
    ),
}

# The result of assessing one line of EmpiricalEvidence against one expected pattern of
# concordance. Written for EMOD. Rationale: definition_rationale.md.
concordance_enum_list = {
    "concordant": (
        "The evidence follows the expected pattern, which supports the upstream Key Event "
        "causing the downstream Key Event."
    ),
    "discordant": (
        "The evidence deviates from the expected pattern. A deviation may reflect the "
        "experimental design or the relative sensitivity of the methods used to measure the "
        "two Key Events, and not only the absence of a causal relationship."
    ),
    "not assessed": (
        "The evidence does not allow this pattern to be assessed, or it has not been "
        "assessed. For example, a study at a single time point cannot show temporal "
        "concordance."
    ),
}

# The general form of a response-response relationship. The AOP Developers' Handbook lists
# "linear, exponential, sigmoidal, threshold, etc." without defining them; the definitions
# were written for EMOD. Rationale: definition_rationale.md.
response_relationship_type_enum_list = {
    "linear": (
        "The downstream Key Event changes in direct proportion to the upstream Key Event "
        "across the range studied."
    ),
    "exponential": (
        "The downstream Key Event changes by a constant factor for each unit of change in "
        "the upstream Key Event, so the response steepens across the range studied."
    ),
    "sigmoidal": (
        "The downstream Key Event changes little at low levels of change in the upstream "
        "Key Event, steeply across a middle range, and levels off at a maximum, as in a "
        "Hill or logistic function."
    ),
    "threshold": (
        "The downstream Key Event does not change until the change in the upstream Key "
        "Event exceeds a threshold, the point of departure. Use this value where the "
        "threshold is the defining feature of the relationship, whatever the form above it."
    ),
    "other": (
        "A form not listed here, such as a non-monotonic relationship. The form is "
        "described in response_relationship."
    ),
}

# Subsets group attributes that answer the same question about a Key Event Relationship,
# across the classes that hold them. Rationale: definition_rationale.md.
SUBSET_DEFINITIONS: dict[str, str] = {
    "EmpiricalSupport": (
        "Attributes that record whether the data are consistent with the upstream Key Event "
        "causing the downstream Key Event. They are anchored to the stressor: each Key Event "
        "is compared against the dose, time-course, or incidence of response under exposure."
    ),
    "QuantitativeUnderstanding": (
        "Attributes that record how precisely the state of the downstream Key Event can be "
        "predicted from the state of the upstream Key Event. The stressor is taken out of "
        "the comparison: one Key Event is expressed as a function of the other."
    ),
}

# Subset membership keyed by sql-based class name -> attr name -> subset name.
ATTRIBUTE_SUBSETS: dict[str, dict[str, str]] = {
    "relationships": {
        "empirical_support": "EmpiricalSupport",
        "quantitative_understanding": "QuantitativeUnderstanding",
        "response_relationship": "QuantitativeUnderstanding",
        "response_relationship_type": "QuantitativeUnderstanding",
        "time_scale": "QuantitativeUnderstanding",
        "known_loops": "QuantitativeUnderstanding",
    },
    "evidences": {
        "dose_concordance": "EmpiricalSupport",
        "temporal_concordance": "EmpiricalSupport",
        "incidence_concordance": "EmpiricalSupport",
    },
    "aop_relationships": {
        "quantitative_understanding_id": "QuantitativeUnderstanding",
    },
}

# Attribute descriptions keyed by sql-based class name -> attr name -> description string.
ATTRIBUTE_DESCRIPTIONS: dict[str, dict[str, str]] = {
    "events": event_definitions,
    "evidences": evidence_definitions,
    "observations": observation_definitions,
    "aop_relationships": aop_relationship_definitions,
    "relationships": relationship_definitions,
    "test_guidelines": test_guideline_definitions,
}

# Enum definitions used to generate the enums: section of the output YAML.
# Keys are snake_case enum names (converted to PascalCase in output).
# Values are either a list (no descriptions) or a dict {value: description}. In the dict
# form a description may instead be a dict with "description" and any of "meaning" (one
# CURIE) and "exact_mappings" and "related_mappings" (lists of CURIEs).
ENUM_DEFINITIONS: dict[str, list | dict] = {
    "biological_action_enum":        biological_action_enum_list,
    "event_component_biological_action_enum": event_component_biological_action_enum_list,
    "biological_organization_enum":  biological_organization_enum_list,
    "biological_object_source_enum": biological_object_source_enum_list,
    "biological_process_source_enum":biological_process_source_enum_list,
    "sex_term_enum":                  sex_terms_enum_list,
    "life_stage_term_enum":          life_stage_terms_enum_list,
    "taxon_term_class_enum":         taxon_term_classes_enum_list,
    "confidence_level_enum":         confidence_levels_enum_list,
    "concordance_enum":              concordance_enum_list,
    "response_relationship_type_enum": response_relationship_type_enum_list,
    "directness_enum":               directnesses_enum_list,
    "oecd_status_enum":              oecd_status_enum_list,
    "key_event_type_enum":           key_event_type_enum_list,
}
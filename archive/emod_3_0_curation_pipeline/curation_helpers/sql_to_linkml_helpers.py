__all__ = [
    "SCHEMA_HEADER",
    "SHARED_SLOTS",
    "LINKML_BUILTIN_TYPES",
    "WIKI_TABLES_TO_DROP",
    "DROPPED_ATTRS",
    "DROPPED_ATTRS_ALL_CLASSES",
    "PURE_PIVOT_UNIDIRECTIONAL",
    "BIDIRECTIONAL_INVERSE",
    "ADDED_INVERSE_LINKS",
    "ADDED_ATTRIBUTES",
    "ADDED_CLASS_VARIANTS",
    "JOIN_TABLES_TO_BIDIRECTIONAL_RELS",
    "JOIN_TABLES_TO_UNIDIRECTIONAL_RELS",
    "CURATED_RANGES",
    "OPTIONAL_ID_TABLES",
    "REFERENCED_BY_ID",
    "CLASS_ORDER",
    "CLASS_RENAMES",
]

# Schema header written verbatim at the top of the output file.
# Sourced from aop_wiki_linkml.yml; inlined here to make the script self-contained.
SCHEMA_HEADER= """\
name: aopwiki-emod
id: http://example.org/aopwiki-emod
default_prefix: http://example.org/aopwiki-emod/
title: AOP Wiki Data Model with EMOD
description: >-
  A LinkML schema for the AOP-Wiki data model, extended with the EMOD (Evidence Model)
  concepts of Assays, Observations, Evidence, and Biological Target Families. It serves
  two purposes: validating content already curated in the AOP-Wiki, and providing a
  structure for Adverse Outcome Pathways derived by automated approaches, including
  analysis of multimodal data and text mining. Both purposes depend on being able to tell
  what evidence supports from what has been inferred, so the classes and slots are
  defined to keep an observation, the method that produced it, and the mechanism inferred
  from it distinct from one another.
prefixes:
  linkml: https://w3id.org/linkml/
  xsd: http://www.w3.org/2001/XMLSchema#
  foaf: http://xmlns.com/foaf/0.1/
  schema: http://schema.org/
  dcterms: http://purl.org/dc/terms/
  prov: http://www.w3.org/ns/prov#
  PATO: http://purl.obolibrary.org/obo/PATO_
default_range: string

imports:
  - linkml:types

# Slot defintions shared across multiple classes
slots:
  changed_at:
    description: Timestamp of when the record was last changed
    range: datetime
  created_at:
    description: Timestamp of when the record was created
    range: datetime
  updated_at:
    description: Timestamp of when the record was last updated
    range: datetime

# Class definitions
"""


SHARED_SLOTS = {"created_at", "updated_at"}

# LinkML built-in scalar types — excluded from PascalCase conversion.
LINKML_BUILTIN_TYPES = {
    "string", "integer", "float", "double", "decimal",
    "boolean", "date", "datetime", "time", "uri",
    "uriorcurie", "curie", "ncname",
}

# Tables from the aop-wiki DB should not be part of the schema at this stage.
WIKI_TABLES_TO_DROP = [
    "alembic_version",
    "entity_counts",
    "oecd_metrics",
    "roles",
    "assignments",
    "event_stressors",
    "chemical_synonyms",                        # should be handled in future using external references
    "citation_relationships",                   # no content at present so skip
    "profiles",                                 # properties should be combined with User class
    "aop_contributors",                         # should be revised so that all user roles are captured in the same manner
    "aop_coaches",                              # should be revised so that all user roles are captured in the same manner
    "stressor_chemicals",                       # could be handled using external references and more time is needed to set this up
    "chemicals",                                # could be handled using external references and more time is needed to set this up     
    "url_links",                                # could be expanded to serve more entities than just AOPs; needs more time to set this up
    "aop_url_links",                            # could be handled using external references and more time is needed to set this up
    "relationship_logs",
    "aop_logs",
    "event_logs",
    "stressor_logs",
    "batch_imports",                            # import bookkeeping; provenance to be modelled on DisMech
    "aop_batch_imports",                        # join to batch_imports
    "can_event_merge_groups",                   # curation working data, not part of the published model
    "can_event_merge_group_members",            # join to can_event_merge_groups
]

# TODO: Add ATTR_RENAMES support to strip "_id" suffix from attributes that reference
# other classes (e.g. upstream_event_id → upstream_event, downstream_event_id → downstream_event).

# Attributes to drop from every class. batch_import_id is EMOD import bookkeeping, not
# part of the data model; provenance is to be modelled on DisMech instead.
DROPPED_ATTRS_ALL_CLASSES: list[str] = ["batch_import_id"]

# Attributes to drop from specific classes. Keys are sql-based class names.
DROPPED_ATTRS: dict[str, list[str]] = {
    "aops": ["status_id", "saaop_status_id", "user_defined_mie", "user_defined_ao", "references"],
    "stressors": ["chemical_description", "characterization_of_exposure", "references"],
    "observations": ["process_is_phenotype", "other", "notes"]
}


# Join tables that collapse to a unidirectional multivalued reference on the parent.
# Format: join_table -> (parent_class, attr_name, target_range)
PURE_PIVOT_UNIDIRECTIONAL: dict[str, tuple[str, str, str]] = {
    "assay_objects": ("assays", "objects", "biological_objects"),
    "assay_processes": ("assays", "processes", "biological_processes"),
    "assay_taxon_terms": ("assays", "taxon_terms", "taxon_terms"),
    # "aop_url_links": ("aops", "url_links", "url_links"),
    "event_sub_events": ("events", "event_components", "sub_events"),
    "experiment_setup_cell_terms": ("experiment_setups", "cell_terms", "cell_terms"),
}

# Join tables that collapse to bidirectional inverse multivalued refs.
# Format: join_table -> (parent_class, parent_attr, inverse_class, inverse_attr)
BIDIRECTIONAL_INVERSE: dict[str, tuple[str, str, str, str]] = {
    "event_assays": ("events", "assays", "assays", "events"),
    "observation_events": ("observations", "events", "events", "observations"),
    "assay_target_families": ("assays", "bio_target_families", "biological_target_families", "assays"),
    "event_target_families": ("events", "bio_target_families", "biological_target_families", "events"),
    "citation_biological_target_families": ("citations", "bio_target_families", "biological_target_families", "citations"),
    "observation_citations": ("observations", "citations", "citations", "observations"),
    "aop_assays": ("aops", "assays", "assays", "aops"),
    "assay_citations": ("assays", "citations", "citations", "assays"),
    "test_guideline_assays": ("test_guidelines", "assays", "assays", "test_guidelines"),
    "test_guideline_events": ("test_guidelines", "events", "events", "test_guidelines"),
}

# Many-to-many links that the EMOD database has no join table for, added here so the
# schema can record them. Same format and output as BIDIRECTIONAL_INVERSE, but always
# applied, since the join table they name is not in the input.
ADDED_INVERSE_LINKS: dict[str, tuple[str, str, str, str]] = {
    "relationship_assays": ("relationships", "assays", "assays", "ke_relationships"),
}

# Attributes that the EMOD database has no column for, added here so the schema can
# record them. Each is appended to its class after the columns from the input and then
# treated like any generated attribute: descriptions come from ATTRIBUTE_DESCRIPTIONS.
# Format: sql-based class name -> {attr_name: range}; a range ending in _enum names an
# enum in ENUM_DEFINITIONS.
ADDED_ATTRIBUTES: dict[str, dict[str, str]] = {
    "evidences": {
        "dose_concordance": "concordance_enum",
        "temporal_concordance": "concordance_enum",
        "incidence_concordance": "concordance_enum",
    },
    "relationships": {
        "response_relationship_type": "response_relationship_type_enum",
    },
}

# Classes that the EMOD database has no table for, added so that one use of a class can
# accept a narrower set of values than the class does in general. Each is written
# directly after the class it copies, with the same attributes, of which the named ones
# take a narrower range. It is a copy and not an is_a subclass: gen-python's subclass
# first converts the value to the narrower enum and then hands it to the parent, which
# fails to convert it again. Its description comes from CLASS_DESCRIPTIONS under the
# variant's name.
# Format: variant name (plural, like a table name) -> (sql-based name of the class it
# copies, {attr_name: narrowed range}).
ADDED_CLASS_VARIANTS: dict[str, tuple[str, dict[str, str]]] = {
    "event_component_biological_actions": (
        "biological_actions",
        {"term": "event_component_biological_action_enum"},
    ),
}

# Join tables that stay as top-level classes; both class_a and class_b get a
# multivalued attr pointing to the join table.
# Format: join_table -> (class_a, class_a_attr, class_b)
# class_a gets a multivalued attr named class_a_attr pointing to the join table.
# class_b gets a multivalued attr named class_a pointing back to the join table.
# Output class names are defined in CLASS_RENAMES.
JOIN_TABLES_TO_BIDIRECTIONAL_RELS: dict[str, tuple[str, str, str]] = {
    "aop_stressors":         ("aops",   "prototypical_stressors",   "stressors"),
    "aop_events":            ("aops",   "events",                   "events"),
    "aop_relationships":     ("aops",   "ke_relationships",         "relationships"),
}

# Join tables that stay as top-level classes; only class_a gets a multivalued attr
# pointing to the join table. Used where class_b is a lookup or reference class.
# Format: join_table -> (class_a, class_a_attr, class_b)
# Output class names are defined in CLASS_RENAMES.
JOIN_TABLES_TO_UNIDIRECTIONAL_RELS: dict[str, tuple[str, str, str]] = {
    "aop_life_stages":           ("aops",          "life_stages",        "life_stage_terms"),
    "aop_sexes":                 ("aops",          "sexes",              "sex_terms"),
    "aop_taxons":                ("aops",          "taxons",             "taxon_terms"),
    "event_life_stages":         ("events",        "life_stages",        "life_stage_terms"),
    "event_sexes":               ("events",        "sexes",              "sex_terms"),
    "event_taxons":              ("events",        "taxons",             "taxon_terms"),
    "relationship_taxons":       ("relationships", "taxons",             "taxon_terms"),
    "relationship_sexes":        ("relationships", "sexes",              "sex_terms"),
    "relationship_life_stages":  ("relationships", "life_stages",        "life_stage_terms"),
}

# Hand-curated FK and type ranges for class attributes.
# Attribute-level range: string is the default and is omitted from this dict.
# Only non-string, non-id ranges are listed (id is always set to integer by
# convert_class_block regardless).
CURATED_RANGES: dict[str, dict[str, str]] = {
    # aop_coaches and aop_contributors are BIDIRECTIONAL_INVERSE — classes removed from output.
    "aop_events": {
        "aop_id": "aops",
        "event_id": "events",
        "essentiality_id": "confidence_levels",
        "row_order": "integer",
        "sequence": "integer",
        "type": "key_event_type_enum",
    },
    "aop_life_stages": {
        "aop_id": "aops",
        "life_stage_term_id": "life_stage_terms",
        "confidence_id": "confidence_levels",
    },
    "aop_logs": {
        "aop_id": "aops",
        "user_id": "users",
    },
    "aop_relationships": {
        "aop_id": "aops",
        "relationship_id": "relationships",
        "confidence_id": "confidence_levels",
        "quantitative_understanding_id": "confidence_levels",
        "row_order": "integer",
        "directness_id": "directnesses",
    },
    "aop_sexes": {
        "aop_id": "aops",
        "sex_term_id": "sex_terms",
        "confidence_id": "confidence_levels",
    },
    "aop_stressors": {
        "aop_id": "aops",
        "stressor_id": "stressors",
        "confidence_id": "confidence_levels",
    },
    "aop_taxons": {
        "aop_id": "aops",
        "taxon_term_id": "taxon_terms",
        "confidence_id": "confidence_levels",
    },
    "aops": {
        "corresponding_author_id": "users",
        "oecd_status_id": "oecd_statuses",
        "assigned_license_id": "assigned_licenses",
        "handbook_id": "handbooks",
        # TINYINT(1) columns; schemauto reads them as string
        "legacy": "boolean",
        "project_129": "boolean",
        "has_references": "boolean",
        "has_structured_methods": "boolean",
    },
    "assays": {
        "reference_id": "citations",
        "taxon_term_id": "taxon_terms",
        "biological_action_id": "biological_actions",
    },
    "assigned_licenses": {
        "license_id": "licenses",
    },
    "chemical_synonyms": {
        "chemical_id": "chemicals",
    },
    "citation_relationships": {
        "citation_id": "citations",
        "relationship_id": "relationships",
    },
    "event_life_stages": {
        "event_id": "events",
        "life_stage_term_id": "life_stage_terms",
        "confidence_id": "confidence_levels",
    },
    "event_logs": {
        "event_id": "events",
        "user_id": "users",
    },
    "event_sexes": {
        "event_id": "events",
        "sex_term_id": "sex_terms",
        "confidence_id": "confidence_levels",
    },
    "event_taxons": {
        "event_id": "events",
        "taxon_term_id": "taxon_terms",
        "confidence_id": "confidence_levels",
    },
    "events": {
        "biological_organization_id": "biological_organizations",
        "organ_term_id": "organ_terms",
        "cell_term_id": "cell_terms",
    },
    "evidences": {
        "upstream_observation_id": "observations",
        "downstream_observation_id": "observations",
        "citation_id": "citations",
        "taxon_term_id": "taxon_terms",
        "sex_term_id": "sex_terms",
        "life_stage_term_id": "life_stage_terms",
        "relationship_id": "relationships",
    },
    "experiment_setups": {
        "assay_id": "assays",
        "causal_agent_id": "stressors",
    },
    "handbooks": {
        "version": "float",
    },
    "harmonized_aops": {
        "new_aop_id": "aops",
        "source_aop_id": "aops",
    },
    "harmonized_events": {
        "source_event_id": "events",
        "harmonized_event_id": "events",
    },
    "observations": {
        "biological_action_id": "biological_actions",
        "biological_process_id": "biological_processes",
        "biological_object_id": "biological_objects",
        "assay_id": "assays",
        "experiment_setup_id": "experiment_setups",
        "stressor_id": "stressors",
    },
    "oecd_statuses": {
        "sort": "integer",
    },
    "profiles": {
        "user_id": "users",
    },
    "relationship_life_stages": {
        "relationship_id": "relationships",
        "life_stage_term_id": "life_stage_terms",
        "confidence_id": "confidence_levels",
    },
    "relationship_logs": {
        "relationship_id": "relationships",
        "user_id": "users",
    },
    "relationship_sexes": {
        "relationship_id": "relationships",
        "sex_term_id": "sex_terms",
        "confidence_id": "confidence_levels",
    },
    "relationship_taxons": {
        "relationship_id": "relationships",
        "taxon_term_id": "taxon_terms",
        "confidence_id": "confidence_levels",
    },
    "relationships": {
        "upstream_event_id": "events",
        "downstream_event_id": "events",
        "has_tabulated_evidence": "boolean",  # TINYINT(1); schemauto reads it as string
    },
    "statuses": {
        "sort": "integer",
    },
    "stressor_chemicals": {
        "chemical_id": "chemicals",
        "stressor_id": "stressors",
    },
    "stressor_logs": {
        "stressor_id": "stressors",
        "user_id": "users",
    },
    "sub_events": {
        "biological_action_id": "event_component_biological_actions",  # see ADDED_CLASS_VARIANTS
        "biological_object_id": "biological_objects",
        "biological_process_id": "biological_processes",
    },
    "test_guidelines": {
        "citation_id": "citations",
    },
}

# Tables whose `id` is an ordinary optional attribute, not the class identifier.
# These are the term lookups: a record names one by its term (and, for ontology
# terms, its source and source_id), and the integer is only the database row. A record written outside the database cannot know that integer,
# so it must be able to leave it out. Every reference to these classes is inlined,
# so none of them needs an identifier to be referred to.
# Use SQL-based table names here (pre-CLASS_RENAMES, pre-PascalCase).
OPTIONAL_ID_TABLES = {
    "biological_actions",
    "biological_objects",
    "biological_processes",
    "biological_organizations",
    "cell_terms",
    "confidence_levels",
    "directnesses",
    "life_stage_terms",
    "organ_terms",
    "sex_terms",
    "taxon_terms",
    # The rows joining an AOP to its Events and to its Key Event Relationships. A
    # record holds them inline in Aop.events and Aop.ke_relationships, and names
    # the Event or relationship by its AOP-Wiki id (see REFERENCED_BY_ID).
    "aop_events",
    "aop_relationships",
}

# Foreign keys written as a reference by identifier instead of inlined. Each
# names an AOP, an Event, a Key Event Relationship or an Observation: classes
# whose identifier is a stable id (for AOPs, Events and relationships, the
# AOP-Wiki id) and which a record keeps in its own file. Inlining them would
# copy the whole object into every record that names it, and a back-reference
# such as aop_id would nest the parent inside its own child. Every other
# foreign key stays inlined.
# Format: sql-based table name -> attribute names.
REFERENCED_BY_ID: dict[str, set[str]] = {
    "aop_events": {"aop_id", "event_id"},
    "aop_relationships": {"aop_id", "relationship_id"},
    "relationships": {"upstream_event_id", "downstream_event_id"},
    "evidences": {"upstream_observation_id", "downstream_observation_id", "relationship_id"},
}

# Classes that appear first in the output, in this order. All other classes follow alphabetically.
# Use SQL-based table names here (pre-CLASS_RENAMES, pre-PascalCase).
CLASS_ORDER = [
    "aops",
    "events",
    "relationships",
    "assays",
    "observations",
    "evidences",
    "stressors",
    "citations",
    "bio_target_families",
    "biological_actions",
    "biological_objects",
    "biological_processes",
    "biological_organizations",
]

# All class name substitutions applied to headers and range: references in the output.
# Use SQL-based table names as keys and desired snake_case output names as values.
CLASS_RENAMES = {
    # Entity class renames
    "biological_target_families":           "bio_target_family",
    "events":                               "event",
    "relationships":                        "ke_relationship",
    "sub_events":                           "event_component",
    "biological_organizations":             "level_of_biological_organization",
    "evidences":                            "empirical_evidence",
    # Join table renames
    "aop_stressors":                        "aop_to_prototypical_stressor",
    "aop_events":                           "aop_to_event",
    "aop_relationships":                    "aop_to_ke_relationship",
    "aop_life_stages":                      "aop_to_life_stage",
    "aop_sexes":                            "aop_to_sex",
    "aop_taxons":                           "aop_to_taxon",
    "event_life_stages":                    "event_to_life_stage",
    "event_sexes":                          "event_to_sex",
    "event_taxons":                         "event_to_taxon",
    "relationship_taxons":                  "ke_relationship_to_taxon",
    "relationship_sexes":                   "ke_relationship_to_sex",
    "relationship_life_stages":             "ke_relationship_to_life_stage",
}

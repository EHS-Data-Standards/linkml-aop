"""Check the two levels of an Event against the schema itself.

MinEvent is the minimal level: what an Event needs to be stored. Event inherits from
it and is the EMOD level: what an Event needs to count as validated. The rule that a
MinEvent needs free text on how it is measured or a linked Assay is a LinkML rule,
which the Python datamodel does not enforce, so these tests use the schema validator.
"""
import pytest
from linkml.validator import validate

from linkml_aop.datamodel import MAIN_SCHEMA_PATH

BASE = {"id": 887, "title": "Inhibition, mitochondrial complex I"}
LEVEL = {"level_of_biological_organization": "Molecular"}
TEXT = {"measurement_method": "Measured spectrophotometrically."}
ASSAY = {"assays": [1]}
DESCRIPTION = {"description": "A decrease in complex I activity."}

# name, record, passes as MinEvent, passes as Event
CASES = [
    ("description and assay", {**BASE, **LEVEL, **DESCRIPTION, **ASSAY}, True, True),
    ("description, assay and text", {**BASE, **LEVEL, **DESCRIPTION, **ASSAY, **TEXT}, True, True),
    ("description and text, no assay", {**BASE, **LEVEL, **DESCRIPTION, **TEXT}, True, False),
    ("assay, no description", {**BASE, **LEVEL, **ASSAY}, True, False),
    ("text only", {**BASE, **LEVEL, **TEXT}, True, False),
    ("no text and no assay", {**BASE, **LEVEL}, False, False),
    ("no level", {**BASE, **TEXT}, False, False),
    ("level not in the list", {**BASE, "level_of_biological_organization": "Subcellular", **TEXT}, False, False),
    ("no title", {"id": 887, **LEVEL, **TEXT}, False, False),
]


def passes(record: dict, target_class: str) -> bool:
    report = validate(record, str(MAIN_SCHEMA_PATH), target_class)
    return not report.results


@pytest.mark.parametrize("name,record,as_min,_", CASES, ids=[c[0] for c in CASES])
def test_min_event(name, record, as_min, _):
    assert passes(record, "MinEvent") is as_min


@pytest.mark.parametrize("name,record,_,as_event", CASES, ids=[c[0] for c in CASES])
def test_event(name, record, _, as_event):
    assert passes(record, "Event") is as_event


def test_a_candidate_event_requires_nothing_but_checks_what_it_holds():
    """CandidateEvent holds a record below the minimal level."""
    assert passes({"id": 887}, "CandidateEvent")
    assert passes({**BASE, **LEVEL}, "CandidateEvent")
    assert not passes({**BASE, "level_of_biological_organization": "Subcellular"}, "CandidateEvent")
    assert not passes({**BASE, "cell_term": {"id": "UBERON:0002107"}}, "CandidateEvent")


def test_the_marker_can_say_below_minimal():
    marked = {**BASE, **LEVEL, "validation": {"level_reached": "BELOW_MINIMAL"}}
    assert passes(marked, "CandidateEvent")
    assert not passes(marked, "MinEvent")


def test_every_event_is_a_min_event():
    """The EMOD level only tightens the minimal level: nothing passes Event alone."""
    for _, record, as_min, as_event in CASES:
        assert as_min or not as_event


def test_validation_marker():
    marked = {
        **BASE, **LEVEL, **TEXT,
        "validation": {
            "level_reached": "MINIMAL",
            "unmet_requirements": ["description", "assays"],
            "checked_on": "2026-12-20",
            "schema_version": "v0.2.0",
        },
    }
    assert passes(marked, "MinEvent")
    marked["validation"]["level_reached"] = "PASSED"
    assert not passes(marked, "MinEvent")


def test_location_terms():
    """A location term is an ontology identifier and a label, from the right ontology."""
    base = {**BASE, **LEVEL, **TEXT}
    assert passes({**base, "cell_term": {"id": "CL:0000255", "label": "eukaryotic cell"}}, "MinEvent")
    assert passes({**base, "organ_term": {"id": "UBERON:0002107", "label": "liver"}}, "MinEvent")
    assert passes({**base, "subcellular_term": {"id": "GO:0005739", "label": "mitochondrion"}}, "MinEvent")
    # the identifier is required, and must come from the field's own ontology
    assert not passes({**base, "organ_term": {"label": "liver"}}, "MinEvent")
    assert not passes({**base, "cell_term": {"id": "UBERON:0002107"}}, "MinEvent")
    assert not passes({**base, "subcellular_term": {"id": "CL:0000255"}}, "MinEvent")


def test_quality_score_is_a_percentage():
    """The range is checked by the schema validator; the Python datamodel does not enforce it."""
    record = {**BASE, **LEVEL, **TEXT}
    assert passes({**record, "quality_score": 87.5}, "MinEvent")
    assert not passes({**record, "quality_score": 120}, "MinEvent")
    assert passes({**record, "quality_score": -21.4}, "MinEvent")

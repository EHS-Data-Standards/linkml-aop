"""The Event level check: an Event's level of biological organization against its description."""
from pathlib import Path

from linkml_aop.checks.event_level import (
    FLAG,
    NOTE,
    UNCHECKED,
    check_events,
    check_level,
    screen_level,
    level_cues,
    levels,
    main,
)
from linkml_aop.checks.records import load_records

ORGAN_TEXT = "A sustained fall in the physiological output of the liver, seen as reduced bile flow."
CELL_TEXT = "Apoptosis of hepatocytes increases, with loss of mitochondrial function in the cell."


def event(level, description=None, **more):
    record = {"id": 1, "title": "t", "level_of_biological_organization": level, **more}
    if description is not None:
        record["description"] = description
    return record


def severities(findings):
    return [finding["severity"] for finding in findings]


def test_levels_are_the_schema_enum_values():
    assert levels() == ["Molecular", "Cellular", "Tissue", "Organ", "Individual", "Population"]


def test_every_level_has_cue_words_from_its_definition():
    cues = level_cues()
    assert set(cues) == set(levels())
    for level in levels():
        assert cues[level], f"{level} has no cue words; is its definition missing?"


def test_cue_words_track_the_definition_text():
    """A word in a level's definition is searched for; one absent from it is not."""
    cues = level_cues()
    assert any("fibrosis" in p for p in cues["Tissue"])
    assert not any("fibrosis" in p for p in cues["Individual"])
    assert any("survival" in p for p in cues["Individual"])
    # Words that appear only inside a definition's quoted examples are not cues:
    # "Increase, Mortality" illustrates the Individual level without defining it.
    assert not any("mortality" in p for p in cues["Individual"])


def test_description_that_fits_the_level_has_no_finding():
    assert check_level(event("Cellular", CELL_TEXT)) == []
    assert check_level(event("Organ", ORGAN_TEXT)) == []


def test_description_for_another_level_is_flagged():
    found = check_level(event("Population", CELL_TEXT))
    assert severities(found) == [FLAG]
    assert found[0]["event_id"] == 1
    assert found[0]["field"] == "description"
    assert "Cellular: apoptosis" in found[0]["evidence"]
    # The finding carries the schema's definition of the assigned level.
    assert found[0]["definition"]


def test_no_description_is_unchecked_not_noted():
    for record in (event("Cellular"), event("Cellular", "  "), event("Cellular", "<p>&nbsp;</p>")):
        found = check_level(record)
        assert severities(found) == [UNCHECKED]
        assert "no description" in found[0]["message"]


def test_text_without_cue_words_is_a_note():
    found = check_level(event("Cellular", "An observation was recorded."))
    assert severities(found) == [NOTE]
    assert "no level cue words" in found[0]["message"]


def test_level_outside_the_schema_is_flagged():
    found = check_level(event("Organism", CELL_TEXT))
    assert severities(found) == [FLAG]
    assert "not a value" in found[0]["message"]


def test_missing_level_is_a_note():
    assert severities(check_level({"id": 1, "description": CELL_TEXT})) == [NOTE]


def test_cell_term_above_the_tissue_level_is_a_note():
    cell_term = {"id": "CL:0000182", "label": "hepatocyte"}
    found = check_level(event("Organ", ORGAN_TEXT, cell_term=cell_term))
    assert severities(found) == [NOTE]
    assert found[0]["field"] == "cell_term"
    assert found[0]["message"] == (
        'An Event at Organ level has a cell term, "hepatocyte" (CL:0000182). '
        "A cell term is expected at the Tissue level and below."
    )
    assert check_level(event("Cellular", CELL_TEXT, cell_term=cell_term)) == []


def test_organ_term_in_the_cell_term_field_is_named_as_misplaced():
    """An organ recorded as a cell term: the note leads with what is wrong, not with the level."""
    cell_term = {"id": "UBERON:0001255", "label": "urinary bladder"}
    found = check_level(event("Organ", ORGAN_TEXT, cell_term=cell_term))
    assert severities(found) == [NOTE]
    assert found[0]["message"] == (
        'The cell term field holds a term that is not a cell type: "urinary bladder" (UBERON:0001255) '
        "is from UBERON, which describes organs and tissues. It was probably meant for the organ term field."
    )
    assert found[0]["evidence"] == ['"urinary bladder" (UBERON:0001255)']


def test_misplaced_cell_term_is_noted_at_any_level():
    # Written with an underscore, as one AOP-Wiki Event has it, and at a level where a cell term is expected.
    found = check_level(event("Cellular", CELL_TEXT, cell_term={"id": "UBERON_0004811", "label": "x"}))
    assert severities(found) == [NOTE]
    assert "is from UBERON" in found[0]["message"]
    found = check_level(event("Cellular", CELL_TEXT, cell_term={"id": "GO:0005739", "label": "mitochondrion"}))
    assert "the Gene Ontology. It was probably meant for the subcellular term field." in found[0]["message"]
    found = check_level(event("Cellular", CELL_TEXT, cell_term={"id": "MESH:D001743", "label": "bladder"}))
    assert found[0]["message"].endswith("is from MESH, not the Cell Ontology.")


def test_cell_term_without_an_identifier_is_read_as_a_cell_type():
    assert check_level(event("Cellular", CELL_TEXT, cell_term={"label": "hepatocyte"})) == []
    found = check_level(event("Organ", ORGAN_TEXT, cell_term={"label": "hepatocyte"}))
    assert 'has a cell term, "hepatocyte".' in found[0]["message"]


def test_check_events_summary():
    result = check_events([
        {**event("Cellular", CELL_TEXT), "id": 1},
        {**event("Population", CELL_TEXT), "id": 2},
        {**event("Tissue"), "id": 3},
    ])
    assert result["summary"] == {
        "events_read": 3,
        "events_with_flags": 1,
        "events_unchecked": 1,
        "findings_by_severity": {FLAG: 1, NOTE: 0, UNCHECKED: 1},
    }
    assert [finding["event_id"] for finding in result["findings"]] == [2, 3]


def test_command_reports_and_does_not_gate(tmp_path, capsys):
    (tmp_path / "KE-2.yaml").write_text(
        "id: 2\ntitle: t\nlevel_of_biological_organization: Population\n"
        f"description: {CELL_TEXT}\n"
    )
    assert main([str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "FLAG Event 2" in out
    assert "1 Event(s) read, 1 flagged" in out


def test_command_needs_a_path(capsys):
    assert main([]) == 2
    assert "python -m linkml_aop.checks.event_level" in capsys.readouterr().err


def test_example_events_have_no_flag():
    examples = Path(__file__).parent.parent / "src" / "data" / "examples" / "valid"
    events = load_records(sorted(examples.glob("*Event-*.yaml")))
    assert events
    assert check_events(events)["summary"]["events_with_flags"] == 0


# ---------------------------------------------------------------------------
# screen_level: the check's findings as a LoBO screening result
# ---------------------------------------------------------------------------

def test_screen_fits_when_the_check_finds_nothing():
    result = screen_level(event("Cellular", CELL_TEXT), screened_on="2026-12-20")
    assert result["outcome"] == "LEVEL_FITS"
    assert result["screened_on"] == "2026-12-20"
    assert result["method"] == "AUTOMATED_SCREEN" and "note" not in result


def test_screen_is_disputed_when_the_check_flags_the_description():
    result = screen_level(event("Population", CELL_TEXT))
    assert result["outcome"] == "LEVEL_DISPUTED"
    assert "Assigned level is Population" in result["note"] and "screened_on" not in result


def test_screen_is_unconfirmed_when_the_check_cannot_judge():
    assert screen_level(event("Cellular", ""))["outcome"] == "LEVEL_UNCONFIRMED"
    assert screen_level(event("Cellular", "An observation was recorded."))["outcome"] == "LEVEL_UNCONFIRMED"
    assert screen_level({"id": 1, "description": CELL_TEXT})["outcome"] == "LEVEL_UNCONFIRMED"
    assert screen_level(event("Organism", CELL_TEXT))["outcome"] == "LEVEL_UNCONFIRMED"


def test_a_cell_term_note_does_not_change_the_outcome():
    record = event("Cellular", CELL_TEXT, cell_term={"id": "GO:0005739", "label": "mitochondrion"})
    assert check_level(record) and screen_level(record)["outcome"] == "LEVEL_FITS"


def test_screening_result_is_accepted_by_the_schema_and_earns_the_quality_point():
    from linkml.validator import validate
    from linkml_aop.checks.quality import score_event
    from linkml_aop.datamodel import MAIN_SCHEMA_PATH

    record = {**event("Cellular", CELL_TEXT), "title": "t", "measurement_method": "m"}
    record["lobo_screening"] = screen_level(record, screened_on="2026-12-20")
    assert validate(record, str(MAIN_SCHEMA_PATH), "MinEvent").results == []
    earned = {c["criterion"]: c["earned"] for c in score_event(record)["criteria"]}
    assert earned["lobo_screening"] == 1

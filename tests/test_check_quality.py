"""The quality score of an Event, from the criteria annotated in the schema."""
from pathlib import Path

from linkml_aop.checks.quality import main, quality_criteria, quality_penalties, score_event, score_events
from linkml_aop.checks.records import load_records

MINIMAL = {
    "id": 1,
    "title": "t",
    "level_of_biological_organization": "Cellular",
    "measurement_method": "m",
}
FULL = {
    **MINIMAL,
    "description": "d",
    "assays": [1],
    "cell_term": {"id": "CL:0000182", "label": "hepatocyte"},
    "lobo_screening": {"outcome": "LEVEL_FITS"},
    "summary_oecd_statuses": {"in_oecd_aop_program": True, "any_oecd_endorsed": True},
    "completion_score": 100.0,
}


def met(result):
    return [c["criterion"] for c in result["criteria"] if c["met"]]


def test_criteria_are_read_from_the_schema():
    criteria = {c["criterion"]: c for c in quality_criteria()}
    assert {name: c["points"] for name, c in criteria.items()} == {
        "title": 1,
        "level_of_biological_organization": 1,
        "measurement_method": 2,
        "description": 1,
        "location": 1,
        "completion_score": 3,
        "summary_oecd_statuses": 3,
        "lobo_screening": 1,
        "assays": 1,
    }
    assert criteria["location"]["fields"] == ["organ_term", "cell_term", "subcellular_term"]
    assert criteria["lobo_screening"]["when"] == ("outcome", "LEVEL_FITS")


def test_full_event_scores_100():
    result = score_event(FULL)
    assert (result["score"], result["earned"], result["available"]) == (100.0, 14, 14)
    assert result["event_id"] == 1


def test_minimal_event_earns_only_the_minimal_criteria():
    result = score_event(MINIMAL)
    assert met(result) == ["title", "level_of_biological_organization", "measurement_method"]
    assert (result["earned"], result["score"]) == (4, 28.6)


def test_empty_record_scores_zero():
    assert score_event({})["score"] == 0.0


def test_blank_and_empty_values_do_not_count():
    result = score_event({**FULL, "description": "  ", "assays": [], "cell_term": {}})
    assert not {"description", "assays", "location"} & set(met(result))


def test_any_one_location_term_meets_the_location_criterion_once():
    for field in ("organ_term", "cell_term", "subcellular_term"):
        assert "location" in met(score_event({**MINIMAL, field: {"id": "X:1"}}))
    both = score_event({**MINIMAL, "organ_term": {"id": "X:1"}, "cell_term": {"id": "X:2"}})
    assert both["earned"] == 5


def test_lobo_screening_counts_only_when_the_level_fits():
    for outcome in ("NOT_SCREENED", "LEVEL_DISPUTED", "LEVEL_UNCONFIRMED"):
        result = score_event({**MINIMAL, "lobo_screening": {"outcome": outcome}})
        assert "lobo_screening" not in met(result)
    assert "lobo_screening" in met(score_event({**MINIMAL, "lobo_screening": {"outcome": "LEVEL_FITS"}}))


def test_oecd_standing_earns_2_in_the_programme_and_3_when_endorsed():
    def oecd(summary):
        result = score_event({**MINIMAL, "summary_oecd_statuses": summary})
        return next(c for c in result["criteria"] if c["criterion"] == "summary_oecd_statuses")["earned"]

    assert oecd({"in_oecd_aop_program": False, "any_oecd_endorsed": False}) == 0
    assert oecd({"in_oecd_aop_program": True, "any_oecd_endorsed": False}) == 2
    assert oecd({"in_oecd_aop_program": True, "any_oecd_endorsed": True}) == 3


def test_completion_score_earns_points_by_the_threshold_it_reaches():
    def completion(value):
        result = score_event({**MINIMAL, "completion_score": value})
        return next(c for c in result["criteria"] if c["criterion"] == "completion_score")["earned"]

    assert [completion(v) for v in (0, 24.9, 25, 49.9, 50, 79.9, 80, 100)] == [0, 0, 1, 1, 2, 2, 3, 3]


def test_only_open_for_adoption_takes_4_points_off():
    assert quality_penalties() == (
        {"penalty": "only_open_for_adoption", "field": "summary_licenses", "points": 4},
    )
    result = score_event({**FULL, "summary_licenses": {"only_open_for_adoption": True}})
    assert (result["earned"], result["available"], result["score"]) == (10, 14, 71.4)
    assert [p["applied"] for p in result["penalties"]] == [True]
    other = score_event({**FULL, "summary_licenses": {"only_open_for_adoption": False, "any_open_for_adoption": True}})
    assert other["score"] == 100.0


def test_a_penalty_can_take_the_score_below_zero():
    result = score_event({"id": 9, "title": "t", "summary_licenses": {"only_open_for_adoption": True}})
    assert (result["earned"], result["score"]) == (-3, -21.4)


def test_command_names_an_applied_penalty(tmp_path, capsys):
    (tmp_path / "KE-9.yaml").write_text(
        "id: 9\ntitle: t\nsummary_licenses:\n  only_open_for_adoption: true\n"
    )
    assert main([str(tmp_path)]) == 0
    assert "penalty: only_open_for_adoption -4)" in capsys.readouterr().out


def test_an_event_at_the_emod_level_scores_above_one_at_the_minimal_level():
    emod = score_event({**MINIMAL, "description": "d", "assays": [1]})
    assert emod["score"] > score_event(MINIMAL)["score"]


def test_example_events_are_scored():
    examples = Path(__file__).parent.parent / "src" / "data" / "examples" / "valid"
    results = score_events(load_records(sorted(examples.glob("*Event-*.yaml"))))
    assert results and all(0 <= result["score"] <= 100 for result in results)


def test_the_score_recorded_in_an_example_is_the_computed_one():
    examples = Path(__file__).parent.parent / "src" / "data" / "examples" / "valid"
    (event,) = load_records([examples / "Event-887.yaml"])
    assert event["quality_score"] == score_event(event)["score"]


def test_command_prints_each_score(tmp_path, capsys):
    (tmp_path / "KE-1.yaml").write_text(
        "id: 1\ntitle: t\nlevel_of_biological_organization: Cellular\nmeasurement_method: m\n"
    )
    assert main([str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert (
        "Event 1: 28.6 (4 of 14 points; not met: description, location, "
        "completion_score, summary_oecd_statuses, lobo_screening, assays)"
    ) in out
    assert "1 Event(s) scored, mean 28.6." in out
    assert main([]) == 2

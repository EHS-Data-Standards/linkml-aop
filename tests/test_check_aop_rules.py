"""The AOP rules check: one Molecular Initiating Event, at the Molecular level; one Adverse Outcome per level."""
import pytest

from linkml_aop.checks.aop_rules import check_aop, check_aops, event_levels, main

EVENTS = [
    {"id": 1, "level_of_biological_organization": "Molecular"},
    {"id": 2, "level_of_biological_organization": "Cellular"},
    {"id": 3, "level_of_biological_organization": "Organ"},
    {"id": 4, "level_of_biological_organization": "Organ"},
    {"id": 5, "level_of_biological_organization": "Individual"},
]
LEVELS = event_levels(EVENTS)

MIE = {"event_id": 1, "type": "MolecularInitiatingEvent"}
KE = {"event_id": 2, "type": "KeyEvent"}
AO = {"event_id": 3, "type": "AdverseOutcome"}


def aop(*members):
    return {"id": 40, "title": "t", "events": list(members)}


def test_event_levels_reads_each_event_record():
    assert LEVELS == {1: "Molecular", 2: "Cellular", 3: "Organ", 4: "Organ", 5: "Individual"}


def test_well_formed_aop_breaks_no_rule():
    assert check_aop(aop(MIE, KE, AO), LEVELS) == []


def test_adverse_outcomes_at_different_levels_are_allowed():
    assert check_aop(aop(MIE, AO, {"event_id": 5, "type": "AdverseOutcome"}), LEVELS) == []


# name, AOP, a phrase each expected problem contains
BROKEN = [
    ("no Key Event", {"id": 40}, ["names no Key Event"]),
    ("Key Event named twice", aop(MIE, KE, KE, AO), ["Key Event 2 is named 2 times"]),
    ("Key Event with no record", aop(MIE, {"event_id": 99, "type": "KeyEvent"}), ["Key Event 99 has no Event record"]),
    ("no Molecular Initiating Event", aop(KE, AO), ["found 0"]),
    (
        "two Molecular Initiating Events",
        aop(MIE, {"event_id": 2, "type": "MolecularInitiatingEvent"}, AO),
        ["found 2", "Event 2 is at level 'Cellular'"],
    ),
    (
        "Molecular Initiating Event above the Molecular level",
        aop({"event_id": 2, "type": "MolecularInitiatingEvent"}, AO),
        ["Event 2 is at level 'Cellular', not Molecular"],
    ),
    (
        "two Adverse Outcomes at one level",
        aop(MIE, AO, {"event_id": 4, "type": "AdverseOutcome"}),
        ["found 2 at 'Organ': [3, 4]"],
    ),
]


@pytest.mark.parametrize("name,record,phrases", BROKEN, ids=[case[0] for case in BROKEN])
def test_broken_rules_are_named(name, record, phrases):
    problems = check_aop(record, LEVELS)
    assert len(problems) == len(phrases)
    for phrase, problem in zip(phrases, problems):
        assert phrase in problem


def test_check_aops_leaves_out_aops_with_no_problem():
    good = aop(MIE, KE, AO)
    bad = {**aop(KE, AO), "id": 41}
    assert list(check_aops([good, bad], EVENTS)) == [41]


def write(directory, name, text):
    directory.mkdir(exist_ok=True)
    (directory / name).write_text(text)


EVENT_YAML = "id: {id}\ntitle: t\nlevel_of_biological_organization: {level}\nmeasurement_method: m\n"
AOP_YAML = "id: 40\ntitle: t\nevents:\n- event_id: 1\n  type: MolecularInitiatingEvent\n- event_id: 3\n  type: {last}\n"


def test_command_passes_and_fails(tmp_path, capsys):
    events, good, bad = tmp_path / "events", tmp_path / "good", tmp_path / "bad"
    write(events, "KE-1.yaml", EVENT_YAML.format(id=1, level="Molecular"))
    write(events, "KE-3.yaml", EVENT_YAML.format(id=3, level="Organ"))
    write(good, "AOP-40.yaml", AOP_YAML.format(last="AdverseOutcome"))
    write(bad, "AOP-40.yaml", AOP_YAML.format(last="MolecularInitiatingEvent"))

    assert main([str(good), str(events)]) == 0
    assert "1 AOP record(s) checked, 0 problem(s)." in capsys.readouterr().out

    assert main([str(bad), str(events)]) == 1
    out = capsys.readouterr().out
    assert "ERROR AOP 40: an AOP has one Molecular Initiating Event, found 2" in out
    assert "ERROR AOP 40: the Molecular Initiating Event 3 is at level 'Organ', not Molecular" in out


def test_command_needs_two_paths(capsys):
    assert main(["only-one"]) == 2
    assert "python -m linkml_aop.checks.aop_rules" in capsys.readouterr().err

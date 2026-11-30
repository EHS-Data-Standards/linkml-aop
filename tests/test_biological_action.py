"""Which classes accept the biological action "no change".

"no change" records an Observation that found no effect. An Event is a change by
definition, so a component of an Event must not take it. The Python datamodel is
checked here because it has disagreed with JSON Schema validation on this before.
"""
import pytest

from linkml_aop import datamodel


def with_action(cls, term: str):
    return cls(id=1, biological_action_id={"term": term})


@pytest.mark.parametrize("cls", [datamodel.EventComponent, datamodel.Observation, datamodel.Assay])
def test_a_kind_of_change_is_accepted(cls):
    assert str(with_action(cls, "increased").biological_action_id.term) == "increased"


@pytest.mark.parametrize("cls", [datamodel.Observation, datamodel.Assay])
def test_no_change_is_accepted(cls):
    assert str(with_action(cls, "no change").biological_action_id.term) == "no change"


def test_no_change_is_rejected_on_an_event_component():
    with pytest.raises(ValueError):
        with_action(datamodel.EventComponent, "no change")

"""Score the quality of an Event, from criteria written in the schema.

    python -m linkml_aop.checks.quality PATH [PATH ...]

Each PATH is a YAML file holding one Event, or a directory of them, in the
schema's shape (``Event`` or ``MinEvent``).

The criteria are not written here. They are the attributes of ``MinEvent`` that
carry a ``quality_points`` annotation in the schema, so changing what counts, or
how much, is an edit to the schema:

- ``quality_points``: the points the attribute is worth when the record has it.
  A blank string or an empty list does not count as having it.
- ``quality_group``: attributes that share a group are one criterion, met when
  the record has any of them (an Event's location is its organ, cell or
  subcellular term).
- ``quality_when``: ``field=value``. The attribute counts only when that field
  inside it has that value (a level screening counts only when its outcome is
  LEVEL_FITS).
- ``quality_levels``: ``field=points, field=points``. The attribute earns the
  points of the highest-scoring field inside it that is true, up to its
  ``quality_points`` (an Event whose AOPs are in the OECD programme earns 2,
  one with an endorsed AOP earns 3).
- ``quality_thresholds``: ``number=points, number=points``. For an attribute
  that holds a number: it earns the points of the highest threshold it reaches,
  up to its ``quality_points`` (a completion score of 25 earns 1, 50 earns 2,
  80 earns 3).
- ``quality_penalty``: ``field=points``. Points are taken off when that field
  inside the attribute is true (an Event whose AOPs are all open for adoption
  loses 4). A penalty adds nothing to the points available.

The score is the points earned, less any penalty, over the points available, as
a percentage; it does not go below 0. It is
separate from the validation marker, which says which level of the schema a
record reached, and from the maturity status, which is free text.
"""
from __future__ import annotations

import sys
from functools import lru_cache
from typing import Iterable

from linkml_runtime.utils.schemaview import SchemaView

from linkml_aop.checks.records import load_records
from linkml_aop.datamodel import MAIN_SCHEMA_PATH

EVENT_CLASS = "MinEvent"
POINTS = "quality_points"
GROUP = "quality_group"
WHEN = "quality_when"
LEVELS = "quality_levels"
PENALTY = "quality_penalty"
THRESHOLDS = "quality_thresholds"


def _annotation(slot, name: str):
    annotations = slot.annotations
    annotation = annotations[name] if annotations and name in annotations else None
    return getattr(annotation, "value", annotation)


@lru_cache(maxsize=None)
def quality_criteria(class_name: str = EVENT_CLASS) -> tuple[dict, ...]:
    """The quality criteria of a class, read from the schema, in schema order.

    Each criterion is ``{"criterion", "fields", "points", "when", "levels",
    "thresholds"}``. ``fields`` has more than one entry for a group; ``when`` is
    ``(field, value)`` or None; ``levels`` is ``((field, points), ...)`` or None;
    ``thresholds`` is ``((number, points), ...)`` or None.
    """
    view = SchemaView(str(MAIN_SCHEMA_PATH))
    criteria: dict[str, dict] = {}
    for slot in view.class_induced_slots(class_name):
        points = _annotation(slot, POINTS)
        if points is None:
            continue
        name = _annotation(slot, GROUP) or slot.name
        when = _annotation(slot, WHEN)
        criterion = criteria.setdefault(name, {"criterion": name, "fields": [], "points": int(points), "when": None, "levels": None, "thresholds": None})
        criterion["fields"].append(slot.name)
        if when:
            criterion["when"] = tuple(part.strip() for part in str(when).split("=", 1))
        levels = _annotation(slot, LEVELS)
        if levels:
            criterion["levels"] = tuple((key, int(value)) for key, value in _pairs(levels))
        thresholds = _annotation(slot, THRESHOLDS)
        if thresholds:
            criterion["thresholds"] = tuple((float(key), int(value)) for key, value in _pairs(thresholds))
    return tuple(criteria.values())


@lru_cache(maxsize=None)
def quality_penalties(class_name: str = EVENT_CLASS) -> tuple[dict, ...]:
    """The quality penalties of a class, read from the schema, in schema order.

    Each penalty is ``{"penalty", "field", "points"}``: ``points`` are taken off
    when ``penalty`` is true inside the attribute ``field``.
    """
    view = SchemaView(str(MAIN_SCHEMA_PATH))
    penalties = []
    for slot in view.class_induced_slots(class_name):
        for key, value in _pairs(_annotation(slot, PENALTY) or ""):
            penalties.append({"penalty": key, "field": slot.name, "points": int(value)})
    return tuple(penalties)


def _pairs(text) -> list[tuple[str, str]]:
    """``"a=1, b=2"`` as ``[("a", "1"), ("b", "2")]``."""
    return [tuple(part.strip() for part in pair.split("=", 1)) for pair in str(text).split(",") if "=" in pair]


def _has(value) -> bool:
    """Whether a value counts as present: a blank string and an empty list or mapping do not."""
    if value is None:
        return False
    if isinstance(value, str):
        return bool(value.strip())
    if isinstance(value, (list, dict)):
        return bool(value)
    return True


def _earned(record: dict, criterion: dict) -> int:
    """The points a record earns for one criterion."""
    best = 0
    for field in criterion["fields"]:
        value = record.get(field)
        if not _has(value):
            continue
        if criterion["thresholds"] is not None:
            if isinstance(value, (int, float)) and not isinstance(value, bool):
                best = max([best] + [points for at, points in criterion["thresholds"] if value >= at])
            continue
        if criterion["levels"] is not None:
            if isinstance(value, dict):
                best = max([best] + [points for key, points in criterion["levels"] if value.get(key) is True])
            continue
        if criterion["when"] is None:
            return criterion["points"]
        key, wanted = criterion["when"]
        if isinstance(value, dict) and str(value.get(key)) == wanted:
            return criterion["points"]
    return min(best, criterion["points"])


def _applies(record: dict, penalty: dict) -> bool:
    value = record.get(penalty["field"])
    return isinstance(value, dict) and value.get(penalty["penalty"]) is True


def score_event(event: dict) -> dict:
    """An Event's quality score, and how it was reached.

    Returns ``{"event_id", "score", "earned", "available", "criteria",
    "penalties"}``. ``score`` is a percentage from 0 to 100 rounded to one
    decimal place. ``criteria`` lists each criterion with its points, the points
    earned and whether it was met (earned anything). ``penalties`` lists each
    penalty with its points and whether it applied. ``earned`` is the total
    after penalties, so it can be negative; the score stops at 0.
    """
    criteria = []
    for criterion in quality_criteria():
        earned = _earned(event, criterion)
        criteria.append({
            "criterion": criterion["criterion"],
            "fields": list(criterion["fields"]),
            "points": criterion["points"],
            "earned": earned,
            "met": earned > 0,
        })
    penalties = [{**penalty, "applied": _applies(event, penalty)} for penalty in quality_penalties()]
    available = sum(c["points"] for c in criteria)
    earned = sum(c["earned"] for c in criteria) - sum(p["points"] for p in penalties if p["applied"])
    return {
        "event_id": event.get("id"),
        "score": round(100 * max(earned, 0) / available, 1) if available else 0.0,
        "earned": earned,
        "available": available,
        "criteria": criteria,
        "penalties": penalties,
    }


def score_events(events: Iterable[dict]) -> list[dict]:
    """The quality score of each Event, in the order given."""
    return [score_event(event) for event in events]


def main(argv: list[str] | None = None) -> int:
    paths = sys.argv[1:] if argv is None else argv
    if not paths:
        print(__doc__.strip().split("\n\n")[1].strip(), file=sys.stderr)
        return 2
    results = score_events(load_records(paths))
    for result in results:
        unmet = ", ".join(c["criterion"] for c in result["criteria"] if not c["met"]) or "none"
        applied = ", ".join(f"{p['penalty']} -{p['points']}" for p in result["penalties"] if p["applied"])
        print(
            f"Event {result['event_id']}: {result['score']} "
            f"({result['earned']} of {result['available']} points; not met: {unmet}"
            + (f"; penalty: {applied})" if applied else ")")
        )
    if results:
        mean = sum(result["score"] for result in results) / len(results)
        print(f"{len(results)} Event(s) scored, mean {mean:.1f}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

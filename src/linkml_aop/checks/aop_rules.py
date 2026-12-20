"""Check the rules on an AOP's Key Events that the schema cannot express.

    python -m linkml_aop.checks.aop_rules AOP_PATH EVENT_PATH

AOP_PATH is a YAML file holding one AOP, or a directory of them; EVENT_PATH is
the same for the Events they name. The records are in the schema's shape
(``Aop``; ``Event`` or ``MinEvent``). Each Key Event's level of biological
organization is read from its Event record.

For every AOP:

- the AOP has at least one Key Event, in ``events``;
- every Key Event named has an Event record, and is named once;
- the AOP has exactly one Molecular Initiating Event, and it is at the
  Molecular level;
- the AOP has at most one Adverse Outcome at each level of biological
  organization.

Exits 1 and lists every problem if any rule is broken.
"""
from __future__ import annotations

import sys
from collections import Counter
from typing import Iterable

from linkml_aop.checks.records import load_records

MIE = "MolecularInitiatingEvent"
AO = "AdverseOutcome"
MIE_LEVEL = "Molecular"


def event_levels(events: Iterable[dict]) -> dict[int, str | None]:
    """Each Event's id and its level of biological organization (None when it has none)."""
    return {event.get("id"): event.get("level_of_biological_organization") for event in events}


def check_aop(aop: dict, level_of: dict[int, str | None]) -> list[str]:
    """The rules one AOP breaks, as sentences. An AOP that breaks none returns an empty list.

    ``level_of`` maps the id of every Event that has a record to its level of
    biological organization; see ``event_levels``.
    """
    problems: list[str] = []
    members = aop.get("events") or []
    if not members:
        return ["the AOP names no Key Event"]

    for event, count in Counter(m.get("event_id") for m in members).items():
        if count > 1:
            problems.append(f"Key Event {event} is named {count} times")
    for event in dict.fromkeys(m.get("event_id") for m in members):
        if event not in level_of:
            problems.append(f"Key Event {event} has no Event record")

    mies = [m.get("event_id") for m in members if m.get("type") == MIE]
    if len(mies) != 1:
        problems.append(f"an AOP has one Molecular Initiating Event, found {len(mies)}: {mies}")
    for event in mies:
        if event in level_of and level_of[event] != MIE_LEVEL:
            problems.append(
                f"the Molecular Initiating Event {event} is at level {level_of[event]!r}, not {MIE_LEVEL}"
            )

    aos_by_level: dict[str | None, list[int]] = {}
    for m in members:
        if m.get("type") == AO and m.get("event_id") in level_of:
            aos_by_level.setdefault(level_of[m["event_id"]], []).append(m["event_id"])
    for level, events in aos_by_level.items():
        if len(events) > 1:
            problems.append(f"at most one Adverse Outcome per level, found {len(events)} at {level!r}: {events}")

    return problems


def check_aops(aops: Iterable[dict], events: Iterable[dict]) -> dict[int, list[str]]:
    """The rules each AOP breaks, keyed by AOP id. AOPs that break none are left out."""
    level_of = event_levels(events)
    found = {aop.get("id"): check_aop(aop, level_of) for aop in aops}
    return {aop_id: problems for aop_id, problems in found.items() if problems}


def main(argv: list[str] | None = None) -> int:
    paths = sys.argv[1:] if argv is None else argv
    if len(paths) != 2:
        print(__doc__.strip().split("\n\n")[1].strip(), file=sys.stderr)
        return 2
    aops = load_records([paths[0]])
    problems = check_aops(aops, load_records([paths[1]]))
    for aop_id, found in problems.items():
        for problem in found:
            print(f"ERROR AOP {aop_id}: {problem}")
    count = sum(len(found) for found in problems.values())
    print(f"{len(aops)} AOP record(s) checked, {count} problem(s).")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

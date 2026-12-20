"""Screen an Event's level of biological organization against its own description.

    python -m linkml_aop.checks.event_level PATH [PATH ...]

Each PATH is a YAML file holding one Event, or a directory of them. The records
are in the schema's shape (``Event`` or ``MinEvent``).

Both halves of the check come from the schema: the permitted levels are the
values of BiologicalOrganizationEnum, and the words the check searches for are
derived from each value's definition. Refining a definition refines the check,
with no edit here.

**This is a screening report, not a gate.** The check is a keyword search over
prose. A ``flag`` means the level and the description look inconsistent and a
person should read the Event; a ``note`` is weaker, and is worth a look only
when reviewing that Event anyway; ``unchecked`` means the Event has no
description, so nothing was compared. None is a verdict. In particular, the
check reads cue words for the level at which a change *happens*, and cannot tell
that apart from where it happens to be *measured*; a reader has to confirm it.

The rule the check rests on (AOP Developers' Handbook v2.8, Section 2): "KEs
should be defined within a particular level of biological organisation. Only
KERs should be used to transition from one level of organisation to another."
"""
from __future__ import annotations

import html
import re
import sys
from functools import lru_cache
from typing import Iterable

from linkml_runtime.utils.schemaview import SchemaView

from linkml_aop.checks.records import load_records
from linkml_aop.datamodel import MAIN_SCHEMA_PATH

FLAG = "flag"
NOTE = "note"
# The check could not be made at all: the Event has no description. Kept separate
# from NOTE so that "nothing to read" is never counted as an observation about text.
UNCHECKED = "unchecked"
SEVERITIES = (FLAG, NOTE, UNCHECKED)

CHECK = "level"
LEVEL = "level_of_biological_organization"
DESCRIPTION = "description"
LEVEL_ENUM = "BiologicalOrganizationEnum"


# ---------------------------------------------------------------------------
# Schema
# ---------------------------------------------------------------------------

@lru_cache(maxsize=1)
def schema_view() -> SchemaView:
    return SchemaView(str(MAIN_SCHEMA_PATH))


def levels() -> list[str]:
    """The permitted levels of biological organization, in schema order."""
    return list(schema_view().get_enum(LEVEL_ENUM).permissible_values)


def level_definition(level: str) -> str | None:
    """The schema's definition of one level."""
    value = schema_view().get_enum(LEVEL_ENUM).permissible_values.get(level)
    return value.description if value is not None else None


# ---------------------------------------------------------------------------
# Cue words
# ---------------------------------------------------------------------------

# The cue words are derived from the schema's own definition of each level, so
# refining a definition changes what the check looks for. Derivation is
# deliberately mechanical: take the words of the definition, drop the quoted
# examples, drop a stop list of framework and grammatical words, and match each
# remaining word with its plural.
#
# What that costs: a definition's incidental words become cues too. "described
# without regard to the cell it occurs in" puts "cell" among the Molecular cues,
# and a definition yields no cue for a term it never spells ("trachea" is not in
# the Organ definition). Both failures make the check quieter rather than
# noisier, because a flag needs the assigned level to have *no* cue.

# Words carried by the definitions that describe the framework rather than the
# biology. They would otherwise match almost any Event text.
DEFINITION_STOP_WORDS = frozenset("""
a an and are as at be been between by can for from in is it its of on or other others
rather than that the their these this to used using where which while with without within
level levels event events key sits sit occurs occur example examples such state states
unit units scale term terms list fixed permitted value values definition definitions
adverse outcome outcomes initiating regulatory toxicity test tests endpoint endpoints
apical typically mainly most also described regard mechanism inside group groups
considered individuals amount handbook says wildlife pollinator pathway pathways concern
will often demographic significance eusocial species them whose here type changes whole
increase decrease loss reduction occur
""".split())


def _cue_pattern(word: str) -> str:
    """Word-boundary pattern for one cue word, matching its plural too."""
    stem = word[:-1] if word.endswith("s") and not word.endswith(("ss", "is", "us")) else word
    return rf"\b{re.escape(stem)}(?:s|es)?\b"


@lru_cache(maxsize=1)
def level_cues() -> dict[str, list[str]]:
    """Cue patterns per level, derived from the schema's definition of each level.

    Quoted examples are excluded: they illustrate the level with particular Key
    Event titles, and their words (a receptor name, a cell type) are not
    vocabulary for the level itself.
    """
    cues: dict[str, list[str]] = {}
    for level in levels():
        without_examples = re.sub(r'"[^"]*"', " ", level_definition(level) or "")
        words: list[str] = []
        for token in re.findall(r"[A-Za-z][A-Za-z-]{3,}", without_examples.lower()):
            if token not in DEFINITION_STOP_WORDS and token not in words:
                words.append(token)
        cues[level] = [_cue_pattern(word) for word in words]
    return cues


def _plain(text: str | None) -> str:
    """Text on one line. A description is expected as plain text; markup left in it is dropped."""
    if not text:
        return ""
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", text))).strip()


def _find(patterns: Iterable[str], text: str) -> list[str]:
    """The distinct matched strings, lowercased, in order of first match."""
    found: list[str] = []
    for pattern in patterns:
        for match in re.finditer(pattern, text, flags=re.IGNORECASE):
            word = match.group(0).lower()
            if word not in found:
                found.append(word)
    return found


# ---------------------------------------------------------------------------
# The check
# ---------------------------------------------------------------------------

# Levels above which carrying a cell term is unexpected.
_ABOVE_TISSUE = {"Organ", "Individual", "Population"}


def _finding(event: dict, severity: str, message: str, field=None, evidence=None, definition=None) -> dict:
    """One finding. ``definition`` carries the schema text the check was made against."""
    return {
        "event_id": event.get("id"),
        "check": CHECK,
        "severity": severity,
        "message": message,
        "field": field,
        "evidence": evidence or [],
        "definition": definition,
    }


# Ontologies a misplaced cell term has come from, and the field such a term belongs in.
_OTHER_ONTOLOGIES = {
    "UBERON": ("UBERON, which describes organs and tissues", "organ term"),
    "GO": ("the Gene Ontology", "subcellular term"),
}


def _cell_term_notes(event: dict, level: str) -> list[dict]:
    """Notes on an Event's cell term: a term that is not a cell type, or a cell type above the tissue level.

    The first is the more telling and is reported alone. It is seen where a term
    was recorded in the wrong field, such as the organ "urinary bladder"
    (UBERON:0001255) in the cell term field of an Organ-level Event.
    """
    cell_term = event.get("cell_term") or {}
    term_id, label = cell_term.get("id"), cell_term.get("label")
    if not (term_id or label):
        return []
    shown = f'"{label}" ({term_id})' if label and term_id else f'"{label}"' if label else str(term_id)

    prefix = re.split(r"[:_]", term_id, maxsplit=1)[0].upper() if term_id else "CL"
    if prefix != "CL":
        source, field = _OTHER_ONTOLOGIES.get(prefix, (f"{prefix}, not the Cell Ontology", None))
        message = f"The cell term field holds a term that is not a cell type: {shown} is from {source}."
        if field:
            message += f" It was probably meant for the {field} field."
        return [_finding(event, NOTE, message, field="cell_term", evidence=[shown])]

    if level in _ABOVE_TISSUE:
        return [_finding(
            event, NOTE,
            f"An Event at {level} level has a cell term, {shown}. "
            "A cell term is expected at the Tissue level and below.",
            field="cell_term", evidence=[shown],
        )]
    return []


def check_level(event: dict) -> list[dict]:
    """Compare an Event's assigned level of biological organization with its description.

    Flags when the description carries cue words for other levels and none for
    the assigned one. Notes when the description carries no cue words at all
    (nothing to judge from), when the cell term field holds a term that is not a
    cell type, and when a cell type is attached to an Event above the tissue
    level. An Event with no finding is returned as an empty list.
    """
    findings: list[dict] = []
    level = event.get(LEVEL)
    valid = levels()

    if not level:
        return [_finding(event, NOTE, "No level of biological organization is assigned.", field=LEVEL)]
    if level not in valid:
        return [_finding(event, FLAG, f"Assigned level {level!r} is not a value of {LEVEL_ENUM}.",
                         field=LEVEL, evidence=valid)]

    text = _plain(event.get(DESCRIPTION))
    all_cues = level_cues()
    cues = {lvl: _find(all_cues[lvl], text) for lvl in valid}
    other = {lvl: words for lvl, words in cues.items() if lvl != level and words}

    if not text:
        findings.append(_finding(
            event, UNCHECKED,
            f"The Event has no description, so its assigned level ({level}) was not checked.",
            field=DESCRIPTION,
        ))
    elif not any(cues.values()):
        findings.append(_finding(
            event, NOTE,
            "The description has text but no level cue words, so the assigned "
            f"level ({level}) cannot be checked against it. The cue words come "
            "from the schema's definitions, so this may be a gap in them.",
            field=DESCRIPTION,
        ))
    elif not cues[level] and other:
        summary = "; ".join(f"{lvl}: {', '.join(words)}" for lvl, words in other.items())
        findings.append(_finding(
            event, FLAG,
            f"Assigned level is {level}, but the description has no {level}-level cue words "
            f"and does have cue words for other levels ({summary}). Read the description to "
            "decide whether the change happens at another level, or whether the assigned "
            "level reflects where the change is measured rather than where it happens.",
            field=DESCRIPTION,
            evidence=[f"{lvl}: {word}" for lvl, words in other.items() for word in words],
            definition=level_definition(level),
        ))

    findings.extend(_cell_term_notes(event, level))
    return findings


SCREEN_METHOD = "Keyword screen: the linkml-aop Event level check, with no reader's review."
LEVEL_FITS = "LEVEL_FITS"
LEVEL_DISPUTED = "LEVEL_DISPUTED"
LEVEL_UNCONFIRMED = "LEVEL_UNCONFIRMED"


def screen_level(event: dict, screened_on: str | None = None) -> dict:
    """The LoBO screening result for an Event, from the Event level check.

    Returns a ``KeyEventLoBOScreening`` to put in the Event's ``lobo_screening``:

    - ``LEVEL_DISPUTED`` when the check flags the description against the level.
    - ``LEVEL_UNCONFIRMED`` when the check could not judge: no description, a
      description with no cue words, or no valid level assigned.
    - ``LEVEL_FITS`` otherwise: the description has cue words for the assigned
      level, or for no other level.

    ``method`` says the outcome comes from the keyword screen alone, so it can be
    told apart from one a reader reached. ``note`` carries the finding that
    decided a disputed or unconfirmed outcome. A note about the cell term does
    not change the outcome; it is about the term, not the level.
    """
    outcome, note = LEVEL_FITS, None
    for finding in check_level(event):
        if finding["field"] == DESCRIPTION and finding["severity"] == FLAG:
            outcome, note = LEVEL_DISPUTED, finding["message"]
            break
        if finding["field"] in (DESCRIPTION, LEVEL):
            outcome, note = LEVEL_UNCONFIRMED, finding["message"]
    result = {"outcome": outcome}
    if screened_on:
        result["screened_on"] = str(screened_on)
    result["method"] = SCREEN_METHOD
    if note:
        result["note"] = note
    return result


def check_events(events: Iterable[dict]) -> dict:
    """Run the check on a collection of Events.

    Returns ``{"findings": [...], "summary": {...}}``. The summary counts the
    Events read, those with a flag, those that could not be checked for want of a
    description, and the findings by severity.
    """
    events = list(events)
    findings = [finding for event in events for finding in check_level(event)]
    by_severity = {severity: 0 for severity in SEVERITIES}
    for finding in findings:
        by_severity[finding["severity"]] += 1
    summary = {
        "events_read": len(events),
        "events_with_flags": len({f["event_id"] for f in findings if f["severity"] == FLAG}),
        "events_unchecked": len({f["event_id"] for f in findings if f["severity"] == UNCHECKED}),
        "findings_by_severity": by_severity,
    }
    return {"findings": findings, "summary": summary}


def main(argv: list[str] | None = None) -> int:
    """Print the screening report. Exits 0 whatever it finds: the report is not a gate."""
    paths = sys.argv[1:] if argv is None else argv
    if not paths:
        print(__doc__.strip().split("\n\n")[1].strip(), file=sys.stderr)
        return 2
    result = check_events(load_records(paths))
    for finding in result["findings"]:
        print(f"{finding['severity'].upper()} Event {finding['event_id']}: {finding['message']}")
    summary = result["summary"]
    print(
        f"{summary['events_read']} Event(s) read, {summary['events_with_flags']} flagged, "
        f"{summary['events_unchecked']} with no description to check."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())

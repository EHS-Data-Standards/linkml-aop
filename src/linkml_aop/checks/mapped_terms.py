"""Check the ontology terms that enum values name in their mappings.

    python -m linkml_aop.checks.mapped_terms            # offline, against term_cache/
    python -m linkml_aop.checks.mapped_terms --refresh  # look up terms not yet recorded

linkml-term-validator checks the ``meaning`` of an enum value: the term exists and
carries the value's name as its label. It does not look at a value's mappings
(``related_mappings``, ``exact_mappings`` and the like), and it does not report a
term that its ontology has made obsolete. This check covers that gap. Every term a
permissible value maps to must exist in its ontology and must not be obsolete.

Like the term validator in ``just test``, the check runs offline. It reads
``term_cache/mappings/terms.csv``, which records for each mapped term its label
and whether it is obsolete. ``--refresh`` looks up, through the Ontology Lookup
Service, any mapped term the file does not hold yet, and adds it; terms already
recorded are left as they are. To look every term up again, delete the file first
(``just rebuild-term-cache`` does).

An obsolete term fails the check whether it was obsolete when first recorded or a
rebuild of the cache found it so later.
"""
from __future__ import annotations

import csv
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from linkml_runtime.utils.schemaview import SchemaView

from linkml_aop.datamodel import MAIN_SCHEMA_PATH

CACHE_PATH = Path("term_cache/mappings/terms.csv")
FIELDS = ["curie", "label", "obsolete", "replaced_by", "retrieved_at"]
MAPPING_SLOTS = (
    "mappings",
    "exact_mappings",
    "close_mappings",
    "related_mappings",
    "narrow_mappings",
    "broad_mappings",
)
OLS_TERMS = "https://www.ebi.ac.uk/ols4/api/ontologies/{ontology}/terms?obo_id={curie}"


@dataclass(frozen=True)
class Term:
    curie: str
    label: str
    obsolete: bool
    replaced_by: str = ""


def mapped_terms(schema_path: str | Path = MAIN_SCHEMA_PATH) -> dict[str, list[str]]:
    """Return each CURIE that an enum value maps to, with the values that use it.

    A value is named ``Enum.value``. The result is sorted by CURIE.
    """
    view = SchemaView(str(schema_path))
    found: dict[str, list[str]] = {}
    for enum_name, enum in view.all_enums().items():
        for value_name, value in enum.permissible_values.items():
            for slot in MAPPING_SLOTS:
                for curie in getattr(value, slot, None) or []:
                    found.setdefault(str(curie), []).append(f"{enum_name}.{value_name}")
    return dict(sorted(found.items()))


def read_cache(path: Path = CACHE_PATH) -> dict[str, Term]:
    if not path.exists():
        return {}
    with path.open(newline="", encoding="utf-8") as handle:
        return {
            row["curie"]: Term(row["curie"], row["label"], row["obsolete"] == "true", row["replaced_by"])
            for row in csv.DictReader(handle)
        }


def append_to_cache(terms: list[Term], path: Path = CACHE_PATH) -> None:
    """Add rows for newly looked-up terms, keeping the existing rows as they are."""
    path.parent.mkdir(parents=True, exist_ok=True)
    is_new = not path.exists()
    stamp = datetime.now().isoformat()
    with path.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, lineterminator="\n")
        if is_new:
            writer.writeheader()
        for term in terms:
            writer.writerow({
                "curie": term.curie,
                "label": term.label,
                "obsolete": "true" if term.obsolete else "false",
                "replaced_by": term.replaced_by,
                "retrieved_at": stamp,
            })


def look_up(curie: str) -> Term | None:
    """Look one term up in the Ontology Lookup Service. None if it has no such term."""
    ontology = curie.split(":", 1)[0].lower()
    url = OLS_TERMS.format(ontology=urllib.parse.quote(ontology), curie=urllib.parse.quote(curie))
    try:
        with urllib.request.urlopen(url, timeout=60) as response:
            found = json.load(response).get("_embedded", {}).get("terms", [])
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return None
        raise
    if not found:
        return None
    term = found[0]
    replaced_by = (term.get("term_replaced_by") or "").replace("_", ":", 1)
    return Term(curie, term.get("label") or "", bool(term.get("is_obsolete")), replaced_by)


def check(mapped: dict[str, list[str]], cache: dict[str, Term]) -> list[str]:
    """Return one problem for each mapped term that is unrecorded or obsolete."""
    problems = []
    for curie, used_by in mapped.items():
        where = ", ".join(used_by)
        term = cache.get(curie)
        if term is None:
            problems.append(
                f"{curie} (mapped from {where}) is not recorded in the term cache; "
                "run `just refresh-term-cache`"
            )
        elif term.obsolete:
            replacement = f"; its ontology replaces it with {term.replaced_by}" if term.replaced_by else ""
            problems.append(f"{curie} \"{term.label}\" (mapped from {where}) is obsolete{replacement}")
    return problems


def refresh(mapped: dict[str, list[str]], path: Path = CACHE_PATH) -> list[str]:
    """Look up the mapped terms the cache does not hold. Return the CURIEs not found."""
    cache = read_cache(path)
    added, missing = [], []
    for curie in mapped:
        if curie in cache:
            continue
        term = look_up(curie)
        if term is None:
            missing.append(curie)
        else:
            added.append(term)
    if added:
        append_to_cache(added, path)
    return missing


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args not in ([], ["--refresh"]):
        print(__doc__.strip().split("\n\n")[1].strip(), file=sys.stderr)
        return 2
    mapped = mapped_terms()
    total = len(mapped)
    problems = []
    if args:
        for curie in refresh(mapped):
            used_by = ", ".join(mapped.pop(curie))
            problems.append(f"{curie} (mapped from {used_by}) does not exist in its ontology")
    problems += check(mapped, read_cache())
    for problem in problems:
        print(f"ERROR {problem}")
    print(f"{total} mapped term(s) checked, {len(problems)} problem(s).")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

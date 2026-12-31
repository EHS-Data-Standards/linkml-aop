"""The mapped terms check: every term an enum value maps to exists and is not obsolete."""
from linkml_aop.checks.mapped_terms import Term, append_to_cache, check, mapped_terms, read_cache

SCHEMA = """\
id: http://example.org/t
name: t
prefixes:
  linkml: https://w3id.org/linkml/
  PATO: http://purl.obolibrary.org/obo/PATO_
imports:
  - linkml:types
enums:
  ActionEnum:
    permissible_values:
      decreased:
        meaning: PATO:0102004
        related_mappings:
          - PATO:0001997
          - PATO:0000911
      abnormal:
        exact_mappings:
          - PATO:0000460
      slowed:
        related_mappings:
          - PATO:0000911
      plain:
"""

AMOUNT = Term("PATO:0001997", "decreased amount", False)
RATE = Term("PATO:0000911", "decreased rate", False)
ABNORMAL = Term("PATO:0000460", "abnormal", False)


def schema(tmp_path):
    path = tmp_path / "t.yaml"
    path.write_text(SCHEMA)
    return path


def test_mapped_terms_collects_every_mapping_slot_and_not_the_meaning(tmp_path):
    assert mapped_terms(schema(tmp_path)) == {
        "PATO:0000460": ["ActionEnum.abnormal"],
        "PATO:0000911": ["ActionEnum.decreased", "ActionEnum.slowed"],
        "PATO:0001997": ["ActionEnum.decreased"],
    }


def test_recorded_live_terms_raise_no_problem(tmp_path):
    cache = {term.curie: term for term in (AMOUNT, RATE, ABNORMAL)}
    assert check(mapped_terms(schema(tmp_path)), cache) == []


def test_a_term_missing_from_the_cache_is_a_problem(tmp_path):
    cache = {term.curie: term for term in (AMOUNT, ABNORMAL)}
    [problem] = check(mapped_terms(schema(tmp_path)), cache)
    assert "PATO:0000911" in problem
    assert "ActionEnum.decreased, ActionEnum.slowed" in problem
    assert "refresh-term-cache" in problem


def test_an_obsolete_term_is_a_problem_and_names_its_replacement(tmp_path):
    obsolete = Term("PATO:0001997", "obsolete decreased amount", True, "PATO:0102004")
    cache = {term.curie: term for term in (obsolete, RATE, ABNORMAL)}
    [problem] = check(mapped_terms(schema(tmp_path)), cache)
    assert "PATO:0001997" in problem and "is obsolete" in problem and "PATO:0102004" in problem


def test_the_cache_keeps_its_rows_when_terms_are_added(tmp_path):
    path = tmp_path / "mappings" / "terms.csv"
    append_to_cache([AMOUNT], path)
    first = path.read_text()
    append_to_cache([Term("PATO:0002301", "obsolete decreased quality", True, "PATO:0102004")], path)
    assert path.read_text().startswith(first)
    assert read_cache(path) == {
        "PATO:0001997": AMOUNT,
        "PATO:0002301": Term("PATO:0002301", "obsolete decreased quality", True, "PATO:0102004"),
    }


def test_the_schema_maps_only_to_recorded_live_terms():
    """The real schema against the committed cache, as `just test` runs it."""
    assert check(mapped_terms(), read_cache()) == []

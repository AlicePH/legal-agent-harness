"""Поисковые параметры инструмента загрузки НПА. Сеть не используется."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "pravo_scraper", ROOT / "tools" / "pravo_scraper.py"
)
scraper = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(scraper)


def _query(*argv):
    parser = scraper.build_parser()
    args = parser.parse_args([*argv, "--output", "out"])
    scraper.validate_args(parser, args)
    return scraper.build_query(parser, args)


def test_query_search_by_name_dates_and_types():
    query = _query(
        "--query",
        "Гражданский кодекс",
        "--document-date-from",
        "2020-01-01",
        "--document-date-to",
        "2024-12-31",
        "--document-types",
        "1,2",
    )
    assert query["Name"] == "Гражданский кодекс"
    assert query["DocumentDateFrom"] == "01.01.2020"
    assert query["DocumentDateTo"] == "31.12.2024"
    assert query["DocumentTypes"] == "1,2"


def test_published_period_still_works():
    query = _query("--published-from", "2022-12-01", "--published-to", "2022-12-31")
    assert query["PublishDateFrom"] == "01.12.2022"
    assert query["PublishDateTo"] == "31.12.2022"
    assert "Name" not in query


def test_empty_query_is_rejected():
    parser = scraper.build_parser()
    args = parser.parse_args(["--query", "  ", "--output", "out"])
    with pytest.raises(SystemExit):
        scraper.validate_args(parser, args)


def test_non_numeric_document_type_is_rejected():
    parser = scraper.build_parser()
    args = parser.parse_args(
        ["--query", "закон", "--document-types", "1,два", "--output", "out"]
    )
    with pytest.raises(SystemExit):
        scraper.validate_args(parser, args)


def test_document_date_period_requires_both_ends():
    parser = scraper.build_parser()
    args = parser.parse_args(
        ["--query", "закон", "--document-date-from", "2020-01-01", "--output", "out"]
    )
    with pytest.raises(SystemExit):
        scraper.validate_args(parser, args)
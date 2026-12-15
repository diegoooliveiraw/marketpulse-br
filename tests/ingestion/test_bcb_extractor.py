
from datetime import date

from src.ingestion.bcb.sgs_extractor import (
    SERIES,
    fetch_series,
)


def test_series_configuration():
    assert "selic_meta" in SERIES
    assert "ipca" in SERIES
    assert "usd_brl" in SERIES


def test_series_codes():
    assert SERIES["selic_meta"]["code"] == 432
    assert SERIES["ipca"]["code"] == 433
    assert SERIES["usd_brl"]["code"] == 1


def test_fetch_series_returns_list():
    data = fetch_series(
        series_code=433,
        start_date=date(2025, 1, 1),
        end_date=date(2025, 12, 31),
    )

    assert isinstance(data, list)

    for record in data:
        assert "data" in record
        assert "valor" in record

import json
import requests

from datetime import date, datetime
from pathlib import Path


BASE_URL = "https://api.bcb.gov.br/dados/serie/bcdata.sgs"

PROJECT_ROOT = Path(__file__).resolve().parents[3]

BRONZE_PATH = PROJECT_ROOT / "data" / "bronze" / "bcb" / "sgs"

SERIES = {
    "selic_meta": {
        "code": 432,
        "description": "Meta Selic definida pelo COPOM",
    },
    "ipca": {
        "code": 433,
        "description": "IPCA - variacao mensal",
    },
    "usd_brl": {
        "code": 1,
        "description": "Dolar comercial - cotacao de venda",
    },
}


def fetch_series(
    series_code: int,
    start_date: date,
    end_date: date,
) -> list[dict]:

    url = f"{BASE_URL}.{series_code}/dados"

    params = {
        "formato": "json",
        "dataInicial": start_date.strftime("%d/%m/%Y"),
        "dataFinal": end_date.strftime("%d/%m/%Y"),
    }

    response = requests.get(
        url,
        params=params,
        timeout=30,
    )

    response.raise_for_status()

    data = response.json()

    if not isinstance(data, list):
        raise ValueError("Resposta inesperada da API do BCB.")

    return data


def save_raw_data(
    series_name: str,
    series_code: int,
    data: list[dict],
    start_date: date,
    end_date: date,
) -> Path:

    extracted_at = datetime.now().astimezone()

    timestamp = extracted_at.strftime("%Y%m%dT%H%M%S")

    output_dir = (
        BRONZE_PATH
        / f"series_{series_code}"
        / f"ingestion_date={extracted_at:%Y-%m-%d}"
    )

    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / f"{timestamp}.json"

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            ensure_ascii=False,
            indent=4,
        )

    manifest = {
        "source": "Banco Central do Brasil - SGS",
        "series_name": series_name,
        "series_code": series_code,
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "extracted_at": extracted_at.isoformat(),
        "records_count": len(data),
        "file": output_file.name,
    }

    manifest_file = output_dir / f"{timestamp}_manifest.json"

    with manifest_file.open("w", encoding="utf-8") as file:
        json.dump(
            manifest,
            file,
            ensure_ascii=False,
            indent=4,
        )

    return output_file


def extract_series(
    series_name: str,
    start_date: date,
    end_date: date,
) -> Path:

    if series_name not in SERIES:
        raise ValueError(f"Serie nao cadastrada: {series_name}")

    if start_date > end_date:
        raise ValueError("A data inicial nao pode ser posterior a final.")

    series = SERIES[series_name]

    print(f"Iniciando extracao: {series_name}")

    data = fetch_series(
        series_code=series["code"],
        start_date=start_date,
        end_date=end_date,
    )

    output_file = save_raw_data(
        series_name=series_name,
        series_code=series["code"],
        data=data,
        start_date=start_date,
        end_date=end_date,
    )

    print(f"Registros coletados: {len(data)}")
    print(f"Arquivo salvo: {output_file}")

    return output_file


if __name__ == "__main__":

    start = date(2025, 1, 1)
    end = date.today()

    for series_name in SERIES:
        extract_series(
            series_name=series_name,
            start_date=start,
            end_date=end,
        )
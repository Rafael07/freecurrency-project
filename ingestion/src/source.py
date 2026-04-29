import dlt
import requests
import os
from dlt.sources import DltResource
from dlt.destinations import filesystem
from dotenv import load_dotenv
from datetime import datetime, timezone
from typing import Iterator

load_dotenv()

DEFAULT_CURRENCIES = os.environ["DEFAULT_CURRENCIES"]
@dlt.resource(name="latest_rates", write_disposition="append")
def latest_rates(api_key: str, base_currency: str, currencies: str) -> Iterator[dict]:   
    API_ENDPOINT = os.environ["API_ENDPOINT"]
    response = requests.get(
        API_ENDPOINT,
        params={
            "apikey": api_key,
            "base_currency": base_currency,
            "currencies": currencies
        },
        timeout=30,
    )

    response.raise_for_status()

    data = response.json().get("data", {})
    extracted_at = datetime.now(timezone.utc).isoformat()

    for target_currency, rate in data.items():
        yield {
            "base_currency": base_currency,
            "target_currency": target_currency,
            "rate": rate,
            "extracted_at": extracted_at,
        }

@dlt.source(name="freecurrency")
def freecurrency_source(
    api_key: str,
    base_currency: str = "BRL",
    currencies: str = DEFAULT_CURRENCIES,
) -> DltResource:
    """
    Source dlt que expõe as cotações mais recentes da FreeCurrency API.

    Args:
        api_key: Chave da API. Lida de SOURCES__FREECURRENCY__API_KEY.
        base_currency: Moeda base para as cotações (default USD).
        currencies: Moedas alvo separadas por vírgula.
    """
    return latest_rates(api_key=api_key, base_currency=base_currency, currencies=currencies)

if __name__ == "__main__":
    load_dotenv()
    api_key = os.environ["API_KEY"]

    destination = filesystem(bucket_url="data")

    pipeline_local = dlt.pipeline(
        pipeline_name="freecurrency_pipeline",
        destination=destination,
        dataset_name="latest",
    )
    load_info = pipeline_local.run(freecurrency_source(api_key=api_key))
    print(load_info)
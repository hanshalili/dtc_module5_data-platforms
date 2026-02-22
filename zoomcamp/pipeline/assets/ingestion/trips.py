"""@bruin
name: ingestion.trips
type: python
image: python:3.11
connection: duckdb-default

materialization:
  type: table
  strategy: append

columns:
  - name: pickup_datetime
    type: timestamp
    description: "When the meter was engaged"
  - name: dropoff_datetime
    type: timestamp
    description: "When the meter was disengaged"
@bruin"""

# imports needed for ingestion
# - dependencies are pinned in `requirements.txt`
# Docs: https://getbruin.com/docs/bruin/assets/python
import os
import json
from datetime import datetime
import pandas as pd
import requests
from dateutil.relativedelta import relativedelta
from io import BytesIO


def materialize():
    """
    Ingest raw parquet files from the TLC public endpoint based on the
    pipeline window and taxi types variable. The resulting DataFrame is
    returned and will be written via Bruin's Python materialization logic.
    """

    # window dates
    start = os.environ.get("BRUIN_START_DATE")
    end = os.environ.get("BRUIN_END_DATE")
    if not start or not end:
        raise ValueError("BRUIN_START_DATE and BRUIN_END_DATE must be set")
    start_date = datetime.fromisoformat(start)
    end_date = datetime.fromisoformat(end)

    # pipeline variables
    vars_json = os.environ.get("BRUIN_VARS", "{}")
    vars_dict = json.loads(vars_json)
    taxi_types = vars_dict.get("taxi_types", ["yellow"])

    dfs = []
    current = datetime(start_date.year, start_date.month, 1)
    while current <= end_date:
        year = current.year
        month = current.month
        for taxi in taxi_types:
            url = (
                f"https://d37ci6vzurychx.cloudfront.net/trip-data/"
                f"{taxi}_tripdata_{year:04d}-{month:02d}.parquet"
            )
            try:
                resp = requests.get(url)
                resp.raise_for_status()
            except requests.HTTPError as exc:
                status = getattr(exc.response, "status_code", None)
                # 403/404 means the file isn't published yet or doesn't exist;
                # skip silently but log for visibility.  Other errors bubble up.
                if status in (403, 404):
                    print(f"warning: no data found at {url} (status {status}), skipping")
                    continue
                else:
                    raise
            df = pd.read_parquet(BytesIO(resp.content))
            df["taxi_type"] = taxi
            df["extracted_at"] = datetime.utcnow()
            dfs.append(df)
        current += relativedelta(months=1)

    if dfs:
        result = pd.concat(dfs, ignore_index=True)
    else:
        result = pd.DataFrame()

    return result
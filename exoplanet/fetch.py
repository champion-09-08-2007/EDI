import io

import lightkurve as lk
import pandas as pd
import requests

from config import EXOPLANET_ARCHIVE_TAP_URL, KOI_COLUMNS, LIGHT_CURVE_AUTHOR, LIGHT_CURVE_TARGET


def fetch_koi_table():
    query = "select " + ",".join(KOI_COLUMNS) + " from cumulative"
    response = requests.get(
        EXOPLANET_ARCHIVE_TAP_URL,
        params={"query": query, "format": "csv"},
        timeout=60,
    )
    response.raise_for_status()

    table = pd.read_csv(io.StringIO(response.text))
    if table.empty:
        raise RuntimeError("NASA Exoplanet Archive returned an empty KOI table")

    return table


def fetch_light_curve(target_name=LIGHT_CURVE_TARGET, author=LIGHT_CURVE_AUTHOR):
    search_result = lk.search_lightcurve(target_name, author=author, cadence="long")
    if len(search_result) == 0:
        raise RuntimeError(f"No light curves found on MAST for target '{target_name}'")

    light_curve_collection = search_result.download_all()
    return light_curve_collection.stitch()

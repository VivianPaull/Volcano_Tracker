import json
from pathlib import Path

import pandas as pd

from data_processing import load_jma_data
from geocoding import geocode_volcanoes
from seismic import analyze_seismic_activity


DATA_DIR = Path(__file__).resolve().parent / "data"
OUTPUT_DIR = Path(__file__).resolve().parent / "output"

DAYS_BACK = 1200
RADIUS_KM = 300
MIN_MAG = 5.5


def main():
    OUTPUT_DIR.mkdir(exist_ok=True)

    # Load and process JMA data
    df = load_jma_data(DATA_DIR)

    print(f"Loaded {len(df)} volcanoes.")

    # Geocode volcanoes
    df = geocode_volcanoes(df, DATA_DIR)

    print(f"Geocoded {df['lat'].notna().sum()} volcanoes.")

    df.to_csv(
        OUTPUT_DIR / "jma_volcanoes_geocoded.csv",
        index=False
    )

    # Analyze surrounding seismic activity
    df = analyze_seismic_activity(
        df,
        radius_km=RADIUS_KM,
        days_back=DAYS_BACK,
        min_mag=MIN_MAG
    )

    df.to_csv(
        OUTPUT_DIR / "volcanoes_with_usgs_quakes.csv",
        index=False
    )

    # Generate JSON output
    result_json = {}

    for _, row in df.iterrows():
        key = row["english_name"]

        if pd.isna(row["lat"]) or pd.isna(row["lon"]):
            result_json[key] = {"status": "unresolved"}
        else:
            activity = row["usgs_weighted_activity"]

            result_json[key] = {
                "usgs_weighted_activity": (
                    None if pd.isna(activity) else float(activity)
                )
            }

    with open(
        OUTPUT_DIR / "volcanoes_with_usgs_quakes.json",
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(result_json, file, ensure_ascii=False, indent=2)

    print("Analysis complete.")


if __name__ == "__main__":
    main()
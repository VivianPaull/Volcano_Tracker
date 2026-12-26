import json
import re
import pandas as pd
import numpy as np

def normalize_name(x):
    if pd.isna(x):
        return np.nan
    x = str(x).strip().lower()
    x = x.replace("mt.", "mount")
    x = x.replace("mt ", "mount ")
    x = x.replace("-", " ")
    x = re.sub(r"[(),]", " ", x)
    x = re.sub(r"\s+", " ", x).strip()
    return x

def match_status_info(name_norm, status_rows):
    if pd.isna(name_norm):
        return pd.Series([np.nan, np.nan])

    for item in sorted(status_rows, key=lambda x: len(x["match_key_norm"]), reverse=True):
        if item["match_key_norm"] in name_norm:
            return pd.Series([item["jma_level_text"], item["latest_update_date"]])

    return pd.Series([pd.NA, pd.NaT])

def load_jma_data(data_dir):
    text = (data_dir / "jma_volcanoes.txt").read_text(
        encoding="utf-8"
    )

    text = re.sub(
        r"^日本の111の活火山\s+111 Active Volcanoes in Japan\s*",
        "",
        text
    )

    parts = re.split(r"(?<!\d)(?=\d+\s)", text)

    rows = []

    for part in parts:
        part = part.strip()

        if not part:
            continue

        m = re.match(
            r"^(\d+)\s+(.+?)\s+([A-Za-z0-9\-\(\)\.,'\/ ]+)$",
            part
        )

        if m:
            number = int(m.group(1))
            japanese_name = m.group(2).strip()
            english_name = m.group(3).strip()

            # Handle unusual bilingual formatting
            if number == 100:
                japanese_name = "西表島北北東 海底火山"
                english_name = "Submarine Volcano NNE of Iriomotejima"

            rows.append((number, japanese_name, english_name))

    df = pd.DataFrame(
        rows,
        columns=["jma_number", "japanese_name", "english_name"]
    )

    df["name_norm"] = df["english_name"].apply(normalize_name)

    with open(
        data_dir / "jma_status_snapshot.json",
        encoding="utf-8"
    ) as file:
        status_info = json.load(file)

    for item in status_info:
        item["match_key_norm"] = normalize_name(item["match_key"])

    df[["jma_level_text", "latest_update_date"]] = (
        df["name_norm"].apply(
            lambda x: match_status_info(x, status_info)
        )
    )

    df["latest_update_date"] = pd.to_datetime(
        df["latest_update_date"], errors="coerce"
    )

    df["jma_level_num"] = pd.to_numeric(
        df["jma_level_text"], errors="coerce"
    )

    return df
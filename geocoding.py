import json
import pandas as pd
import requests

from data_processing import normalize_name

def generate_name_variants(name):
    variants = [
        f"{name}, Japan",
        f"{name} volcano, Japan",
        name.replace("-", " ") + ", Japan",
    ]

    if name.endswith("san"):
        base = name[:-3]
        variants.extend([
            f"Mount {base}, Japan",
            f"{base}-san, Japan",
        ])

    if name.endswith("dake"):
        base = name[:-4]
        variants.extend([
            f"Mount {base}, Japan",
            f"{base}-dake, Japan",
        ])

    if name.endswith("jima"):
        base = name[:-4]
        variants.extend([
            f"{base}jima, Japan",
            f"{base}-jima, Japan",
            f"{base} island, Japan",
        ])

    seen = set()
    out = []
    for v in variants:
        if v not in seen:
            seen.add(v)
            out.append(v)
    return out

def geocode_one_query(query):
    url = "https://geocoding-api.open-meteo.com/v1/search"
    params = {
        "name": query,
        "count": 10,
        "language": "en",
        "format": "json",
    }

    r = requests.get(url, params=params, timeout=30)
    r.raise_for_status()
    data = r.json()
    results = data.get("results", [])

    if not results:
        return None

    japan_matches = [
        x for x in results
        if str(x.get("country", "")).lower() == "japan"
    ]
    candidates = japan_matches if japan_matches else results

    query_norm = normalize_name(query)

    scored = []
    for x in candidates:
        full_text = " ".join([
            str(x.get("name", "")),
            str(x.get("admin1", "")),
            str(x.get("admin2", "")),
            str(x.get("admin3", "")),
            str(x.get("admin4", "")),
            str(x.get("country", "")),
        ])
        full_norm = normalize_name(full_text)

        score = 0
        if any(token in full_norm for token in query_norm.split()):
            score += 1
        if any(term in full_norm for term in [
            "mount", "volcano", "jima", "shima", "rocks",
            "seamount", "caldera", "dake", "san"
        ]):
            score += 1

        scored.append((score, x))

    scored.sort(key=lambda t: t[0], reverse=True)
    best_score, best = scored[0]

    if best_score == 0:
        return None

    return {
        "lat": best.get("latitude"),
        "lon": best.get("longitude"),
        "display_name": best.get("name"),
        "country": best.get("country"),
        "query_used": query,
    }

def geocode_with_candidates(row, candidate_query_map):
    name = row["english_name"]
    queries = []

    if name in candidate_query_map:
        queries.extend(candidate_query_map[name])

    alias_query = row["geocode_query"]
    if pd.notna(alias_query):
        queries.append(alias_query)

    queries.extend(generate_name_variants(name))

    seen = set()
    deduped_queries = []
    for q in queries:
        if q not in seen:
            seen.add(q)
            deduped_queries.append(q)

    for q in deduped_queries:
        try:
            result = geocode_one_query(q)
            if result is not None:
                return pd.Series(result)
        except Exception as e:
            print(f"Error for {name} using '{q}': {e}")

    return pd.Series({
        "lat": pd.NA,
        "lon": pd.NA,
        "display_name": pd.NA,
        "country": pd.NA,
        "query_used": pd.NA,
    })

def geocode_with_retry_queries(row, retry_query_map):
    name = row["english_name"]
    queries = retry_query_map.get(name, [])

    for q in queries:
        try:
            result = geocode_one_query(q)
            if result is not None:
                return pd.Series(result)
        except Exception as e:
            print(f"Retry error for {name} using '{q}': {e}")

    return pd.Series({
        "lat": pd.NA,
        "lon": pd.NA,
        "display_name": pd.NA,
        "country": pd.NA,
        "query_used": pd.NA,
    })

def geocode_volcanoes(df, data_dir):
    df = df.copy()

    with open(
        data_dir / "geocoding_aliases.json",
        encoding="utf-8"
    ) as file:
        maps = json.load(file)

    alias_map = maps["alias_map"]
    candidate_query_map = maps["candidate_query_map"]
    retry_query_map = maps["retry_query_map"]

    df["geocode_query"] = (
        df["english_name"]
        .map(alias_map)
        .fillna(df["english_name"] + ", Japan")
    )

    columns = [
        "lat", "lon", "display_name", "country", "query_used"
    ]

    for col in columns:
        if col not in df.columns:
            df[col] = pd.NA

    # Pass 1: Initial geocoding
    mask = df["lat"].isna()

    if mask.any():
        df.loc[mask, columns] = df.loc[mask].apply(
            lambda row: geocode_with_candidates(
                row, candidate_query_map
            ),
            axis=1
        )

    # Pass 2: Retry unresolved volcanoes
    mask = (
        df["english_name"].isin(retry_query_map)
        & df["lat"].isna()
    )

    if mask.any():
        df.loc[mask, columns] = df.loc[mask].apply(
            lambda row: geocode_with_retry_queries(
                row, retry_query_map
            ),
            axis=1
        )

    return df
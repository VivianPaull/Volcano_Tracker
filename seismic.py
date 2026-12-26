import math
from datetime import datetime, timedelta, timezone

import pandas as pd
import requests

def haversine_km(lat1, lon1, lat2, lon2):
    r = 6371.0
    p1 = math.radians(lat1)
    p2 = math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)

    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))

def get_usgs_nearby_quakes(lat, lon, radius_km=300, days_back=1200, min_mag=5.5):
    url = "https://earthquake.usgs.gov/fdsnws/event/1/query"

    end_dt = datetime.now(timezone.utc)
    start_dt = end_dt - timedelta(days=days_back)

    params = {
        "format": "geojson",
        "starttime": start_dt.strftime("%Y-%m-%dT%H:%M:%S"),
        "endtime": end_dt.strftime("%Y-%m-%dT%H:%M:%S"),
        "latitude": lat,
        "longitude": lon,
        "maxradiuskm": radius_km,
        "minmagnitude": min_mag,
        "orderby": "time",
        "limit": 20000,
        "eventtype": "earthquake",
    }

    try:
        r = requests.get(url, params=params, timeout=60)
        r.raise_for_status()
        data = r.json()
        features = data.get("features", [])

        if not features:
            return pd.Series({
                "usgs_quake_count": 0,
                "usgs_max_mag": pd.NA,
                "usgs_mean_mag": pd.NA,
                "usgs_days_since_last_quake": pd.NA,
                "usgs_min_distance_km": pd.NA,
                "usgs_weighted_activity": 0.0,
            })

        mags = []
        quake_times = []
        distances = []
        weighted_score = 0.0

        for f in features:
            props = f.get("properties", {})
            geom = f.get("geometry", {})

            mag = props.get("mag")
            time_ms = props.get("time")
            coords = geom.get("coordinates", [])

            if mag is None or len(coords) < 2:
                continue

            quake_lon = coords[0]
            quake_lat = coords[1]

            d = haversine_km(lat, lon, quake_lat, quake_lon)

            mags.append(mag)
            distances.append(d)
            
            SOFTENING_KM = 1.0
            weighted_score += mag / (d**2 + SOFTENING_KM**2)

            if time_ms is not None:
                quake_times.append(pd.to_datetime(time_ms, unit="ms", utc=True))

        if not mags:
            return pd.Series({
                "usgs_quake_count": 0,
                "usgs_max_mag": pd.NA,
                "usgs_mean_mag": pd.NA,
                "usgs_days_since_last_quake": pd.NA,
                "usgs_min_distance_km": pd.NA,
                "usgs_weighted_activity": 0.0,
            })

        if quake_times:
            most_recent = max(quake_times)
            days_since = (pd.Timestamp.now(tz="UTC") - most_recent).total_seconds() / 86400
        else:
            days_since = pd.NA

        return pd.Series({
            "usgs_quake_count": int(len(mags)),
            "usgs_max_mag": float(max(mags)),
            "usgs_mean_mag": float(sum(mags) / len(mags)),
            "usgs_days_since_last_quake": days_since,
            "usgs_min_distance_km": float(min(distances)) if distances else pd.NA,
            "usgs_weighted_activity": float(weighted_score),
        })

    except Exception as e:
        print(f"USGS error for ({lat}, {lon}): {e}")
        return pd.Series({
            "usgs_quake_count": pd.NA,
            "usgs_max_mag": pd.NA,
            "usgs_mean_mag": pd.NA,
            "usgs_days_since_last_quake": pd.NA,
            "usgs_min_distance_km": pd.NA,
            "usgs_weighted_activity": pd.NA,
        })

def analyze_seismic_activity(
    df,
    radius_km=300,
    days_back=1200,
    min_mag=5.5
):
    df = df.copy()

    df["lat"] = pd.to_numeric(df["lat"], errors="coerce")
    df["lon"] = pd.to_numeric(df["lon"], errors="coerce")

    columns = [
        "usgs_quake_count",
        "usgs_max_mag",
        "usgs_mean_mag",
        "usgs_days_since_last_quake",
        "usgs_min_distance_km",
        "usgs_weighted_activity"
    ]

    for col in columns:
        df[col] = pd.NA

    mask = df["lat"].notna() & df["lon"].notna()

    if mask.any():
        df.loc[mask, columns] = df.loc[mask].apply(
            lambda row: get_usgs_nearby_quakes(
                row["lat"],
                row["lon"],
                radius_km=radius_km,
                days_back=days_back,
                min_mag=min_mag
            ),
            axis=1
        )

    return df
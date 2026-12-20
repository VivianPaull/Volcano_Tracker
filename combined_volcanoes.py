import json
import math
from datetime import datetime, timedelta, timezone

import pandas as pd
import numpy as np
import re
import requests

text = """日本の111の活火山 111 Active Volcanoes in Japan 1 知床硫黄山 Shiretoko-Iozan 2 羅臼岳 Rausudake 3 天頂山 Tenchozan 4 摩周 Mashu 5 アトサヌプリ Atosanupuri 6 雄阿寒岳 Oakandake 7 雌阿寒岳 Meakandake 8 丸山 Maruyama 9 大雪山 Taisetsuzan 10 十勝岳 Tokachidake 11 利尻山 Rishirizan 12 樽前山 Tarumaesan 13 恵庭岳 Eniwadake 14 倶多楽 Kuttara 15 有珠山 Usuzan 16 羊蹄山 Yoteisan 17 ニセコ Niseko 18 北海道駒ヶ岳 Hokkaido-Komagatake 19 恵山 Esan 20 渡島大島 Oshima-Oshima 21 恐山 Osorezan 22 岩木山 Iwakisan 23 八甲田山 Hakkodasan 24 十和田 Towada 25 秋田焼山 Akita-Yakeyama 26 八幡平 Hachimantai 27 岩手山 Iwatesan 28 秋田駒ヶ岳 Akita-Komagatake 29 鳥海山 Chokaisan 30 栗駒山 Kurikomayama 31 鳴子 Naruko 32 肘折 Hijiori 33 蔵王山 Zaozan(Zaosan) 34 吾妻山 Azumayama 35 安達太良山 Adatarayama 36 磐梯山 Bandaisan 37 沼沢 Numazawa 38 燧ヶ岳 Hiuchigatake 39 那須岳 Nasudake 40 高原山 Takaharayama 41 男体山 Nantaisan 42 日光白根山 Nikko-Shiranesan 43 赤城山 Akagisan 44 榛名山 Harunasan 45 草津白根山 Kusatsu-Shiranesan 46 浅間山 Asamayama 47 横岳 Yokodake 48 新潟焼山 Niigata-Yakeyama 49 妙高山 Myokosan 50 弥陀ヶ原 Midagahara 51 焼岳 Yakedake 52 アカンダナ山 Akandanayama 53 乗鞍岳 Norikuradake 54 御嶽山 Ontakesan 55 白山 Hakusan 56 富士山 Fujisan 57 箱根山 Hakoneyama 58 伊豆東部火山群 Izu-Tobu Volcanoes 59 伊豆大島 Izu-Oshima 60 利島 Toshima 61 新島 Niijima 62 神津島 Kozushima 63 三宅島 Miyakejima 64 御蔵島 Mikurajima 65 八丈島 Hachijojima 66 青ヶ島 Aogashima 67 ベヨネース列岩 Beyonesu(Bayonnaise)Rocks 68 須美寿島 Sumisujima(Smith Rocks) 69 伊豆鳥島 Izu-Torishima 70 孀婦岩 Sofugan 71 西之島 Nishinoshima 72 海形海山 Kaikata Seamount 73 海徳海山 Kaitoku Seamount 74 噴火浅根 Funka Asane 75 硫黄島 Ioto 76 北福徳堆 Kita-Fukutokutai 77 福徳岡ノ場 Fukutoku-Oka-no-Ba 78 南日吉海山 Minami-Hiyoshi Seamount 79 日光海山 Nikko Seamount 80 三瓶山 Sanbesan 81 阿武火山群 Abu Volcanoes 82 鶴見岳・伽藍岳 Tsurumidake and Garandake 83 由布岳 Yufudake 84 九重山 Kujusan 85 阿蘇山 Asosan 86 雲仙岳 Unzendake 87 福江火山群 Fukue Volcanoes 88 霧島山 Kirishimayama 89 米丸・住吉池 Yonemaru and Sumiyoshiike 90 若尊 Wakamiko 91 桜島 Sakurajima 92 池田・山川 Ikeda and Yamagawa 93 開聞岳 Kaimondake 94 薩摩硫黄島 Satsuma-Iojima 95 口永良部島 Kuchinoerabujima 96 口之島 Kuchinoshima 97 中之島 Nakanoshima 98 諏訪之瀬島 Suwanosejima 99 硫黄鳥島 Io-Torishima 100 西表島北北東 Submarine Volcano 海底火山 NNE of Iriomotejima 101 茂世路岳 Moyorodake 102 散布山 Chirippusan 103 指臼岳 Sashiusudake 104 小田萌山 Odamoisan 105 択捉焼山 Etorofu-Yakeyama 106 択捉阿登佐岳 Etorofu-Atosanupuri 107 ベルタルベ山 Berutarubesan 108 ルルイ岳 Ruruidake 109 爺爺岳 Chachadake 110 羅臼山 Raususan 111 泊山 Tomariyama"""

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

text = re.sub(r"^日本の111の活火山\s+111 Active Volcanoes in Japan\s*", "", text)
parts = re.split(r'(?=\d+\s)', text)

rows = []
for part in parts:
    part = part.strip()
    if not part:
        continue

    m = re.match(r"^(\d+)\s+(.+?)\s+([A-Za-z0-9\-\(\)\.,'\/ ]+)$", part)
    if m:
        number = int(m.group(1))
        japanese_name = m.group(2).strip()
        english_name = m.group(3).strip()
        rows.append((number, japanese_name, english_name))

df_jma = pd.DataFrame(rows, columns=["jma_number", "japanese_name", "english_name"])
df_jma["name_norm"] = df_jma["english_name"].apply(normalize_name)

status_info = [
    {"match_key": "yakedake", "jma_level_text": "1", "latest_update_date": "2026-03-04 14:00"},
    {"match_key": "kirishimayama", "jma_level_text": "2", "latest_update_date": "2025-10-17 11:00"},
    {"match_key": "meakandake", "jma_level_text": "2", "latest_update_date": "2025-09-15 15:20"},
    {"match_key": "kusatsu shiranesan", "jma_level_text": "2", "latest_update_date": "2025-08-04 05:50"},
    {"match_key": "iwatesan", "jma_level_text": "2", "latest_update_date": "2024-10-02 15:00"},
    {"match_key": "sumisujima smith rocks", "jma_level_text": "3", "latest_update_date": "2024-09-19 11:00"},
    {"match_key": "suwanosejima", "jma_level_text": "2", "latest_update_date": "2024-03-27 11:00"},
    {"match_key": "asamayama", "jma_level_text": "2", "latest_update_date": "2023-03-23 15:30"},
    {"match_key": "beyonesu bayonnaise rocks", "jma_level_text": "3", "latest_update_date": "2023-01-26 19:30"},
    {"match_key": "sakurajima", "jma_level_text": "3", "latest_update_date": "2022-07-27 20:00"},
    {"match_key": "fukutoku oka no ba", "jma_level_text": "3", "latest_update_date": "2021-08-16 14:00"},
    {"match_key": "satsuma iojima", "jma_level_text": "2", "latest_update_date": "2021-03-08 14:00"},
    {"match_key": "nishinoshima", "jma_level_text": "3", "latest_update_date": "2020-12-18 14:00"},
    {"match_key": "ioto", "jma_level_text": "2", "latest_update_date": "2007-12-01 10:01"},
]

for item in status_info:
    item["match_key_norm"] = normalize_name(item["match_key"])

def match_status_info(name_norm, status_rows):
    if pd.isna(name_norm):
        return pd.Series([np.nan, np.nan])

    for item in sorted(status_rows, key=lambda x: len(x["match_key_norm"]), reverse=True):
        if item["match_key_norm"] in name_norm:
            return pd.Series([item["jma_level_text"], item["latest_update_date"]])

    return pd.Series(["0", pd.NaT])

df_jma[["jma_level_text", "latest_update_date"]] = df_jma["name_norm"].apply(
    lambda x: match_status_info(x, status_info)
)

df_jma["latest_update_date"] = pd.to_datetime(df_jma["latest_update_date"], errors="coerce")
df_jma["jma_level_num"] = pd.to_numeric(df_jma["jma_level_text"], errors="coerce").fillna(0)
df_jma["status_above_baseline"] = df_jma["jma_level_num"] > 0

alias_map = {
    "Shiretoko-Iozan": "Shiretoko Iozan, Japan",
    "Rausudake": "Mount Rausu, Japan",
    "Tenchozan": "Tenchozan, Japan",
    "Mashu": "Lake Mashu caldera, Japan",
    "Atosanupuri": "Mount Io, Hokkaido, Japan",
    "Oakandake": "Mount Oakan, Japan",
    "Meakandake": "Mount Meakan, Japan",
    "Maruyama": "Maruyama volcano, Japan",
    "Taisetsuzan": "Daisetsuzan volcanic group, Japan",
    "Tokachidake": "Mount Tokachi, Japan",
    "Rishirizan": "Mount Rishiri, Japan",
    "Tarumaesan": "Mount Tarumae, Japan",
    "Eniwadake": "Mount Eniwa, Japan",
    "Kuttara": "Kuttara caldera, Japan",
    "Usuzan": "Mount Usu, Japan",
    "Yoteisan": "Mount Yotei, Japan",
    "Niseko": "Niseko volcanic group, Japan",
    "Hokkaido-Komagatake": "Hokkaido Komagatake, Japan",
    "Esan": "Mount Esan, Japan",
    "Oshima-Oshima": "Oshima Oshima, Japan",
    "Osorezan": "Mount Osore, Japan",
    "Iwakisan": "Mount Iwaki, Japan",
    "Hakkodasan": "Hakkoda Mountains, Japan",
    "Towada": "Towada volcano, Japan",
    "Akita-Yakeyama": "Akita Yakeyama, Japan",
    "Hachimantai": "Hachimantai volcano, Japan",
    "Iwatesan": "Mount Iwate, Japan",
    "Akita-Komagatake": "Akita Komagatake, Japan",
    "Chokaisan": "Mount Chokai, Japan",
    "Kurikomayama": "Mount Kurikoma, Japan",
    "Naruko": "Naruko volcano, Japan",
    "Hijiori": "Hijiori caldera, Japan",
    "Zaozan(Zaosan)": "Mount Zao, Japan",
    "Azumayama": "Azuma volcano, Japan",
    "Adatarayama": "Mount Adatara, Japan",
    "Bandaisan": "Mount Bandai, Japan",
    "Numazawa": "Numazawa volcano, Japan",
    "Hiuchigatake": "Mount Hiuchi, Japan",
    "Nasudake": "Mount Nasu, Japan",
    "Takaharayama": "Takahara volcano, Japan",
    "Nantaisan": "Mount Nantai, Japan",
    "Nikko-Shiranesan": "Mount Nikko Shirane, Japan",
    "Akagisan": "Mount Akagi, Japan",
    "Harunasan": "Mount Haruna, Japan",
    "Kusatsu-Shiranesan": "Mount Kusatsu-Shirane, Japan",
    "Asamayama": "Mount Asama, Japan",
    "Yokodake": "Mount Yoko, Japan",
    "Niigata-Yakeyama": "Niigata Yakeyama, Japan",
    "Myokosan": "Mount Myoko, Japan",
    "Midagahara": "Midagahara volcano, Japan",
    "Yakedake": "Mount Yake, Japan",
    "Akandanayama": "Akandana volcano, Japan",
    "Norikuradake": "Mount Norikura, Japan",
    "Ontakesan": "Mount Ontake, Japan",
    "Hakusan": "Mount Haku, Japan",
    "Fujisan": "Mount Fuji, Japan",
    "Hakoneyama": "Hakone volcano, Japan",
    "Izu-Tobu Volcanoes": "Izu Tobu volcanic group, Japan",
    "Izu-Oshima": "Izu Oshima, Japan",
    "Toshima": "Toshima, Japan",
    "Niijima": "Niijima, Japan",
    "Kozushima": "Kozushima, Japan",
    "Miyakejima": "Miyakejima, Japan",
    "Mikurajima": "Mikurajima, Japan",
    "Hachijojima": "Hachijojima, Japan",
    "Aogashima": "Aogashima, Japan",
    "Beyonesu(Bayonnaise)Rocks": "Bayonnaise Rocks, Japan",
    "Sumisujima(Smith Rocks)": "Smith Rocks, Japan",
    "Izu-Torishima": "Izu Torishima, Japan",
    "Sofugan": "Sofugan, Japan",
    "Nishinoshima": "Nishinoshima, Japan",
    "Kaikata Seamount": "Kaikata Seamount, Japan",
    "Kaitoku Seamount": "Kaitoku Seamount, Japan",
    "Funka Asane": "Funka Asane, Japan",
    "Ioto": "Ioto, Japan",
    "Kita-Fukutokutai": "Kita Fukutokutai, Japan",
    "Fukutoku-Oka-no-Ba": "Fukutoku Oka no Ba, Japan",
    "Minami-Hiyoshi Seamount": "Minami Hiyoshi Seamount, Japan",
    "Nikko Seamount": "Nikko Seamount, Japan",
    "Sanbesan": "Mount Sanbe, Japan",
    "Abu Volcanoes": "Abu volcanic group, Japan",
    "Tsurumidake and Garandake": "Tsurumidake and Garandake, Japan",
    "Yufudake": "Mount Yufu, Japan",
    "Kujusan": "Kuju Mountains, Japan",
    "Asosan": "Mount Aso, Japan",
    "Unzendake": "Mount Unzen, Japan",
    "Fukue Volcanoes": "Fukue volcanic group, Japan",
    "Kirishimayama": "Mount Kirishima, Japan",
    "Yonemaru and Sumiyoshiike": "Yonemaru and Sumiyoshiike, Japan",
    "Wakamiko": "Wakamiko caldera, Japan",
    "Sakurajima": "Sakurajima, Japan",
    "Ikeda and Yamagawa": "Ikeda and Yamagawa, Japan",
    "Kaimondake": "Mount Kaimon, Japan",
    "Satsuma-Iojima": "Satsuma Iojima, Japan",
    "Kuchinoerabujima": "Kuchinoerabujima, Japan",
    "Kuchinoshima": "Kuchinoshima, Japan",
    "Nakanoshima": "Nakanoshima, Tokara Islands, Japan",
    "Suwanosejima": "Suwanosejima, Japan",
    "Io-Torishima": "Io Torishima, Japan",
    "Submarine Volcano NNE of Iriomotejima": "Submarine volcano northeast of Iriomotejima, Japan",
    "Moyorodake": "Moyorodake, Japan",
    "Chirippusan": "Chirippusan, Japan",
    "Sashiusudake": "Sashiusudake, Japan",
    "Odamoisan": "Odamoisan, Japan",
    "Etorofu-Yakeyama": "Etorofu Yakeyama, Japan",
    "Etorofu-Atosanupuri": "Etorofu Atosanupuri, Japan",
    "Berutarubesan": "Berutarubesan, Japan",
    "Ruruidake": "Ruruidake, Japan",
    "Chachadake": "Chachadake, Japan",
    "Raususan": "Raususan, Japan",
    "Tomariyama": "Tomariyama, Japan",
}

candidate_query_map = {
    "Iwatesan": [
        "Mount Iwate, Japan",
        "Iwate volcano, Japan",
        "Iwate-san, Japan",
        "Iwatesan, Japan",
    ],
    "Kusatsu-Shiranesan": [
        "Mount Kusatsu-Shirane, Japan",
        "Kusatsu-Shirane, Japan",
        "Kusatsu Shirane volcano, Japan",
        "Kusatsu-Shiranesan, Japan",
    ],
    "Beyonesu(Bayonnaise)Rocks": [
        "Bayonnaise Rocks, Japan",
        "Beyonesu Rocks, Japan",
        "Bayonnaise, Japan",
        "Myojin Sho area, Japan",
    ],
    "Sumisujima(Smith Rocks)": [
        "Smith Rocks, Japan",
        "Sumisu-jima, Japan",
        "Sumisujima, Japan",
    ],
    "Ioto": [
        "Ioto, Japan",
        "Iwo To, Japan",
        "Iwo Jima, Japan",
        "Iwojima, Japan",
    ],
    "Fukutoku-Oka-no-Ba": [
        "Fukutoku-Oka-no-Ba, Japan",
        "Fukutoku Oka no Ba, Japan",
        "Fukutokuokanoba, Japan",
    ],
    "Kirishimayama": [
        "Mount Kirishima, Japan",
        "Kirishima volcano, Japan",
        "Kirishimayama, Japan",
        "Shinmoedake, Japan",
    ],
    "Satsuma-Iojima": [
        "Satsuma-Iojima, Japan",
        "Satsuma Iojima, Japan",
        "Iojima, Kagoshima, Japan",
        "Kikai caldera, Japan",
    ],
}

retry_query_map = {
    "Iwatesan": [
        "Iwate volcano, Japan",
        "Iwate-san volcano, Japan",
        "Mount Iwate volcano, Japan",
        "Iwate, volcano, Japan",
        "Mt. Iwate, Japan",
        "Iwate San",
    ],
    "Kusatsu-Shiranesan": [
        "Shirane-san",
        "Kusatsu-Shirane volcano, Japan",
        "Mount Kusatsu-Shirane volcano, Japan",
        "Kusatsu Shirane volcano, Gunma, Japan",
        "Yugama crater, Gunma, Japan",
        "Mount Kusatsu-Shirane, Japan",
        "Mt. Kusatsu-Shirane",
        "Mt. Kusatsu",
    ],
    "Beyonesu(Bayonnaise)Rocks": [
        "Bayonnaise Rocks volcano, Japan",
        "Bayonnaise Rocks, Izu-Bonin, Japan",
        "Beyonesu Rocks, Japan",
        "Bayonnaise Rocks seamount, Japan",
        "Bayonnaise Rocks, Japan",
    ],
    "Sumisujima(Smith Rocks)": [
        "Smith Rocks volcano, Japan",
        "Smith Rocks, Izu-Bonin, Japan",
        "Sumisu-jima, Japan",
        "Sumisujima volcano, Japan",
        "Smith Island, Japan",
        "Sumisu Jima",
    ],
    "Fukutoku-Oka-no-Ba": [
        "Fukutoku-Oka-no-Ba volcano, Japan",
        "Fukutoku-Oka-no-Ba, Ogasawara, Japan",
        "Fukutoku Oka no Ba volcano, Japan",
        "Fukutokuokanoba volcano, Japan",
        "Fukutoku-Okanoba, Japan",
    ],
    "Nishinoshima": [
        "Nishinoshima volcano, Japan",
        "Nishinoshima island volcano, Japan",
        "Nishinoshima, Ogasawara, Japan",
        "Nishino-shima volcano, Japan",
        "Nishino Shima",
    ],
}

df_jma["geocode_query"] = df_jma["english_name"].map(alias_map).fillna(df_jma["english_name"] + ", Japan")

for col in ["lat", "lon", "display_name", "country", "query_used"]:
    if col not in df_jma.columns:
        df_jma[col] = pd.NA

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

def geocode_with_candidates(row):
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

def geocode_with_retry_queries(row):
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

# PASS 1: all rows
mask = df_jma["lat"].isna()
df_jma.loc[mask, ["lat", "lon", "display_name", "country", "query_used"]] = (
    df_jma.loc[mask].apply(geocode_with_candidates, axis=1)
)

# PASS 2: unresolved rows only
retry_names = list(retry_query_map.keys())
mask = df_jma["english_name"].isin(retry_names) & df_jma["lat"].isna()
df_jma.loc[mask, ["lat", "lon", "display_name", "country", "query_used"]] = (
    df_jma.loc[mask].apply(geocode_with_retry_queries, axis=1)
)

unmatched = df_jma.loc[df_jma["lat"].isna(), ["english_name", "geocode_query"]]
print("\nUNMATCHED:")
print(unmatched.to_string(index=False))
print(f"\nMatched: {df_jma['lat'].notna().sum()} / {len(df_jma)}")

print("\nACTIVE / ABOVE-BASELINE:")
print(
    df_jma.loc[
        df_jma["status_above_baseline"],
        ["english_name", "jma_level_text", "query_used", "display_name", "lat", "lon"]
    ].to_string(index=False)
)

df_jma.to_csv("jma_volcanoes_geocoded.csv", index=False)
print("\nSaved: jma_volcanoes_geocoded.csv")

DAYS_BACK = 1200
RADIUS_KM = 300
MIN_MAG = 5.5

# Reuse the geocoded dataframe directly instead of writing/reading volcanos.txt
df = df_jma[["english_name", "jma_level_text", "query_used", "display_name", "lat", "lon"]].copy()
df["jma_level_num"] = pd.to_numeric(df["jma_level_text"], errors="coerce").fillna(0)
df["lat"] = pd.to_numeric(df["lat"], errors="coerce")
df["lon"] = pd.to_numeric(df["lon"], errors="coerce")

print("Loaded rows:", len(df))
print(df.head())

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
            weighted_score += mag / ((d) ** 2)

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

mask = df["lat"].notna() & df["lon"].notna()

df.loc[mask, [
    "usgs_quake_count",
    "usgs_max_mag",
    "usgs_mean_mag",
    "usgs_days_since_last_quake",
    "usgs_min_distance_km",
    "usgs_weighted_activity",
]] = df.loc[mask].apply(
    lambda row: get_usgs_nearby_quakes(
        row["lat"],
        row["lon"],
        radius_km=RADIUS_KM,
        days_back=DAYS_BACK,
        min_mag=MIN_MAG,
    ),
    axis=1
)

print("\nActive / above-baseline rows with USGS quake metrics:")
print(
    df.loc[
        df["jma_level_num"] > 0,
        [
            "english_name",
            "jma_level_num",
            "lat",
            "lon",
            "usgs_quake_count",
            "usgs_max_mag",
            "usgs_min_distance_km",
            "usgs_weighted_activity",
        ]
    ].to_string(index=False)
)


df.to_csv("volcanos_with_usgs_quakes.csv", index=False)
print("\nSaved to volcanos_with_usgs_quakes.csv")

result_json = {}

for _, row in df.iterrows():
    key = row["english_name"]

    if pd.isna(row["lat"]) or pd.isna(row["lon"]):
        result_json[key] = {"status": "unresolved"}
    else:
        result_json[key] = {
            "usgs_weighted_activity": None if pd.isna(row.get("usgs_weighted_activity")) else float(row["usgs_weighted_activity"]),
        }

with open("volcanos_with_usgs_quakes.json", "w", encoding="utf-8") as f:
    json.dump(result_json, f, ensure_ascii=False, indent=2)

print("Saved to volcanos_with_usgs_quakes.json")
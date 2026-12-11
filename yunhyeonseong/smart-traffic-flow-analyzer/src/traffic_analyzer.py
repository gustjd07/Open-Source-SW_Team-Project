"""Core data-processing functions for Smart Traffic Flow Analyzer.

The application accepts hourly traffic observations and calculates a
volume-to-capacity (V/C) ratio for a simple, explainable congestion indicator.
"""
from __future__ import annotations

from typing import Iterable

import pandas as pd

REQUIRED_COLUMNS = [
    "timestamp",
    "road_name",
    "vehicle_count",
    "avg_speed_kmh",
    "capacity_per_hour",
]

COLUMN_ALIASES = {
    "timestamp": ["datetime", "date_time", "date", "일시", "날짜", "시간"],
    "road_name": ["road", "location", "segment", "도로명", "도로", "구간", "지점"],
    "vehicle_count": ["traffic_volume", "volume", "vehicles", "교통량", "차량수", "통행량"],
    "avg_speed_kmh": ["avg_speed", "average_speed", "speed_kmh", "평균속도", "평균속도_kmh", "속도"],
    "capacity_per_hour": ["capacity", "road_capacity", "hourly_capacity", "시간당용량", "도로용량", "용량"],
}

CONGESTION_LABELS = ["원활", "보통", "혼잡", "매우 혼잡"]


def normalize_columns(data: pd.DataFrame) -> pd.DataFrame:
    """Return a copy with supported English/Korean headers normalized."""
    df = data.copy()
    normalized = {str(col).strip().lower().replace(" ", "_"): col for col in df.columns}
    rename: dict[str, str] = {}
    for canonical, aliases in COLUMN_ALIASES.items():
        candidates = [canonical, *aliases]
        for candidate in candidates:
            key = candidate.lower().replace(" ", "_")
            if key in normalized:
                rename[normalized[key]] = canonical
                break
    return df.rename(columns=rename)


def analyze_traffic_data(data: pd.DataFrame) -> pd.DataFrame:
    """Validate and enrich raw observations with congestion indicators.

    Invalid rows (missing values, unparseable timestamps, negative counts or
    speeds, and non-positive capacity) are removed. Raises ValueError if the
    input is missing required columns or no valid rows remain.
    """
    if not isinstance(data, pd.DataFrame):
        raise TypeError("입력 데이터는 pandas DataFrame이어야 합니다.")

    df = normalize_columns(data)
    missing = [column for column in REQUIRED_COLUMNS if column not in df.columns]
    if missing:
        missing_text = ", ".join(missing)
        raise ValueError(f"필수 열이 없습니다: {missing_text}")

    df = df[REQUIRED_COLUMNS].copy()
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    df["road_name"] = df["road_name"].astype("string").str.strip()
    for column in ["vehicle_count", "avg_speed_kmh", "capacity_per_hour"]:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    df = df.dropna(subset=REQUIRED_COLUMNS)
    df = df[
        (df["road_name"] != "")
        & (df["vehicle_count"] >= 0)
        & (df["avg_speed_kmh"] >= 0)
        & (df["capacity_per_hour"] > 0)
    ].copy()

    if df.empty:
        raise ValueError("분석할 수 있는 유효한 데이터가 없습니다. CSV 값과 형식을 확인해 주세요.")

    df["vehicle_count"] = df["vehicle_count"].round().astype(int)
    df["vc_ratio"] = df["vehicle_count"] / df["capacity_per_hour"]
    # Demonstration thresholds for this project; they are not official legal grades.
    df["congestion_level"] = pd.cut(
        df["vc_ratio"],
        bins=[-float("inf"), 0.6, 0.8, 1.0, float("inf")],
        labels=CONGESTION_LABELS,
        right=False,
    ).astype("string")
    df["date"] = df["timestamp"].dt.date
    df["hour"] = df["timestamp"].dt.hour
    df["day_of_week"] = df["timestamp"].dt.day_name()
    return df.sort_values(["timestamp", "road_name"]).reset_index(drop=True)


def summarize_traffic(data: pd.DataFrame) -> dict[str, float | int | str]:
    """Calculate high-level indicators from an analyzed dataframe."""
    if data.empty:
        return {
            "total_vehicles": 0,
            "average_speed": 0.0,
            "average_vc_ratio": 0.0,
            "congested_observations": 0,
            "most_congested_road": "-",
        }

    road_vc = data.groupby("road_name", observed=False)["vc_ratio"].mean()
    return {
        "total_vehicles": int(data["vehicle_count"].sum()),
        "average_speed": float(data["avg_speed_kmh"].mean()),
        "average_vc_ratio": float(data["vc_ratio"].mean()),
        "congested_observations": int(data["congestion_level"].isin(["혼잡", "매우 혼잡"]).sum()),
        "most_congested_road": str(road_vc.idxmax()),
    }

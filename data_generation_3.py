

import os
import random
from datetime import datetime

import numpy as np
import pandas as pd


RANDOM_SEED = 42
random.seed(RANDOM_SEED)
np.random.seed(RANDOM_SEED)

NUM_AIRCRAFT = 20
PLANNING_START = datetime(2024, 1, 1)
PLANNING_END = datetime(2024, 12, 31)

BASE_HANGAR_CAPACITY = 3

AIRCRAFT_TYPES = ["B737", "A320", "B777", "A330", "B787"]
BASE_AIRPORTS = ["IST", "ESB", "ADB", "SAW", "AYT"]

MAINTENANCE_CONFIG = {
    "A-check": {
        "duration_days_range": (1, 2),
        "max_days_between_range": (30, 60),
    },
    "C-check": {
        "duration_days_range": (5, 10),
        "max_days_between_range": (180, 365),
    },
}


def ensure_dir(path: str) -> None:
    if path and not os.path.exists(path):
        os.makedirs(path)


def classify_due_status(days_since: int, max_gap: int) -> str:
    if days_since > max_gap:
        return "overdue"
    if days_since >= max_gap - 7:
        return "due_soon"
    return "not_due"


def generate_aircraft_data() -> pd.DataFrame:
    rng = np.random.default_rng(RANDOM_SEED)
    date_range = pd.date_range(PLANNING_START, PLANNING_END, freq="D")
    records = []

    used_ids = set()

    for _ in range(NUM_AIRCRAFT):
        while True:
            ac_id = f"TC-{''.join(random.choices('ABCDEFGHIJKLMNOPQRSTUVWXYZ', k=3))}"
            if ac_id not in used_ids:
                used_ids.add(ac_id)
                break

        ac_type = random.choice(AIRCRAFT_TYPES)
        base_airport = random.choice(BASE_AIRPORTS)
        maint_type = random.choice(["A-check", "C-check"])

        cfg = MAINTENANCE_CONFIG[maint_type]

        max_days_between = int(
            rng.integers(
                cfg["max_days_between_range"][0],
                cfg["max_days_between_range"][1] + 1
            )
        )

        maint_duration = int(
            rng.integers(
                cfg["duration_days_range"][0],
                cfg["duration_days_range"][1] + 1
            )
        )

        lookback_max = max_days_between + 30
        lookback_days = int(rng.integers(1, lookback_max + 1))

        last_maint_dt = pd.Timestamp(PLANNING_START) - pd.Timedelta(days=lookback_days)

        flight_intensity = round(float(rng.uniform(0.4, 1.0)), 2)

        for dt in date_range:
            dt_ts = pd.Timestamp(dt)
            days_since = (dt_ts - last_maint_dt).days

            due_status = classify_due_status(days_since, max_days_between)
            maintenance_required = 1 if due_status in ["due_soon", "overdue"] else 0

            scheduled_flights = int(rng.integers(2, 9))
            flight_hours = round(
                scheduled_flights * float(rng.uniform(1.5, 3.5)) * flight_intensity,
                2
            )

            records.append({
                "aircraft_id": ac_id,
                "date": dt_ts,
                "scheduled_flights": scheduled_flights,
                "flight_hours": flight_hours,
                "last_maintenance_date": last_maint_dt,
                "days_since_last_maintenance": days_since,
                "max_days_between_maintenance": max_days_between,
                "maintenance_duration_days": maint_duration,
                "maintenance_required": maintenance_required,
                "maintenance_type": maint_type,
                "aircraft_type": ac_type,
                "base_airport": base_airport,
                "flight_intensity": flight_intensity,
                "due_status": due_status,
            })

    df = pd.DataFrame(records)
    df["date"] = pd.to_datetime(df["date"])
    df["last_maintenance_date"] = pd.to_datetime(df["last_maintenance_date"])

    return df


def generate_capacity_data() -> pd.DataFrame:
    date_range = pd.date_range(PLANNING_START, PLANNING_END, freq="D")
    records = []

    for idx, dt in enumerate(date_range, start=1):
        if dt.weekday() in [5, 6]:
            capacity = max(1, BASE_HANGAR_CAPACITY // 2)
        else:
            capacity = BASE_HANGAR_CAPACITY

        records.append({
            "date": pd.Timestamp(dt),
            "day_index": idx,
            "maintenance_capacity": capacity,
        })

    df = pd.DataFrame(records)
    df["date"] = pd.to_datetime(df["date"])

    return df


def main():
    print("=" * 60)
    print("Aircraft Maintenance - Data Generation")
    print("=" * 60)

    output_dir = "data"
    ensure_dir(output_dir)

    aircraft_df = generate_aircraft_data()
    capacity_df = generate_capacity_data()

    aircraft_path = os.path.join(output_dir, "synthetic_aircraft_data_3.csv")
    capacity_path = os.path.join(output_dir, "capacity_data.csv")

    aircraft_df.to_csv(aircraft_path, index=False)
    capacity_df.to_csv(capacity_path, index=False)

    print("\nSaved files:")
    print(aircraft_path)
    print(capacity_path)

    print("\nAircraft rows:", len(aircraft_df))
    print("Aircraft count:", aircraft_df["aircraft_id"].nunique())
    print("\nMaintenance type count:")
    print(aircraft_df.drop_duplicates("aircraft_id")["maintenance_type"].value_counts())
    print("\nDue status count:")
    print(aircraft_df["due_status"].value_counts())

 
    return aircraft_df, capacity_df


if __name__ == "__main__":
    aircraft_df, capacity_df = main()
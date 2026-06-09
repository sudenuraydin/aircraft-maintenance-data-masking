#!/usr/bin/env python3
# -*- coding: utf-8 -*-


import os
import random
import pandas as pd


RANDOM_SEED = 42
PLANNING_START = pd.Timestamp("2024-01-01")

COST_INDEX_CONFIG = {
    "A-check": (1, 3),
    "C-check": (7, 10),
}

MAINTENANCE_TYPE_MAP = {
    "A-check": "Maintenance_Type_1",
    "C-check": "Maintenance_Type_2",
}


def ensure_dir(path: str) -> None:
    if path and not os.path.exists(path):
        os.makedirs(path)


def build_aircraft_id_map(aircraft_ids) -> dict:
    unique_ids = sorted(set(aircraft_ids))
    return {old_id: f"A{str(i + 1).zfill(3)}" for i, old_id in enumerate(unique_ids)}


def build_base_airport_map(base_airports) -> dict:
    unique_bases = sorted(set(base_airports))
    return {old_base: f"Base_{i + 1}" for i, old_base in enumerate(unique_bases)}


def build_cost_index_map(df: pd.DataFrame) -> dict:
    rng = random.Random(RANDOM_SEED)
    first_rows = df.drop_duplicates("aircraft_id")[["aircraft_id", "maintenance_type"]]

    cost_map = {}

    for _, row in first_rows.iterrows():
        aircraft_id = row["aircraft_id"]
        maintenance_type = row["maintenance_type"]

        low, high = COST_INDEX_CONFIG.get(maintenance_type, (1, 5))
        cost_map[aircraft_id] = rng.randint(low, high)

    return cost_map


def mask_aircraft_data(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df["date"] = pd.to_datetime(df["date"])
    df["last_maintenance_date"] = pd.to_datetime(df["last_maintenance_date"])

    id_map = build_aircraft_id_map(df["aircraft_id"])
    base_map = build_base_airport_map(df["base_airport"])


    cost_map = build_cost_index_map(df)
    df["cost_index"] = df["aircraft_id"].map(cost_map)

   
    df["aircraft_id"] = df["aircraft_id"].map(id_map)

   
    df["base_airport"] = df["base_airport"].map(base_map)

   
    df["maintenance_type"] = df["maintenance_type"].map(MAINTENANCE_TYPE_MAP)

   
    df["day_index"] = (df["date"] - PLANNING_START).dt.days + 1

 
    df["last_maintenance_day_index"] = (
        df["last_maintenance_date"] - PLANNING_START
    ).dt.days + 1

   
    df["due_day_index"] = (
        df["last_maintenance_day_index"] + df["max_days_between_maintenance"]
    )

  
    max_flight_hours = df["flight_hours"].max()
    max_scheduled_flights = df["scheduled_flights"].max()

    df["flight_hours_normalized"] = (
        df["flight_hours"] / max_flight_hours
    ).round(4)

    df["scheduled_flights_normalized"] = (
        df["scheduled_flights"] / max_scheduled_flights
    ).round(4)

   
    df = df.drop(columns=[
        "date",
        "last_maintenance_date",
        "flight_hours",
        "scheduled_flights",
    ])

    col_order = [
        "aircraft_id",
        "day_index",
        "aircraft_type",
        "base_airport",
        "scheduled_flights_normalized",
        "flight_hours_normalized",
        "last_maintenance_day_index",
        "days_since_last_maintenance",
        "max_days_between_maintenance",
        "due_day_index",
        "maintenance_duration_days",
        "maintenance_required",
        "maintenance_type",
        "due_status",
        "flight_intensity",
        "cost_index",
    ]

    existing_cols = [col for col in col_order if col in df.columns]
    extra_cols = [col for col in df.columns if col not in existing_cols]

    df = df[existing_cols + extra_cols]

    return df


def mask_capacity_data(capacity_df: pd.DataFrame) -> pd.DataFrame:
    cap = capacity_df.copy()
    cap["date"] = pd.to_datetime(cap["date"])

    cap["day_index"] = (cap["date"] - PLANNING_START).dt.days + 1

    cap_masked = cap[["day_index", "maintenance_capacity"]].copy()
    cap_masked = cap_masked.sort_values("day_index").reset_index(drop=True)

    return cap_masked


def main():
    print("=" * 60)
    print("Aircraft Maintenance - Data Masking")
    print("=" * 60)

    data_dir = "data"
    ensure_dir(data_dir)

    aircraft_path = os.path.join(data_dir, "synthetic_aircraft_data_3.csv")
    capacity_path = os.path.join(data_dir, "capacity_data.csv")

    
    

    aircraft_df = pd.read_csv(aircraft_path)
    capacity_df = pd.read_csv(capacity_path)

    masked_aircraft = mask_aircraft_data(aircraft_df)
    masked_capacity = mask_capacity_data(capacity_df)

    aircraft_masked_path = os.path.join(data_dir, "aircraft_masked.csv")
    capacity_masked_path = os.path.join(data_dir, "capacity_masked.csv")

    masked_aircraft.to_csv(aircraft_masked_path, index=False)
    masked_capacity.to_csv(capacity_masked_path, index=False)

    
    print(aircraft_masked_path)
    print(capacity_masked_path)

    
    print(masked_aircraft.head().to_string(index=False))
    print(masked_capacity.head().to_string(index=False))


    return masked_aircraft, masked_capacity


if __name__ == "__main__":
    masked_aircraft, masked_capacity = main()
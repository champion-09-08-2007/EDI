import numpy as np
import pandas as pd

from config import COARSE_STEP_MINUTES, FINE_STEP_SECONDS, REFINEMENT_THRESHOLD_KM, SCREENING_VOLUME_KM
from debris.propagate import fine_time_grid, position_matrix


def _coarse_pass(station_records, station_positions, debris_records, debris_positions, coarse_epochs):
    results = []
    for station_index, (station_name, _, _) in enumerate(station_records):
        station_pos = station_positions[station_index]
        for debris_index, (debris_name, _, _) in enumerate(debris_records):
            debris_pos = debris_positions[debris_index]
            separation = np.linalg.norm(station_pos - debris_pos, axis=0)
            closest_index = int(np.argmin(separation))
            results.append(
                {
                    "station_index": station_index,
                    "debris_index": debris_index,
                    "station": station_name,
                    "debris_object": debris_name,
                    "coarse_distance_km": float(separation[closest_index]),
                    "coarse_time": coarse_epochs[closest_index],
                }
            )
    return pd.DataFrame(results)


def refine_pair(timescale, station_satellite, debris_satellite, coarse_time):
    fine_times = fine_time_grid(timescale, coarse_time, COARSE_STEP_MINUTES, FINE_STEP_SECONDS)
    station_pos = position_matrix(station_satellite, fine_times)
    debris_pos = position_matrix(debris_satellite, fine_times)
    separation = np.linalg.norm(station_pos - debris_pos, axis=0)
    closest_index = int(np.argmin(separation))
    fine_epochs = fine_times.utc_datetime()
    return float(separation[closest_index]), fine_epochs[closest_index], fine_epochs, separation


def screen_conjunctions(
    timescale,
    station_records,
    station_satellites,
    station_positions,
    debris_records,
    debris_satellites,
    debris_positions,
    coarse_epochs,
):
    coarse_table = _coarse_pass(station_records, station_positions, debris_records, debris_positions, coarse_epochs)

    refined_distances = []
    refined_times = []
    for _, row in coarse_table.iterrows():
        if row["coarse_distance_km"] <= REFINEMENT_THRESHOLD_KM:
            distance, time, _, _ = refine_pair(
                timescale,
                station_satellites[row["station_index"]],
                debris_satellites[row["debris_index"]],
                row["coarse_time"],
            )
        else:
            distance, time = row["coarse_distance_km"], row["coarse_time"]
        refined_distances.append(distance)
        refined_times.append(time)

    coarse_table["closest_approach_km"] = refined_distances
    coarse_table["time_of_closest_approach"] = refined_times
    coarse_table["flagged"] = coarse_table["closest_approach_km"] <= SCREENING_VOLUME_KM

    ordered = coarse_table.sort_values("closest_approach_km").reset_index(drop=True)
    return ordered[["station", "debris_object", "closest_approach_km", "time_of_closest_approach", "flagged"]]

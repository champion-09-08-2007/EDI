from datetime import timedelta

from skyfield.api import EarthSatellite


def build_satellites(tle_records, timescale):
    return [EarthSatellite(line1, line2, name, timescale) for name, line1, line2 in tle_records]


def coarse_time_grid(timescale, start, hours, step_minutes):
    steps = int((hours * 60) // step_minutes) + 1
    moments = [start + timedelta(minutes=step_minutes * i) for i in range(steps)]
    return timescale.from_datetimes(moments)


def fine_time_grid(timescale, center_datetime, span_minutes, step_seconds):
    half_span_seconds = span_minutes * 60
    steps = int((2 * half_span_seconds) // step_seconds) + 1
    moments = [
        center_datetime + timedelta(seconds=step_seconds * i - half_span_seconds)
        for i in range(steps)
    ]
    return timescale.from_datetimes(moments)


def position_matrix(satellite, time_array):
    return satellite.at(time_array).position.km

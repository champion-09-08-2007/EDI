import numpy as np

from config import BLS_PERIOD_MAX_DAYS, BLS_PERIOD_MIN_DAYS, BLS_PERIOD_SAMPLES


def clean_light_curve(light_curve):
    return (
        light_curve.remove_nans()
        .normalize()
        .flatten(window_length=401)
        .remove_outliers(sigma=5)
    )


def run_bls(light_curve):
    period_grid = np.linspace(BLS_PERIOD_MIN_DAYS, BLS_PERIOD_MAX_DAYS, BLS_PERIOD_SAMPLES)
    periodogram = light_curve.to_periodogram(method="bls", period=period_grid, frequency_factor=500)

    best_period = periodogram.period_at_max_power
    best_t0 = periodogram.transit_time_at_max_power
    best_duration = periodogram.duration_at_max_power

    folded = light_curve.fold(period=best_period, epoch_time=best_t0)
    return periodogram, folded, best_period.value, best_duration.value

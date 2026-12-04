import sys
import webbrowser
from datetime import datetime, timezone

from skyfield.api import load

from config import COARSE_STEP_MINUTES, DEBRIS_GROUP, LIGHT_CURVE_TARGET, SCREENING_WINDOW_HOURS, STATION_GROUP
from debris.fetch import fetch_tle_group
from debris.propagate import build_satellites, coarse_time_grid, position_matrix
from debris.screen import refine_pair, screen_conjunctions
from exoplanet.classify import prepare_features, train_classifier
from exoplanet.fetch import fetch_koi_table, fetch_light_curve
from exoplanet.signal import clean_light_curve, run_bls
from integration.report import build_report, write_report
from integration.storage import get_connection, save_conjunction_table, save_koi_table
from integration.visualize import (
    plot_closest_conjunction,
    plot_confusion_matrix,
    plot_feature_importance,
    plot_folded_curve,
    plot_periodogram,
)


def run_debris_pipeline(timescale):
    print("Fetching station TLEs from CelesTrak...")
    station_records = fetch_tle_group(STATION_GROUP)
    print(f"  {len(station_records)} stations retrieved")

    print(f"Fetching debris TLEs for group '{DEBRIS_GROUP}'...")
    debris_records = fetch_tle_group(DEBRIS_GROUP)
    print(f"  {len(debris_records)} debris objects retrieved")

    start = datetime.now(timezone.utc)
    coarse_times = coarse_time_grid(timescale, start, SCREENING_WINDOW_HOURS, COARSE_STEP_MINUTES)
    coarse_epochs = coarse_times.utc_datetime()

    station_satellites = build_satellites(station_records, timescale)
    debris_satellites = build_satellites(debris_records, timescale)

    print("Propagating orbits across the screening window...")
    station_positions = [position_matrix(sat, coarse_times) for sat in station_satellites]
    debris_positions = [position_matrix(sat, coarse_times) for sat in debris_satellites]

    print("Screening for conjunctions and refining close candidates...")
    conjunction_table = screen_conjunctions(
        timescale,
        station_records,
        station_satellites,
        station_positions,
        debris_records,
        debris_satellites,
        debris_positions,
        coarse_epochs,
    )
    flagged_count = int(conjunction_table["flagged"].sum())
    print(f"  {len(conjunction_table)} pairs screened, {flagged_count} flagged inside the screening volume")

    top = conjunction_table.iloc[0]
    station_names = [record[0] for record in station_records]
    debris_names = [record[0] for record in debris_records]
    top_station_satellite = station_satellites[station_names.index(top["station"])]
    top_debris_satellite = debris_satellites[debris_names.index(top["debris_object"])]

    _, _, fine_epochs, fine_separation = refine_pair(
        timescale, top_station_satellite, top_debris_satellite, top["time_of_closest_approach"]
    )
    closest_pair_plot = plot_closest_conjunction(fine_epochs, fine_separation, top["station"], top["debris_object"])

    return conjunction_table, closest_pair_plot


def run_exoplanet_pipeline():
    print("Querying the NASA Exoplanet Archive for the KOI cumulative table...")
    koi_table = fetch_koi_table()
    print(f"  {len(koi_table)} KOI rows retrieved")

    features, labels, _ = prepare_features(koi_table)
    print(f"Training the classifier on {len(features)} labeled objects...")
    _, metrics = train_classifier(features, labels)
    print(f"  held-out test accuracy: {metrics['accuracy'] * 100:.1f}%")

    print(f"Downloading a real light curve for {LIGHT_CURVE_TARGET} from MAST via Lightkurve...")
    raw_light_curve = fetch_light_curve()
    cleaned_light_curve = clean_light_curve(raw_light_curve)

    print("Running a Box Least Squares transit search...")
    periodogram, folded, best_period, best_duration = run_bls(cleaned_light_curve)
    print(f"  strongest candidate period: {best_period:.4f} days, duration: {best_duration:.4f} days")

    periodogram_plot = plot_periodogram(periodogram)
    folded_plot, transit_depth_pct = plot_folded_curve(folded)
    feature_plot = plot_feature_importance(metrics["feature_importances"])
    confusion_plot = plot_confusion_matrix(metrics["confusion_matrix"], metrics["classes"])

    return (
        koi_table,
        metrics,
        periodogram_plot,
        folded_plot,
        feature_plot,
        confusion_plot,
        best_period,
        best_duration,
        transit_depth_pct,
    )


def main():
    timescale = load.timescale()

    conjunction_table, closest_pair_plot = run_debris_pipeline(timescale)
    (
        koi_table,
        metrics,
        periodogram_plot,
        folded_plot,
        feature_plot,
        confusion_plot,
        best_period,
        best_duration,
        transit_depth_pct,
    ) = run_exoplanet_pipeline()

    print("Saving results to SQLite...")
    connection = get_connection()
    save_conjunction_table(connection, conjunction_table)
    save_koi_table(connection, koi_table)
    connection.close()

    print("Building the HTML report...")
    html = build_report(
        conjunction_table,
        closest_pair_plot,
        koi_table,
        metrics,
        feature_plot,
        confusion_plot,
        periodogram_plot,
        folded_plot,
        LIGHT_CURVE_TARGET,
        best_period,
        best_duration,
        transit_depth_pct,
    )
    report_path = write_report(html)
    print(f"Report written to {report_path}")

    webbrowser.open(report_path.as_uri())


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"Run failed: {error}", file=sys.stderr)
        sys.exit(1)

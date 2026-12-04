from pathlib import Path

CELESTRAK_BASE_URL = "https://celestrak.org/NORAD/elements/gp.php"
STATION_GROUP = "stations"
DEBRIS_GROUP = "iridium-33-debris"

SCREENING_WINDOW_HOURS = 48
COARSE_STEP_MINUTES = 5
REFINEMENT_THRESHOLD_KM = 500.0
FINE_STEP_SECONDS = 5
SCREENING_VOLUME_KM = 50.0

EXOPLANET_ARCHIVE_TAP_URL = "https://exoplanetarchive.ipac.caltech.edu/TAP/sync"
KOI_COLUMNS = [
    "kepid",
    "kepoi_name",
    "koi_disposition",
    "koi_score",
    "koi_period",
    "koi_duration",
    "koi_depth",
    "koi_prad",
    "koi_teq",
    "koi_insol",
    "koi_model_snr",
    "koi_impact",
    "koi_steff",
    "koi_slogg",
    "koi_srad",
]

LIGHT_CURVE_TARGET = "Kepler-10"
LIGHT_CURVE_AUTHOR = "Kepler"
BLS_PERIOD_MIN_DAYS = 0.5
BLS_PERIOD_MAX_DAYS = 20.0
BLS_PERIOD_SAMPLES = 10000

PROJECT_ROOT = Path(__file__).resolve().parent
OUTPUT_DIR = PROJECT_ROOT / "output"
DATABASE_PATH = OUTPUT_DIR / "project.db"
REPORT_PATH = OUTPUT_DIR / "report.html"

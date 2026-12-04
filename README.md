# Computational Orbital Mechanics for Space Debris Collision Detection and Exoplanet Detection

Group 11 &middot; AI & Data Science &middot; Vishwakarma Institute of Technology

This program screens real tracked objects in Earth orbit for close approaches against
the tracked space stations, and separately searches a real Kepler light curve for a
transiting exoplanet signal, cross-checked against a classifier trained on NASA's own
Kepler Objects of Interest catalogue. Every dataset is pulled live from its official
public source when the program runs. Nothing is simulated, sampled in advance, or
hand-written into the repository.

## What it uses

| Module | Data source | Access method |
|---|---|---|
| Debris collision screening | CelesTrak's `stations` and `iridium-33-debris` catalogues | Public HTTP endpoint, no account needed |
| Exoplanet classifier | NASA Exoplanet Archive, Kepler Objects of Interest cumulative table | Public TAP query, no account needed |
| Transit search | A real Kepler light curve (default target: Kepler-10) | NASA/MAST, via the `lightkurve` library, no account needed |

## 1. Prerequisites

- Python 3.10, 3.11, or 3.12
- An internet connection — the program fetches live data on every run and ships no
  data files of its own
- Roughly 700 MB of free disk space the first time you run it, mostly for the
  scientific libraries and the downloaded light curve

## 2. Set up

Open a terminal inside the project folder.

**Windows**
```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

**macOS / Linux**
```
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

This installs `skyfield` (orbit propagation), `lightkurve` and its `astropy`
dependency (light-curve access and the Box Least Squares transit search),
`scikit-learn` (the classifier), `plotly` (the interactive charts in the
report), and `requests`, `numpy`, `pandas`. The first install typically takes
3 to 6 minutes.

## 3. Run it

```
python main.py
```

The console prints each stage as it happens — fetching TLEs, propagating orbits,
screening conjunctions, querying the KOI table, training the classifier, downloading
the light curve, and running the transit search. A full run typically takes 2 to 5
minutes, most of it spent downloading the light curve from MAST.

When it finishes, it writes:

- `output/project.db` — a SQLite database holding the full conjunction-screening
  table and the full KOI reference table
- `output/report.html` — an interactive report that opens automatically in
  your default browser. Every chart (closest-approach distance, BLS
  periodogram, folded light curve, feature importance, confusion matrix) is
  a live Plotly plot you can hover, zoom, and pan, each with a short written
  analysis of what it shows. The conjunction table has a search box (filter
  by station or object name), a "flagged only" toggle, and sortable columns.
  The page loads the Plotly library and Google Fonts from their CDNs, so an
  internet connection is needed to view it correctly, same as for running
  the pipeline itself.

## 4. Adjusting it

Every tunable value lives in `config.py` — which CelesTrak groups to screen, the
screening window and time resolution, the flag threshold, which star's light curve
to search, and the BLS period range. Change a value, save, and run `python main.py`
again.

## 5. Project layout

```
main.py                    orchestrates the full run
config.py                  every adjustable setting
debris/fetch.py            pulls TLEs from CelesTrak
debris/propagate.py        SGP4 orbit propagation with Skyfield
debris/screen.py           coarse-then-refined conjunction screening
exoplanet/fetch.py         KOI table (TAP) and light curve (MAST) access
exoplanet/signal.py        light curve cleaning and the BLS transit search
exoplanet/classify.py      the KOI disposition classifier
integration/storage.py     SQLite persistence
integration/visualize.py   chart generation
integration/report.py      builds output/report.html
```

## Notes on the method

The debris screening runs a coarse pass across the full window first, then
re-propagates only the pairs that close to within `REFINEMENT_THRESHOLD_KM` at a
much finer time step, so the reported closest-approach distance is not an artifact
of a coarse sampling grid. `SCREENING_VOLUME_KM` is a first-pass flagging threshold,
in the same spirit as the coarse screening volumes used in real conjunction
assessment work, not a collision-probability estimate.

The exoplanet classifier is a `RandomForestClassifier` trained on real transit and
stellar parameters (period, duration, depth, radius, temperature, insolation,
signal-to-noise, impact parameter, and host-star properties) against NASA's own
`koi_disposition` label, evaluated on a held-out test split.

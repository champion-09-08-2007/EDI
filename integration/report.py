from datetime import datetime, timezone

from config import (
    BLS_PERIOD_MAX_DAYS,
    BLS_PERIOD_MIN_DAYS,
    REFINEMENT_THRESHOLD_KM,
    REPORT_PATH,
    SCREENING_VOLUME_KM,
)

TABLE_ROW_LIMIT = 250

PLOTLY_CDN = "https://cdn.plot.ly/plotly-2.35.2.min.js"

STYLE = """
:root {
  --bg: #0A0E1A;
  --panel: #121A2B;
  --panel-raised: #16203780;
  --border: #263252;
  --text: #E6EAF2;
  --muted: #94A0BA;
  --teal: #4FD1C1;
  --gold: #E0A94C;
  --coral: #E2584F;
  --font-display: 'Space Grotesk', 'Segoe UI', system-ui, sans-serif;
  --font-body: 'IBM Plex Sans', 'Segoe UI', system-ui, sans-serif;
  --font-mono: 'IBM Plex Mono', 'Consolas', monospace;
}

* { box-sizing: border-box; }

html { font-size: 21px; }

body {
  margin: 0;
  background: var(--bg);
  color: var(--text);
  font-family: var(--font-body);
  line-height: 1.65;
}

.page {
  max-width: 1160px;
  margin: 0 auto;
  padding: 3rem 1.75rem 5rem;
}

header.hero {
  padding-bottom: 2.5rem;
  border-bottom: 1px solid var(--border);
  margin-bottom: 2.75rem;
}

header.hero .kicker {
  color: var(--muted);
  font-family: var(--font-mono);
  font-size: 1rem;
  margin-bottom: 0.6rem;
}

header.hero h1 {
  font-family: var(--font-display);
  font-size: 2.5rem;
  line-height: 1.18;
  margin: 0 0 0.9rem;
  font-weight: 600;
  max-width: 24ch;
}

header.hero p.lede {
  color: var(--muted);
  font-size: 1.1rem;
  max-width: 64ch;
  margin: 0 0 2.2rem;
}

.stat-row {
  display: flex;
  flex-wrap: wrap;
  gap: 1.25rem;
}

.stat {
  background: var(--panel);
  border: 1px solid var(--border);
  border-radius: 6px;
  padding: 1.3rem 1.5rem;
  min-width: 200px;
  flex: 1;
}

.stat .value {
  font-family: var(--font-mono);
  font-size: 2.1rem;
  color: var(--teal);
  display: block;
  margin-bottom: 0.35rem;
}

.stat.gold .value { color: var(--gold); }
.stat.coral .value { color: var(--coral); }

.stat .label {
  color: var(--muted);
  font-size: 0.95rem;
}

section.module {
  margin-bottom: 3.75rem;
}

section.module .module-tag {
  font-family: var(--font-mono);
  color: var(--teal);
  font-size: 0.95rem;
  margin-bottom: 0.5rem;
  letter-spacing: 0.03em;
}

section.module.exoplanet .module-tag { color: var(--gold); }

section.module h2 {
  font-family: var(--font-display);
  font-size: 1.8rem;
  margin: 0 0 0.75rem;
  font-weight: 600;
}

section.module p.intro {
  color: var(--muted);
  max-width: 70ch;
  font-size: 1.05rem;
  margin: 0 0 1.75rem;
}

.grid-two {
  display: flex;
  gap: 1.5rem;
  align-items: stretch;
}

.grid-two > * {
  flex: 1;
  min-width: 0;
}

.grid-two + .grid-two,
.grid-two + .panel,
.panel + .panel {
  margin-top: 1.5rem;
}

@media (max-width: 900px) {
  .grid-two { flex-direction: column; }
}

.panel {
  background: var(--panel);
  border: 1px solid var(--border);
  border-radius: 6px;
  padding: 1rem 1.1rem 1.1rem;
}

.panel .chart-wrap { width: 100%; }
.panel .chart-wrap .plotly-graph-div { width: 100% !important; }

.analysis {
  margin: 0.75rem 0 0;
  padding-top: 0.85rem;
  border-top: 1px dashed var(--border);
  color: var(--text);
  font-size: 0.98rem;
  line-height: 1.55;
}

.analysis .analysis-tag {
  display: block;
  font-family: var(--font-mono);
  color: var(--muted);
  font-size: 0.82rem;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  margin-bottom: 0.35rem;
}

.analysis b { color: var(--teal); font-weight: 600; }
section.module.exoplanet .analysis b { color: var(--gold); }
.analysis b.warn { color: var(--coral); }

.table-toolbar {
  display: flex;
  align-items: center;
  gap: 0.9rem;
  flex-wrap: wrap;
  margin-bottom: 0.9rem;
}

.table-toolbar .search-box {
  position: relative;
  flex: 1;
  min-width: 240px;
}

.table-toolbar input[type="search"] {
  width: 100%;
  background: var(--bg);
  border: 1px solid var(--border);
  border-radius: 5px;
  color: var(--text);
  font-family: var(--font-mono);
  font-size: 1rem;
  padding: 0.65rem 0.9rem 0.65rem 2.1rem;
  outline: none;
  transition: border-color 0.15s ease;
}

.table-toolbar input[type="search"]::placeholder { color: var(--muted); }
.table-toolbar input[type="search"]:focus { border-color: var(--teal); }

.table-toolbar .search-icon {
  position: absolute;
  left: 0.75rem;
  top: 50%;
  transform: translateY(-50%);
  color: var(--muted);
  font-family: var(--font-mono);
  pointer-events: none;
}

.table-toolbar .match-count {
  font-family: var(--font-mono);
  color: var(--muted);
  font-size: 0.95rem;
  white-space: nowrap;
}

.table-toolbar .match-count b { color: var(--teal); }

.table-toolbar .flag-toggle {
  display: flex;
  align-items: center;
  gap: 0.4rem;
  font-family: var(--font-mono);
  font-size: 0.92rem;
  color: var(--muted);
  cursor: pointer;
  user-select: none;
  white-space: nowrap;
}

.table-toolbar .flag-toggle input { accent-color: var(--coral); }

.table-wrap { overflow-x: auto; max-height: 560px; overflow-y: auto; border: 1px solid var(--border); border-radius: 6px; }

table {
  border-collapse: collapse;
  width: 100%;
  font-size: 0.98rem;
}

thead th {
  position: sticky;
  top: 0;
  background: var(--panel);
  z-index: 1;
}

th, td {
  text-align: left;
  padding: 0.65rem 0.85rem;
  border-bottom: 1px solid var(--border);
  white-space: nowrap;
}

th {
  color: var(--muted);
  font-weight: 600;
  font-family: var(--font-body);
  cursor: pointer;
  user-select: none;
}

th:hover { color: var(--text); }

th .sort-arrow { display: inline-block; width: 1em; color: var(--teal); }

td.mono, th.mono { font-family: var(--font-mono); }

tr.flagged td { color: var(--coral); }

tr.hidden-row { display: none; }

.badge {
  display: inline-block;
  font-family: var(--font-mono);
  font-size: 0.92rem;
  padding: 0.2rem 0.6rem;
  border-radius: 4px;
  border: 1px solid var(--border);
}

.badge.flagged { color: var(--coral); border-color: var(--coral); }
.badge.clear { color: var(--teal); border-color: var(--teal); }

.table-note {
  color: var(--muted);
  font-size: 0.88rem;
  margin: 0.6rem 0 0;
}

footer {
  border-top: 1px solid var(--border);
  padding-top: 1.75rem;
  color: var(--muted);
  font-size: 0.95rem;
}
"""

SCRIPT = """
(function () {
  var searchInput = document.getElementById('table-search');
  var flagToggle = document.getElementById('flag-only');
  var matchCountEl = document.getElementById('match-count');
  var table = document.getElementById('conjunction-table');
  if (!table) { return; }
  var tbody = table.tBodies[0];

  function applyFilters() {
    var query = (searchInput.value || '').trim().toLowerCase();
    var flaggedOnly = flagToggle.checked;
    var rows = tbody.querySelectorAll('tr');
    var visible = 0;
    rows.forEach(function (row) {
      var haystack = (row.dataset.station + ' ' + row.dataset.debris).toLowerCase();
      var matchesQuery = query === '' || haystack.indexOf(query) !== -1;
      var matchesFlag = !flaggedOnly || row.dataset.flagged === '1';
      var show = matchesQuery && matchesFlag;
      row.classList.toggle('hidden-row', !show);
      if (show) { visible += 1; }
    });
    matchCountEl.innerHTML = 'showing <b>' + visible + '</b> of ' + rows.length + ' rows';
  }

  searchInput.addEventListener('input', applyFilters);
  flagToggle.addEventListener('change', applyFilters);
  applyFilters();

  var headers = table.tHead.rows[0].cells;
  Array.prototype.forEach.call(headers, function (header, columnIndex) {
    var sortType = header.dataset.sortType;
    if (!sortType) { return; }
    header.addEventListener('click', function () {
      var ascending = header.dataset.sortDir !== 'asc';
      Array.prototype.forEach.call(headers, function (h) {
        h.removeAttribute('data-sort-dir');
        var arrow = h.querySelector('.sort-arrow');
        if (arrow) { arrow.textContent = ''; }
      });
      header.dataset.sortDir = ascending ? 'asc' : 'desc';
      var arrow = header.querySelector('.sort-arrow');
      if (arrow) { arrow.textContent = ascending ? '\\u25B2' : '\\u25BC'; }

      var rows = Array.prototype.slice.call(tbody.querySelectorAll('tr'));
      rows.sort(function (a, b) {
        var aVal = a.cells[columnIndex].dataset.sort;
        var bVal = b.cells[columnIndex].dataset.sort;
        if (sortType === 'number') {
          aVal = parseFloat(aVal); bVal = parseFloat(bVal);
          return ascending ? aVal - bVal : bVal - aVal;
        }
        if (aVal < bVal) { return ascending ? -1 : 1; }
        if (aVal > bVal) { return ascending ? 1 : -1; }
        return 0;
      });
      rows.forEach(function (row) { tbody.appendChild(row); });
    });
  });
})();
"""


def _stat_block(value, label, tone=""):
    classes = ("stat " + tone).strip()
    return f'<div class="{classes}"><span class="value">{value}</span><span class="label">{label}</span></div>'


def _conjunction_rows(conjunction_table, row_limit):
    rows = []
    for _, row in conjunction_table.head(row_limit).iterrows():
        flagged = bool(row["flagged"])
        tone = "flagged" if flagged else "clear"
        time_value = row["time_of_closest_approach"]
        rows.append(
            "<tr class=\"{tone}\" data-station=\"{station_attr}\" data-debris=\"{debris_attr}\" "
            "data-flagged=\"{flagged_flag}\">"
            "<td class=\"mono\" data-sort=\"{station_attr}\">{station}</td>"
            "<td class=\"mono\" data-sort=\"{debris_attr}\">{debris}</td>"
            "<td class=\"mono\" data-sort=\"{distance:.4f}\">{distance:.2f} km</td>"
            "<td class=\"mono\" data-sort=\"{iso_time}\">{time}</td>"
            "<td data-sort=\"{flagged_flag}\"><span class=\"badge {tone}\">{status}</span></td></tr>".format(
                tone=tone,
                station_attr=row["station"].replace('"', "'"),
                debris_attr=row["debris_object"].replace('"', "'"),
                station=row["station"],
                debris=row["debris_object"],
                distance=row["closest_approach_km"],
                iso_time=time_value.strftime("%Y-%m-%dT%H:%M:%S"),
                time=time_value.strftime("%Y-%m-%d %H:%M UTC"),
                status="FLAGGED" if flagged else "CLEAR",
                flagged_flag="1" if flagged else "0",
            )
        )
    return "\n".join(rows)


def _classification_rows(report_dict, class_names):
    rows = []
    for class_name in class_names:
        stats = report_dict.get(class_name)
        if not stats:
            continue
        rows.append(
            "<tr><td>{name}</td><td class=\"mono\">{precision:.2f}</td>"
            "<td class=\"mono\">{recall:.2f}</td><td class=\"mono\">{f1:.2f}</td>"
            "<td class=\"mono\">{support:.0f}</td></tr>".format(
                name=class_name,
                precision=stats["precision"],
                recall=stats["recall"],
                f1=stats["f1-score"],
                support=stats["support"],
            )
        )
    return "\n".join(rows)


def _debris_analysis(conjunction_table, closest_row, flagged_count):
    total_pairs = len(conjunction_table)
    flagged = bool(closest_row["flagged"])
    approach_km = closest_row["closest_approach_km"]
    station = closest_row["station"]
    debris = closest_row["debris_object"]
    when = closest_row["time_of_closest_approach"].strftime("%d %b %Y, %H:%M UTC")

    if flagged:
        verdict = f'<b class="warn">inside the {SCREENING_VOLUME_KM:.0f} km flag threshold</b>'
    else:
        verdict = f'clear of the {SCREENING_VOLUME_KM:.0f} km flag threshold, by <b>{SCREENING_VOLUME_KM - approach_km:.1f} km</b>' if approach_km < SCREENING_VOLUME_KM * 3 else f'well clear of the {SCREENING_VOLUME_KM:.0f} km flag threshold'

    share = (flagged_count / total_pairs * 100) if total_pairs else 0.0

    return (
        f'The tightest pass in this window is <b>{station}</b> and <b>{debris}</b>, closing to '
        f'<b>{approach_km:.2f} km</b> on {when} &mdash; {verdict}. Any coarse pair inside '
        f'{REFINEMENT_THRESHOLD_KM:.0f} km was re-propagated at a finer time step so this figure is not an '
        f'artifact of the coarse 5-minute grid. Across all {total_pairs:,} station&ndash;debris pairs screened, '
        f'<b class="{"warn" if flagged_count else ""}">{flagged_count}</b> ({share:.1f}%) closed inside the flag '
        f'threshold. This is a distance-only first pass, not a collision probability &mdash; a real conjunction '
        f'assessment would fold in each object\'s position covariance before estimating actual risk.'
    )


def _periodogram_analysis(best_period, best_duration):
    return (
        f'The strongest periodic signal in the light curve sits at <b>{best_period:.4f} days</b>, with an '
        f'estimated transit duration of <b>{best_duration:.4f} days</b> ({best_duration * 24:.2f} hours). The '
        f'search swept {BLS_PERIOD_MIN_DAYS:.1f}&ndash;{BLS_PERIOD_MAX_DAYS:.1f} day periods; the marked peak is '
        f'the period Box Least Squares scored highest, not a confirmed planet &mdash; a real vetting pass would '
        f'check for a matching secondary eclipse, odd/even depth consistency, and centroid motion before ruling '
        f'out a false positive.'
    )


def _folded_analysis(depth_pct, best_duration):
    return (
        f'Folding the light curve on that period lines up every cycle on the same phase axis. The dip near phase '
        f'0 sits roughly <b>{depth_pct:.3f}%</b> below the median out-of-transit flux, over the '
        f'{best_duration * 24:.1f}-hour window BLS found &mdash; consistent with a small, well-defined transit '
        f'rather than scatter, though instrumental noise can produce a similar shape.'
    )


def _feature_analysis(feature_importances):
    ranked = sorted(feature_importances.items(), key=lambda item: item[1], reverse=True)
    top_three = ranked[:3]
    top_names = ", ".join(f"<b>{name}</b> ({value * 100:.1f}%)" for name, value in top_three)
    return (
        f'The classifier leans most heavily on {top_names} when telling a real planet candidate from a false '
        f'positive. That lines up with how vetting actually works in practice: transit shape and signal-to-noise '
        f'carry more information than any single stellar property on its own.'
    )


def _confusion_analysis(matrix, class_names, report_dict, accuracy_pct):
    matrix = list(matrix)
    worst_pair = None
    worst_count = -1
    for i, actual in enumerate(class_names):
        for j, predicted in enumerate(class_names):
            if i == j:
                continue
            count = matrix[i][j]
            if count > worst_count:
                worst_count = count
                worst_pair = (actual, predicted)

    confusion_sentence = ""
    if worst_pair and worst_count > 0:
        confusion_sentence = (
            f' The most common mix-up is <b>{worst_pair[0]}</b> objects predicted as <b>{worst_pair[1]}</b> '
            f'({worst_count} case{"s" if worst_count != 1 else ""} in the held-out test split).'
        )

    weakest_class = min(class_names, key=lambda name: report_dict.get(name, {}).get("recall", 1.0))
    weakest_recall = report_dict.get(weakest_class, {}).get("recall", 0.0) * 100

    return (
        f'On the held-out test split the model scores <b>{accuracy_pct:.1f}%</b> overall accuracy. Recall is '
        f'lowest for <b>{weakest_class}</b> ({weakest_recall:.1f}%), meaning that class is the one most often '
        f'missed.{confusion_sentence}'
    )


def build_report(
    conjunction_table,
    closest_pair_plot,
    koi_table,
    metrics,
    feature_plot,
    confusion_plot,
    periodogram_plot,
    folded_plot,
    light_curve_target,
    best_period,
    best_duration,
    transit_depth_pct,
):
    flagged_count = int(conjunction_table["flagged"].sum())
    closest_row = conjunction_table.iloc[0]
    accuracy_pct = metrics["accuracy"] * 100
    generated_at = datetime.now(timezone.utc).strftime("%d %b %Y, %H:%M UTC")
    row_limit = min(TABLE_ROW_LIMIT, len(conjunction_table))

    closest_tone = "coral" if flagged_count else ""
    hero_stats = "".join(
        [
            _stat_block(f"{len(conjunction_table):,}", "object pairs screened"),
            _stat_block(f"{closest_row['closest_approach_km']:.1f} km", "closest approach found", closest_tone),
            _stat_block(f"{flagged_count}", "conjunctions flagged", closest_tone),
            _stat_block(f"{len(koi_table):,}", "KOI records analyzed"),
            _stat_block(f"{accuracy_pct:.1f}%", "exoplanet classifier accuracy", "gold"),
        ]
    )

    classification_table = _classification_rows(metrics["report"], metrics["classes"])
    table_note = (
        f"Showing the {row_limit:,} closest pairs of {len(conjunction_table):,} screened, ranked by closest "
        f"approach. The complete table lives in <span class=\"mono\">output/project.db</span>."
        if len(conjunction_table) > row_limit
        else f"All {len(conjunction_table):,} screened pairs."
    )

    debris_analysis = _debris_analysis(conjunction_table, closest_row, flagged_count)
    periodogram_analysis = _periodogram_analysis(best_period, best_duration)
    folded_analysis = _folded_analysis(transit_depth_pct, best_duration)
    feature_analysis = _feature_analysis(metrics["feature_importances"])
    confusion_analysis = _confusion_analysis(
        metrics["confusion_matrix"], metrics["classes"], metrics["report"], accuracy_pct
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Orbital Mechanics Report</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">
<script src="{PLOTLY_CDN}"></script>
<style>{STYLE}</style>
</head>
<body>
<div class="page">

<header class="hero">
<div class="kicker">Generated {generated_at}</div>
<h1>Computational Orbital Mechanics &mdash; Debris Collision &amp; Exoplanet Detection</h1>
<p class="lede">Live conjunction screening against the CelesTrak catalogue, paired with a signal-processing and machine-learning pipeline built on NASA's Kepler Objects of Interest.</p>
<div class="stat-row">{hero_stats}</div>
</header>

<section class="module debris">
<div class="module-tag">Module 1</div>
<h2>Space debris collision screening</h2>
<p class="intro">Every tracked station is propagated against the {closest_row['debris_object']} debris family over a {conjunction_table.shape[0]}-pair screening pass using SGP4, and any pair that closes to within the screening volume is re-propagated at a much finer time step to pin down its true closest approach.</p>
<div class="panel">
<div class="chart-wrap">{closest_pair_plot}</div>
<div class="analysis"><span class="analysis-tag">Reading this chart</span>{debris_analysis}</div>
</div>
<div class="panel">
<div class="table-toolbar">
<div class="search-box">
<span class="search-icon">&#128269;</span>
<input type="search" id="table-search" placeholder="Search by station or object name&hellip;">
</div>
<label class="flag-toggle"><input type="checkbox" id="flag-only"> flagged only</label>
<span class="match-count" id="match-count"></span>
</div>
<div class="table-wrap">
<table id="conjunction-table">
<thead><tr>
<th data-sort-type="text">Station <span class="sort-arrow"></span></th>
<th data-sort-type="text">Object <span class="sort-arrow"></span></th>
<th data-sort-type="number">Closest approach <span class="sort-arrow"></span></th>
<th data-sort-type="text">Time (UTC) <span class="sort-arrow"></span></th>
<th data-sort-type="number">Status <span class="sort-arrow"></span></th>
</tr></thead>
<tbody>{_conjunction_rows(conjunction_table, row_limit)}</tbody>
</table>
</div>
<p class="table-note">{table_note} Click a column header to sort.</p>
</div>
</section>

<section class="module exoplanet">
<div class="module-tag">Module 2</div>
<h2>Exoplanet transit detection</h2>
<p class="intro">A Box Least Squares search over a real Kepler light curve for {light_curve_target} surfaces the strongest periodic dimming signal, phase-folded below, while a classifier trained on {len(koi_table):,} real KOI dispositions cross-checks candidates against NASA's own vetting.</p>
<div class="grid-two">
<div class="panel">
<div class="chart-wrap">{periodogram_plot}</div>
<div class="analysis"><span class="analysis-tag">Reading this chart</span>{periodogram_analysis}</div>
</div>
<div class="panel">
<div class="chart-wrap">{folded_plot}</div>
<div class="analysis"><span class="analysis-tag">Reading this chart</span>{folded_analysis}</div>
</div>
</div>
<div class="grid-two">
<div class="panel">
<div class="chart-wrap">{feature_plot}</div>
<div class="analysis"><span class="analysis-tag">Reading this chart</span>{feature_analysis}</div>
</div>
<div class="panel">
<div class="chart-wrap">{confusion_plot}</div>
<div class="analysis"><span class="analysis-tag">Reading this chart</span>{confusion_analysis}</div>
</div>
</div>
<div class="panel table-wrap">
<table>
<thead><tr><th>Disposition</th><th>Precision</th><th>Recall</th><th>F1</th><th>Support</th></tr></thead>
<tbody>{classification_table}</tbody>
</table>
</div>
</section>

<footer>
Data sources: CelesTrak (TLE orbital elements), NASA Exoplanet Archive (Kepler Objects of Interest, via its TAP service), and NASA/MAST via Lightkurve (Kepler light curves). The full screening table and KOI reference table are stored in <span class="mono">output/project.db</span>.
</footer>

</div>
<script>{SCRIPT}</script>
</body>
</html>"""

    return html


def write_report(html):
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(html, encoding="utf-8")
    return REPORT_PATH

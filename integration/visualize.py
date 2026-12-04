"""Interactive chart builders (Plotly) for the HTML report.

Each function returns an HTML <div> fragment (Plotly's inline JS, not the
full page) so report.py can drop it straight into the page body. The
Plotly runtime itself is loaded once, in the report's <head>.
"""

import numpy as np
import plotly.graph_objects as go

from config import SCREENING_VOLUME_KM

BACKGROUND = "#0A0E1A"
PANEL = "#121A2B"
GRID = "#263252"
TEXT = "#E6EAF2"
MUTED = "#94A0BA"
TEAL = "#4FD1C1"
GOLD = "#E0A94C"
CORAL = "#E2584F"

FONT_BODY = "IBM Plex Sans, Segoe UI, system-ui, sans-serif"
FONT_DISPLAY = "Space Grotesk, Segoe UI, system-ui, sans-serif"


def _layout(title, xaxis_title, yaxis_title, height=420, extra=None):
    layout = dict(
        title=dict(text=title, font=dict(color=TEXT, size=19, family=FONT_DISPLAY), x=0.02, xanchor="left"),
        paper_bgcolor=BACKGROUND,
        plot_bgcolor=PANEL,
        font=dict(color=TEXT, size=15, family=FONT_BODY),
        xaxis=dict(title=xaxis_title, gridcolor=GRID, zerolinecolor=GRID, color=MUTED, linecolor=GRID),
        yaxis=dict(title=yaxis_title, gridcolor=GRID, zerolinecolor=GRID, color=MUTED, linecolor=GRID),
        margin=dict(l=64, r=24, t=56, b=52),
        hoverlabel=dict(bgcolor=PANEL, font_color=TEXT, bordercolor=GRID, font_size=14),
        height=height,
        showlegend=False,
    )
    if extra:
        layout.update(extra)
    return go.Layout(**layout)


def _to_div(figure):
    return figure.to_html(
        full_html=False,
        include_plotlyjs=False,
        config={"displayModeBar": True, "displaylogo": False, "responsive": True, "scrollZoom": False},
    )


def plot_closest_conjunction(fine_epochs, separation_km, station_name, debris_name):
    figure = go.Figure()
    figure.add_trace(
        go.Scatter(
            x=fine_epochs,
            y=separation_km,
            mode="lines",
            line=dict(color=TEAL, width=2.5),
            name="Separation",
            hovertemplate="%{x|%H:%M:%S}<br>%{y:.2f} km<extra></extra>",
        )
    )
    figure.add_hline(
        y=SCREENING_VOLUME_KM,
        line=dict(color=CORAL, width=1.5, dash="dash"),
        annotation_text=f"flag threshold, {SCREENING_VOLUME_KM:.0f} km",
        annotation_font=dict(color=CORAL, size=13),
        annotation_position="top left",
    )
    figure.update_layout(_layout(f"{station_name} vs {debris_name}", "Time (fine resolution, UTC)", "Separation (km)"))
    return _to_div(figure)


def plot_periodogram(periodogram):
    period = periodogram.period.value
    power = periodogram.power.value
    best_index = int(np.argmax(power))

    figure = go.Figure()
    figure.add_trace(
        go.Scatter(
            x=period,
            y=power,
            mode="lines",
            line=dict(color=GOLD, width=1.6),
            hovertemplate="period %{x:.4f} d<br>power %{y:.3f}<extra></extra>",
        )
    )
    figure.add_trace(
        go.Scatter(
            x=[period[best_index]],
            y=[power[best_index]],
            mode="markers",
            marker=dict(color=CORAL, size=11, symbol="diamond", line=dict(color=TEXT, width=1)),
            hovertemplate=f"strongest candidate<br>{period[best_index]:.4f} d<extra></extra>",
        )
    )
    figure.update_layout(_layout("Box Least Squares periodogram", "Period (days)", "BLS power"))
    return _to_div(figure)


def plot_folded_curve(folded_light_curve):
    phase = folded_light_curve.phase.value
    flux = folded_light_curve.flux.value

    baseline = float(np.nanmedian(flux))
    dip_depth = baseline - float(np.nanpercentile(flux, 1))
    depth_pct = max(dip_depth, 0.0) * 100

    figure = go.Figure()
    figure.add_trace(
        go.Scattergl(
            x=phase,
            y=flux,
            mode="markers",
            marker=dict(color=TEAL, size=3, opacity=0.55),
            hovertemplate="phase %{x:.3f}<br>flux %{y:.5f}<extra></extra>",
        )
    )
    figure.update_layout(_layout("Phase-folded light curve", "Phase", "Normalized flux"))
    return _to_div(figure), depth_pct


def plot_feature_importance(feature_importances):
    names = list(feature_importances.keys())
    values = list(feature_importances.values())
    order = sorted(range(len(values)), key=lambda i: values[i])
    names = [names[i] for i in order]
    values = [values[i] for i in order]
    colors = [GOLD if i >= len(values) - 3 else "#8A6A3A" for i in range(len(values))]

    figure = go.Figure()
    figure.add_trace(
        go.Bar(
            x=values,
            y=names,
            orientation="h",
            marker=dict(color=colors),
            hovertemplate="%{y}<br>importance %{x:.3f}<extra></extra>",
        )
    )
    figure.update_layout(_layout("Classifier feature importance", "Importance", "", extra={"yaxis": dict(color=MUTED)}))
    return _to_div(figure)


def plot_confusion_matrix(matrix, class_names):
    matrix = np.asarray(matrix)
    text = matrix.astype(str)
    colorscale = [[0.0, PANEL], [0.55, "#1D6E63"], [1.0, TEAL]]

    figure = go.Figure(
        data=go.Heatmap(
            z=matrix,
            x=class_names,
            y=class_names,
            colorscale=colorscale,
            showscale=False,
            text=text,
            texttemplate="%{text}",
            textfont=dict(color=TEXT, size=15),
            hovertemplate="actual %{y}<br>predicted %{x}<br>count %{z}<extra></extra>",
            xgap=3,
            ygap=3,
        )
    )
    figure.update_layout(
        _layout(
            "Confusion matrix",
            "Predicted",
            "Actual",
            height=440,
            extra={"yaxis": dict(autorange="reversed", color=MUTED)},
        )
    )
    return _to_div(figure)

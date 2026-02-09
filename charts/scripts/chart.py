#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "matplotlib>=3.8",
#     "polars>=1.0",
# ]
# ///
"""
Chart generator with clean light theme.
Run with: uv run chart.py --type bar --title "My Chart" --data '...' --output /tmp/chart.png
Supports: bar, horizontal_bar, line, scatter, pie, area, multi_bar, multi_line.
"""

import argparse
import json
import sys
from datetime import datetime

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import polars as pl

# ── Theme ──────────────────────────────────────────────────────────────────────
THEME = {
    "bg": "#ffffff",
    "text": "#1a1a2e",
    "text_secondary": "#6b7280",
    "grid": "#f0f0f0",
    "spine": "#d1d5db",
    "accent": "#6366f1",
    "box_bg": "#f9fafb",
    "box_border": "#e5e7eb",
}

PALETTE = ["#6366f1", "#f59e0b", "#10b981", "#8b5cf6", "#ec4899", "#06b6d4", "#f97316", "#14b8a6"]
GRADIENT = ["#dbeafe", "#93c5fd", "#fbbf24", "#f97316", "#ef4444"]


def setup_theme(ax, fig):
    fig.patch.set_facecolor(THEME["bg"])
    ax.set_facecolor(THEME["bg"])
    ax.tick_params(colors=THEME["text_secondary"], labelsize=10)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color(THEME["spine"])
    ax.yaxis.grid(True, color=THEME["grid"], linestyle="-", linewidth=0.5)
    ax.set_axisbelow(True)


def get_colors(values, mode="auto"):
    n = len(values)
    if mode == "single":
        return [THEME["accent"]] * n
    elif mode == "category":
        return [PALETTE[i % len(PALETTE)] for i in range(n)]
    elif mode == "gradient":
        cmap = plt.colormaps.get_cmap("RdYlGn_r").resampled(n)
        return [cmap(i / max(n - 1, 1)) for i in range(n)]
    else:  # auto — intensity-based
        if not values:
            return []
        mn, mx = min(values), max(values)
        rng = mx - mn if mx != mn else 1
        colors = []
        for v in values:
            ratio = (v - mn) / rng
            idx = min(int(ratio * (len(GRADIENT) - 1)), len(GRADIENT) - 1)
            colors.append(GRADIENT[idx])
        return colors


def try_parse_dates(labels):
    """Try to parse labels as dates using Polars. Returns (dates, True) or (labels, False)."""
    try:
        s = pl.Series("d", labels)
        parsed = s.str.to_date("%Y-%m-%d", strict=True)
        return parsed.to_list(), True
    except Exception:
        pass
    try:
        s = pl.Series("d", labels)
        parsed = s.str.to_datetime("%Y-%m-%dT%H:%M:%S", strict=True)
        return [d.date() for d in parsed.to_list()], True
    except Exception:
        pass
    return labels, False


def build_dataframe(data, sort="none"):
    """Build a Polars DataFrame from data dict and optionally sort."""
    labels = data["labels"]
    values = data["values"]
    df = pl.DataFrame({"label": labels, "value": values})
    if sort == "desc":
        df = df.sort("value", descending=True)
    elif sort == "asc":
        df = df.sort("value")
    return df


def add_subtitle(ax, text):
    ax.text(
        0.98, 0.95, text,
        transform=ax.transAxes, fontsize=11, color=THEME["text_secondary"],
        ha="right", va="top",
        bbox=dict(boxstyle="round,pad=0.4", facecolor=THEME["box_bg"], edgecolor=THEME["box_border"], alpha=0.9),
    )


def add_threshold(ax, value, label=None):
    ax.axhline(y=value, color="#6366f1", linestyle="--", linewidth=0.8, alpha=0.5)
    if label:
        ax.text(ax.get_xlim()[0], value * 1.02, label, fontsize=8, color="#6366f1", alpha=0.7)


def chart_bar(ax, data, args):
    df = build_dataframe(data, args.sort)
    labels = df["label"].to_list()
    values = df["value"].to_list()
    x_dates, is_date = try_parse_dates(labels)

    colors = get_colors(values, args.color_mode)

    if is_date and args.sort == "none":
        dates_dt = [datetime(d.year, d.month, d.day) for d in x_dates]
        width = max(1, (max(dates_dt) - min(dates_dt)).days / len(dates_dt) * 0.6)
        bars = ax.bar(dates_dt, values, width=width, color=colors, edgecolor="none", alpha=0.9)
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %y"))
        ax.xaxis.set_major_locator(mdates.AutoDateLocator())
    else:
        x = range(len(labels))
        bars = ax.bar(x, values, color=colors, edgecolor="none", alpha=0.9)
        ax.set_xticks(list(x))
        ax.set_xticklabels(labels, rotation=45 if len(labels) > 10 else 0, ha="right" if len(labels) > 10 else "center")

    show = args.show_values or (args.show_values is None and len(values) < 30)
    if show:
        for bar, v in zip(bars, values):
            if v > max(values) * 0.15:
                ax.text(
                    bar.get_x() + bar.get_width() / 2, bar.get_height() + max(values) * 0.01,
                    str(v), ha="center", va="bottom", fontsize=8, color=THEME["text"], fontweight="bold",
                )


def chart_horizontal_bar(ax, data, args):
    df = build_dataframe(data, args.sort)
    labels = df["label"].to_list()
    values = df["value"].to_list()

    colors = get_colors(values, args.color_mode)
    y = range(len(labels))
    bars = ax.barh(y, values, color=colors, edgecolor="none", alpha=0.9)
    ax.set_yticks(list(y))
    ax.set_yticklabels(labels)
    ax.invert_yaxis()
    ax.xaxis.grid(True, color=THEME["grid"], linestyle="-", linewidth=0.5)
    ax.yaxis.grid(False)

    show = args.show_values or (args.show_values is None and len(values) < 30)
    if show:
        for bar, v in zip(bars, values):
            ax.text(bar.get_width() + max(values) * 0.01, bar.get_y() + bar.get_height() / 2,
                    str(v), ha="left", va="center", fontsize=9, color=THEME["text"], fontweight="bold")


def chart_line(ax, data, args):
    labels = data["labels"]
    values = data["values"]
    x_dates, is_date = try_parse_dates(labels)

    if is_date:
        x = [datetime(d.year, d.month, d.day) for d in x_dates]
    else:
        x = list(range(len(labels)))

    ax.plot(x, values, color=THEME["accent"], linewidth=2, marker="o", markersize=4, alpha=0.9)
    ax.fill_between(x, values, alpha=0.1, color=THEME["accent"])

    if is_date:
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %y"))
        ax.xaxis.set_major_locator(mdates.AutoDateLocator())
    else:
        ax.set_xticks(x)
        ax.set_xticklabels(labels, rotation=45 if len(labels) > 10 else 0, ha="right" if len(labels) > 10 else "center")


def chart_scatter(ax, data, args):
    x = data.get("x", list(range(len(data.get("values", [])))))
    y = data.get("y", data.get("values", []))
    labels = data.get("labels", [])

    ax.scatter(x, y, color=THEME["accent"], s=60, alpha=0.8, edgecolors="white", linewidth=0.5)
    for i, lbl in enumerate(labels):
        if lbl:
            ax.annotate(lbl, (x[i], y[i]), textcoords="offset points", xytext=(5, 5),
                        fontsize=8, color=THEME["text_secondary"])


def chart_pie(ax, data, args):
    df = pl.DataFrame({"label": data["labels"], "value": data["values"]})
    total = df["value"].sum()
    threshold = total * 0.03

    # Filter small slices
    big = df.filter(pl.col("value") >= threshold)
    other_val = total - big["value"].sum()

    labels = big["label"].to_list()
    values = big["value"].to_list()
    if other_val > 0:
        labels.append("Other")
        values.append(other_val)

    colors = [PALETTE[i % len(PALETTE)] for i in range(len(values))]

    wedges, texts, autotexts = ax.pie(
        values, labels=labels, colors=colors, autopct="%1.1f%%",
        startangle=90, textprops={"color": THEME["text"], "fontsize": 10},
    )
    for t in autotexts:
        t.set_fontsize(9)
        t.set_color("white")


def chart_area(ax, data, args):
    labels = data["labels"]
    values = data["values"]
    x_dates, is_date = try_parse_dates(labels)

    if is_date:
        x = [datetime(d.year, d.month, d.day) for d in x_dates]
    else:
        x = list(range(len(labels)))

    ax.fill_between(x, values, alpha=0.3, color=THEME["accent"])
    ax.plot(x, values, color=THEME["accent"], linewidth=2)

    if is_date:
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %y"))
        ax.xaxis.set_major_locator(mdates.AutoDateLocator())
    else:
        ax.set_xticks(x)
        ax.set_xticklabels(labels, rotation=45 if len(labels) > 10 else 0)


def chart_multi_bar(ax, data, args):
    labels = data["labels"]
    series = data["series"]
    x = pl.Series("x", list(range(len(labels))))
    n = len(series)
    width = 0.8 / n

    for i, s in enumerate(series):
        offset = (i - n / 2 + 0.5) * width
        color = PALETTE[i % len(PALETTE)]
        ax.bar((x + offset).to_list(), s["values"], width, label=s["name"], color=color, alpha=0.9)

    ax.set_xticks(x.to_list())
    ax.set_xticklabels(labels, rotation=45 if len(labels) > 10 else 0, ha="right" if len(labels) > 10 else "center")
    ax.legend(facecolor=THEME["box_bg"], edgecolor=THEME["box_border"], labelcolor=THEME["text"])


def chart_multi_line(ax, data, args):
    labels = data["labels"]
    series = data["series"]
    x_dates, is_date = try_parse_dates(labels)

    if is_date:
        x = [datetime(d.year, d.month, d.day) for d in x_dates]
    else:
        x = list(range(len(labels)))

    for i, s in enumerate(series):
        color = PALETTE[i % len(PALETTE)]
        ax.plot(x, s["values"], color=color, linewidth=2, marker="o", markersize=3, label=s["name"], alpha=0.9)

    if is_date:
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %y"))
        ax.xaxis.set_major_locator(mdates.AutoDateLocator())
    else:
        ax.set_xticks(x)
        ax.set_xticklabels(labels, rotation=45 if len(labels) > 10 else 0)

    ax.legend(facecolor=THEME["box_bg"], edgecolor=THEME["box_border"], labelcolor=THEME["text"])


CHART_TYPES = {
    "bar": chart_bar,
    "horizontal_bar": chart_horizontal_bar,
    "line": chart_line,
    "scatter": chart_scatter,
    "pie": chart_pie,
    "area": chart_area,
    "multi_bar": chart_multi_bar,
    "multi_line": chart_multi_line,
}


def main():
    parser = argparse.ArgumentParser(description="Generate charts with clean light theme")
    parser.add_argument("--type", required=True, choices=CHART_TYPES.keys())
    parser.add_argument("--title", required=True)
    parser.add_argument("--data", required=True, help="JSON data string")
    parser.add_argument("--output", required=True)
    parser.add_argument("--xlabel", default="")
    parser.add_argument("--ylabel", default="")
    parser.add_argument("--width", type=float, default=14)
    parser.add_argument("--height", type=float, default=7)
    parser.add_argument("--dpi", type=int, default=150)
    parser.add_argument("--color-mode", default="auto", choices=["auto", "gradient", "single", "category"])
    parser.add_argument("--threshold", type=float, default=None)
    parser.add_argument("--threshold-label", default=None)
    parser.add_argument("--show-values", default=None, type=lambda x: x.lower() == "true")
    parser.add_argument("--sort", default="none", choices=["desc", "asc", "none"])
    parser.add_argument("--subtitle", default=None)
    parser.add_argument("--csv", default=None, help="Read data from CSV file (columns: label, value)")

    args = parser.parse_args()

    if args.csv:
        df = pl.read_csv(args.csv)
        data = {"labels": df["label"].to_list(), "values": df["value"].to_list()}
    else:
        data = json.loads(args.data)

    fig, ax = plt.subplots(figsize=(args.width, args.height))
    setup_theme(ax, fig)

    ax.set_title(args.title, fontsize=18, color=THEME["text"], fontweight="bold", pad=20)
    if args.xlabel:
        ax.set_xlabel(args.xlabel, fontsize=13, color=THEME["text_secondary"])
    if args.ylabel:
        ax.set_ylabel(args.ylabel, fontsize=13, color=THEME["text_secondary"])

    CHART_TYPES[args.type](ax, data, args)

    if args.subtitle:
        add_subtitle(ax, args.subtitle)
    if args.threshold is not None:
        add_threshold(ax, args.threshold, args.threshold_label)

    plt.tight_layout()
    plt.savefig(args.output, dpi=args.dpi, bbox_inches="tight", facecolor=THEME["bg"])
    plt.close()
    print(f"Chart saved: {args.output}")


if __name__ == "__main__":
    main()

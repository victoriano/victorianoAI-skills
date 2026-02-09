---
name: charts
description: Generate charts and data visualizations (bar, line, scatter, pie, heatmap, area) as PNG images using matplotlib. Use when asked to create a chart, graph, plot, visualization, or diagram of data. Triggers on "chart", "graph", "gráfica", "gráfico", "bar chart", "plot", "visualize data", "line chart", "pie chart", "scatter plot".
---

# Charts Skill

Generate publication-quality charts as PNG images using matplotlib with a clean light theme.

## Quick Start

```bash
uv run <skill_dir>/scripts/chart.py --type bar --title "My Chart" --data '{"labels":["A","B","C"],"values":[10,20,30]}' --output /tmp/chart.png
```

Uses PEP 723 inline script metadata — `uv run` auto-resolves `matplotlib` and `polars` deps (cached after first run, near-instant). No manual pip install needed.

## Chart Types

| Type | Use case |
|------|----------|
| `bar` | Compare categories or counts |
| `horizontal_bar` | Compare categories with long labels |
| `line` | Trends over time |
| `scatter` | Correlations between two variables |
| `pie` | Proportions of a whole |
| `area` | Cumulative trends |
| `multi_bar` | Grouped comparison |
| `multi_line` | Multiple trend lines |

## Parameters

All passed as CLI args to `scripts/chart.py`:

| Param | Required | Description |
|-------|----------|-------------|
| `--type` | Yes | Chart type (see above) |
| `--title` | Yes | Chart title |
| `--data` | Yes | JSON string with chart data (see Data Formats) |
| `--output` | Yes | Output PNG path |
| `--xlabel` | No | X-axis label |
| `--ylabel` | No | Y-axis label |
| `--width` | No | Figure width in inches (default: 14) |
| `--height` | No | Figure height in inches (default: 7) |
| `--dpi` | No | Resolution (default: 150) |
| `--color-mode` | No | `auto` (default), `gradient`, `single`, `category` |
| `--threshold` | No | Draw a horizontal threshold line at this value |
| `--threshold-label` | No | Label for the threshold line |
| `--show-values` | No | Show value labels on bars/points (default: auto for bars with <30 items) |
| `--sort` | No | `desc`, `asc`, or `none` (default: none) |
| `--subtitle` | No | Subtitle / annotation text (top-right box) |

## Data Formats

### Single series (bar, line, scatter, pie, area, horizontal_bar)
```json
{"labels": ["Jan", "Feb", "Mar"], "values": [10, 20, 30]}
```

### Date-based (line, bar, area) — auto-formats x-axis
```json
{"labels": ["2025-01-01", "2025-02-01", "2025-03-01"], "values": [10, 20, 30]}
```

### Multi-series (multi_bar, multi_line)
```json
{
  "labels": ["Q1", "Q2", "Q3"],
  "series": [
    {"name": "Revenue", "values": [100, 150, 200]},
    {"name": "Costs", "values": [80, 90, 110]}
  ]
}
```

### Scatter with two axes
```json
{"x": [1, 2, 3, 4], "y": [10, 20, 15, 25], "labels": ["A", "B", "C", "D"]}
```

## Color Modes

- **auto**: Intensity-based gradient for single series (darker=lower, brighter=higher). Default.
- **gradient**: Explicit gradient from cool to warm colors.
- **single**: One accent color for all bars/points.
- **category**: Distinct colors per category (good for pie charts and comparisons).

## Workflow

1. Prepare data as JSON or CSV
2. Run `uv run <skill_dir>/scripts/chart.py` with appropriate type and params
3. Send the output PNG to the user via `message` tool

## CSV Input

Instead of `--data` JSON, pass `--csv /path/to/file.csv` with columns `label` and `value`.

## Tips

- For time series with sparse dates, use `bar` (not `line`) to avoid misleading interpolation.
- Use `--sort desc` for ranking charts.
- Use `--threshold` to highlight reference lines (goals, averages, limits).
- The script auto-detects date labels and formats the x-axis accordingly.
- For >30 bars, value labels are hidden by default to avoid clutter.
- Pie charts auto-calculate percentages and hide slices <3%.

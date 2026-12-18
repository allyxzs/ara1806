"""Walking Route Planner core: shade, safety and rest stops per segment.

Scores come only from the segments the user describes; there is no map.
"""
from __future__ import annotations


def _r2(v):
    return round(v + 0.0, 2)


def plan_route(data):
    pace = float(data.get("pace_kmh", 4.8))
    segments_in = data.get("segments") or []
    if pace <= 0 or pace > 12:
        raise ValueError("pace_kmh must be between 0 and 12")
    if not segments_in:
        raise ValueError("segments must be a non-empty list")

    segments = []
    total_m = 0.0
    total_min = 0.0
    shade_weighted = 0.0
    safety_weighted = 0.0
    warnings = []
    since_rest = 0.0
    max_gap = 0.0

    for raw in segments_in:
        name = str(raw.get("name", "Segment"))
        dist = float(raw.get("distance_m", 0))
        shade = float(raw.get("shade_pct", 0))
        lighting = float(raw.get("lighting", 0))
        sidewalk = bool(raw.get("sidewalk", False))
        slope = float(raw.get("slope_pct", 0))
        rest = bool(raw.get("rest_stop", False))
        if dist <= 0:
            raise ValueError(f"segment {name!r}: distance_m must be positive")
        if not 0 <= shade <= 100 or not 0 <= lighting <= 5:
            raise ValueError(f"segment {name!r}: shade_pct 0-100, lighting 0-5")

        factor = max(0.5, min(1.1, 1 - slope * 0.03))
        minutes = dist / 1000 / (pace * factor) * 60
        safety = min(100.0, lighting * 12 + (25 if sidewalk else 0) + shade * 0.15)

        total_m += dist
        total_min += minutes
        shade_weighted += shade * dist
        safety_weighted += safety * dist
        since_rest += dist
        if rest:
            max_gap = max(max_gap, since_rest)
            since_rest = 0.0
        if slope > 8 and "steep" not in warnings:
            warnings.append("steep")
        if lighting <= 1 and "dark" not in warnings:
            warnings.append("dark")
        if not sidewalk and "no_sidewalk" not in warnings:
            warnings.append("no_sidewalk")

        segments.append({
            "name": name, "distance_m": _r2(dist), "minutes": _r2(minutes),
            "shade_pct": _r2(shade), "lighting": lighting,
            "sidewalk": sidewalk, "slope_pct": _r2(slope),
            "rest_stop": rest, "safety": _r2(safety),
        })

    max_gap = max(max_gap, since_rest)
    shade_pct = shade_weighted / total_m
    safety_score = safety_weighted / total_m
    if max_gap > 1500:
        warnings.insert(0, "long_no_rest")
    if shade_pct < 30:
        warnings.append("low_shade")
    route_score = safety_score * 0.5 + shade_pct * 0.3 + (100 - min(100.0, max_gap / 30)) * 0.2

    return {
        "segments": segments,
        "total_km": _r2(total_m / 1000),
        "total_min": _r2(total_min),
        "shade_pct": _r2(shade_pct),
        "safety_score": _r2(safety_score),
        "route_score": _r2(route_score),
        "max_rest_gap_m": _r2(max_gap),
        "warnings": warnings,
    }


DEMO_INPUT = {
    "pace_kmh": 4.8,
    "segments": [
        {"name": "Elm Street", "distance_m": 600, "shade_pct": 70, "lighting": 4,
         "sidewalk": True, "slope_pct": 1, "rest_stop": False},
        {"name": "Market Square", "distance_m": 450, "shade_pct": 35, "lighting": 5,
         "sidewalk": True, "slope_pct": 0, "rest_stop": True},
        {"name": "Riverside Path", "distance_m": 1100, "shade_pct": 85, "lighting": 3,
         "sidewalk": True, "slope_pct": 2, "rest_stop": False},
        {"name": "Hill Steps", "distance_m": 380, "shade_pct": 55, "lighting": 2,
         "sidewalk": False, "slope_pct": 9, "rest_stop": False},
        {"name": "Old Town Lane", "distance_m": 520, "shade_pct": 60, "lighting": 4,
         "sidewalk": True, "slope_pct": 3, "rest_stop": True},
    ],
}


def demo_text(lang="en"):
    headers = {
        "en": "ARA 1806 Walking Route Planner — demo (5 segments)",
        "pt": "ARA 1806 Walking Route Planner — demo (5 trechos)",
        "es": "ARA 1806 Walking Route Planner — demo (5 tramos)",
    }
    r = plan_route(DEMO_INPUT)
    lines = [headers.get(lang, headers["en"])]
    for s in r["segments"]:
        lines.append(f"{s['name']:<16} {s['distance_m']:6.0f} m  {s['minutes']:5.1f} min  shade {s['shade_pct']:.0f}%")
    lines.append(f"total {r['total_km']:.2f} km in {r['total_min']:.0f} min, "
                 f"shade {r['shade_pct']:.0f}%, safety {r['safety_score']:.0f}, "
                 f"route score {r['route_score']:.0f}")
    lines.append("warnings: " + (", ".join(r["warnings"]) or "none"))
    return "\n".join(lines) + "\n"


def chart_bars():
    r = plan_route(DEMO_INPUT)
    return [(s["name"].split()[0], s["shade_pct"], f"{s['shade_pct']:.0f}%")
            for s in r["segments"]]

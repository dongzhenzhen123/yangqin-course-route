"""Choose duplicate yangqin course positions for a passage with fixed hand assignments."""
import argparse
import json
import math
from pathlib import Path


HANDS = ("left", "right")


def point(value):
    if (not isinstance(value, list) or len(value) != 2 or
            any(type(n) not in (int, float) or not math.isfinite(n) for n in value)):
        raise ValueError("Every position needs two finite coordinates in centimetres")
    return tuple(value)


def chart_from(rows):
    if not isinstance(rows, dict) or not rows:
        raise ValueError("Supply a chart keyed by the sounding pitch and octave")
    chart = {}
    for note, positions in rows.items():
        if not isinstance(note, str) or not note.strip() or not isinstance(positions, dict) or not positions:
            raise ValueError("Each pitch needs a nonempty map of course labels to coordinates")
        if any(not isinstance(label, str) or not label.strip() for label in positions):
            raise ValueError("Use nonempty course labels")
        chart[note] = {label: point(xy) for label, xy in sorted(positions.items())}
    return chart


def plan_hand(positions, start):
    """Dynamic programming over one hand's successive strikes."""
    if not positions:
        return [], 0.0
    previous = positions[0]
    costs = {label: math.dist(start, xy) if start is not None else 0.0 for label, xy in previous.items()}
    parents = []
    for choices in positions[1:]:
        next_costs, parent = {}, {}
        for label, xy in choices.items():
            next_costs[label], parent[label] = min(
                (costs[prior] + math.dist(previous[prior], xy), prior) for prior in previous
            )
        parents.append(parent)
        previous, costs = choices, next_costs
    travel, final = min((distance, label) for label, distance in costs.items())
    if not math.isfinite(travel):
        raise ValueError("Travel distance exceeds floating-point range")
    path = [final]
    for parent in reversed(parents):
        path.append(parent[path[-1]])
    return path[::-1], travel


def plan(data):
    if not isinstance(data, dict):
        raise ValueError("Expected a JSON object")
    chart = chart_from(data.get("courses"))
    phrase = data.get("phrase")
    if not isinstance(phrase, list) or not phrase:
        raise ValueError("Supply at least one strike in phrase")
    starts = data.get("start_cm", {})
    if not isinstance(starts, dict) or set(starts).difference(HANDS):
        raise ValueError("start_cm accepts left and right hand coordinates")
    starts = {hand: point(xy) for hand, xy in starts.items()}
    strikes = []
    choices_by_hand = {hand: [] for hand in HANDS}
    for i, row in enumerate(phrase, 1):
        if not isinstance(row, list) or len(row) != 2:
            raise ValueError(f"Strike {i} needs a [hand, pitch] pair")
        hand, note = row
        if hand not in HANDS or not isinstance(note, str) or note not in chart:
            raise ValueError(f"Strike {i} needs a known hand and a pitch present on this chart")
        choices_by_hand[hand].append(chart[note])
        strikes.append((hand, note))
    distance, paths = {}, {}
    for hand in HANDS:
        labels, distance[hand] = plan_hand(choices_by_hand[hand], starts.get(hand))
        paths[hand] = iter(labels)
    route = [{"hand": hand, "pitch": note, "course": next(paths[hand])} for hand, note in strikes]
    return {"route": route, "travel_cm": distance, "total_cm": sum(distance.values())}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("chart_and_phrase", help="JSON file containing courses, phrase and optional start_cm")
    args = parser.parse_args()
    try:
        data = json.loads(Path(args.chart_and_phrase).read_text(encoding="utf-8-sig"))
        print(json.dumps(plan(data), indent=2, allow_nan=False))
    except (OSError, ValueError, OverflowError) as error:
        parser.exit(2, f"{error}\n")

"""Recompute alert metrics from the aggregate counts in the report."""
from typing import NamedTuple


class Counts(NamedTuple):
    hits: int
    false_alarms: int
    misses: int
    correct_rejections: int


def metrics(counts):
    if any(type(n) is not int or n < 0 for n in counts):
        raise ValueError("Counts must be nonnegative integers")
    alerts = counts.hits + counts.false_alarms
    events = counts.hits + counts.misses
    return {
        "days": sum(counts),
        "alerts": alerts,
        "events": events,
        "precision": counts.hits / alerts if alerts else None,
        "recall": counts.hits / events if events else None,
    }


MODELS = {
    "Before ensemble": Counts(42, 9, 14, 280),
    "With ensemble": Counts(39, 8, 17, 281),
}


if __name__ == "__main__":
    for name, counts in MODELS.items():
        result = metrics(counts)
        print(name)
        print(f"  {result['days']} days, {result['alerts']} alerts, {result['events']} events")
        print(f"  Precision {result['precision']:.1%}, recall {result['recall']:.1%}")
        print(f"  {counts.false_alarms} false alarms, {counts.misses} misses")

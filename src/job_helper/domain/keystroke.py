import random


def keystroke_delays(text: str, rng: random.Random | None = None) -> tuple[float, ...]:
    source = rng or random
    pauses: list[float] = []
    for _ in text:
        delay = source.uniform(0.055, 0.140)
        if source.random() < 0.08:
            delay += source.uniform(0.200, 0.400)
        pauses.append(delay)
    return tuple(pauses)

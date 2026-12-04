import random

MAX_READING_SECONDS = 20.0


def startup_delay(rng: random.Random | None = None) -> float:
    source = rng or random
    return source.uniform(2.5, 8.0)


def between_steps_delay(rng: random.Random | None = None) -> float:
    source = rng or random
    if source.random() < 0.10:
        return source.uniform(6.0, 18.0)
    return source.uniform(0.6, 2.4)


def reading_delay(text: str, rng: random.Random | None = None) -> float:
    source = rng or random
    seconds = 0.8 + 0.03 * len(text) + source.uniform(-0.2, 0.6)
    return min(MAX_READING_SECONDS, max(0.5, seconds))

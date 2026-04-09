import random
from datetime import datetime
from schemas import WatchData, DeterministicOutput, UserStateVector

EMBEDDING_DIM = 32  # placeholder — set to real dim when model is ready

async def run_deterministic_model(
    user_id: str,
    watch_data: WatchData,
    llm_args: dict,
) -> DeterministicOutput:
    """
    Stub: replace this entire function body with the real model call.
    The interface (inputs / outputs) should remain stable.
    """
    embedding = _fake_embedding(watch_data)

    hrv = watch_data.heart.heart_rate_variability
    named = {
        "recovery":  _clamp(hrv / 100),
        "stress":    _clamp(1 - hrv / 100),
        "readiness": _clamp(watch_data.sleep.sleep_score / 100
                             if watch_data.sleep.sleep_score else 0.5),
        "activity":  _clamp(watch_data.activity.exercise_time_minutes / 60),
    }

    state = UserStateVector(
        embedding=embedding,
        dimensions=EMBEDDING_DIM,
        confidence=0.85,        # stub always confident
        version="stub-0.1",
        named_dimensions=named,
    )

    return DeterministicOutput(
        user_id=user_id,
        computed_at=datetime.utcnow(),
        state=state,
        delta=None,   # delta requires storing previous snapshots — add later
    )

def _fake_embedding(watch_data: WatchData) -> list[float]:
    # Deterministic-ish seed so same data → same vector
    seed = int(watch_data.heart.resting_heart_rate * 100 + watch_data.heart.heart_rate_variability)
    rng = random.Random(seed)
    return [round(rng.gauss(0, 1), 4) for _ in range(EMBEDDING_DIM)]

def _clamp(v: float, lo=0.0, hi=1.0) -> float:
    return max(lo, min(hi, v))

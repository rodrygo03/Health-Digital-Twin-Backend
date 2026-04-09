from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

# ---------------------------------------------------------------------------
# Watch data — mirrors Apple HealthKit identifiers
# ---------------------------------------------------------------------------

class HeartMetrics(BaseModel):
    resting_heart_rate:     float           # bpm
    heart_rate_variability: float           # RMSSD, ms
    heart_rate:             float           # current bpm
    vo2_max:                Optional[float] = None


class SleepMetrics(BaseModel):
    total_duration_hours:   float
    deep_sleep_hours:       float
    rem_sleep_hours:        float
    awake_duration_hours:   float
    sleep_score:            Optional[float] = None   # 0–100
    bedtime_start:          Optional[datetime] = None
    wake_time_end:          Optional[datetime] = None


class ActivityMetrics(BaseModel):
    step_count:             int
    active_energy_burned:   float           # kcal
    exercise_time_minutes:  float
    stand_hours:            int
    vo2_max:                Optional[float] = None


class WorkoutSession(BaseModel):
    workout_activity_type:  str             # e.g. "HKWorkoutActivityTypeRunning"
    duration_minutes:       float
    average_heart_rate:     float           # bpm
    maximum_heart_rate:     float           # bpm
    energy_burned:          float           # kcal
    start_date:             datetime


class WatchData(BaseModel):
    recorded_at:                    datetime
    heart:                          HeartMetrics
    sleep:                          SleepMetrics
    activity:                       ActivityMetrics
    workouts:                       list[WorkoutSession] = Field(default_factory=list)
    blood_oxygen_saturation:        Optional[float] = None   # %
    respiratory_rate_bpm:           Optional[float] = None
    wrist_temperature_delta_c:      Optional[float] = None   # vs baseline
    environmental_audio_exposure_db: Optional[float] = None  # dB


# ---------------------------------------------------------------------------
# Agent request
# ---------------------------------------------------------------------------

class AgentRequest(BaseModel):
    session_id: str
    user_id:    str
    message:    str
    watch_data: WatchData
    timestamp:  datetime = Field(default_factory=datetime.utcnow)


# ---------------------------------------------------------------------------
# Deterministic model I/O
# ---------------------------------------------------------------------------

class DeterministicInput(BaseModel):
    user_id:      str
    recorded_at:  datetime
    features:     list[float]   # ordered, normalised
    feature_keys: list[str]     # parallel labels for interpretability


class UserStateVector(BaseModel):
    """Physiological state produced by the deterministic model."""
    embedding:        list[float]
    dimensions:       int
    confidence:       float                          # 0–1
    version:          str
    named_dimensions: Optional[dict[str, float]] = None
    # e.g. {"recovery": 0.72, "stress": 0.31} — the LLM reasons over these


class DeterministicOutput(BaseModel):
    user_id:     str
    computed_at: datetime
    state:       UserStateVector
    delta:       Optional[UserStateVector] = None   # change vs previous snapshot


# ---------------------------------------------------------------------------
# Agent response
# ---------------------------------------------------------------------------

class AgentResponse(BaseModel):
    session_id:     str
    message:        str                     # natural language reply
    state_snapshot: Optional[DeterministicOutput] = None
    insights:       list[str] = []          # structured bullets for the app UI
    follow_up:      Optional[str] = None    # suggested next question
    confidence:     Optional[float] = None  # from DeterministicOutput.state.confidence

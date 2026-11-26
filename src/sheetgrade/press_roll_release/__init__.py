"""压榨换辊放行与湿部基线重算。"""

from . import algorithm as _algorithm
from .algorithm import (
    AXIS_FIELDS,
    LabReservationLedger,
    LabSlotLedger,
    LabSlots,
    LaboratoryLedger,
    PressRollBaselineService,
    PressRollReleaseService,
    build_post_change_baseline,
    build_press_roll_baseline,
    build_wet_baseline,
    confirm_roll_break,
    confirm_press_roll_break,
    continuous_segments,
    detect_press_roll_break,
    detect_roll_break,
    evaluate,
    plan_press_roll,
    plan_press_roll_release,
    rebase_wet_baseline,
    reconcile_batch,
    reconcile_press_roll,
    reconcile_press_roll_batch,
    release_after_press_roll,
    release_batch_idempotent,
    release_press_roll_batch,
    reserve_key,
    reservation_key,
    run_press_roll_release,
    score_reading_with_baseline,
    score_wet_signal,
    segment_meter_readings,
    segment_readings,
    split_continuous_segments,
)

__all__ = [
    "AXIS_FIELDS", "evaluate", "plan_press_roll_release", "reconcile_press_roll_batch",
    "reconcile_press_roll", "release_press_roll_batch", "release_after_press_roll",
    "plan_press_roll", "run_press_roll_release", "reconcile_batch",
    "release_batch_idempotent", "build_wet_baseline", "build_post_change_baseline",
    "build_press_roll_baseline", "rebase_wet_baseline", "confirm_press_roll_break",
    "detect_press_roll_break", "confirm_roll_break", "detect_roll_break",
    "segment_readings", "split_continuous_segments", "continuous_segments",
    "segment_meter_readings", "score_reading_with_baseline", "score_wet_signal",
    "reservation_key", "reserve_key", "LabReservationLedger", "LabSlotLedger",
    "LaboratoryLedger", "LabSlots", "PressRollReleaseService", "PressRollBaselineService",
]


def __getattr__(name):
    """兼容参考实现中可能使用的近义命名。"""
    return _algorithm.dynamic_attribute(name)

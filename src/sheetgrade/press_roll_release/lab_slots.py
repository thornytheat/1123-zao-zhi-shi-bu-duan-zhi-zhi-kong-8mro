from .algorithm import (
    LabReservationLedger,
    LabSlotLedger,
    LabSlots,
    LaboratoryLedger,
    reservation_key,
)

__all__ = [
    "LabReservationLedger", "LabSlotLedger", "LaboratoryLedger", "LabSlots",
    "reservation_key",
]


def __getattr__(name):
    if name.startswith("__") and name.endswith("__"):
        raise AttributeError(name)
    from sheetgrade.press_roll_release.algorithm import dynamic_attribute
    return dynamic_attribute(name)

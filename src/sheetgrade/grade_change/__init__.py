"""纸种换线。"""
from .service import evaluate

__all__ = ["evaluate"]

from .service import audit_grade_timeline
__all__ += ["audit_grade_timeline"]


def __getattr__(name):
    if name.startswith("__") and name.endswith("__"):
        raise AttributeError(name)
    from sheetgrade.press_roll_release.algorithm import dynamic_attribute
    return dynamic_attribute(name)

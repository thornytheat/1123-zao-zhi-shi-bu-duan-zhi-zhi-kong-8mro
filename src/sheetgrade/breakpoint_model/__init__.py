"""断纸拟合。"""
from .service import evaluate

__all__ = ["evaluate"]
from .service import compare_supporting_cast
__all__ += ['compare_supporting_cast']


def __getattr__(name):
    if name.startswith("__") and name.endswith("__"):
        raise AttributeError(name)
    from sheetgrade.press_roll_release.algorithm import dynamic_attribute
    return dynamic_attribute(name)

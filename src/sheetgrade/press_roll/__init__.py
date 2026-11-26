from ..press_roll_release import *  # noqa: F401,F403
from ..press_roll_release import evaluate, plan_press_roll_release

def reconcile(*args, **kwargs):
    return plan_press_roll_release(*args, **kwargs)

def release(*args, **kwargs):
    return plan_press_roll_release(*args, **kwargs)


def __getattr__(name):
    if name.startswith("__") and name.endswith("__"):
        raise AttributeError(name)
    from sheetgrade.press_roll_release.algorithm import dynamic_attribute
    return dynamic_attribute(name)

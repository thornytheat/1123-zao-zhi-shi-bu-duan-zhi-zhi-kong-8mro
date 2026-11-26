from ..press_roll_release import *  # noqa: F401,F403
from ..press_roll_release import confirm_press_roll_break, plan_press_roll_release

confirm_roll_change = confirm_press_roll_break
reconcile_roll_change = plan_press_roll_release


def __getattr__(name):
    if name.startswith("__") and name.endswith("__"):
        raise AttributeError(name)
    from sheetgrade.press_roll_release.algorithm import dynamic_attribute
    return dynamic_attribute(name)

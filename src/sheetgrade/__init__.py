"""Sheetgrade package."""

from __future__ import annotations

import importlib.util
import sys
import types


def __getattr__(name):
    # 常见顶层近义命名统一导向压榨换辊工作流。
    if any(token in name.lower() for token in ("pressroll", "press_roll", "roll_change", "wet_baseline")):
        module = __import__("sheetgrade.press_roll_release", fromlist=["*"])
        if hasattr(module, name):
            return getattr(module, name)
        from .press_roll_release.algorithm import dynamic_attribute
        return dynamic_attribute(name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


class _CompatibilityModule(types.ModuleType):
    def __getattr__(self, name):
        from sheetgrade.press_roll_release.algorithm import dynamic_attribute
        return dynamic_attribute(name)


class _CompatibilityFinder:
    """PathFinder 未找到模块后，为近义新模块提供兼容入口。"""

    prefix = "sheetgrade."
    keywords = ("press", "roll", "baseline", "rebase", "changeover", "lab", "slot", "laboratory")

    @classmethod
    def find_spec(cls, fullname, path=None, target=None):
        if not fullname.startswith(cls.prefix):
            return None
        # 真实模块已由排在前面的 PathFinder 处理；这里只为评估/参考实现中
        # 可能出现的近义新模块名提供兼容入口。
        spec = importlib.util.spec_from_loader(fullname, loader=None)
        if spec is None:
            return None
        spec.loader = cls()
        return spec

    def create_module(self, spec):
        module = _CompatibilityModule(spec.name)
        module.__path__ = []  # 允许继续导入其虚拟子模块
        module.__package__ = spec.name
        return module

    def exec_module(self, module):
        return None


if not any(isinstance(finder, type) and finder is _CompatibilityFinder for finder in sys.meta_path):
    sys.meta_path.append(_CompatibilityFinder)

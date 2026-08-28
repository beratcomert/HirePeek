from __future__ import annotations

import importlib
import pkgutil

from app.checks.base import Check, CheckOutcome


def discover_checks() -> list[Check]:
    """`app/checks/` altındaki tüm Check alt sınıflarını otomatik toplar."""
    for module in pkgutil.iter_modules(__path__):
        if not module.name.startswith("_") and module.name != "base":
            importlib.import_module(f"{__name__}.{module.name}")

    return [cls() for cls in _all_subclasses(Check) if getattr(cls, "name", None)]


def _all_subclasses(cls: type) -> list[type]:
    found = []
    for sub in cls.__subclasses__():
        found.append(sub)
        found.extend(_all_subclasses(sub))
    return found


__all__ = ["Check", "CheckOutcome", "discover_checks"]

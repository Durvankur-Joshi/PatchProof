"""Rules the model cannot talk its way around."""
from .cheats import check_cheats
from .imports import check_imports
from .paths import check_path
from .secrets import check_secrets, find_injection

__all__ = ["check_path", "check_cheats", "check_imports", "check_secrets", "find_injection"]

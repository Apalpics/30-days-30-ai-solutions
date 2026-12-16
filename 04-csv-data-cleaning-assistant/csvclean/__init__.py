"""A small assistant that profiles and cleans messy CSV files."""

from .cleaner import CleanResult, clean
from .profile import profile

__all__ = ["CleanResult", "clean", "profile"]
__version__ = "0.1.0"

"""Analyze tree tests: success, directness, first clicks, destinations, dead ends."""

from tree_test_lab.analysis import analyze
from tree_test_lab.loader import load_study
from tree_test_lab.models import Config

__version__ = "0.1.0"
__all__ = ["Config", "__version__", "analyze", "load_study"]

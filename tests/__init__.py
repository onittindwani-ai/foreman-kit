"""Foreman Kit tests. Run from the kit folder: python3 -m unittest tests

The load_tests hook makes sure the test module is discovered even though this package is loaded by name.
"""
import os
import unittest


def load_tests(loader, standard_tests, pattern):
    here = os.path.dirname(os.path.abspath(__file__))
    kit_root = os.path.dirname(here)
    standard_tests.addTests(loader.discover(start_dir=here, pattern="test_*.py", top_level_dir=kit_root))
    return standard_tests


__all__ = ["load_tests", "unittest"]

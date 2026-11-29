"""My Addon — Anki entry point.

Anki imports this package at startup. Keep this file tiny: all real work lives
in ``main.py`` and its helpers, which makes the add-on easy to test and keeps
import failures isolated.
"""

from .main import init

init()

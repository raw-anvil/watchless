"""Check the committed notes against the current renderer."""

import subprocess
import sys
import unittest
from pathlib import Path


class Examples(unittest.TestCase):
    def test_published_examples_are_current(self):
        script = Path(__file__).resolve().parents[1] / "scripts" / "refresh_examples.py"
        subprocess.run([sys.executable, str(script), "--check"], check=True)

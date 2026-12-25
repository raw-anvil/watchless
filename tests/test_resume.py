import sys
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import watchless
from visuals import changed


class Pipeline(unittest.TestCase):
    def test_resume_after_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.mp4"
            source.write_bytes(b"fixture")
            args = Namespace(
                out=root / "notes",
                model="tiny",
                mode="auto",
                language="en",
                step=None,
                chunk_seconds=30,
            )
            chunk = ("en", [{"start": 1, "end": 32, "text": "hi"}])
            with (
                patch("visuals.frames", return_value=([], 65)) as select,
                patch(
                    "speech.transcribe",
                    side_effect=[chunk, RuntimeError("interrupted"), chunk, chunk],
                ) as speech,
            ):
                with self.assertRaises(RuntimeError):
                    watchless.prepare(args, [str(source)], root)
                self.assertFalse(args.out.exists())
                watchless.prepare(args, [str(source)], root)
                select.assert_called_once()
                self.assertEqual(
                    [c.args[-2] for c in speech.call_args_list], [0, 30, 30, 60]
                )
            result = watchless.load(args.out / "transcript.json")
            self.assertEqual(
                [(s["start"], s["end"]) for s in result], [(1, 30), (31, 60), (61, 65)]
            )
            self.assertFalse(list(root.glob(".notes.watchless-*")))

    def test_local_edit_and_motion_thresholds(self):
        base = np.zeros((54, 96, 3), dtype=np.int16)
        edit = base.copy()
        edit[:3, :5] = 160
        self.assertTrue(changed(edit, base, "code"))
        self.assertFalse(changed(edit, base, "auto"))
        self.assertTrue(changed(base + 2, base, "slides"))
        self.assertFalse(changed(base, base, "demo"))

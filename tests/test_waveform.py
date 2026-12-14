import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import tempfile
import time
import unittest
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
import pyqtgraph as pg
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QCoreApplication, QEvent

from draw import FileLoaderThread, DotPreparerThread, ProOscilloscope, merge_signed_words


class WaveformTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.window = ProOscilloscope()
        self.callback_errors = []
        patch("sys.excepthook", side_effect=lambda *args: self.callback_errors.append(args)).start()
        self.errors = patch("draw.QMessageBox.critical", side_effect=AssertionError).start()
        self.addCleanup(patch.stopall)

    def tearDown(self):
        self.window.close()
        self.window.deleteLater()
        QCoreApplication.sendPostedEvents(None, QEvent.DeferredDelete)
        self.app.processEvents()
        self.assertFalse(self.callback_errors, self.callback_errors)

    def load_text(self, content):
        with tempfile.TemporaryDirectory() as directory:
            filename = Path(directory) / "trace.csv"
            filename.write_text(content, encoding="utf-8")
            loader = FileLoaderThread(str(filename))
            frames, errors = [], []
            loader.finished_signal.connect(frames.append)
            loader.error_signal.connect(errors.append)
            loader.run()
            self.assertFalse(errors)
            self.assertEqual(len(frames), 1)
            return frames[0]

    def render(self, frame):
        self.window.df = frame
        self.window.recalc_time()
        self.app.processEvents()

    def test_csv_load_keeps_32_bit_integer_precision(self):
        frame = self.load_text("Position\n16777217\n2147483647\n-2147483647\n")
        self.assertEqual(frame.Position.tolist(), [16777217, 2147483647, -2147483647])

    def test_plot_data_keeps_32_bit_integer_precision(self):
        self.render(pd.DataFrame({"Position": [16777217, 2147483647]}))
        values = self.window.trace_dict["Position"]["curve"].yData
        self.assertEqual(float(values[0]), 16777217)
        self.assertEqual(float(values[1]), 2147483647)

    def test_large_trace_preserves_single_sample_pulse(self):
        signal = np.zeros(400004)
        signal[1] = 12345
        signal[-1] = -54321
        self.render(pd.DataFrame({"Pulse": signal}))
        curve = self.window.trace_dict["Pulse"]["curve"]
        x, y = curve.xData, curve.yData
        self.assertEqual(np.max(y), 12345)
        self.assertEqual(np.min(y), -54321)
        self.assertEqual(len(x), len(signal))
        self.assertEqual(x[-1], (len(signal) - 1) * self.window.spin_rate.value())
        self.window.main_vb.setXRange(0, x[-1], padding=0)
        self.app.processEvents()
        displayed = curve.getData()[1]
        self.assertEqual(float(np.max(displayed)), 12345)
        self.assertEqual(float(np.min(displayed)), -54321)

    def test_plot_clips_without_discarding_source_samples(self):
        self.render(pd.DataFrame({"Signal": [0, 10, 0, -10, 0]}))
        curve = self.window.trace_dict["Signal"]["curve"]
        self.assertIsInstance(curve, pg.PlotDataItem)
        self.assertFalse(curve.opts["autoDownsample"])
        self.assertTrue(curve.opts["clipToView"])

    def test_dot_cache_matches_loaded_samples(self):
        self.render(pd.DataFrame({"Signal": np.arange(100)}))
        deadline = time.monotonic() + 5
        while self.window.dots_cache is None and time.monotonic() < deadline:
            self.app.processEvents()
            time.sleep(0.01)
        self.assertIsNotNone(self.window.dots_cache)
        np.testing.assert_array_equal(self.window.dots_cache["Signal"][1], np.arange(100))

    def test_channel_visibility_updates_statistics(self):
        self.render(pd.DataFrame({"A": [1, 2], "B": [3, 4]}))
        self.window.on_wave_toggle(0, "A")
        self.assertEqual(self.window.stats_table.rowCount(), 1)
        self.assertIn("B", self.window.stats_table.item(0, 0).text())

    def test_sampling_interval_updates_time_axis(self):
        self.render(pd.DataFrame({"Signal": [0, 1, 2]}))
        self.window.spin_rate.setValue(5)
        np.testing.assert_array_equal(self.window.time_axis, [0, 5, 10])

    def test_recalculating_and_closing_stop_workers_cleanly(self):
        self.render(pd.DataFrame({"Signal": np.arange(10000)}))
        workers = []
        for rate in (1, 2, 5, 10):
            workers.append(self.window.dot_worker)
            self.window.spin_rate.setValue(rate)
        workers.append(self.window.dot_worker)
        self.window.close()
        self.assertTrue(all(not worker.isRunning() for worker in workers))

    def test_stale_worker_result_does_not_replace_current_cache(self):
        self.render(pd.DataFrame({"Signal": [1, 2, 3]}))
        original = self.window.dots_cache
        old_worker = DotPreparerThread(pd.DataFrame({"Old": [99]}), np.array([0.0]))
        old_worker.finished_signal.connect(self.window.on_dots_prepared)
        old_worker.run()
        self.assertIs(self.window.dots_cache, original)

    def test_word_merge_signed_boundaries(self):
        result = merge_signed_words(
            [0x7FFF, 0x8000, 0xFFFF, -1], [0xFFFF, 1, 0xFFFF, 0xFFFF]
        )
        self.assertEqual(result.tolist(), [2147483647, -2147483647, -1, -1])

    def test_merge_dialog_preserves_full_integer_range(self):
        from types import SimpleNamespace
        from PyQt5.QtWidgets import QDialog
        self.render(pd.DataFrame({"High": [32767, 32768], "Low": [65535, 1]}))
        dialog = SimpleNamespace(
            exec_=lambda: QDialog.Accepted, removed_cols=[],
            pending_merges=[("Position", "High", "Low")],
        )
        with patch("draw.MergeManagerDialog", return_value=dialog):
            self.window.open_merge_manager()
        self.assertEqual(self.window.df.Position.tolist(), [2147483647, -2147483647])


if __name__ == "__main__":
    unittest.main()

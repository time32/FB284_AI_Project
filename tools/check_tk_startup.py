"""Smoke-test the Tk entry points using hidden windows and real Tk variables."""
import os
import tempfile
import tkinter as tk
import unittest
import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import FB284calculate_AI as calculator
import gui_AI


class TkWindowTests(unittest.TestCase):
    def test_calculator_and_monitor_start_hidden(self):
        with patch.object(tk.Tk, "deiconify"), patch.object(tk.Toplevel, "deiconify"):
            app = calculator.FB284Calculator()
            try:
                app.gear_n.set("10")
                app.gear_d.set("1")
                app.Velocity.set("600")
                app.calc_drive()
                self.assertEqual(app.res_real_spd.get(), "1.00")
                monitor = gui_AI.ProDriveDashboard(app)
                monitor.update_idletasks()
                self.assertTrue(monitor.winfo_exists())
                monitor.destroy()
            finally:
                app.destroy()

    def test_resources_resolve_outside_project_directory(self):
        previous = Path.cwd()
        with tempfile.TemporaryDirectory() as directory:
            try:
                os.chdir(directory)
                for module in (calculator, gui_AI):
                    with self.subTest(module=module.__name__):
                        self.assertTrue(Path(module.resource_path(module.ICON_FILE)).is_file())
            finally:
                os.chdir(previous)


if __name__ == "__main__":
    unittest.main(verbosity=2)

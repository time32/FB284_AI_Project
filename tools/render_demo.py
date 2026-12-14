"""Render the synthetic CSV into a screenshot without opening a desktop window."""
import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pandas as pd
from PyQt5.QtCore import QCoreApplication, QEvent
from PyQt5.QtWidgets import QApplication, QStyleFactory
from PyQt5.QtGui import QFontDatabase
from draw import ProOscilloscope


def main():
    app = QApplication.instance() or QApplication([])
    # The Windows offscreen platform does not enumerate system fonts.
    if not QFontDatabase().families() and sys.platform == "win32":
        font_directory = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
        for name in ("msyh.ttc", "msyhbd.ttc", "consola.ttf"):
            font = font_directory / name
            if font.is_file():
                QFontDatabase.addApplicationFont(str(font))
    app.setStyle(QStyleFactory.create("Fusion"))
    window = ProOscilloscope()
    window.resize(1280, 800)
    window.setWindowTitle("Synthetic waveform example")
    window.df = pd.read_csv(ROOT / "examples" / "demo_waveform.csv")
    window.recalc_time()
    window.show()
    deadline = time.monotonic() + 5
    while window.dots_cache is None and time.monotonic() < deadline:
        app.processEvents()
        time.sleep(0.01)
    if window.dots_cache is None:
        raise RuntimeError("Demo dot preprocessing did not finish")
    window.chk_crosshair.setChecked(True)
    window.reset_views()
    app.processEvents()
    window.update_stats_table()
    window.status_label.setText(" 合成示例 | Synthetic data | 500 rows | 2 ms/sample")
    output = ROOT / "docs" / "images" / "waveform-demo.png"
    output.parent.mkdir(parents=True, exist_ok=True)
    if not window.grab().save(str(output)):
        raise RuntimeError("Could not save demo screenshot")
    window.close()
    window.deleteLater()
    QCoreApplication.sendPostedEvents(None, QEvent.DeferredDelete)
    app.processEvents()
    print(output)


if __name__ == "__main__":
    main()

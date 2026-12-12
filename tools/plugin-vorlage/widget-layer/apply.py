"""Copies widget_layer.py (shared overlay for all widget plugins) into a widget pack.

    python3 apply.py <pack-ordner>

Then wire it up in plugin.py once (see README.md): create WidgetLayer(...) and let
sync_layer()/check_layer() call LAYER.sync(on) / LAYER.check(). Running it again
refreshes the copy.
"""
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
pack = Path(sys.argv[1])
target = pack / "plugin" if (pack / "plugin" / "plugin.py").exists() else pack
if not (target / "plugin.py").exists():
    sys.exit(f"{pack}: no plugin.py found")
shutil.copyfile(HERE / "widget_layer.py", target / "widget_layer.py")
shutil.copyfile(HERE / "screens.js", target / "screens.js")   # "Where to show" picker for the plugin page
text = (target / "plugin.py").read_text(encoding="utf-8")
print(f"{target}/widget_layer.py updated.")
if "widget_layer.WidgetLayer(" not in text:
    print("plugin.py does not use it yet: see README.md, section 'Einbau'.")

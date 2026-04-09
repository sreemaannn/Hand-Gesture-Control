"""
fix.py — Run this ONCE if you get ModuleNotFoundError.
It checks your folder structure and creates any missing files.

Usage:  python fix.py
        (run from inside the GestureLauncher folder)
"""
import os, sys

here = os.path.dirname(os.path.abspath(__file__))
print(f"\n[Fix] App directory: {here}")
print(f"[Fix] Python:        {sys.executable}\n")

REQUIRED = {
    "main.py":                  "Entry point",
    "install.py":               "Installer",
    os.path.join("core","__init__.py"):         "Core package marker",
    os.path.join("core","gesture_engine.py"):   "Gesture detection",
    os.path.join("core","startup.py"):          "Startup service",
    os.path.join("ui","__init__.py"):           "UI package marker",
    os.path.join("ui","mainwindow.py"):         "Main window",
    os.path.join("ui","splash.py"):             "Splash screen",
    os.path.join("ui","styles.py"):             "Stylesheet",
}

ok = True
for rel_path, desc in REQUIRED.items():
    full = os.path.join(here, rel_path)
    exists = os.path.exists(full)
    status = "✓" if exists else "✗  MISSING"
    print(f"  {status}  {rel_path:<40}  ({desc})")
    if not exists:
        ok = False
        # Auto-create missing __init__.py files
        if rel_path.endswith("__init__.py"):
            os.makedirs(os.path.dirname(full), exist_ok=True)
            open(full, "w").close()
            print(f"          → Created empty {rel_path}")

print()
if ok:
    print("✅  All files present. Run:  python main.py")
else:
    print("⚠  Some files are missing. Make sure you downloaded ALL files")
    print("   from Claude and placed them in the SAME folder as main.py.")
    print()
    print("   Expected structure:")
    print("   C:\\Gesture_launch\\")
    print("     main.py")
    print("     install.py")
    print("     fix.py")
    print("     core\\")
    print("       __init__.py")
    print("       gesture_engine.py")
    print("       startup.py")
    print("     ui\\")
    print("       __init__.py")
    print("       mainwindow.py")
    print("       splash.py")
    print("       styles.py")

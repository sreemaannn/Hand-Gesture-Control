"""
install.py — One-click setup for GestureLauncher
Run: python install.py
"""
import subprocess, sys, os, platform

PACKAGES = [
    "PyQt6",
    "opencv-python",
    "mediapipe",
    "numpy",
]

def banner(msg):
    print(f"\n{'─'*50}")
    print(f"  {msg}")
    print('─'*50)

def main():
    print("""
  ╔══════════════════════════════════════╗
  ║   GestureLauncher  —  Installer      ║
  ╚══════════════════════════════════════╝
""")
    py = sys.executable
    banner("Installing dependencies...")

    failed = []
    for pkg in PACKAGES:
        print(f"  ▶ {pkg}...", end=" ", flush=True)
        r = subprocess.run(
            [py, "-m", "pip", "install", "--quiet", "--upgrade", pkg],
            capture_output=True, text=True
        )
        if r.returncode == 0:
            print("✓")
        else:
            print("✗  (see error below)")
            print(f"     {r.stderr.strip()[:200]}")
            failed.append(pkg)

    banner("Registering startup service...")
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from core.startup import StartupService
        if StartupService.enable():
            print("  ✓ Startup on boot: ENABLED")
        else:
            print("  ! Could not enable startup (run manually if needed)")
    except Exception as e:
        print(f"  ! Startup registration skipped: {e}")

    print()
    if failed:
        print(f"  ⚠  Some packages failed: {', '.join(failed)}")
        print("     Try running:  pip install " + " ".join(failed))
    else:
        print("  ✅  All done!")
        print(f"\n  Launch with:  python main.py\n")

if __name__ == "__main__":
    main()

"""Turns the RustDesk source tree into the "Salad" brand.

Runs on GitHub Actions right after checkout (see .github/workflows/salad-windows.yml),
so it also patches the libs/hbb_common submodule, which we cannot commit to.
Safe to run more than once.

To rename the product later, change BRAND below.
"""
import shutil
import sys
from pathlib import Path

BRAND = "Salad"
DESCRIPTION = f"{BRAND} Remote Desktop"

ROOT = Path(__file__).resolve().parent.parent
LOGO = Path(__file__).resolve().parent / "logo"


def replace(rel: str, old: str, new: str, required: bool = True):
    p = ROOT / rel
    text = p.read_text(encoding="utf-8")
    if old not in text:
        if new in text:
            return  # already applied
        if required:
            sys.exit(f"[branding] pattern not found in {rel}: {old!r}")
        print(f"[branding] skip {rel} (pattern not found)")
        return
    p.write_text(text.replace(old, new), encoding="utf-8")
    print(f"[branding] {rel}")


def copy(src: str, dst: str):
    shutil.copyfile(LOGO / src, ROOT / dst)
    print(f"[branding] {dst} <- {src}")


def main():
    # App name: the UI and all translations take it from here.
    replace("libs/hbb_common/src/config.rs",
            'APP_NAME: RwLock<String> = RwLock::new("RustDesk".to_owned())',
            f'APP_NAME: RwLock<String> = RwLock::new("{BRAND}".to_owned())')
    # Windows window title / single-instance lookup.
    replace("flutter/windows/runner/main.cpp",
            'std::wstring app_name = L"RustDesk";',
            f'std::wstring app_name = L"{BRAND}";')
    # File properties shown by Windows.
    replace("flutter/windows/runner/Runner.rc",
            'VALUE "FileDescription", "RustDesk Remote Desktop"',
            f'VALUE "FileDescription", "{DESCRIPTION}"')
    replace("flutter/windows/runner/Runner.rc",
            'VALUE "ProductName", "RustDesk"',
            f'VALUE "ProductName", "{BRAND}"')
    replace("Cargo.toml", 'ProductName = "RustDesk"', f'ProductName = "{BRAND}"')
    replace("Cargo.toml", 'FileDescription = "RustDesk Remote Desktop"',
            f'FileDescription = "{DESCRIPTION}"')

    # Icons and logo.
    copy("salad.ico", "res/icon.ico")
    copy("salad.ico", "res/tray-icon.ico")
    copy("salad.ico", "flutter/windows/runner/resources/app_icon.ico")
    copy("salad-512.png", "res/icon.png")
    copy("salad-32.png", "res/32x32.png")
    copy("salad-64.png", "res/64x64.png")
    copy("salad-128.png", "res/128x128.png")
    copy("salad-256.png", "res/128x128@2x.png")
    copy("salad.svg", "flutter/assets/icon.svg")
    print("[branding] done")


if __name__ == "__main__":
    main()

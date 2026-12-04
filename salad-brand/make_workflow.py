"""Builds .github/workflows/salad-windows.yml from upstream flutter-build.yml.

Keeps only the Windows x64 build, applies the Salad branding after checkout,
and publishes Salad-<version>-x86_64.exe to the "salad" release of this repo.
Re-run after pulling a new upstream version:  python salad-brand/make_workflow.py
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / ".github/workflows/flutter-build.yml"
DST = ROOT / ".github/workflows/salad-windows.yml"

text = SRC.read_text(encoding="utf-8")
lines = text.splitlines(keepends=True)


def job_block(name: str) -> str:
    start = next(i for i, l in enumerate(lines) if l == f"  {name}:\n")
    end = next((i for i in range(start + 1, len(lines))
                if re.match(r"^  [A-Za-z0-9_-]+:\n$", lines[i])), len(lines))
    return "".join(lines[start:end])


def must_sub(pattern: str, repl: str, s: str, flags=0) -> str:
    out, n = re.subn(pattern, repl, s, flags=flags)
    if n == 0:
        sys.exit(f"pattern not found: {pattern}")
    return out


header = "".join(lines[: next(i for i, l in enumerate(lines) if l == "jobs:\n")])
header = must_sub(r"^name: .*\n", "name: Build Salad for Windows\n", header)
header = must_sub(
    r"^on:\n  workflow_call:\n",
    "on:\n  workflow_dispatch:\n",
    header, flags=re.M)
header = header.replace('default: "nightly"', 'default: "salad"')
header += "permissions:\n  contents: write\n  actions: read\n\n"

bridge = job_block("generate-bridge")
topmost = job_block("build-RustDeskTempTopMostWindow")
windows = job_block("build-for-windows-flutter")

no_needs = lambda s: re.sub(r"^    needs: \[validate-update-metadata-keys\]\n", "", s, flags=re.M)
bridge, topmost = no_needs(bridge), no_needs(topmost)

# x64 only
topmost = must_sub(r"\n          - \{\n              target: windows-11-arm,.*?\}\n", "\n", topmost, flags=re.S)
windows = must_sub(r"\n          - \{\n              target: aarch64-pc-windows-msvc,.*?\}\n", "\n", windows, flags=re.S)

# Apply branding right after checkout.
windows = must_sub(
    r"(      - name: Checkout source code\n(?:        .*\n)+?)(\n      - name: )",
    r"\1\n      - name: Apply Salad branding\n        shell: bash\n        run: python3 salad-brand/apply_branding.py\n\2",
    windows)

# Drop the MSI steps; the self-extracting exe is enough for testing.
for step in ("Add MSBuild to PATH", "Build msi", "Build pre-built MSI template",
             "Upload unsigned msi template", "Upload signed Windows Flutter MSI"):
    windows = must_sub(
        rf"      - name: {re.escape(step)}\n(?:(?!      - name: ).*\n)*", "", windows)

windows = windows.replace(
    "./SignOutput/rustdesk-${{ env.VERSION }}-${{ matrix.job.arch }}.exe",
    "./SignOutput/Salad-${{ env.VERSION }}-${{ matrix.job.arch }}.exe")
windows = must_sub(r"            \./SignOutput/rustdesk-\*\.msi\n", "", windows)
windows = must_sub(r"\./SignOutput/rustdesk-\*\.exe", "./SignOutput/Salad-*.exe", windows)
windows = must_sub(r"prerelease: true\n", "prerelease: true\n          name: Salad (test build)\n", windows)

# Also keep the plain artifact so it is downloadable even if the release step fails.
windows += """
      - name: Upload Salad exe
        if: env.UPLOAD_ARTIFACT == 'true'
        uses: actions/upload-artifact@043fb46d1a93c77aae656e7c1c64a875d1fc6a0a # v7.0.1
        with:
          name: Salad-windows-x64
          path: ./SignOutput/Salad-*.exe
          if-no-files-found: error

"""

DST.write_text(header + "jobs:\n" + bridge + topmost + windows, encoding="utf-8")
print("wrote", DST)

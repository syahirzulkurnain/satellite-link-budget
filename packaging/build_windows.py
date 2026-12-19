"""Build a Windows portable release package from an allowlisted source tree.

Run at repo root: python packaging/build_windows.py
No install or publishing is done by this script.
"""
from argparse import ArgumentParser
import hashlib
from importlib.metadata import PackageNotFoundError, version
import json
from pathlib import Path
import platform
import shutil
import struct
import subprocess
import sys
import sysconfig
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PLATFORMS = {"win-amd64": ("x64", 0x8664), "win-arm64": ("arm64", 0xAA64)}
DATA_FILES = {
    "web/index.html": "web",
    "assets/branding/favicon.ico": "assets/branding",
    "assets/branding/favicon.png": "assets/branding",
    "assets/branding/github-banner.png": "assets/branding",
}
PYINSTALLER = "6.22.3"


def pe_machine(path):
    with path.open("rb") as f:
        if f.read(2) != b"MZ":
            raise RuntimeError("Not a Windows executable")
        f.seek(0x3C)
        offset = struct.unpack("<I", f.read(4))[0]
        f.seek(offset)
        if f.read(4) != b"PE\0\0":
            raise RuntimeError("Invalid PE signature")
        return struct.unpack("<H", f.read(2))[0]


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def main():
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("--output-dir", type=Path, default=ROOT.parent / "SatLinkLab-Releases")
    args = ap.parse_args()
    target = sysconfig.get_platform().lower()
    if sys.platform != "win32" or target not in PLATFORMS:
        raise SystemExit(f"Use 64-bit Windows Python (x64 or ARM64); found {target}")
    arch, expected_pe = PLATFORMS[target]
    try:
        installed = version("pyinstaller")
    except PackageNotFoundError:
        installed = None
    if installed != PYINSTALLER:
        raise SystemExit(f"Install pinned build dependency: python -m pip install pyinstaller=={PYINSTALLER}")
    sys.path.insert(0, str(ROOT))
    from app import VERSION
    output = args.output_dir.resolve()
    if output == ROOT or ROOT in output.parents:
        raise SystemExit("Choose an output directory outside the Git repository")
    output.mkdir(parents=True, exist_ok=True)
    name = f"SatLinkLab-V{VERSION}-Windows-{arch}"
    archive = output / (name + ".zip")
    sha = output / (name + ".zip.sha256")
    if archive.exists() or sha.exists():
        raise SystemExit(f"Output already exists. Move it or use --output-dir: {archive}")
    for file in [*DATA_FILES, "assets/branding/satlink-icon.ico", "launcher.py",
                 "packaging/START_HERE.txt", "LICENSE", "packaging/NOTICE.txt", f"docs/SatLink_Lab_User_Guide_V{VERSION}.pdf"]:
        if not (ROOT / file).is_file():
            raise SystemExit(f"Required file missing: {file}")
    print(f"Building {name} with Python {platform.python_version()} ({target})", flush=True)
    with tempfile.TemporaryDirectory(prefix="satlink-build-") as tmp:
        temp = Path(tmp)
        command = [sys.executable, "-m", "PyInstaller", "--noconfirm", "--onedir",
                   "--console", "--noupx", "--name", "SatLinkLab",
                   "--distpath", str(temp / "dist"), "--workpath", str(temp / "work"),
                   "--specpath", str(temp / "spec"), "--paths", str(ROOT),
                   "--icon", str(ROOT / "assets/branding/satlink-icon.ico")]
        for source, dest in DATA_FILES.items():
            command += ["--add-data", f"{ROOT / source}:{dest}"]
        command += [str(ROOT / "launcher.py")]
        subprocess.run(command, cwd=ROOT, check=True)
        bundle = temp / "dist" / "SatLinkLab"
        exe = bundle / "SatLinkLab.exe"
        if pe_machine(exe) != expected_pe:
            raise RuntimeError("Executable architecture does not match build label")
        # Test from a different working directory with the real executable.
        check = subprocess.run([str(exe), "--self-test"], cwd=temp, check=True,
                               capture_output=True, text=True, timeout=60)
        print(check.stdout, end="", flush=True)
        result = json.loads(check.stdout.strip().splitlines()[-1])
        if result.get("status") != "PASS" or result.get("version") != VERSION:
            raise RuntimeError("Packaged self-test failed")
        shutil.copy2(ROOT / "packaging/START_HERE.txt", bundle / "START_HERE.txt")
        shutil.copy2(ROOT / "LICENSE", bundle / "LICENSE")
        shutil.copy2(ROOT / f"docs/SatLink_Lab_User_Guide_V{VERSION}.pdf", bundle / "User_Guide.pdf")
        # Preserve interpreter notices when provided by the installation.
        notices = bundle / "notices"
        notices.mkdir(exist_ok=True)
        py_license = Path(sys.base_prefix) / "LICENSE.txt"
        if py_license.is_file():
            shutil.copy2(py_license, notices / "Python-LICENSE.txt")
        else:
            raise RuntimeError("Python LICENSE.txt missing; locate interpreter licence before distributing")
        shutil.copy2(ROOT / "packaging/NOTICE.txt", notices / "NOTICE.txt")
        (bundle / "BUILD_INFO.json").write_text(json.dumps({
            "product": "SatLink Lab", "version": VERSION, "architecture": arch,
            "python": platform.python_version(), "pyinstaller": PYINSTALLER,
            "packaged_self_test": result, "release_status": "VERSIONED RELEASE BUILD"
        }, indent=2) + "\n", encoding="utf-8")
        # Only the generated bundle is zipped, never the repository, workbook or slides.
        temporary_archive = temp / archive.name
        with zipfile.ZipFile(temporary_archive, "w", zipfile.ZIP_DEFLATED) as z:
            for path in sorted(bundle.rglob("*")):
                if path.is_file():
                    z.write(path, Path(name) / path.relative_to(bundle))
        with zipfile.ZipFile(temporary_archive) as z:
            if z.testzip() is not None:
                raise RuntimeError("ZIP integrity test failed")
        # Exclusive creation avoids silently replacing a previous build.
        with temporary_archive.open("rb") as f, archive.open("xb") as out:
            shutil.copyfileobj(f, out)
        with sha.open("x", encoding="ascii") as f:
            f.write(f"{digest(archive)}  {archive.name}\n")
    print(f"BUILD PASS\nZIP: {archive}\nSHA256: {sha}", flush=True)


if __name__ == "__main__":
    main()

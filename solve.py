#!/usr/bin/env python3
"""
Headless runner for TexasSolver.

Usage:
    python solve.py <config.txt> [output.json]

If <output.json> is omitted, the `dump_result` line already present in the
config is honored (written relative to this project's root).
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEFAULT_BINARY = ROOT / "build" / "texassolver"
DEFAULT_RESOURCES = ROOT / "resources"


def rewrite_dump_path(config_text: str, output_path: Path) -> tuple[str, Path]:
    """Rewrite the `dump_result <path>` line so the JSON lands at output_path."""
    lines = config_text.splitlines()
    replaced = False
    for i, line in enumerate(lines):
        if re.match(r"^\s*dump_result\b", line):
            lines[i] = f"dump_result {output_path}"
            replaced = True
            break
    if not replaced:
        lines.append(f"dump_result {output_path}")
    return "\n".join(lines) + "\n", output_path


def extract_dump_path(config_text: str) -> Path | None:
    for line in config_text.splitlines():
        m = re.match(r"^\s*dump_result\s+(\S+)", line)
        if m:
            return Path(m.group(1))
    return None


def main() -> int:
    ap = argparse.ArgumentParser(description="Run TexasSolver headlessly.")
    ap.add_argument("config", type=Path, help="Path to config .txt")
    ap.add_argument("output", nargs="?", type=Path, default=None,
                    help="Optional output .json path (overrides dump_result in config)")
    ap.add_argument("--binary", type=Path, default=DEFAULT_BINARY,
                    help=f"Solver binary (default: {DEFAULT_BINARY})")
    ap.add_argument("--resources", type=Path, default=DEFAULT_RESOURCES,
                    help=f"Resource directory (default: {DEFAULT_RESOURCES})")
    ap.add_argument("--mode", choices=("holdem", "shortdeck"), default="holdem")
    args = ap.parse_args()

    if not args.binary.exists():
        sys.exit(
            f"Binary not found at {args.binary}.\n"
            f"Build it first:\n"
            f"  cmake -S {ROOT} -B {ROOT / 'build'} -DCMAKE_BUILD_TYPE=Release\n"
            f"  cmake --build {ROOT / 'build'} -j"
        )
    if not args.config.exists():
        sys.exit(f"Config not found: {args.config}")
    if not args.resources.exists():
        sys.exit(f"Resources dir not found: {args.resources}")

    config_text = args.config.read_text()
    cwd = ROOT

    if args.output:
        output_abs = args.output.resolve()
        output_abs.parent.mkdir(parents=True, exist_ok=True)
        rewritten, _ = rewrite_dump_path(config_text, output_abs)
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as tf:
            tf.write(rewritten)
            config_path = Path(tf.name)
    else:
        rel = extract_dump_path(config_text)
        if rel is None:
            sys.exit("Config has no `dump_result` line and no output path was given.")
        output_abs = (cwd / rel).resolve() if not rel.is_absolute() else rel
        config_path = args.config.resolve()

    cmd = [
        str(args.binary.resolve()),
        "-i", str(config_path),
        "-r", str(args.resources.resolve()),
        "-m", args.mode,
    ]
    print(f"[solve.py] running: {' '.join(cmd)}", flush=True)
    print(f"[solve.py] cwd:     {cwd}", flush=True)
    print(f"[solve.py] output:  {output_abs}", flush=True)

    try:
        rc = subprocess.call(cmd, cwd=str(cwd))
    finally:
        if args.output and config_path.exists() and str(config_path).startswith(tempfile.gettempdir()):
            config_path.unlink(missing_ok=True)

    if rc != 0:
        sys.exit(f"Solver exited with code {rc}")
    if not output_abs.exists():
        sys.exit(f"Solver finished but {output_abs} was not produced.")

    print(output_abs)
    return 0


if __name__ == "__main__":
    sys.exit(main())

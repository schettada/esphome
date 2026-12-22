#!/usr/bin/env python3
"""Discover device entrypoints and stage isolated ESPHome test configs."""
import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
STAGE = ROOT / ".ci-work" / "config"
PREFIX = "github://schettada/esphome/"
# Match the repository's scalar package shorthand, including commented-out
# references (left untouched). Explicit refs are deliberately rejected in CI
# rather than silently testing a different checkout.
PACKAGE = re.compile(
    r"^(?P<lead>\s*(?:[\w.-]+:\s*|-\s+))"
    r"(?P<quote>['\"]?)github://schettada/esphome/"
    r"(?P<path>[\w./-]+\.ya?ml)(?P=quote)(?P<tail>\s*(?:#.*)?)$"
)
BOARD = re.compile(r"^(esp32|esp8266|rp2040|bk72xx|rtl87xx|nrf52|host|ln882x):\s*(?:#.*)?$", re.M)


def discover():
    return sorted(
        p.name for p in ROOT.iterdir()
        if p.is_file() and p.suffix in (".yaml", ".yml")
        and p.name != "secrets.yaml" and BOARD.search(p.read_text(encoding="utf-8"))
    )


def stage():
    if STAGE.exists():
        raise SystemExit(f"{STAGE} already exists; remove the isolated stage before rerunning")
    STAGE.mkdir(parents=True)
    files = subprocess.check_output(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=ROOT
    ).decode().split("\0")
    paths = set()
    for name in files:
        if not name:
            continue
        rel = Path(name)
        if rel.parts[0] in {".github", "development", ".ci-work", ".ci-cache", ".esphome"}:
            continue
        if rel.name == "secrets.yaml" or not (ROOT / rel).is_file():
            continue
        if (ROOT / rel).is_symlink():
            raise SystemExit(f"Unsupported symlink: {rel}")
        paths.add(rel)
    for rel in sorted(paths):
        src, dst = ROOT / rel, STAGE / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        if rel.suffix not in (".yaml", ".yml"):
            shutil.copyfile(src, dst)
            continue
        result = []
        for line in src.read_text(encoding="utf-8").splitlines():
            if PREFIX in line and not line.lstrip().startswith("#"):
                match = PACKAGE.fullmatch(line)
                if not match:
                    raise SystemExit(f"Unsupported self-package reference in {rel}: {line}")
                target = Path(match["path"])
                if target not in paths or ".." in target.parts:
                    raise SystemExit(f"Missing or invalid package {target} in {rel}")
                # Includes are relative to the YAML containing the reference.
                import os
                local = os.path.relpath(target, rel.parent)
                line = f'{match["lead"]}!include {local}{match["tail"]}'
            result.append(line)
        dst.write_text("\n".join(result) + "\n", encoding="utf-8")
    shutil.copyfile(ROOT / "development/secrets.example.yaml", STAGE / "secrets.yaml")
    print(f"Staged {len(paths)} files and dummy secrets at {STAGE}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["list", "stage"])
    args = parser.parse_args()
    devices = discover()
    if not devices:
        raise SystemExit("No device entrypoints found")
    if args.command == "list":
        print(json.dumps(devices))
    else:
        stage()


if __name__ == "__main__":
    main()

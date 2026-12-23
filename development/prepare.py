#!/usr/bin/env python3
"""Discover device entrypoints and stage isolated ESPHome test configs."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
STAGE = ROOT / ".ci-work" / "config"
PREFIX = "github://schettada/esphome/"
SELF_URL = "https://github.com/schettada/esphome"
# Match only supported self-package forms. Unsupported refs must fail rather
# than silently compiling a different checkout.
PACKAGE = re.compile(
    r"^(?P<lead>\s*(?:[\w.-]+:\s*|-\s+))"
    r"(?P<quote>['\"]?)github://schettada/esphome/"
    r"(?P<path>[\w./-]+\.ya?ml)(?P=quote)(?P<tail>\s*(?:#.*)?)$"
)
PACKAGE_BLOCK = re.compile(
    r"^(?P<indent> +)(?P<key>[\w.-]+):[ \t]*(?P<comment>#.*)?$"
)
FIELD = re.compile(
    r"^(?P<indent> +)(?P<key>[\w.-]+):[ \t]*"
    r"(?P<quote>['\"]?)(?P<value>[^'\"#\s]+)(?P=quote)[ \t]*(?:#.*)?$"
)
ROOT_PACKAGES = re.compile(r"^packages:[ \t]*(?:#.*)?$")
SELF_REMOTE = re.compile(r"https?://github\.com/schettada/esphome(?:\.git)?(?=[/'\"\s#,}\]]|$)")
YAML_PATH = re.compile(r"[\w./-]+\.ya?ml")
BOARD = re.compile(r"^(esp32|esp8266|rp2040|bk72xx|rtl87xx|nrf52|host|ln882x):\s*(?:#.*)?$", re.M)


def discover():
    return sorted(
        p.name for p in ROOT.iterdir()
        if p.is_file() and p.suffix in (".yaml", ".yml")
        and p.name != "secrets.yaml" and BOARD.search(p.read_text(encoding="utf-8"))
    )


def is_content(line):
    return bool(line.strip()) and not line.lstrip().startswith("#")


def local_package(path, rel, paths):
    target = Path(path)
    if (not YAML_PATH.fullmatch(path) or target.is_absolute()
            or ".." in target.parts or target not in paths):
        raise SystemExit(f"Missing or invalid package {target} in {rel}")
    return os.path.relpath(target, rel.parent)


def rewrite_self_packages(text, rel, paths):
    """Resolve supported same-repository packages to the isolated checkout.

    Accept shorthand (no explicit ref) and named single-file remote mappings
    using the default branch or explicit main, with optional refresh: always.
    Fail closed for other same-repository shapes rather than fetching upstream.
    """
    lines = text.splitlines()
    result = []
    in_packages = False
    i = 0
    while i < len(lines):
        line = lines[i]
        if is_content(line) and not line[0].isspace():
            in_packages = bool(ROOT_PACKAGES.fullmatch(line))

        header = PACKAGE_BLOCK.fullmatch(line) if in_packages else None
        if header:
            # Examine just this named entry; the next sibling or root key
            # terminates its block. Comments and blank lines are harmless.
            j = i + 1
            while j < len(lines):
                child = lines[j]
                if is_content(child) and len(child) - len(child.lstrip()) <= len(header["indent"]):
                    break
                j += 1
            block = lines[i + 1:j]
            if any(is_content(child) and SELF_REMOTE.search(child) for child in block):
                fields = {}
                field_indent = None
                for child in block:
                    if not is_content(child):
                        continue
                    match = FIELD.fullmatch(child)
                    if not match or match["key"] in fields or (
                        field_indent is not None and match["indent"] != field_indent
                    ):
                        raise SystemExit(f"Unsupported self-package mapping in {rel}: {line}")
                    field_indent = match["indent"]
                    fields[match["key"]] = match["value"]
                if (set(fields) - {"url", "file", "ref", "refresh"}
                        or fields.get("url") not in {SELF_URL, SELF_URL + ".git"}
                        or "file" not in fields
                        or fields.get("ref", "main") != "main"
                        or fields.get("refresh", "always") != "always"):
                    raise SystemExit(f"Unsupported self-package mapping in {rel}: {line}")
                local = local_package(fields["file"], rel, paths)
                comment = f' {header["comment"]}' if header["comment"] else ""
                result.append(f'{header["indent"]}{header["key"]}: !include {local}{comment}')
                # Preserve any comments/blank lines between this and the next
                # sibling/root key. Production YAML is never edited.
                result.extend(child for child in block if not is_content(child))
                i = j
                continue

        if is_content(line) and PREFIX in line:
            match = PACKAGE.fullmatch(line)
            if not match:
                raise SystemExit(f"Unsupported self-package reference in {rel}: {line}")
            local = local_package(match["path"], rel, paths)
            line = f'{match["lead"]}!include {local}{match["tail"]}'
        elif is_content(line) and SELF_REMOTE.search(line):
            raise SystemExit(f"Unsupported self-package reference in {rel}: {line}")
        result.append(line)
        i += 1
    return "\n".join(result) + "\n"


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
        staged_text = rewrite_self_packages(src.read_text(encoding="utf-8"), rel, paths)
        dst.write_text(staged_text, encoding="utf-8")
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

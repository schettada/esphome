# ESPHome development and CI

The GitHub Actions workflow uses the official ESPHome Docker image
`ghcr.io/esphome/esphome:2026.12.2`, matching the standalone production
Docker version. A push to main, pull request to main, or manual run in
the Actions tab validates and compiles every discovered device in an
independent job. One failing device does not stop the others. No firmware
is flashed, uploaded, or deployed, and no home network access is needed.

## Device coverage

The current root-level entrypoints are:

- aio.yaml
- aquasure.yaml
- fireplace.yaml
- humidifier-700.yaml
- utility-meter.yaml
- utility-meter-s3-zero.yaml

The discovery script finds root YAML files with a top-level supported board
declaration. Reusable packages do not qualify. Keep future complete device
files at the root with an explicit board declaration, or extend discovery.

## Why staging matters

The normal device YAML references shared packages through GitHub. CI copies
the working tree into an ignored `.ci-work/config` directory, excluding
local secrets and development infrastructure. It rewrites this repository's
scalar `github://schettada/esphome/...` package references and named
single-file remote mappings (`url`, `file`, optional `ref: main` and
`refresh: always`) to relative `!include` paths. CI deliberately tests the
actual checkout rather than refreshing from remote main, even for pull
requests or uncommitted local edits, without altering production files.
It fails on missing or unsupported self-package references (including refs
other than main); extend the script if introducing a new package reference
format.
External component sources still resolve normally from upstream.

The staged secrets.yaml is copied from secrets.example.yaml and contains
only public dummy values. Add a dummy value to that fixture whenever
introducing a new secret; never commit real credentials.

## Run locally (Linux with Python 3, Git and Docker)

From the repository root:

```sh
python3 development/test_prepare.py
python3 development/prepare.py list
# Start with a fresh isolated stage. Do not remove your actual ESPHome data.
python3 development/prepare.py stage
mkdir -p .ci-cache
docker run --rm -v "$PWD/.ci-work/config:/config" -v "$PWD/.ci-cache:/cache" \
  ghcr.io/esphome/esphome:2026.12.2 config /config/aio.yaml
docker run --rm -v "$PWD/.ci-work/config:/config" -v "$PWD/.ci-cache:/cache" \
  ghcr.io/esphome/esphome:2026.12.2 compile /config/aio.yaml
```

Repeat for any device. Before staging again, remove only
`.ci-work/config` (Docker may have created root-owned files, so use
appropriate local ownership/permissions). Retain `.ci-cache` for reuse.
CI caches the mounted /cache toolchain directories per ESPHome version
and device. GitHub may evict caches; increment the key suffix to reset
a stale cache. Generated firmware stays in the isolated test environment;
do not flash it because it contains dummy credentials.

## Results and limitations

Open the repository's Actions tab, select **ESPHome validation and compile**,
and inspect each device's validation/compile steps. A green result confirms
schema validation and compilation, not electrical safety, GPIO correctness,
RF decoding or sensor accuracy. Test actual hardware on a separate bench
before deployment. Shared packages are tested via their consumers.
Unreferenced optional modules are not compiled independently.
External component revisions may change unless pinned in production YAML.

When upgrading ESPHome, update the workflow version and the local command
examples together, and review the release notes and all test results.

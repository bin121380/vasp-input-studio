# Contributing to VASP Input Studio

Thank you for helping improve VASP Input Studio.

## Before you start

- Search existing issues and pull requests to avoid duplicate work.
- For a substantial behavior change, open an issue first to discuss the design.
- Keep VASP binaries, license files, POTCAR archives, calculation outputs, credentials, and machine-local configuration out of the repository.
- Use a GitHub noreply address if you do not want your personal email exposed in commit metadata.

## Development setup

```bash
git clone https://github.com/bin121380/vasp-input-studio.git
cd vasp-input-studio
python3 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -r requirements-dev.txt
```

Optional AiiDA support can be installed with:

```bash
.venv/bin/pip install -r requirements-aiida.txt
```

Copy the example configuration for local use, but do not commit the resulting file:

```bash
cp -n .env.example .env.local
```

## Making changes

1. Create a focused branch from `main`.
2. Keep each commit limited to one logical change.
3. Add or update tests for behavior changes and bug fixes.
4. Update the documentation when user-visible behavior changes.
5. Avoid generated outputs, large calculation artifacts, and licensed scientific data.

## Validation

Run the complete local check before opening a pull request:

```bash
./scripts/check_all.sh
```

This compiles the Python sources, checks the browser JavaScript syntax, and runs all tests with pytest, including the unittest suites. The JavaScript check requires Node.js on `PATH`.

## Interactive demo

The small POSCAR files in `resources/examples/structures/` are idealized teaching
structures. Keep examples free of personal data, licensed files and run outputs.
If you change the examples, the shared inspector or input generation, rebuild
the standalone demo from the repository root and check its downloads.

```bash
.venv/bin/python scripts/build_preview.py
.venv/bin/python -m pytest -q tests/test_preview.py
```

Open `docs/preview.html` locally and compare all three examples. The preview
uses the same inspector as the live workbench, with precomputed inputs and
archives. Switch languages and open [a shared file link](https://bin121380.github.io/vasp-input-studio/#zh/MoS2/Quick/KPOINTS.scf)
to check the selected example, preset and file. Do not hand-edit the generated document.
The GitHub Pages site is deployed separately from the application. See the
[release checklist](docs/GITHUB_RELEASE_CHECKLIST.md).

## Pull requests

A pull request should:

- explain the problem and the chosen solution;
- identify user-visible or compatibility effects;
- describe how the change was tested;
- link related issues;
- keep unrelated formatting or refactoring out of the diff;
- pass the Linux matrix for Python 3.10, 3.11 and 3.12, plus Windows on Python 3.12.

By submitting a contribution, you agree that it may be distributed under the repository's MIT License.

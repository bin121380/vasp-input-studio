"""Read-only exports of the editable project inputs, independent of job data."""
from __future__ import annotations

import hashlib
import io
import json
import stat
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from .config import APP_VERSION
from .materials import GENERATED_FILE_CANDIDATES, INCAR_TEMPLATE_FILES, file_generation_states
from .structure_resolution import relax_contcar_available


# Keep exports separate from the broader preview list, which includes artifacts
# such as BORN. Never walk the workspace or accept filenames from a request.
BUNDLE_FILES = ("POSCAR", *INCAR_TEMPLATE_FILES, *GENERATED_FILE_CANDIDATES)
MAX_INPUT_BYTES = 16 * 1024 * 1024


def read_bundle_files(system_dir: Path) -> dict[str, bytes]:
    files = {}
    remaining = MAX_INPUT_BYTES
    for name in BUNDLE_FILES:
        path = system_dir / name
        try:
            info = path.lstat()
        except FileNotFoundError:
            continue
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or path.is_symlink():
            raise ValueError(f"{name} must be a local, unlinked input file")
        if info.st_size > remaining:
            raise ValueError("The input bundle exceeds 16 MiB")
        with path.open("rb") as handle:
            data = handle.read(remaining + 1)
        remaining -= len(data)
        if remaining < 0:
            raise ValueError("The input bundle exceeds 16 MiB")
        try:
            data.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ValueError(f"{name} is not UTF-8 text") from exc
        files[name] = data.replace(b"\r\n", b"\n")
    if not files.get("POSCAR", b"").strip():
        raise ValueError("A saved POSCAR is required for export")
    return files


def input_bundle(system_dir: Path) -> bytes:
    """Snapshot saved files without regeneration, archives or absolute paths."""
    files = read_bundle_files(system_dir)
    states = file_generation_states(system_dir, list(files))
    warnings = [
        "Review inputs and convergence before use. Add your licensed POTCAR in POSCAR species order.",
        "This is a Studio input snapshot. Select and rename stage files before using VASP.",
    ]
    if relax_contcar_available(system_dir):
        warnings.append(
            "Only the original POSCAR is included. Downstream inputs may use runs/relax/CONTCAR, "
            "which must be reviewed and copied separately."
        )
    for name, state in states.items():
        if state["managed"] and not state["fresh"]:
            warnings.append(f"{name}: {state['note']}")
        if not files[name].strip():
            warnings.append(f"{name} is empty.")
    missing = [name for name in BUNDLE_FILES if name not in files]
    if missing:
        warnings.append("Some inputs are missing. See missing_files.")
    manifest = {
        "schema": "vasp-input-studio/inputs-v1",
        "studio_version": APP_VERSION,
        "system": system_dir.name,
        "potcar_included": False,
        "warnings": warnings,
        "missing_files": missing,
        "files": {
            name: {
                "sha256": hashlib.sha256(data).hexdigest(),
                "bytes": len(data),
                "tags": states[name]["tags"],
            }
            for name, data in files.items()
        },
    }
    buffer = io.BytesIO()
    with ZipFile(buffer, "w", compression=ZIP_DEFLATED) as archive:
        for name, data in files.items():
            archive.writestr(name, data)
        archive.writestr("manifest.json", json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    return buffer.getvalue()

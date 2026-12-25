"""Build docs/preview.html from the same viewer and example inputs as the app."""
from __future__ import annotations

import base64
from io import BytesIO
import json
import os
from pathlib import Path
import sys
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from jinja2 import Environment, FileSystemLoader, select_autoescape

ROOT = Path(__file__).resolve().parents[1]


def stable_archive(raw: bytes) -> str:
    """Remove ZIP timestamps and platform differences from the checked-in tour."""
    data = BytesIO()
    with ZipFile(BytesIO(raw)) as source, ZipFile(data, "w") as dest:
        for name in source.namelist():
            info = ZipInfo(name)
            info.create_system = 3
            dest.writestr(info, source.read(name), compress_type=ZIP_DEFLATED)
    return base64.b64encode(data.getvalue()).decode("ascii")


def build(temp: Path) -> str:
    # This script runs in its own process. Keep local project data, executables,
    # .env.local, plugins and licensed archives out of the generated document.
    for key in list(os.environ):
        if key.startswith("VASP_STUDIO_") or key == "VASPKIT_CMD":
            del os.environ[key]
    os.environ["VASP_STUDIO_WORKSPACE_ROOT"] = str(temp / "data")
    os.environ["VASP_STUDIO_RUNTIME_DIR"] = str(temp / "runtime")
    sys.path.insert(0, str(ROOT))
    from app import config
    config.settings = config.Settings(_env_file=None)
    from app import main
    from app.bundles import input_bundle
    from app.examples import EXAMPLES

    samples = []
    for example in EXAMPLES.values():
        project = main.create_example(example.name)
        settings = project["material_settings"]
        directory = main.SYSTEMS_DIR / example.name
        versions = []
        for tier in [None, *settings["precision_tiers"]]:
            if tier:
                # The form sends these exact fields to Save Parameters.
                form = {**settings, **tier, "precision_tier": tier["id"]}
                main.save_material_settings(directory, form)
            files = main.input_review_entries(directory)
            versions.append({
                "label": tier["label"] if tier else "Initial",
                "mesh": (tier or settings)["kmesh_text"],
                "cutoff": (tier or settings)["encut_text"],
                "entries": [{"path": item["path"], "content": item["content"]} for item in files],
                "zip": stable_archive(input_bundle(directory)),
            })
        samples.append({
            "name": example.name,
            "label": example.label,
            "description": example.description,
            "structure": project["structure"],
            "material_settings": {"material_class": example.material_class},
            "versions": versions,
        })
    return render_preview(samples)


def render_preview(samples: list[dict]) -> str:
    env = Environment(loader=FileSystemLoader(ROOT / "templates"), autoescape=select_autoescape())
    return env.get_template("preview.html").render(
        offline=True,
        samples=json.dumps(samples, ensure_ascii=False, indent=2).replace("<", "\\u003c"),
        preview="\n".join(
            "    " + line if line else "" for line in (ROOT / "static/preview.js").read_text(encoding="utf-8").splitlines()
        ),
        logo=(ROOT / "static/mark.svg").read_text(encoding="utf-8"),
        icon=base64.b64encode((ROOT / "static/mark.svg").read_bytes()).decode("ascii"),
        css=(ROOT / "static/inspector.css").read_text(encoding="utf-8"),
        js="\n".join((ROOT / "static" / name).read_text(encoding="utf-8") for name in ("crystal.js", "inspector.js")),
    ) + "\n"


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="studio-preview-") as temp_dir:
        output = ROOT / "docs" / "preview.html"
        output.write_text(build(Path(temp_dir)), encoding="utf-8", newline="\n")
        print(f"Built {output.name} ({output.stat().st_size:,} bytes)")

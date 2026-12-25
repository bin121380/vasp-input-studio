"""Check the public, offline tour against the files it offers for download."""
from base64 import b64decode
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
from zipfile import ZipFile

from app.bundles import BUNDLE_FILES
from app.examples import EXAMPLES
from scripts.build_preview import render_preview


ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / "docs" / "preview.html").read_text(encoding="utf-8")


def test_offline_viewer_has_no_remote_dependencies_and_tracks_source():
    assert not re.search(r'<(?:script|img|iframe|source)\b[^>]*\bsrc\s*=', HTML, re.I)
    assert '<link rel="stylesheet"' not in HTML
    for asset in ["inspector.css", "crystal.js", "inspector.js", "mark.svg"]:
        assert (ROOT / "static" / asset).read_text(encoding="utf-8") in HTML, "Run python scripts/build_preview.py"


def embedded_samples():
    source = re.search(r'<script id="samples" type="application/json">(.*?)</script>', HTML, re.S)
    assert source is not None
    return json.loads(source.group(1))


def test_tour_tracks_templates_and_scripts():
    assert HTML == render_preview(embedded_samples()), "Rebuild the demo with scripts/build_preview.py"


def test_public_demo_links_open_files_the_tour_contains():
    routes = {
        "/".join((sample["name"], version["label"], entry["path"]))
        for sample in embedded_samples()
        for version in sample["versions"]
        for entry in version["entries"]
    }
    base = "https://bin121380.github.io/vasp-input-studio/"
    for language, filename in [("", "README.md"), ("zh/", "README.zh-CN.md")]:
        readme = (ROOT / filename).read_text(encoding="utf-8")
        anchors = re.findall(re.escape(base) + r"#([^\s)]+)", readme)
        assert language + "MoS2/Quick/KPOINTS.scf" in anchors
        for anchor in anchors:
            if anchor == "zh":
                continue
            assert anchor.startswith(language) and anchor.removeprefix(language) in routes, anchor


def test_example_zip_matches_every_preview():
    samples = embedded_samples()
    assert [sample["name"] for sample in samples] == list(EXAMPLES)
    for sample in samples:
        assert [version["label"] for version in sample["versions"]] == ["Initial", "Quick", "Standard", "High"]
        for version in sample["versions"]:
            files = {item["path"]: item["content"] for item in version["entries"]}
            assert files["POSCAR"] == EXAMPLES[sample["name"]].poscar()
            assert files["KPOINTS.scf"].splitlines()[3] == version["mesh"]
            assert f"ENCUT = {version['cutoff']}\n" in files["INCAR.scf"]
            if sample["name"] == "MoS2":
                assert version["mesh"].split()[-1] == "1"
            with ZipFile(BytesIO(b64decode(version["zip"]))) as archive:
                assert set(archive.namelist()) == set(BUNDLE_FILES) | {"manifest.json"}
                assert len(archive.namelist()) == len(BUNDLE_FILES) + 1
                manifest = json.loads(archive.read("manifest.json"))
                assert manifest["system"] == sample["name"]
                assert manifest["potcar_included"] is False
                assert not manifest["missing_files"]
                for name in BUNDLE_FILES:
                    data = archive.read(name)
                    assert data == files[name].encode("utf-8")
                    assert sha256(data).hexdigest() == manifest["files"][name]["sha256"]

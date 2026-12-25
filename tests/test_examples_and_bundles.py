import hashlib
import io
import json
import os
from zipfile import ZipFile

import pytest
from fastapi.testclient import TestClient

from app import bundles, input_generation, main, materials
from app.examples import EXAMPLES


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "SYSTEMS_DIR", tmp_path)
    monkeypatch.setattr(main, "JOBS_FILE", tmp_path / "jobs.json")
    monkeypatch.setattr(input_generation, "VASPKIT_BINARY", None)
    monkeypatch.setattr(materials, "POTCAR_ARCHIVES", {})
    with TestClient(main.app) as session:
        yield session


@pytest.mark.parametrize("name, sites, mesh", [
    ("SrTiO3", 5, "10 10 10"), ("Si", 2, "10 10 10"), ("MoS2", 3, "9 9 1")
])
def test_examples_generate_editable_projects_without_launching_jobs(client, tmp_path, name, sites, mesh):
    response = client.post(f"/api/examples/{name}")
    assert response.status_code == 201
    detail = response.json()
    folder = tmp_path / name
    assert detail["name"] == name
    assert not detail["quarantined"]
    assert len(detail["structure"]["atoms"]) == sites
    assert detail["files"]["KPOINTS.scf"].splitlines()[3] == mesh
    assert detail["files"]["KPOINTS.band"] == detail["files"]["KPATH.in"]
    assert len(detail["input_review"]["entries"]) == len(bundles.BUNDLE_FILES) == 16
    assert all(item["generation_state"]["fresh"] for item in detail["input_review"]["entries"][1:])
    assert not (folder / "POTCAR").exists()
    assert not (folder / "runs").exists()
    assert not (tmp_path / "jobs.json").exists()
    if name == "MoS2":
        assert detail["metadata"]["material_class"] == "2d"
        assert "ISIF = 2" in detail["files"]["INCAR.relax"]
        points = [line for line in detail["files"]["KPATH.in"].splitlines()[4:] if line.strip()]
        assert len(points) == 6
        assert all(float(line.split()[2]) == 0 for line in points)


def test_examples_never_overwrite_local_work(client, tmp_path):
    assert client.post("/api/examples/Si").status_code == 201
    existing = tmp_path / "Si" / "INCAR.scf"
    existing.write_text("manual edit\n")
    assert client.post("/api/examples/Si").json()["name"] == "Si-2"
    assert existing.read_text() == "manual edit\n"
    assert client.post("/api/examples/unknown").status_code == 404


def test_export_only_includes_saved_inputs_and_manifest(client, tmp_path):
    client.post("/api/examples/SrTiO3")
    folder = tmp_path / "SrTiO3"
    for name in ("POTCAR", "POTCAR.bak", "BORN", "OUTCAR", "INCAR.scf.bak", ".env.local", "config.json"):
        (folder / name).write_text("excluded")
    (folder / "runs" / "relax").mkdir(parents=True)
    (folder / "runs" / "relax" / "CONTCAR").write_text(EXAMPLES["SrTiO3"].poscar())
    (folder / "INCAR.scf").write_bytes(b"ENCUT = 575\r\n")
    (folder / "KPOINTS.dos").unlink()
    before = {path: path.read_bytes() for path in folder.rglob("*") if path.is_file()}
    response = client.get("/api/systems/SrTiO3/inputs.zip")
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/zip"
    assert 'filename="SrTiO3-inputs.zip"' in response.headers["content-disposition"]
    assert response.headers["cache-control"] == "no-store"
    with ZipFile(io.BytesIO(response.content)) as archive:
        assert archive.testzip() is None
        manifest = json.loads(archive.read("manifest.json"))
        assert manifest["potcar_included"] is False
        assert manifest["missing_files"] == ["KPOINTS.dos"]
        assert set(archive.namelist()) == set(bundles.BUNDLE_FILES).difference({"KPOINTS.dos"}) | {"manifest.json"}
        assert archive.read("INCAR.scf") == b"ENCUT = 575\n"
        assert "manual" in manifest["files"]["INCAR.scf"]["tags"]
        assert "stale" in manifest["files"]["KPOINTS.scf"]["tags"]
        assert any("CONTCAR" in warning for warning in manifest["warnings"])
        assert str(tmp_path) not in json.dumps(manifest)
        for name, attrs in manifest["files"].items():
            data = archive.read(name)
            assert b"excluded" not in data
            assert hashlib.sha256(data).hexdigest() == attrs["sha256"]
            assert len(data) == attrs["bytes"]
    assert all(path.read_bytes() == data for path, data in before.items())


def test_export_requires_poscar_and_rejects_oversized_inputs(client, tmp_path, monkeypatch):
    assert client.get("/api/systems/unknown/inputs.zip").status_code == 404
    folder = tmp_path / "missing"
    folder.mkdir()
    assert client.get("/api/systems/missing/inputs.zip").status_code == 400
    (folder / "POSCAR").write_text(EXAMPLES["Si"].poscar())
    monkeypatch.setattr(bundles, "MAX_INPUT_BYTES", 10)
    assert client.get("/api/systems/missing/inputs.zip").status_code == 400


def test_export_refuses_linked_files(client, tmp_path):
    folder = tmp_path / "linked"
    folder.mkdir()
    (folder / "POSCAR").write_text(EXAMPLES["Si"].poscar())
    private = tmp_path / "private.txt"
    private.write_text("excluded")
    os.link(private, folder / "INCAR.scf")
    assert client.get("/api/systems/linked/inputs.zip").status_code == 400


def test_import_cif_and_export_its_converted_poscar(client):
    cif = """data_cubic
_cell_length_a 3.905
_cell_length_b 3.905
_cell_length_c 3.905
_cell_angle_alpha 90
_cell_angle_beta 90
_cell_angle_gamma 90
_space_group_name_H-M_alt 'P 1'
loop_
_atom_site_label
_atom_site_type_symbol
_atom_site_fract_x
_atom_site_fract_y
_atom_site_fract_z
Sr1 Sr 0 0 0
Ti1 Ti 0.5 0.5 0.5
O1 O 0.5 0.5 0
O2 O 0.5 0 0.5
O3 O 0 0.5 0.5
"""
    response = client.post("/api/projects", json={
        "name": "cif-oxide", "structure_format": "cif", "structure_content": cif,
    })
    assert response.status_code == 200
    detail = response.json()
    assert detail["composition_formula"] == "SrTiO3"
    assert detail["summary"]["a_A"] == pytest.approx(3.905)
    download = client.get("/api/systems/cif-oxide/inputs.zip")
    with ZipFile(io.BytesIO(download.content)) as archive:
        assert archive.read("POSCAR").decode() == detail["files"]["POSCAR"]

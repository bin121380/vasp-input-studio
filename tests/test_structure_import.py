"""Regression coverage for the shared POSCAR parser and reciprocal basis."""
from math import isclose

import pytest
import seekpath

from app import main
from app.input_generation import parse_poscar_model, seekpath_kpath_text


CELL = """Example
1.0
1 0 0
0 2 0
0 0 3
Si O
1 1
Selective dynamics
Cartesian
0 0 0 F F F
0.5 1 1.5 T T T
"""


@pytest.mark.parametrize(
    "scale, expected",
    [("1.0", [1, 2, 3]), ("-48", [2, 4, 6]), ("2 3 4", [2, 6, 12])],
)
def test_cartesian_scales_match_viewer_and_generator(scale, expected):
    text = CELL.replace("\n1.0\n", f"\n{scale}\n")
    model = parse_poscar_model(text)
    view = main.parse_poscar_text(text)
    assert view["atoms"] == model["atoms"]
    assert view["lattice"] == model["lattice"]
    assert main._cell_volume(view["lattice"]) == pytest.approx(expected[0] * expected[1] * expected[2])
    assert view["atoms"][1]["cartesian"] == pytest.approx([v / 2 for v in expected])
    assert view["atoms"][1]["fractional"] == pytest.approx([0.5] * 3)


def test_direct_coordinates_use_scaled_lattice_only_once():
    text = CELL.replace("1.0\n", "2 3 4\n").replace("Cartesian", "Direct").replace("0.5 1 1.5", "0.5 0.5 0.5")
    assert parse_poscar_model(text)["atoms"][1]["cartesian"] == pytest.approx([1, 3, 6])


@pytest.mark.parametrize("before, after", [
    ("\n1.0\n", "\n0\n"), ("\n1.0\n", "\n1 -1 1\n"), ("\n1.0\n", "\n1 2\n"),
    ("0 2 0", "0 2"), ("0 2 0", "0 0 0"), ("1 1\nSelective", "1 2\nSelective"),
    ("Si O", "Si"), ("Cartesian", "unknown"), ("0.5 1 1.5", "nan 1 1.5"),
    ("0.5 1 1.5 T T T", "0.5 1"), ("0.5 1 1.5 T T T", ""),
])
def test_invalid_import_reports_readable_error_before_project_creation(tmp_path, monkeypatch, before, after):
    monkeypatch.setattr(main, "SYSTEMS_DIR", tmp_path)
    with pytest.raises(main.HTTPException) as error:
        main.create_project(main.ProjectCreateRequest(name="bad", structure_content=CELL.replace(before, after)))
    assert error.value.status_code == 400
    assert not (tmp_path / "bad").exists()


def test_seekpath_keeps_the_reciprocal_basis_of_the_supplied_cell():
    model = parse_poscar_model("Si\n1\n2 0 0\n0 1 0\n0 0 1\nSi\n2\nDirect\n0 0 0\n0.5 0 0\n")
    with pytest.warns(seekpath.SupercellWarning):
        path = seekpath_kpath_text(model)
    assert "supercell" in path.splitlines()[0]
    # The primitive M point is (1/2, 1/2, 0). Doubling a halves a*.
    assert any(isclose(float(line.split()[0]), 1) for line in path.splitlines() if line.endswith("! M"))


def test_losing_project_creation_race_preserves_other_request(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "SYSTEMS_DIR", tmp_path)
    project = tmp_path / "shared"
    original = main._project_creation_poscar_text

    def concurrent_creator(*args):
        project.mkdir()
        (project / "marker").write_text("keep")
        return original(*args)

    monkeypatch.setattr(main, "_project_creation_poscar_text", concurrent_creator)
    with pytest.raises(main.HTTPException) as error:
        main.create_project(main.ProjectCreateRequest(name="shared", structure_content=CELL))
    assert error.value.status_code == 409
    assert (project / "marker").read_text() == "keep"

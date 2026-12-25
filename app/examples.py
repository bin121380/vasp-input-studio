"""Idealized, editable teaching cells. No calculated or licensed data."""
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Example:
    name: str
    label: str
    description: str
    material_class: str = "bulk"
    band_path: str = ""

    def poscar(self) -> str:
        path = Path(__file__).resolve().parents[1] / "resources" / "examples" / "structures"
        return (path / f"{self.name}.vasp").read_text(encoding="utf-8")

    def available_name(self, systems: Path) -> str:
        candidate = self.name
        index = 1
        while (systems / candidate).exists() or (systems / candidate).is_symlink():
            index += 1
            candidate = f"{self.name}-{index}"
        return candidate


# The monolayer needs an in-plane path, not a 3D path through the vacuum axis.
MONOLAYER_PATH = """Hexagonal monolayer (in-plane)
61
Line-mode
Reciprocal
0.00000000 0.00000000 0 ! G
0.50000000 0.00000000 0 ! M

0.50000000 0.00000000 0 ! M
0.33333333 0.33333333 0 ! K

0.33333333 0.33333333 0 ! K
0.00000000 0.00000000 0 ! G
"""

EXAMPLES = {
    "SrTiO3": Example("SrTiO3", "SrTiO₃", "Cubic perovskite"),
    "Si": Example("Si", "Si", "Diamond primitive cell"),
    "MoS2": Example("MoS2", "MoS₂", "Hexagonal monolayer", "2d", MONOLAYER_PATH),
}

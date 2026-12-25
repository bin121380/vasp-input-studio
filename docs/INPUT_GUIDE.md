# From a structure to a reviewed input set

[English overview](../README.md) · [中文说明](../README.zh-CN.md) · [Configuration](CONFIGURATION.md)

## Try a known structure

The examples use idealized coordinates for teaching. They contain no calculated results. Open the [interactive preview](https://bin121380.github.io/vasp-input-studio/) without installing anything. In the local app, start in **Examples**, open a project and inspect its saved files in **Overview**. Reopening an example creates a fresh copy with a numeric suffix.

| Example POSCAR | Check in the viewer | Check in the files |
| --- | --- | --- |
| [SrTiO₃](../resources/examples/structures/SrTiO3.vasp) | Five sites per cubic cell. Boundary images complete the corners and faces. | The element order is Sr, Ti, O. The initial SCF mesh is `10 10 10`. |
| [Si](../resources/examples/structures/Si.vasp) | Two sites in a primitive diamond cell. The displayed conventional cubic parameter is 5.431 Å. | Distinguish the primitive vectors in POSCAR from the conventional cell edge. |
| [MoS₂](../resources/examples/structures/MoS2.vasp) | Three sites per cell. The initial view repeats the cell in the plane for clarity. | Inspect `KPOINTS.scf` and the in-plane Γ–M–K–Γ path in `KPATH.in`. The third k coordinate stays zero along this path. |

Drag the cell to rotate. Use the mouse wheel or + and − buttons to zoom. With the canvas focused, arrow keys rotate, + and − zoom and Home resets the camera. Choose **Single cell** for just the sites listed in POSCAR. Periodic copies are display-only. For structures over 500 sites, the viewer limits the display to one cell.

## Import your own structure

1. In **+ New project**, name the project and choose the material class. Drop a CIF or a species-labelled POSCAR into the field, or paste the text. Check the detected format before creating the project.
2. Verify the cell and composition after import. Resolve partial occupancies and disorder before using a CIF for a specific calculation. For a POSCAR, include the element names above the counts. The app supports Direct or Cartesian coordinates, selective dynamics, a single scale, a negative target volume or three positive component scales. See the [VASP POSCAR specification](https://vasp.at/wiki/index.php/POSCAR).
3. In **Setup**, review the material class, spin, magnetic order, exchange-correlation choice, potential mapping, energy cutoff and k-point meshes. A vacuum or magnetism suggestion is a prompt to check your model. It cannot select the correct magnetic ground state.
4. Pick a starting level if useful. **Initial** in the offline demo shows the project defaults. **Quick**, **Standard** and **High** use cell-dependent meshes. They can also change the cutoff, phonon supercell, band sampling and wall time. Check the values before saving.
5. **Save Parameters** regenerates managed inputs and can overwrite manual edits. Save a copy first if needed. After saving, review the individual files and the full text below. A green or fresh state tracks their origin, not their physical accuracy.

For the SeeK-path fallback the band coordinates use the reciprocal basis of the supplied cell. In a supercell the labels refer to the underlying primitive path, and band folding still matters. Check paths for slabs, distorted cells, supercells and custom conventions. See the [SeeK-path documentation](https://seekpath.readthedocs.io/en/latest/maindoc.html).

## What the ZIP contains

**Download ZIP** reads saved files on disk. It does not save pending form changes, regenerate inputs, submit a job or send anything to a remote calculator. A new example includes the following 16 text inputs and `manifest.json`.

| Files | Use |
| --- | --- |
| `POSCAR` | Original project structure |
| `INCAR.relax`, `INCAR.scf`, `INCAR.dos`, `INCAR.converge`, `INCAR.band`, `INCAR.elastic`, `INCAR.charge`, `INCAR.phonon` | Stage-specific control settings |
| `KPOINTS.relax`, `KPOINTS.scf`, `KPOINTS.dos`, `KPOINTS.band`, `KPOINTS.phonon` | Stage-specific meshes or line-mode path |
| `KPATH.in` and `band.conf` | Band path and phonopy configuration |
| `manifest.json` | SHA-256 hashes of the archived bytes, file sizes, review tags, missing files and warnings |

The archive normalizes CRLF text to LF. Export requires a nonempty POSCAR and accepts at most 16 MiB of input text. Linked files are rejected. No POTCAR, BORN, relaxed structure, calculation directories, job history, credentials or machine settings are collected. **Your structure, project name and comments in saved files are included.** Check those before sharing a bundle.

The tags `manual`, `stale` and `untracked` identify files edited after generation, files whose sources changed, and files without a recorded baseline, respectively. Missing files appear in `missing_files`. Read the manifest before using a partial export.

## Example for a first relaxation

From an extracted example directory, assemble an empty stage folder on a POSIX machine.

```bash
mkdir relax-inputs
cp POSCAR relax-inputs/POSCAR
cp INCAR.relax relax-inputs/INCAR
cp KPOINTS.relax relax-inputs/KPOINTS
```

Supply your own licensed [POTCAR](https://vasp.at/wiki/index.php/POTCAR) matching the element order. Check the [energy cutoff](https://vasp.at/wiki/index.php/ENCUT), [k-point sampling](https://vasp.at/wiki/index.php/KPOINTS), magnetic settings, relaxation constraints and convergence for your target quantity. Use the appropriate executable and resource settings for your site.

For **post-relaxation calculations**, inspect the converged CONTCAR separately and use it when the downstream stage calls for the relaxed structure. The archive always carries the original project POSCAR. For **band and DOS calculations**, verify the SCF baseline, required charge density and restart files. Hybrid bands may require a mesh in KPOINTS and a path in KPOINTS_OPT. For **phonons**, create the actual displaced supercells and check the force workflow. The snapshot alone cannot supply these prerequisites.

## Verify the downloaded files

In the extracted directory, save the following as `verify.py` and run `python verify.py`. The check detects changes since export. It does not establish the source of an archive.

```python
from hashlib import sha256
import json
from pathlib import Path

manifest = json.loads(Path("manifest.json").read_text(encoding="utf-8"))
for name, info in manifest["files"].items():
    path = Path(name)
    if path.name != name or path.is_symlink() or not path.is_file():
        raise SystemExit(f"Unexpected or missing input {name}")
    if sha256(path.read_bytes()).hexdigest() != info["sha256"]:
        raise SystemExit(f"Changed input {name}")
print("All archived inputs match the manifest.")
for warning in manifest["warnings"]:
    print(warning)
```

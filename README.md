# VASP Input Studio

**Turn a CIF or POSCAR into a set of VASP inputs you can inspect before spending compute time.** Rotate the cell, compare k-point meshes, review `INCAR` settings and download the files from a local browser window.

**[Try the live demo](https://bin121380.github.io/vasp-input-studio/)** · [中文说明](README.zh-CN.md) · [Quick start](#quick-start) · [Input guide](docs/INPUT_GUIDE.md) · [Troubleshooting](INSTALLATION_TROUBLESHOOTING.md)

[![CI](https://github.com/bin121380/vasp-input-studio/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/bin121380/vasp-input-studio/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-32638e)](requirements.txt)
[![MIT license](https://img.shields.io/badge/license-MIT-087b68)](LICENSE)

[![A local SrTiO3 project showing a rotatable cubic cell, its SCF input, a 10 × 10 × 10 mesh and the ZIP download](docs/assets/workbench.png)](https://bin121380.github.io/vasp-input-studio/#SrTiO3/Initial/INCAR.scf)

## Interactive demo

**[Compare k-point meshes for a MoS₂ monolayer](https://bin121380.github.io/vasp-input-studio/#MoS2/Quick/KPOINTS.scf)** without installing Python or VASP.

1. Open the linked example. In `KPOINTS.scf`, the **Quick** mesh is `6 6 1`.
2. Switch **Starting settings** to **High**. The mesh becomes `13 13 1`. The third direction stays at one point because this example has vacuum along **c**.
3. Check `INCAR.scf` for the corresponding cutoff. **Download ZIP** saves the 16 displayed files and their manifest. **Copy link** shares the selected example, preset and file.

You can also explore [cubic SrTiO₃](https://bin121380.github.io/vasp-input-studio/#SrTiO3/Initial/POSCAR) and [primitive Si](https://bin121380.github.io/vasp-input-studio/#Si/Initial/KPATH.in). The demo contains 12 precomputed input sets, with no calculated results. [Download the single HTML file](docs/preview.html) using **Download raw file** to use it offline. Install the local app to generate inputs from your own structures.

## Quick start

Use Python 3.10 or newer. Input preparation needs the Python dependencies only. There is no JavaScript build step, account or external calculation service.

**Linux or macOS**

```bash
git clone https://github.com/bin121380/vasp-input-studio.git
cd vasp-input-studio
./install.sh
./start.sh
```

**Windows PowerShell** · structure import, input generation and review

```powershell
git clone https://github.com/bin121380/vasp-input-studio.git
Set-Location vasp-input-studio
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8010
```

Open [127.0.0.1:8010](http://127.0.0.1:8010). Select **SrTiO₃** or **Import POSCAR or CIF**. On an existing workspace, choose **Examples** or **+ New project**. Each example creates a separate editable project. Nothing is submitted automatically.

![The example picker offers cubic SrTiO3, primitive silicon and monolayer MoS2](docs/assets/examples.png)

## What can I check?

| Question | Where to look |
| --- | --- |
| Does the structure match my model? | **Overview** shows the cell, sites and periodic images. The legend counts sites in the original POSCAR. |
| Does the k-point mesh make sense for this cell? | **Setup** suggests meshes using the cell geometry and flags possible vacuum directions. Compare Quick, Standard and High before saving. |
| Which files will I take to the cluster? | Inspect individual files, copy text or export the saved stage inputs. The manifest lists checksums, missing files, edits and stale inputs. |
| What changed after relaxation? | Review the downstream structure and file freshness. The input ZIP contains the original POSCAR. A relaxed CONTCAR must be transferred separately. |
| Can I run and inspect calculations? | Configure a local POSIX runner or AiiDA. Track relaxation, SCF, DOS, band, elastic, charge, phonon and convergence stages. Explore available band, DOS, projected DOS and phonon data. |

**Before running VASP**, verify the potential order, spin state, cutoff, k sampling and stage prerequisites. The presets are starting points. An exported ZIP is a collection of stage files. It excludes POTCAR, run directories and local settings. See [how to prepare a stage and verify a bundle](docs/INPUT_GUIDE.md).

## Installation profiles

| Goal | Setup |
| --- | --- |
| Prepare inputs only | Install [requirements.txt](requirements.txt). The app uses ASE for CIF import and can generate band paths with SeeK-path. |
| Run local calculations | Configure your own VASP, MPI and [environment script](resources/examples/vasp_env.example.sh) on a POSIX system. Add VASPKIT, phonopy or Bader as needed. |
| Use AiiDA | Install [requirements-aiida.txt](requirements-aiida.txt) and configure the profile, daemon, codes and POTCAR family separately. |

See [configuration, manual installation and storage paths](docs/CONFIGURATION.md). VASP Input Studio has no built-in authentication and can execute configured commands. Keep it on `127.0.0.1` and use an SSH tunnel for remote access. See [Security](SECURITY.md).

## Feedback and citation

This project is in public beta. [Report an issue](https://github.com/bin121380/vasp-input-studio/issues/new/choose) with the smallest shareable structure, your platform and what you expected. If the tool saved you a round of input preparation, a star helps other researchers find it.

For development, see [Contributing](CONTRIBUTING.md). To cite the software and its scientific dependencies, see [CITATION.cff](CITATION.cff) and the [SeeK-path citation guidance](https://seekpath.readthedocs.io/en/latest/maindoc.html#how-to-cite).

## License and independence

[MIT](LICENSE) covers the Studio code. Bundled fonts retain their own licenses. VASP Input Studio is an independent, unofficial project. It is unaffiliated with the VASP developers and VASP Software GmbH. VASP is a trademark of its respective owner. Obtain your own VASP license, executables and POTCAR datasets. None are distributed here.

# Configuration and running calculations

[Quick start](../README.md#quick-start) · [Input guide](INPUT_GUIDE.md) · [Troubleshooting](../INSTALLATION_TROUBLESHOOTING.md)

## Manual installation

From the repository root on Linux or macOS, use this alternative to `./install.sh`.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
./start.sh
```

The UI is served at [127.0.0.1:8010](http://127.0.0.1:8010). Windows users can use the [PowerShell instructions](../README.md#quick-start). The bundled local calculation runner requires a POSIX shell and user-configured commands.

## Where files go

| Installation | Projects | Runtime state |
| --- | --- | --- |
| Manual, with no overrides | `./data/systems/` | `./runtime/` |
| `./install.sh` with default XDG locations | `~/.local/share/vasp-input-studio/workspace/systems/` | `~/.local/state/vasp-input-studio/runtime/` |

The installer respects `XDG_DATA_HOME` and `XDG_STATE_HOME`. It writes `.env.local` if absent and preserves existing settings. For a manual setup, copy [the example](../.env.example) only if you need overrides. Use absolute paths. The environment takes precedence over the local file.

```bash
cp -n .env.example .env.local
```

Set `VASP_STUDIO_WORKSPACE_ROOT` and `VASP_STUDIO_RUNTIME_DIR` to change the storage locations. Changing a path selects a different workspace. It does not move previous projects. Keep configuration, archives, user structures and calculation outputs out of version control.

## Remote access

This is a single-user service. It can run scripts and modify local files and has no built-in authentication. Keep the loopback binding. To view a workstation instance from a laptop, run the following on the laptop and open the local URL above.

```bash
ssh -L 8010:127.0.0.1:8010 user@workstation
```

For another local port, use `VASP_STUDIO_PORT=8011 ./start.sh` and adjust the tunnel accordingly. Never publish the FastAPI server to the public internet. The [standalone demo](preview.html) contains only example inputs and runs independently of the server.

## Optional direct runner

Copy the supplied example into an ignored local file and edit the MPI and VASP commands for your machine.

```bash
cp -n resources/examples/vasp_env.example.sh vasp-env.local.sh
```

Set the launcher path in `.env.local`. Set the optional VASPKIT and POTCAR paths only if you have those resources.

```dotenv
VASP_STUDIO_VASP_ENV_SCRIPT=/absolute/path/to/vasp-env.local.sh
VASP_STUDIO_VASPKIT_CMD=/absolute/path/to/vaspkit
VASP_STUDIO_POTCAR_ARCHIVE_PBE_64=/absolute/path/to/POTCAR_PBE_64.tar.gz
```

Use your own licensed PAW datasets. VASPKIT, phonopy and Bader are external tools for specific workflows. Check **Expert Override → Backend** and the [troubleshooting notes](../INSTALLATION_TROUBLESHOOTING.md) for available integrations.

## Optional AiiDA

Use `INSTALL_AIIDA=1 ./install.sh` for an initial installation, or install the extra dependencies in the existing environment.

```bash
.venv/bin/python -m pip install -r requirements-aiida.txt
```

Example `.env.local` values follow. Replace the labels with those registered at your site.

```dotenv
VASP_STUDIO_ENABLE_AIIDA_BACKEND=1
VASP_STUDIO_AIIDA_PROFILE_NAME=vasp_studio_pg
VASP_STUDIO_AIIDA_CODE_STD_LABEL=vasp_std_localhost
VASP_STUDIO_AIIDA_CODE_GAM_LABEL=vasp_gam_localhost
VASP_STUDIO_AIIDA_POTCAR_FAMILY_NAME=PBE_64
```

The installer does not create a profile, configure a broker, start a daemon or register VASP codes and potential families. Complete the [post-install checks](../INSTALLATION_TROUBLESHOOTING.md). Leave the backend disabled for an input-only workstation.

## Release archive

Maintainers can run `./packaging/build_linux_release.sh` to create a Linux source bundle in `dist/`. Follow the [release checklist](GITHUB_RELEASE_CHECKLIST.md) and [contribution guide](../CONTRIBUTING.md). The bundle leaves out local data, environments, credentials and calculation outputs.

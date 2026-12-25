# GitHub Release Checklist

Use this checklist from the repository root before publishing.

## 1. Run local checks

Install the [development dependencies](../requirements-dev.txt). Rebuild the
offline tour when the examples, templates or viewer change. Verify the
downloaded files before publishing.

```bash
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python scripts/build_preview.py
./scripts/check_all.sh
git diff --check
```

## 2. Review the change

- Inspect the staged paths with `git diff --cached --name-only`.
- Exclude private structures, credentials, .env.local, virtual environments, actual calculation outputs and licensed files.
- Check that screenshots use only the example workspace and contain no personal paths.
- Open the English and Chinese README links on the branch.
- Confirm that tests pass on all supported CI platforms.
- For a tagged release, align VERSION, CITATION.cff and the release notes before tagging.

## 3. Check the archive

```bash
./packaging/build_linux_release.sh
tar -tzf dist/vasp-input-studio-*-linux-*.tar.gz
```

Inspect the archive contents and check a fresh installation. Release assets
belong on the matching GitHub Release. Do not commit the release archive.

## 4. Verify the public demo

The [public preview](https://bin121380.github.io/vasp-input-studio/) is a static copy of
`docs/preview.html`. Updating the application branch does not change Pages.

- After reviewing the generated file, the maintainer can copy it to `index.html`
  on the separate `gh-pages` branch. Preserve `.nojekyll`. Keep the demo branch
  limited to these two files.
- Compare the deployed file with the reviewed copy. Confirm that the
  [English](https://bin121380.github.io/vasp-input-studio/#MoS2/Quick/KPOINTS.scf) and
  [Chinese](https://bin121380.github.io/vasp-input-studio/#zh/MoS2/Quick/KPOINTS.scf)
  links both open the Quick mesh and that switching to High changes the ZIP.
- Check the local installation link and social preview image when moving to
  a new release. Use only examples intended for public distribution.

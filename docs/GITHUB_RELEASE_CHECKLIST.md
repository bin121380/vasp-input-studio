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

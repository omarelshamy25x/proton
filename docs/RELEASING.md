# Releasing

Releases are **automatic** ([release-please](https://github.com/googleapis/release-please)) and published to
PyPI (`proton-gui`) with Trusted Publishing (no token stored in the repo). Workflow: `.github/workflows/publish.yml`.

## How it works

1. Merge PRs into `main` with a **Conventional Commit title** (squash merge uses the PR title):

   | Title | Effect |
   |---|---|
   | `fix: ...` | patch release (2.0.1 → 2.0.2) |
   | `feat: ...` | minor release (2.0.1 → 2.1.0) |
   | `feat!: ...` or a `BREAKING CHANGE:` footer | major release (→ 3.0.0) |
   | `docs:`, `chore:`, `ci:`, `test:`, `refactor:` | no release on their own |

2. release-please opens/updates a PR titled `chore(main): release X.Y.Z` with the new version
   (`proton/__init__.py`) and the `CHANGELOG.md` entry.
3. **Merge that PR when you want to release.** It creates the tag and the GitHub Release, and the workflow
   builds and uploads the package to PyPI. Check with `pip install -U proton-gui`.

Note: PRs created by `GITHUB_TOKEN` don't trigger CI checks. If the release PR shows no checks, close and reopen it.

## Manual release (fallback)

1. Set `__version__` in `proton/__init__.py` and the version in `.release-please-manifest.json`; update `CHANGELOG.md`; merge to `main`.
2. GitHub → **Releases → Draft a new release**, tag `vX.Y.Z` (create on publish), target `main`, write the notes, **Publish release**
   (or `gh release create vX.Y.Z --target main --generate-notes`).
3. The same workflow publishes to PyPI on the `release` event.

## One-time setup (already done)

- PyPI: pending/trusted publisher for project `proton-gui`: owner `osmarsjunior`, repo `proton`, workflow `publish.yml`, environment `pypi`.
- GitHub: environment `pypi`; Actions allowed to create pull requests.

Local dry run: `python -m pip install build twine && python -m build && python -m twine check dist/*`

# Releasing

Releases are published to PyPI (`proton-gui`) automatically when a GitHub Release is published
(see `.github/workflows/publish.yml`). It uses PyPI *Trusted Publishing*, so no token is stored in the repo.

## One-time setup

1. Create/sign in to your account on <https://pypi.org>.
2. Go to **Your projects → Publishing → Add a new pending publisher** and fill in:
   - PyPI project name: `proton-gui`
   - Owner: `osmarsjunior`, Repository: `proton`
   - Workflow: `publish.yml`, Environment: `pypi`
3. In the GitHub repo, **Settings → Environments → New environment** named `pypi`
   (optionally require your approval before publishing).

## Each release

1. Update `__version__` in `proton/__init__.py` and `CHANGELOG.md`; merge to `main`.
2. Create a GitHub Release with tag `vX.Y.Z` (target `main`) using the changelog notes.
3. The workflow builds, checks and uploads the package. Verify with `pip install proton-gui`.

Local dry run: `python -m pip install build twine && python -m build && python -m twine check dist/*`

# Publishing

PyPI publishing is not set up.
1. Create the project on PyPI.
2. Add a trusted publisher for this repository and the release workflow.
3. Add a job with `id-token: write` that runs `pypa/gh-action-pypi-publish`.
4. Keep the existing release workflow for GitHub release assets.
5. Bump the version in pyproject.toml and CHANGELOG.md.
6. Tag with `v*`.

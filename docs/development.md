# Development

You need [uv](https://docs.astral.sh/uv/).

```bash
uv sync                  # install the package and dev tools
uvx pre-commit install   # hooks for pre-commit, commit-msg and post-checkout
uv run gdcruiser tests/fixtures
```

The checks CI runs on every pull request:

```bash
uv run ruff format --check .
uv run ruff check .
uv run pytest
```

The pre-commit hooks fix whitespace and line endings, run Ruff and pytest, and enforce
[Conventional Commits](https://www.conventionalcommits.org/). Commit types drive releases:
`feat` cuts a minor version, `fix` and `perf` a patch. A merge to `main` tags the release and
publishes it to PyPI.

Test projects live in `tests/fixtures/`; the samples in [output formats](output-formats.md)
come from there.

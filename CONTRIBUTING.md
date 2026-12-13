# Contributing

1. Install development tools: `pip install -e ".[dev]"`.
2. Run `make lint` and `make test` before opening a pull request.
3. Expectations in tests must come from hand-calculated examples, never from the code under test.
4. The package has zero runtime dependencies. Do not add any.
5. Use Conventional Commits (`feat:`, `fix:`, `docs:`, `test:`, `ci:`, `chore:`).
6. Never include real participant names or real study data in fixtures.

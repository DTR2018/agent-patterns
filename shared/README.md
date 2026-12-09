# shared

- `agent_shared/contracts.py` - Pydantic input and output contracts used by every pattern
- `agent_shared/__init__.py` - `DATA_DIR`, the path to `data/`
- `pyproject.toml` - makes `shared/` the `agent-shared` package; each version adds it with `uv add --editable <path-to>/shared`
- `data/policy-manual/` - synthetic benefits policy manual, numbered sections
- `data/cases/` - synthetic applicant cases

All data here is synthetic.

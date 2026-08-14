# Contributing

Contributions that improve format support, validation, documentation, and
examples are welcome. Please open an issue before proposing a wire-format
change so compatibility implications can be discussed first.

Set up a development environment and run the checks with:

```bash
python -m pip install -e '.[dev,codegen]'
ruff check .
ruff format --check .
pytest
python -m build
```

Files in `src/highwayscene/{common,data,frame,label,sensors}.py` are generated from the
schemas under `proto/highwayscene`. Edit the schemas and run
`./scripts/generate_bindings.sh`; do not edit generated fields directly.

Existing Protobuf field numbers, types, and enum values form the stable file
format and must remain wire-compatible.

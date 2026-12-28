# Structured workflow loop

Use Python 3.12 in a virtual environment. Run from this directory.

```sh
python -m pip install -r requirements.txt
python workflow.py
python -m unittest -v
```

The offline demo uses two fixtures. It rejects an empty object, then accepts a
valid plan. No credentials or network access are needed after installation.

For a frontier model, call `run(task, generate)` with a function that takes one
prompt and returns the model's raw text. Alternatively, use a trusted text-only
adapter that reads a UTF-8 prompt from stdin and writes only JSON to stdout:

```sh
python workflow.py "Review a DNS change" --command python /path/to/your_adapter.py
```

Each prompt contains the JSON schema. Malformed JSON, extra fields, wrong types
and empty steps trigger a fresh request with validation feedback. The limit is
one initial call plus three retries. Adapter failures and 60-second subprocess
timeouts stop immediately. Disable any retries in your adapter to bound billed
requests. Only send approved data. A valid shape does not establish correctness.
Review the plan before taking any action. This script never executes plan steps.

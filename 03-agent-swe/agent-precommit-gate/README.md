# Pre-commit gate

From the root of a **trusted target repository**, run
`sh /path/to/agent-precommit-gate/install.sh`. This copies the hook to Git's
local hooks directory and refuses existing hooks and custom hook paths.

With `package.json`, define a test script and install dependencies for `npm test`.
Otherwise supply `pyproject.toml` or `tests/` and put Ruff and pytest on PATH.
Other layouts fail closed. The checks run on the **working tree**, including
unstaged changes. Review the staged diff separately and repeat checks in CI.
To uninstall, remove only the copied pre-commit file after checking its contents.

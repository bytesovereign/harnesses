# Repository instructions

## 1. Pinned Versions
Use Python 3.12.4.
Use Ruff 0.17.8 and pytest 9.1.1.
Check versions before editing.

## 2. Dependency Policy
Use the standard library first.
Ask before adding a package.
Keep lockfile changes separate.

## 3. Verification Command
Run from the repository root:
`ruff check . && pytest -q`
Report failures with exit codes.

## 4. Protected Paths
Never read or edit `.env`.
Leave `secrets/` untouched.
Ask before changing `.github/`.

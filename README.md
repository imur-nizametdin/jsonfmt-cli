# jsonfmt-cli

Small command line tool that pretty-prints JSON files and optionally sorts
object keys. It was built while learning how `pathlib` and `json` fit
together, so the code stays close to the standard library.

## What it does

- Re-indents any valid JSON document with a configurable indent width.
- `--sort` orders object keys alphabetically at every level.
- `--in-place` rewrites the file and leaves `<name>.bak` next to it.
- `--check` exits with status 1 when the file is not already formatted.
- Parse errors are reported with line and column numbers.

## Usage

```sh
git clone https://github.com/imur-nizametdin/jsonfmt-cli
python -m jsonfmt config.json --sort --in-place
python -m jsonfmt config.json --check
```

Writing to stdout when `--in-place` is omitted:

```sh
python -m jsonfmt package.json --indent 4
```

## Edge cases

- Keys are sorted by their string form, so numeric-looking keys sort as text.
- The backup file is overwritten on each run, not appended to.
- Non-UTF-8 input fails with a readable error instead of a traceback.
- `--check` never writes to disk, which keeps CI runs read-only.
- Exit codes: 0 success, 1 bad JSON or unformatted file, 2 bad arguments.

## Tests

```sh
python -m unittest discover -s tests
```

Caveat: large files are loaded fully into memory before formatting.

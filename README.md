# codebase-report

CLI that uses the [Cursor Python SDK](https://cursor.com/docs/sdk/python) to scan a folder and write a detailed Markdown or PDF report about the application and tech stack.

## Requirements

- Python 3.10 or later (required by `cursor-sdk`)
- A Cursor API key

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
export CURSOR_API_KEY="cursor_..."
```

Create an API key from [Cursor Dashboard → Integrations](https://cursor.com/dashboard/integrations).

## Usage

Scan the current directory (Markdown):

```bash
codebase-report --output report.md
```

Scan a specific path:

```bash
codebase-report --output report.md /path/to/project
```

Write a PDF instead:

```bash
codebase-report --pdf --output report.pdf /path/to/project
```

Help:

```bash
codebase-report --help
```

You can also run the module directly:

```bash
python -m codebase_report --output report.md .
```

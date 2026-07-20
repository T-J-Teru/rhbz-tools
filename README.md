# rhbz-tools

`rhbz-tools` is a suite of command-line utilities written in Python for interacting with the [Red Hat Bugzilla](https://bugzilla.redhat.com) REST API.

It allows developers and maintainers to query open bugs, view clean bug details and comment threads directly in the terminal, and bulk-download bug descriptions and attachments without needing a web browser.

---

## Features

* **`rhbz-get-bug`**: Downloads a bug's initial description (`comment #0`) and saves all attached files into a local output directory with anti-overwrite safety checks.
* **`rhbz-gdb-bugs`**: Queries and lists open Fedora `gdb` bugs in a formatted terminal table, supporting output limits, raw bug counts, and wide text formatting.
* **`rhbz-view-bug`**: Displays comprehensive bug metadata, attachment summaries, and readable comment history—automatically suppressing automated system noise (like attachment creation logs).

---

## Installation

### Prerequisites

* Python >= 3.7
* `requests` library

### Local / Editable Installation

1. Navigate to your project directory:
   ```bash
   cd /home/andrew/projects/rhbz-tools
   ```

2. Install the package in editable mode:
   ```bash
   pip install -e .
   ```

*(Note: If using Python 3.7 or an older pip version, ensure you have a minimal `setup.py` alongside `pyproject.toml`.)*

Installing in editable mode (`-e`) links the scripts to your Python environment's binary folder so you can run `rhbz-get-bug`, `rhbz-gdb-bugs`, and `rhbz-view-bug` from any directory in your terminal.

---

## Project Structure

```text
rhbz-tools/
├── pyproject.toml
├── setup.py
├── .gitignore
├── README.md
└── src/
    └── rhbz_tools/
        ├── __init__.py
        ├── client.py      # Core Bugzilla REST API client class
        ├── get_bug.py     # rhbz-get-bug CLI script
        ├── gdb_bugs.py    # rhbz-gdb-bugs CLI script
        └── view_bug.py    # rhbz-view-bug CLI script
```

---

## Usage Guide

### 1. rhbz-get-bug

Downloads the bug description and all binary/text attachments into a target directory.

```bash
rhbz-get-bug <BUG_ID> <OUTPUT_DIR>
```

**Safety Feature:** If `<OUTPUT_DIR>` exists and is not empty, the command stops immediately to avoid overwriting your local files.

**Example:**
```bash
rhbz-get-bug 2100000 ./bug_2100000_files
```

---

### 2. rhbz-gdb-bugs

Query open Fedora `gdb` component bugs from the CLI.

```bash
rhbz-gdb-bugs [OPTIONS]
```

**Options:**
* `-l, --limit N`: Limit output to the first N bugs.
* `-c, --count`: Print only the integer count of matching open bugs.
* `-w, --wide`: Disable summary truncation in the output table.

**Examples:**
```bash
# List all open gdb bugs
rhbz-gdb-bugs

# Display only the first 5 bugs without summary truncation
rhbz-gdb-bugs -l 5 -w

# Output only the number of open bugs
rhbz-gdb-bugs -c
```

---

### 3. rhbz-view-bug

Inspect metadata, attachment summaries, and readable comment threads in your terminal.

```bash
rhbz-view-bug <BUG_ID> [OPTIONS]
```

**Options:**
* `-a, --all-comments`: Include automated system comments (e.g. "Created attachment..."). By default, system noise is filtered out for cleaner reading.

**Example:**
```bash
rhbz-view-bug 2100000
```

---

## Python API Usage

The underlying HTTP REST requests are managed by the `BugzillaClient` class in `src/rhbz_tools/client.py`. You can import and use this client directly in other Python scripts:

```python
from rhbz_tools.client import BugzillaClient

client = BugzillaClient()

# Fetch metadata for a specific bug
bug = client.get_bug(2100000)
print(f"Summary: {bug['summary']}")

# Search open bugs
bugs = client.search_bugs(
    product="Fedora",
    component="gdb",
    status="__open__"
)
```
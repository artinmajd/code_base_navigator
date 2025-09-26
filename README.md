## Moorcheh Codebase Navigator (Demo)

A small Python package and demo to index a local codebase into Moorcheh.ai and run natural-language search over code.

### Quickstart

1) Create and activate virtual environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2) Install dependencies

```bash
pip install -r requirements.txt
```

3) Configure environment

Create a `.env` next to this README:

```
MOORCHEH_API_KEY=YOUR_KEY
NAMESPACE=mcnav-demo
CHUNK_LINES=120
OVERLAP_LINES=20
INCLUDE_EXTS=.py,.js,.ts,.tsx,.java,.go,.rs,.cpp,.c,.h,.hpp,.swift,.kt,.rb,.php,.cs,.scala,.sh,.yaml,.yml,.json,.toml,.ini,.env,.md
EXCLUDE_DIRS=.git,.hg,.svn,.idea,.vscode,node_modules,dist,build,coverage,venv,.venv,__pycache__,.mypy_cache,.pytest_cache,.DS_Store
MAX_FILE_SIZE_KB=512
```

4) Run the demo

```bash
# Make sure venv is activated
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Run the demo
python demo.py /path/to/repo --query "Where is the login logic?"
```

Or use the convenience script:
```bash
./activate.sh
python demo.py /path/to/repo --query "Where is the login logic?"
```

### Project structure

```
src/mcnav/
  __init__.py
  config.py           # Loads .env and exposes AppConfig
  chunker.py          # Walks repo, chunks by lines with overlap, adds metadata
  moorcheh_client.py  # Thin wrapper: ensure namespace, upload, search
  ingest.py           # Orchestrates chunking and uploading

demo.py               # End-to-end ingest + search demo
```

### Notes
- Chunks are created line-based for clarity and demo speed.
- Each document ID encodes `filepath:start-end` to keep results traceable.
- Default excludes common build and VCS directories.

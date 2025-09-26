import os
from dataclasses import dataclass
from typing import List

from dotenv import load_dotenv

# Load .env file from the project root (where demo.py is located)
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), '.env'))


@dataclass
class AppConfig:
    api_key: str
    namespace: str

    # Chunking strategy (by lines)
    chunk_lines: int = 120
    overlap_lines: int = 20

    # File discovery
    include_exts: List[str] = None
    exclude_dirs: List[str] = None
    max_file_size_kb: int = 512


def parse_list(env_value: str, default: List[str]) -> List[str]:
    if not env_value:
        return default
    items = [item.strip() for item in env_value.split(",")]
    return [item for item in items if item]


def load_config() -> AppConfig:
    api_key = os.getenv("MOORCHEH_API_KEY", "").strip()
    namespace = os.getenv("NAMESPACE", "mcnav-demo").strip()

    chunk_lines = int(os.getenv("CHUNK_LINES", "120"))
    overlap_lines = int(os.getenv("OVERLAP_LINES", "20"))
    include_exts = parse_list(
        os.getenv(
            "INCLUDE_EXTS",
            ".py,.js,.ts,.tsx,.java,.go,.rs,.cpp,.c,.h,.hpp,.swift,.kt,.rb,.php,.cs,.scala,.sh,.yaml,.yml,.json,.toml,.ini,.env,.md",
        ),
        default=[
            ".py",
            ".js",
            ".ts",
            ".tsx",
            ".java",
            ".go",
            ".rs",
            ".cpp",
            ".c",
            ".h",
            ".hpp",
            ".swift",
            ".kt",
            ".rb",
            ".php",
            ".cs",
            ".scala",
            ".sh",
            ".yaml",
            ".yml",
            ".json",
            ".toml",
            ".ini",
            ".env",
            ".md",
        ],
    )
    exclude_dirs = parse_list(
        os.getenv(
            "EXCLUDE_DIRS",
            ".git,.hg,.svn,.idea,.vscode,node_modules,dist,build,coverage,venv,.venv,__pycache__,.mypy_cache,.pytest_cache,.DS_Store",
        ),
        default=[
            ".git",
            ".hg",
            ".svn",
            ".idea",
            ".vscode",
            "node_modules",
            "dist",
            "build",
            "coverage",
            "venv",
            ".venv",
            "__pycache__",
            ".mypy_cache",
            ".pytest_cache",
            ".DS_Store",
        ],
    )
    max_file_size_kb = int(os.getenv("MAX_FILE_SIZE_KB", "512"))

    if not api_key:
        raise ValueError(
            "MOORCHEH_API_KEY is not set. Add it to your environment or .env file."
        )

    return AppConfig(
        api_key=api_key,
        namespace=namespace,
        chunk_lines=chunk_lines,
        overlap_lines=overlap_lines,
        include_exts=include_exts,
        exclude_dirs=exclude_dirs,
        max_file_size_kb=max_file_size_kb,
    )



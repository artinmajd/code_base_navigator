"""Moorcheh Codebase Navigator (mcnav).

Modules:
- config: load environment configuration
- chunker: chunk code files into searchable documents
- moorcheh_client: thin wrapper around Moorcheh SDK
- ingest: orchestrate chunking and upload

This package powers the demo script for indexing and searching code.
"""

__all__ = [
    "config",
    "chunker",
    "moorcheh_client",
    "ingest",
]



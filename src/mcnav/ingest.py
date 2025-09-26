from typing import List

from .config import AppConfig
from .chunker import CodeChunk, chunk_to_document_id, generate_code_chunks
from .moorcheh_client import MCNavMoorcheh


def chunk_repo(repo_path: str, config: AppConfig) -> List[CodeChunk]:
    chunks: List[CodeChunk] = []
    for chunk in generate_code_chunks(
        repo_path=repo_path,
        include_exts=config.include_exts or [".py"],
        exclude_dirs=config.exclude_dirs or [],
        max_file_size_kb=config.max_file_size_kb,
        chunk_lines=config.chunk_lines,
        overlap_lines=config.overlap_lines,
    ):
        chunks.append(chunk)
    return chunks


def to_documents(repo_path: str, chunks: List[CodeChunk]) -> List[dict]:
    documents: List[dict] = []
    for chunk in chunks:
        doc_id = chunk_to_document_id(repo_path, chunk)
        documents.append(
            {
                "id": doc_id,
                "text": chunk.text,
                "metadata": chunk.metadata,
            }
        )
    return documents


def ingest_repo(repo_path: str, config: AppConfig) -> int:
    chunks = chunk_repo(repo_path, config)
    documents = to_documents(repo_path, chunks)
    with MCNavMoorcheh(api_key=config.api_key, namespace=config.namespace) as mc:
        mc.ensure_namespace("text")
        mc.upload_documents(documents)
    return len(documents)



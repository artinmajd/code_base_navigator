import argparse
import os
import time

from src.mcnav.config import load_config
from src.mcnav.ingest import ingest_repo
from src.mcnav.moorcheh_client import MCNavMoorcheh


def main():
    parser = argparse.ArgumentParser(description="Moorcheh Codebase Navigator - Demo")
    parser.add_argument("repo", help="Path to the repository to index/search")
    parser.add_argument("--query", dest="query", default="Where is the login logic?", help="Search query")
    args = parser.parse_args()

    config = load_config()

    print(f"Indexing repo: {args.repo}")
    count = ingest_repo(args.repo, config)
    print(f"Uploaded {count} chunks to namespace '{config.namespace}'.")

    print("Waiting briefly for indexing...")
    time.sleep(2)

    with MCNavMoorcheh(api_key=config.api_key, namespace=config.namespace) as mc:
        res = mc.search(query=args.query, top_k=8)
        results = res.get("results", []) if isinstance(res, dict) else res
        print(f"Top {len(results)} results for: {args.query}")
        for i, item in enumerate(results, 1):
            # Access nested metadata structure
            meta = item.get("metadata", {}).get("metadata", {})
            text = item.get("text", "")
            filepath = meta.get("filepath", "?")
            filename = meta.get("filename", "?")
            start_line = meta.get("start_line", "?")
            end_line = meta.get("end_line", "?")
            language = meta.get("language", "?")
            
            # Enhanced metadata
            function_name = meta.get("function_name", "")
            function_start = meta.get("function_start", 0)
            function_end = meta.get("function_end", 0)
            is_inside_function = meta.get("is_inside_function", False)
            code_type = meta.get("code_type", "general")
            
            print("-" * 80)
            print(f"RESULT #{i}")
            print(f"📁 File: {filepath}")
            print(f"📄 Filename: {filename}")
            print(f"📍 Lines: {start_line}-{end_line}")
            print(f"🔤 Language: {language}")
            
            # Enhanced function context display
            if function_name and is_inside_function:
                print(f"🏷️ Function: {function_name}()")
                print(f"🔧 Type: {code_type}")
                print(f"📏 Function Range: {function_start}-{function_end}")
            elif function_name:
                print(f"🏷️ Near Function: {function_name}()")
                print(f"🔧 Type: {code_type}")
            else:
                print(f"🔧 Type: {code_type}")
            
            print("-" * 40)
            print("CODE:")
            print(text)
            print()


if __name__ == "__main__":
    main()



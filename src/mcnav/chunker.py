import os
import re
from dataclasses import dataclass
from typing import Dict, Generator, Iterable, List, Tuple, Optional


@dataclass
class CodeChunk:
    text: str
    metadata: Dict[str, object]


def is_binary_file(file_path: str) -> bool:
    try:
        with open(file_path, "rb") as f:
            chunk = f.read(1024)
            if b"\0" in chunk:
                return True
        return False
    except Exception:
        return True


def iter_code_files(
    repo_path: str,
    include_exts: Iterable[str],
    exclude_dirs: Iterable[str],
    max_file_size_kb: int,
) -> Generator[Tuple[str, str], None, None]:
    include_exts_set = {ext.lower() for ext in include_exts}
    exclude_dirs_set = set(exclude_dirs)

    for root, dirs, files in os.walk(repo_path):
        dirs[:] = [d for d in dirs if d not in exclude_dirs_set]
        for name in files:
            file_path = os.path.join(root, name)
            _, ext = os.path.splitext(name)
            if ext.lower() not in include_exts_set:
                continue
            try:
                if os.path.getsize(file_path) > max_file_size_kb * 1024:
                    continue
            except Exception:
                continue
            if is_binary_file(file_path):
                continue
            try:
                with open(file_path, "r", encoding="utf-8", errors="replace") as f:
                    content = f.read()
                yield file_path, content
            except Exception:
                continue


def chunk_text_by_lines(content: str, chunk_lines: int, overlap_lines: int) -> List[Tuple[int, int, str]]:
    lines = content.splitlines(keepends=False)
    chunks: List[Tuple[int, int, str]] = []
    if chunk_lines <= 0:
        return [(1, len(lines), content)]

    start = 0
    total = len(lines)
    while start < total:
        end = min(start + chunk_lines, total)
        chunk_text = "\n".join(lines[start:end])
        chunks.append((start + 1, end, chunk_text))
        if end == total:
            break
        start = max(end - overlap_lines, start + 1)
    return chunks


def language_from_path(file_path: str) -> str:
    ext = os.path.splitext(file_path)[1].lstrip(".")
    return ext or "text"


@dataclass
class FunctionContext:
    name: str
    start_line: int
    end_line: int
    inside: bool
    code_type: str


def analyze_function_context(content: str, start_line: int, end_line: int, language: str) -> FunctionContext:
    """Analyze function context for a given line range"""
    lines = content.splitlines()
    
    if language == "py":
        return analyze_python_function_context(lines, start_line, end_line)
    elif language in ["js", "ts", "tsx"]:
        return analyze_javascript_function_context(lines, start_line, end_line)
    elif language == "java":
        return analyze_java_function_context(lines, start_line, end_line)
    else:
        # For other languages, return basic context
        return FunctionContext(name="", start_line=0, end_line=0, inside=False, code_type="general")


def analyze_python_function_context(lines: List[str], start_line: int, end_line: int) -> FunctionContext:
    """Analyze Python function/class context"""
    # Look for function or class definitions before the chunk
    function_name = ""
    function_start = 0
    function_end = 0
    inside = False
    code_type = "general"
    
    # Search backwards from start_line to find containing function/class
    for i in range(start_line - 1, -1, -1):
        line = lines[i].strip()
        
        # Check for function definition
        func_match = re.match(r'^def\s+(\w+)\s*\(', line)
        if func_match:
            function_name = func_match.group(1)
            function_start = i + 1
            code_type = "function"
            inside = True
            break
            
        # Check for class definition
        class_match = re.match(r'^class\s+(\w+)', line)
        if class_match:
            function_name = class_match.group(1)
            function_start = i + 1
            code_type = "class"
            inside = True
            break
    
    # If we found a function/class, try to find its end
    if function_name:
        # Look for the end of the function (next function/class or end of file)
        for i in range(function_start, len(lines)):
            line = lines[i].strip()
            if (i > function_start and 
                (re.match(r'^def\s+\w+\s*\(', line) or 
                 re.match(r'^class\s+\w+', line))):
                function_end = i
                break
        else:
            function_end = len(lines)
    
    return FunctionContext(
        name=function_name,
        start_line=function_start,
        end_line=function_end,
        inside=inside,
        code_type=code_type
    )


def analyze_javascript_function_context(lines: List[str], start_line: int, end_line: int) -> FunctionContext:
    """Analyze JavaScript/TypeScript function/class context"""
    function_name = ""
    function_start = 0
    function_end = 0
    inside = False
    code_type = "general"
    
    # Search backwards for function/class definitions
    for i in range(start_line - 1, -1, -1):
        line = lines[i].strip()
        
        # Check for function declaration
        func_match = re.match(r'^(?:export\s+)?(?:async\s+)?function\s+(\w+)', line)
        if func_match:
            function_name = func_match.group(1)
            function_start = i + 1
            code_type = "function"
            inside = True
            break
            
        # Check for arrow function or const function
        arrow_match = re.match(r'^(?:export\s+)?(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s+)?\(', line)
        if arrow_match:
            function_name = arrow_match.group(1)
            function_start = i + 1
            code_type = "function"
            inside = True
            break
            
        # Check for class definition
        class_match = re.match(r'^(?:export\s+)?class\s+(\w+)', line)
        if class_match:
            function_name = class_match.group(1)
            function_start = i + 1
            code_type = "class"
            inside = True
            break
    
    # Find function end
    if function_name:
        brace_count = 0
        in_function = False
        for i in range(function_start - 1, len(lines)):
            line = lines[i]
            if '{' in line:
                brace_count += line.count('{')
                in_function = True
            if '}' in line:
                brace_count -= line.count('}')
                if in_function and brace_count == 0:
                    function_end = i + 1
                    break
        else:
            function_end = len(lines)
    
    return FunctionContext(
        name=function_name,
        start_line=function_start,
        end_line=function_end,
        inside=inside,
        code_type=code_type
    )


def analyze_java_function_context(lines: List[str], start_line: int, end_line: int) -> FunctionContext:
    """Analyze Java method/class context"""
    function_name = ""
    function_start = 0
    function_end = 0
    inside = False
    code_type = "general"
    
    # Search backwards for method/class definitions
    for i in range(start_line - 1, -1, -1):
        line = lines[i].strip()
        
        # Check for method definition
        method_match = re.match(r'^(?:public|private|protected)?\s*(?:static\s+)?(?:[\w<>,\s]+\s+)?(\w+)\s*\(', line)
        if method_match and not line.startswith('class '):
            function_name = method_match.group(1)
            function_start = i + 1
            code_type = "method"
            inside = True
            break
            
        # Check for class definition
        class_match = re.match(r'^(?:public\s+)?class\s+(\w+)', line)
        if class_match:
            function_name = class_match.group(1)
            function_start = i + 1
            code_type = "class"
            inside = True
            break
    
    # Find method/class end
    if function_name:
        brace_count = 0
        in_function = False
        for i in range(function_start - 1, len(lines)):
            line = lines[i]
            if '{' in line:
                brace_count += line.count('{')
                in_function = True
            if '}' in line:
                brace_count -= line.count('}')
                if in_function and brace_count == 0:
                    function_end = i + 1
                    break
        else:
            function_end = len(lines)
    
    return FunctionContext(
        name=function_name,
        start_line=function_start,
        end_line=function_end,
        inside=inside,
        code_type=code_type
    )


def generate_code_chunks(
    repo_path: str,
    include_exts: Iterable[str],
    exclude_dirs: Iterable[str],
    max_file_size_kb: int,
    chunk_lines: int,
    overlap_lines: int,
) -> Generator[CodeChunk, None, None]:
    repo_path_abs = os.path.abspath(repo_path)
    for file_path, content in iter_code_files(
        repo_path_abs, include_exts, exclude_dirs, max_file_size_kb
    ):
        rel_path = os.path.relpath(file_path, repo_path_abs)
        language = language_from_path(file_path)
        
        for start_line, end_line, text in chunk_text_by_lines(
            content, chunk_lines, overlap_lines
        ):
            # Analyze function context for this chunk
            function_context = analyze_function_context(content, start_line, end_line, language)
            
            metadata = {
                "filename": os.path.basename(file_path),
                "filepath": rel_path,
                "language": language,
                "start_line": start_line,
                "end_line": end_line,
                # Enhanced metadata with function context
                "function_name": function_context.name,
                "function_start": function_context.start_line,
                "function_end": function_context.end_line,
                "is_inside_function": function_context.inside,
                "code_type": function_context.code_type,
            }
            yield CodeChunk(text=text, metadata=metadata)


def chunk_to_document_id(repo_root: str, chunk: CodeChunk) -> str:
    filepath = str(chunk.metadata.get("filepath", "unknown"))
    start_line = chunk.metadata.get("start_line", 1)
    end_line = chunk.metadata.get("end_line", 1)
    raw_id = f"{filepath}:{start_line}-{end_line}"
    safe_id = raw_id.replace("/", "_").replace("\\", "_")
    return safe_id



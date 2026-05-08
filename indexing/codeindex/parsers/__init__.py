from pathlib import Path

from indexing.codeindex.parsers.python_parser import extract as _py
from indexing.codeindex.parsers.typescript_parser import extract as _ts
from indexing.codeindex.parsers.csharp_parser import extract as _cs
from indexing.codeindex.parsers.go_parser import extract as _go
from indexing.codeindex.parsers.sql_parser import extract as _sql
from indexing.codeindex.parsers.cpp_parser import extract as _cpp
from indexing.codeindex.parsers.html_parser import extract as _html
from indexing.codeindex.parsers.yaml_parser import extract as _yaml

_DISPATCH: dict[str, callable] = {
    ".py":   _py,
    ".ts":   _ts,  ".tsx": _ts,
    ".js":   _ts,  ".jsx": _ts,  ".mjs": _ts,  ".cjs": _ts,
    ".cs":   _cs,
    ".go":   _go,
    ".sql":  _sql,
    ".cpp":  _cpp, ".cc": _cpp, ".cxx": _cpp,
    ".c":    _cpp,
    ".h":    _cpp, ".hpp": _cpp,
    ".html": _html, ".htm": _html,
    ".yaml": _yaml, ".yml": _yaml,
}

SUPPORTED_EXTENSIONS: frozenset[str] = frozenset(_DISPATCH)


def extract(file_path: str, project_id: str) -> tuple[list, list]:
    ext = Path(file_path).suffix.lower()
    parser = _DISPATCH.get(ext)
    if parser is None:
        return [], []
    return parser(file_path, project_id)

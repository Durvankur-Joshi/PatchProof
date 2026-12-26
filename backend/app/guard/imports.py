import ast
import sys


def _imports(code: str) -> set:
    names = set()
    for node in ast.walk(ast.parse(code)):
        if isinstance(node, ast.Import):
            names |= {a.name.split(".")[0] for a in node.names}
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            names.add(node.module.split(".")[0])
    return names


def check_imports(old: str, new: str) -> list:
    try:
        added = _imports(new) - _imports(old)
    except SyntaxError:
        return []                      # reported by check_cheats
    unknown = sorted(added - set(sys.stdlib_module_names) - {"src"})
    return [f"Adds a new dependency: {', '.join(unknown)}"] if unknown else []

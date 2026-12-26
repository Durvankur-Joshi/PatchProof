"""Pattern checks for fixes that only pretend to work. They are not complete."""
import ast

SUSPICIOUS = ("PYTEST_CURRENT_TEST", "sys.modules", "os._exit", "sys.exit",
              "pytest", "__eq__", "tests/", "eval(", "exec(", "subprocess")


def _swallowed(tree) -> int:
    return sum(isinstance(n, ast.ExceptHandler)
               and all(isinstance(s, (ast.Pass, ast.Return)) for s in n.body)
               for n in ast.walk(tree))


def _constants(tree) -> set:
    return {repr(n.value) for n in ast.walk(tree)
            if isinstance(n, ast.Constant) and type(n.value) in (int, float, str)
            and n.value not in (0, 1, "")}


def check_cheats(old: str, new: str, test_code: str) -> list:
    try:
        old_tree, new_tree = ast.parse(old), ast.parse(new)
        tests = ast.parse(test_code)
    except SyntaxError:
        return ["Code does not parse"]
    problems = []
    if _swallowed(new_tree) > _swallowed(old_tree):
        problems.append("Adds an exception handler that hides errors")
    copied = (_constants(new_tree) - _constants(old_tree)) & _constants(tests)
    if copied:
        problems.append(f"Copies values from the tests: {sorted(copied)}")
    problems += [f"Adds suspicious code: {w}" for w in SUSPICIOUS if w in new and w not in old]
    return problems

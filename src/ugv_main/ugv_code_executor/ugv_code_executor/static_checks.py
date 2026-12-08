import ast
import sys

# 🚨 List of disallowed modules/functions
DISALLOWED_IMPORTS = ['os', 'sys', 'subprocess']

def is_safe_python_code(code_str):
    try:
        tree = ast.parse(code_str)
    except SyntaxError as e:
        print(f"Syntax error: {e}")
        return False

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for name in node.names:
                if name.name in DISALLOWED_IMPORTS:
                    print(f"Disallowed import: {name.name}")
                    return False
        elif isinstance(node, ast.ImportFrom):
            if node.module in DISALLOWED_IMPORTS:
                print(f"Disallowed import from: {node.module}")
                return False
    return True

# ✅ Example usage: python static_checks.py path/to/generated_code.py
if __name__ == "__main__":
    path = sys.argv[1]
    with open(path, 'r') as f:
        code = f.read()
    result = is_safe_python_code(code)
    print("SAFE" if result else "UNSAFE")
    sys.exit(0 if result else 1)

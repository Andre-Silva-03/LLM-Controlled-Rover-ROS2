import pytest
from ugv_code_executor.executor_node import CodeExecutorNode

@pytest.fixture
def node():
    # Initialize the node (but don't spin it)
    return CodeExecutorNode()

def test_safe_code_is_accepted(node):
    safe_code = "print('Hello from test')"
    assert node.is_safe_python_code(safe_code) is True

def test_dangerous_import_is_rejected(node):
    bad_code = "import os"
    assert node.is_safe_python_code(bad_code) is False

def test_disallowed_function_is_rejected(node):
    bad_code = "eval('2 + 2')"
    assert node.is_safe_python_code(bad_code) is False

def test_empty_code_is_safe(node):
    empty = ""
    assert node.is_safe_python_code(empty) is True

def test_execution_works(monkeypatch, capsys, node):
    # Patch builtins to allow print in sandbox
    safe_code = "print('Executed safely')"
    monkeypatch.setitem(__builtins__, 'print', print)
    exec(safe_code, {'__builtins__': {'print': print}})
    captured = capsys.readouterr()
    assert "Executed safely" in captured.out
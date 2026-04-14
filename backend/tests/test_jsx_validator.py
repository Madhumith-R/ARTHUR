"""Unit tests for JSX export compliance validator."""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.exporters.lms_exporter import JSXValidator


def test_jsx_validator_accepts_inline_jsx():
    content = '<div className="ok"><p>Hello</p></div>'
    result = JSXValidator.validate_jsx(content)
    assert result["valid"] is True
    assert result["total_errors"] == 0


def test_jsx_validator_rejects_variable_declarations():
    content = 'const x = 42;\n<div className="ok">{x}</div>'
    result = JSXValidator.validate_jsx(content)
    assert result["valid"] is False
    assert result["total_errors"] >= 1

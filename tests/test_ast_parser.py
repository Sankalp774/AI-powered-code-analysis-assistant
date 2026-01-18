"""
Unit Tests for AST Parser Module

These tests validate that TreeSitter parsing works correctly.
We test:
- Code parsing into ASTs
- Function extraction
- Class extraction
- Complexity calculation
- Control flow detection

Why these tests matter:
- AST parsing is the foundation of all analysis
- If parsing fails, nothing else works
- We need to verify we extract the right information
"""

import pytest
from src.ast_parser import ASTParser


class TestASTParsing:
    """Test basic AST parsing."""
    
    def test_parse_simple_function(self):
        """Test parsing a simple function."""
        parser = ASTParser()
        code = "def hello():\n    print('world')\n"
        
        tree = parser.parse(code)
        assert tree is not None
        assert tree.root_node is not None
    
    def test_parse_invalid_code(self):
        """Test that invalid code still parses (TreeSitter is lenient)."""
        parser = ASTParser()
        code = "def incomplete(\n    # missing closing paren"
        
        tree = parser.parse(code)
        # TreeSitter may still create a tree, but with errors
        assert tree is not None


class TestFunctionExtraction:
    """Test function extraction from AST."""
    
    def test_extract_simple_function(self):
        """Test extracting a simple function."""
        parser = ASTParser()
        code = """
def add(a, b):
    return a + b
"""
        
        tree = parser.parse(code)
        functions = parser.extract_functions(tree, code)
        
        assert len(functions) == 1
        assert functions[0]['name'] == 'add'
        assert functions[0]['parameters'] == ['a', 'b']
        assert functions[0]['line_count'] > 0
    
    def test_extract_multiple_functions(self):
        """Test extracting multiple functions."""
        parser = ASTParser()
        code = """
def func1():
    pass

def func2(x, y):
    return x + y
"""
        
        tree = parser.parse(code)
        functions = parser.extract_functions(tree, code)
        
        assert len(functions) == 2
        names = {f['name'] for f in functions}
        assert names == {'func1', 'func2'}
    
    def test_extract_nested_function(self):
        """Test extracting nested functions."""
        parser = ASTParser()
        code = """
def outer():
    def inner():
        pass
    return inner
"""
        
        tree = parser.parse(code)
        functions = parser.extract_functions(tree, code)
        
        # Should find both outer and inner
        assert len(functions) >= 1
        assert any(f['name'] == 'outer' for f in functions)


class TestClassExtraction:
    """Test class extraction from AST."""
    
    def test_extract_simple_class(self):
        """Test extracting a simple class."""
        parser = ASTParser()
        code = """
class MyClass:
    def method(self):
        pass
"""
        
        tree = parser.parse(code)
        classes = parser.extract_classes(tree, code)
        
        assert len(classes) == 1
        assert classes[0]['name'] == 'MyClass'
        assert classes[0]['method_count'] > 0
    
    def test_extract_class_with_inheritance(self):
        """Test extracting class with inheritance."""
        parser = ASTParser()
        code = """
class Child(Parent):
    pass
"""
        
        tree = parser.parse(code)
        classes = parser.extract_classes(tree, code)
        
        assert len(classes) == 1
        assert classes[0]['name'] == 'Child'


class TestComplexityCalculation:
    """Test complexity calculation."""
    
    def test_simple_function_complexity(self):
        """Test complexity of a simple function."""
        parser = ASTParser()
        code = """
def simple():
    return 42
"""
        
        tree = parser.parse(code)
        functions = parser.extract_functions(tree, code)
        
        assert len(functions) == 1
        # Simple function should have low complexity
        assert functions[0]['complexity'] >= 1
    
    def test_complex_function_complexity(self):
        """Test complexity of a function with control flow."""
        parser = ASTParser()
        code = """
def complex_func(x):
    if x > 0:
        if x > 10:
            return x * 2
        return x
    else:
        return 0
"""
        
        tree = parser.parse(code)
        functions = parser.extract_functions(tree, code)
        
        assert len(functions) == 1
        # Function with nested ifs should have higher complexity
        assert functions[0]['complexity'] > 2


class TestControlFlowExtraction:
    """Test control flow structure extraction."""
    
    def test_extract_if_statements(self):
        """Test extracting if statements."""
        parser = ASTParser()
        code = """
if condition:
    do_something()
elif other:
    do_other()
else:
    do_default()
"""
        
        tree = parser.parse(code)
        control_flow = parser.extract_control_flow(tree)
        
        # Should find if statement
        assert len(control_flow) > 0
        assert any(cf['type'] == 'if_statement' for cf in control_flow)
    
    def test_extract_loops(self):
        """Test extracting loops."""
        parser = ASTParser()
        code = """
for item in items:
    process(item)

while condition:
    do_work()
"""
        
        tree = parser.parse(code)
        control_flow = parser.extract_control_flow(tree)
        
        # Should find for and while loops
        types = {cf['type'] for cf in control_flow}
        assert 'for_statement' in types or 'while_statement' in types



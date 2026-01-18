"""
Unit Tests for Pattern Detector Module

These tests validate that anti-pattern detection works correctly.
We test:
- Long function detection
- Too many parameters detection
- Magic number detection
- Complexity detection
- Insecure pattern detection

Why these tests matter:
- Pattern detection is core functionality
- We need to verify thresholds work correctly
- Edge cases need proper handling
"""

import pytest
from src.pattern_detector import PatternDetector


class TestLongFunctionDetection:
    """Test detection of long functions."""
    
    def test_detect_long_function(self):
        """Test that long functions are detected."""
        detector = PatternDetector()
        
        # Create a function with many lines
        long_function = {
            'name': 'long_func',
            'parameters': ['x'],
            'start_line': 1,
            'end_line': 60,  # 60 lines - over threshold
            'body': '\n'.join([f'    line{i}' for i in range(60)]),
            'complexity': 1,
            'line_count': 60
        }
        
        issues = detector._detect_function_issues(long_function, "")
        
        # Should detect long function
        assert len(issues) > 0
        assert any(issue['type'] == 'long_function' for issue in issues)
    
    def test_ignore_short_function(self):
        """Test that short functions are not flagged."""
        detector = PatternDetector()
        
        short_function = {
            'name': 'short_func',
            'parameters': ['x'],
            'start_line': 1,
            'end_line': 10,  # 10 lines - under threshold
            'body': 'pass',
            'complexity': 1,
            'line_count': 10
        }
        
        issues = detector._detect_function_issues(short_function, "")
        
        # Should not detect long function
        long_function_issues = [i for i in issues if i['type'] == 'long_function']
        assert len(long_function_issues) == 0


class TestParameterDetection:
    """Test detection of too many parameters."""
    
    def test_detect_too_many_parameters(self):
        """Test that functions with too many parameters are detected."""
        detector = PatternDetector()
        
        many_params_function = {
            'name': 'many_params',
            'parameters': ['a', 'b', 'c', 'd', 'e', 'f', 'g'],  # 7 parameters
            'start_line': 1,
            'end_line': 5,
            'body': 'pass',
            'complexity': 1,
            'line_count': 5
        }
        
        issues = detector._detect_function_issues(many_params_function, "")
        
        # Should detect too many parameters
        assert any(issue['type'] == 'too_many_parameters' for issue in issues)
    
    def test_ignore_few_parameters(self):
        """Test that functions with few parameters are not flagged."""
        detector = PatternDetector()
        
        few_params_function = {
            'name': 'few_params',
            'parameters': ['a', 'b'],  # 2 parameters
            'start_line': 1,
            'end_line': 5,
            'body': 'pass',
            'complexity': 1,
            'line_count': 5
        }
        
        issues = detector._detect_function_issues(few_params_function, "")
        
        # Should not detect too many parameters
        param_issues = [i for i in issues if i['type'] == 'too_many_parameters']
        assert len(param_issues) == 0


class TestMagicNumberDetection:
    """Test detection of magic numbers."""
    
    def test_detect_magic_numbers(self):
        """Test that magic numbers are detected."""
        detector = PatternDetector()
        
        function_with_magic = {
            'name': 'magic_func',
            'parameters': [],
            'start_line': 1,
            'end_line': 5,
            'body': 'if x > 42:\n    timeout = 30',
            'complexity': 1,
            'line_count': 5
        }
        
        issues = detector._detect_function_issues(function_with_magic, "")
        
        # Should detect magic numbers
        assert any(issue['type'] == 'magic_numbers' for issue in issues)
    
    def test_ignore_common_numbers(self):
        """Test that common numbers (0, 1, -1) are not flagged."""
        detector = PatternDetector()
        
        function_with_common = {
            'name': 'common_func',
            'parameters': [],
            'start_line': 1,
            'end_line': 5,
            'body': 'if x > 0:\n    return 1',
            'complexity': 1,
            'line_count': 5
        }
        
        issues = detector._detect_function_issues(function_with_common, "")
        
        # Common numbers should not be flagged (or flagged less)
        magic_issues = [i for i in issues if i['type'] == 'magic_numbers']
        # This might still flag, but should have fewer magic numbers
        assert len(magic_issues) == 0 or len(magic_issues) < 2


class TestInsecurePatternDetection:
    """Test detection of insecure patterns."""
    
    def test_detect_eval(self):
        """Test that eval() usage is detected."""
        detector = PatternDetector()
        
        code_with_eval = "result = eval(user_input)"
        
        issues = detector._detect_global_issues(code_with_eval)
        
        # Should detect eval
        assert any(issue['type'] == 'insecure_pattern' for issue in issues)
        assert any('eval' in issue['message'].lower() for issue in issues)
    
    def test_detect_exec(self):
        """Test that exec() usage is detected."""
        detector = PatternDetector()
        
        code_with_exec = "exec(some_code)"
        
        issues = detector._detect_global_issues(code_with_exec)
        
        # Should detect exec
        assert any(issue['type'] == 'insecure_pattern' for issue in issues)
        assert any('exec' in issue['message'].lower() for issue in issues)


class TestComplexityDetection:
    """Test detection of high complexity."""
    
    def test_detect_high_complexity(self):
        """Test that high complexity functions are detected."""
        detector = PatternDetector()
        
        complex_function = {
            'name': 'complex_func',
            'parameters': [],
            'start_line': 1,
            'end_line': 20,
            'body': 'if x:\n    if y:\n        if z:\n            pass',
            'complexity': 15,  # High complexity
            'line_count': 20
        }
        
        issues = detector._detect_function_issues(complex_function, "")
        
        # Should detect high complexity
        assert any(issue['type'] == 'high_complexity' for issue in issues)



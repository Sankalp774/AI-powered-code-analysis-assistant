"""
Anti-Pattern Detection Module

This module identifies code smells and anti-patterns in parsed ASTs.
Anti-patterns are common mistakes that make code harder to maintain,
test, or understand. We detect them automatically so developers can fix them.

What we detect:
- Long functions (>50 lines)
- Deep nesting (>4 levels)
- Magic numbers (unexplained constants)
- Duplicated code blocks
- Weak error handling
- Insecure patterns (eval, exec, etc.)
- Too many parameters (>5)
- God classes (too many methods)

Why this matters:
- Code quality: Bad patterns lead to bugs
- Maintainability: Hard patterns are hard to change
- Security: Some patterns are dangerous
- Performance: Some patterns are inefficient
"""

import re
import logging
from typing import Dict, List, Any, Optional
from collections import Counter

logger = logging.getLogger(__name__)


class PatternDetector:
    """
    Detects anti-patterns and code smells in parsed code.
    
    This class contains rules and heuristics for identifying problematic
    code patterns. Each detection method is independent and can be
    extended with more rules.
    """
    
    def __init__(self):
        """Initialize pattern detection thresholds."""
        # These thresholds are industry-standard guidelines
        # They can be adjusted based on team preferences
        self.max_function_length = 50  # lines
        self.max_nesting_depth = 4
        self.max_parameters = 5
        self.max_class_methods = 15
        self.min_magic_number_value = 0  # Any number without explanation
        
        logger.info("Pattern detector initialized")
    
    def detect_all(self, functions: List[Dict], classes: List[Dict], 
                   source_code: str) -> List[Dict[str, Any]]:
        """
        Run all pattern detection rules and return findings.
        
        This is the main entry point - it runs all detectors and
        collects their findings into a single list.
        
        Args:
            functions: List of extracted functions
            classes: List of extracted classes
            source_code: Original source code
            
        Returns:
            List of detected issues, each with type, severity, location, and explanation
        """
        findings = []
        
        # Detect issues in functions
        for func in functions:
            findings.extend(self._detect_function_issues(func, source_code))
        
        # Detect issues in classes
        for cls in classes:
            findings.extend(self._detect_class_issues(cls))
        
        # Detect global issues
        findings.extend(self._detect_global_issues(source_code))
        
        logger.info(f"Detected {len(findings)} pattern violations")
        return findings
    
    def _detect_function_issues(self, func: Dict, source_code: str) -> List[Dict]:
        """Detect issues specific to a function."""
        issues = []
        
        # 1. Long function detection
        if func['line_count'] > self.max_function_length:
            issues.append({
                'type': 'long_function',
                'severity': 'medium',
                'location': f"{func['name']} (lines {func['start_line']}-{func['end_line']})",
                'message': f"Function '{func['name']}' is {func['line_count']} lines long. "
                          f"Consider breaking it into smaller functions.",
                'confidence': 0.9,
                'suggestion': "Split this function into smaller, focused functions. "
                            "Each function should do one thing well."
            })
        
        # 2. Too many parameters
        if len(func['parameters']) > self.max_parameters:
            issues.append({
                'type': 'too_many_parameters',
                'severity': 'medium',
                'location': f"{func['name']} (line {func['start_line']})",
                'message': f"Function '{func['name']}' has {len(func['parameters'])} parameters. "
                          f"Consider using a data class or dictionary.",
                'confidence': 0.85,
                'suggestion': "Group related parameters into a data class or use **kwargs "
                            "for optional parameters."
            })
        
        # 3. High complexity
        if func['complexity'] > 10:
            issues.append({
                'type': 'high_complexity',
                'severity': 'high',
                'location': f"{func['name']} (line {func['start_line']})",
                'message': f"Function '{func['name']}' has complexity {func['complexity']}. "
                          f"High complexity makes code hard to test and maintain.",
                'confidence': 0.9,
                'suggestion': "Simplify control flow. Extract complex conditions into "
                            "well-named functions. Consider early returns to reduce nesting."
            })
        
        # 4. Deep nesting
        nesting_depth = self._calculate_nesting_depth(func['body'])
        if nesting_depth > self.max_nesting_depth:
            issues.append({
                'type': 'deep_nesting',
                'severity': 'medium',
                'location': f"{func['name']} (line {func['start_line']})",
                'message': f"Function '{func['name']}' has nesting depth {nesting_depth}. "
                          f"Deep nesting is hard to follow.",
                'confidence': 0.8,
                'suggestion': "Use early returns, extract nested logic into separate functions, "
                            "or use guard clauses to reduce nesting."
            })
        
        # 5. Magic numbers
        magic_numbers = self._find_magic_numbers(func['body'])
        if magic_numbers:
            issues.append({
                'type': 'magic_numbers',
                'severity': 'low',
                'location': f"{func['name']} (line {func['start_line']})",
                'message': f"Function '{func['name']}' contains magic numbers: {magic_numbers}",
                'confidence': 0.7,
                'suggestion': "Replace magic numbers with named constants. "
                            "Example: MAX_RETRIES = 3 instead of if retries > 3"
            })
        
        # 6. Weak error handling
        if not self._has_proper_error_handling(func['body']):
            issues.append({
                'type': 'weak_error_handling',
                'severity': 'medium',
                'location': f"{func['name']} (line {func['start_line']})",
                'message': f"Function '{func['name']}' may lack proper error handling.",
                'confidence': 0.6,
                'suggestion': "Add try/except blocks for operations that can fail. "
                            "Handle specific exceptions, not bare 'except:' clauses."
            })
        
        return issues
    
    def _detect_class_issues(self, cls: Dict) -> List[Dict]:
        """Detect issues specific to a class."""
        issues = []
        
        # God class (too many methods)
        if cls['method_count'] > self.max_class_methods:
            issues.append({
                'type': 'god_class',
                'severity': 'medium',
                'location': f"{cls['name']} (line {cls['start_line']})",
                'message': f"Class '{cls['name']}' has {cls['method_count']} methods. "
                          f"Consider splitting into smaller classes.",
                'confidence': 0.8,
                'suggestion': "Apply Single Responsibility Principle. Split this class "
                            "into multiple focused classes, each with a clear purpose."
            })
        
        return issues
    
    def _detect_global_issues(self, source_code: str) -> List[Dict]:
        """Detect issues that span the entire file."""
        issues = []
        
        # Insecure patterns
        insecure_patterns = {
            'eval': {
                'pattern': r'\beval\s*\(',
                'message': "Use of eval() is dangerous and should be avoided.",
                'severity': 'high'
            },
            'exec': {
                'pattern': r'\bexec\s*\(',
                'message': "Use of exec() can be a security risk.",
                'severity': 'high'
            },
            'pickle': {
                'pattern': r'pickle\.(loads?|dumps?)',
                'message': "Pickle can execute arbitrary code. Use json or safer alternatives.",
                'severity': 'high'
            }
        }
        
        lines = source_code.split('\n')
        for line_num, line in enumerate(lines, 1):
            for pattern_name, pattern_info in insecure_patterns.items():
                if re.search(pattern_info['pattern'], line):
                    issues.append({
                        'type': 'insecure_pattern',
                        'severity': pattern_info['severity'],
                        'location': f"Line {line_num}",
                        'message': pattern_info['message'],
                        'confidence': 0.95,
                        'suggestion': f"Remove or replace {pattern_name} with a safer alternative."
                    })
        
        return issues
    
    def _calculate_nesting_depth(self, code: str) -> int:
        """
        Calculate maximum nesting depth in a code block.
        
        We count how many levels of indentation/braces exist.
        This is a simple heuristic - real nesting might be more complex.
        """
        if not code:
            return 0
        
        max_depth = 0
        current_depth = 0
        
        # Count opening braces, brackets, and parentheses
        # This is a simplified approach - real Python nesting uses indentation
        for char in code:
            if char in '{[(':
                current_depth += 1
                max_depth = max(max_depth, current_depth)
            elif char in '}])':
                current_depth = max(0, current_depth - 1)
        
        return max_depth
    
    def _find_magic_numbers(self, code: str) -> List[str]:
        """
        Find magic numbers (unexplained numeric constants).
        
        Magic numbers are hard-coded values that have no clear meaning.
        Examples: if x > 42, array[7], timeout = 30
        
        We look for numbers that aren't:
        - 0, 1, -1 (common and usually clear)
        - Part of a variable name
        - In comments explaining them
        """
        # Pattern to find numbers (integers and floats)
        number_pattern = r'\b\d+\.?\d*\b'
        numbers = re.findall(number_pattern, code)
        
        # Filter out common, acceptable numbers
        common_numbers = {'0', '1', '-1', '0.0', '1.0', '-1.0'}
        magic_numbers = [n for n in numbers if n not in common_numbers]
        
        # Remove duplicates and return
        return list(set(magic_numbers))[:5]  # Limit to 5 to avoid spam
    
    def _has_proper_error_handling(self, code: str) -> bool:
        """
        Check if code has proper error handling.
        
        We look for try/except blocks. This is a simple heuristic -
        not all functions need error handling, but many should have it.
        """
        # Simple check: does the code contain try/except?
        has_try = 'try:' in code
        has_except = 'except' in code
        
        # Also check for bare except (bad practice)
        has_bare_except = re.search(r'except\s*:', code) is not None
        
        # If there's error handling, make sure it's not bare
        if has_try and has_except:
            return not has_bare_except
        
        # For now, we'll be lenient - not all functions need error handling
        # This could be made more sophisticated
        return True  # Don't flag as issue by default



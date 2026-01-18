"""
Refactoring Suggestion Engine

This module generates concrete refactoring suggestions based on detected issues.
It provides before/after code examples and explains why each change improves the code.

What it does:
- Takes detected issues and generates specific fixes
- Creates diff-style output showing before/after
- Provides explanations and reasoning
- Assigns confidence scores to suggestions

Why this matters:
- Developers need actionable advice, not just problems
- Seeing the fix helps understand the issue
- Diffs make it easy to apply changes
"""

import logging
import difflib
from typing import Dict, List, Any, Optional
import re

logger = logging.getLogger(__name__)


class RefactorEngine:
    """
    Generates refactoring suggestions with before/after code examples.
    
    This engine takes detected issues and creates concrete suggestions
    for how to fix them. It generates diffs and explanations.
    """
    
    def __init__(self):
        """Initialize the refactoring engine."""
        logger.info("Refactoring engine initialized")
    
    def generate_suggestions(self, issues: List[Dict], 
                            functions: List[Dict],
                            source_code: str) -> List[Dict[str, Any]]:
        """
        Generate refactoring suggestions for detected issues.
        
        Args:
            issues: List of detected code issues
            functions: List of function information
            source_code: Original source code
            
        Returns:
            List of refactoring suggestions with code examples
        """
        suggestions = []
        
        for issue in issues:
            suggestion = self._generate_suggestion_for_issue(
                issue, functions, source_code
            )
            if suggestion:
                suggestions.append(suggestion)
        
        logger.info(f"Generated {len(suggestions)} refactoring suggestions")
        return suggestions
    
    def _generate_suggestion_for_issue(self, issue: Dict, 
                                       functions: List[Dict],
                                       source_code: str) -> Optional[Dict]:
        """
        Generate a specific suggestion for a single issue.
        
        This routes to specific suggestion generators based on issue type.
        Each issue type has its own refactoring strategy.
        """
        issue_type = issue.get('type')
        
        # Route to specific suggestion generator
        if issue_type == 'long_function':
            return self._suggest_split_function(issue, functions, source_code)
        elif issue_type == 'too_many_parameters':
            return self._suggest_parameter_refactor(issue, functions, source_code)
        elif issue_type == 'high_complexity':
            return self._suggest_simplify_complexity(issue, functions, source_code)
        elif issue_type == 'deep_nesting':
            return self._suggest_reduce_nesting(issue, functions, source_code)
        elif issue_type == 'magic_numbers':
            return self._suggest_extract_constants(issue, functions, source_code)
        elif issue_type == 'code_duplication':
            return self._suggest_extract_common_code(issue, functions, source_code)
        elif issue_type == 'god_class':
            return self._suggest_split_class(issue, functions, source_code)
        else:
            # Generic suggestion for other issue types
            return self._create_generic_suggestion(issue)
    
    def _suggest_split_function(self, issue: Dict, functions: List[Dict],
                                source_code: str) -> Optional[Dict]:
        """
        Suggest splitting a long function into smaller ones.
        
        This is a simplified example - real implementation would analyze
        the function body to find logical split points.
        """
        # Find the function mentioned in the issue
        func_name = self._extract_function_name(issue.get('location', ''))
        func = self._find_function(func_name, functions)
        
        if not func:
            return None
        
        # Create a simple suggestion
        # In a real implementation, we'd analyze the function to find
        # logical boundaries for splitting
        original_code = func.get('body', '')
        
        # Example: suggest extracting a helper function
        # This is a template - real implementation would be smarter
        suggestion_code = self._create_split_function_example(original_code, func_name)
        
        return {
            'issue_type': issue['type'],
            'title': f"Split function '{func_name}' into smaller functions",
            'explanation': issue.get('suggestion', ''),
            'reasoning': "Long functions are hard to test, understand, and maintain. "
                        "Breaking them into smaller functions improves readability and "
                        "makes the code more modular.",
            'confidence': issue.get('confidence', 0.8),
            'location': issue.get('location', ''),
            'original_code': original_code[:500],  # Limit length for display
            'suggested_code': suggestion_code[:500],
            'diff': self._generate_diff(original_code, suggestion_code),
            'steps': [
                "1. Identify logical sections in the function",
                "2. Extract each section into a separate function",
                "3. Call the new functions from the original",
                "4. Test to ensure behavior is unchanged"
            ]
        }
    
    def _suggest_parameter_refactor(self, issue: Dict, functions: List[Dict],
                                   source_code: str) -> Optional[Dict]:
        """Suggest refactoring functions with too many parameters."""
        func_name = self._extract_function_name(issue.get('location', ''))
        func = self._find_function(func_name, functions)
        
        if not func:
            return None
        
        params = func.get('parameters', [])
        if len(params) <= 5:
            return None
        
        # Suggest using a dataclass or dictionary
        original_signature = f"def {func_name}({', '.join(params)}):"
        
        # Create example with dataclass
        dataclass_name = f"{func_name.title()}Params"
        suggested_signature = f"def {func_name}(params: {dataclass_name}):"
        
        dataclass_code = f"""
from dataclasses import dataclass

@dataclass
class {dataclass_name}:
    {chr(10).join(f'    {param}: type' for param in params[:3])}
    # ... other parameters
"""
        
        return {
            'issue_type': issue['type'],
            'title': f"Refactor '{func_name}' to use a parameter object",
            'explanation': issue.get('suggestion', ''),
            'reasoning': "Too many parameters make functions hard to call and maintain. "
                        "Grouping them into a data class improves clarity and makes it "
                        "easier to add new parameters later.",
            'confidence': issue.get('confidence', 0.85),
            'location': issue.get('location', ''),
            'original_code': original_signature,
            'suggested_code': dataclass_code + suggested_signature,
            'diff': self._generate_diff(original_signature, suggested_signature),
            'steps': [
                "1. Create a dataclass to hold the parameters",
                "2. Update function signature to accept the dataclass",
                "3. Update all call sites to use the new structure",
                "4. Test thoroughly"
            ]
        }
    
    def _suggest_simplify_complexity(self, issue: Dict, functions: List[Dict],
                                    source_code: str) -> Optional[Dict]:
        """Suggest simplifying complex control flow."""
        return {
            'issue_type': issue['type'],
            'title': "Simplify control flow",
            'explanation': issue.get('suggestion', ''),
            'reasoning': "High complexity makes code hard to understand and test. "
                        "Simplifying control flow improves maintainability.",
            'confidence': issue.get('confidence', 0.8),
            'location': issue.get('location', ''),
            'original_code': "# Complex nested conditionals...",
            'suggested_code': "# Extract conditions into well-named functions\n"
                            "# Use early returns to reduce nesting",
            'diff': None,
            'steps': [
                "1. Extract complex conditions into named functions",
                "2. Use early returns to reduce nesting",
                "3. Consider using guard clauses",
                "4. Add unit tests for each branch"
            ]
        }
    
    def _suggest_reduce_nesting(self, issue: Dict, functions: List[Dict],
                               source_code: str) -> Optional[Dict]:
        """Suggest reducing nesting depth."""
        return {
            'issue_type': issue['type'],
            'title': "Reduce nesting depth",
            'explanation': issue.get('suggestion', ''),
            'reasoning': "Deep nesting is hard to follow. Early returns and extracted "
                        "functions make code more linear and readable.",
            'confidence': issue.get('confidence', 0.8),
            'location': issue.get('location', ''),
            'original_code': "# Deeply nested if/for/while blocks...",
            'suggested_code': "# Use early returns\n"
                            "# Extract nested logic into functions",
            'diff': None,
            'steps': [
                "1. Identify the deepest nesting level",
                "2. Use early returns for error cases",
                "3. Extract nested blocks into separate functions",
                "4. Test to ensure logic is preserved"
            ]
        }
    
    def _suggest_extract_constants(self, issue: Dict, functions: List[Dict],
                                   source_code: str) -> Optional[Dict]:
        """Suggest extracting magic numbers as named constants."""
        return {
            'issue_type': issue['type'],
            'title': "Replace magic numbers with named constants",
            'explanation': issue.get('suggestion', ''),
            'reasoning': "Magic numbers have no clear meaning. Named constants make "
                        "code self-documenting and easier to maintain.",
            'confidence': issue.get('confidence', 0.7),
            'location': issue.get('location', ''),
            'original_code': "if retries > 3:\n    timeout = 30",
            'suggested_code': "MAX_RETRIES = 3\nTIMEOUT_SECONDS = 30\n\n"
                            "if retries > MAX_RETRIES:\n    timeout = TIMEOUT_SECONDS",
            'diff': self._generate_diff(
                "if retries > 3:\n    timeout = 30",
                "MAX_RETRIES = 3\nTIMEOUT_SECONDS = 30\n\n"
                "if retries > MAX_RETRIES:\n    timeout = TIMEOUT_SECONDS"
            ),
            'steps': [
                "1. Identify all magic numbers in the function",
                "2. Create named constants at module or class level",
                "3. Replace numbers with constant names",
                "4. Add comments explaining the values if needed"
            ]
        }
    
    def _suggest_extract_common_code(self, issue: Dict, functions: List[Dict],
                                    source_code: str) -> Optional[Dict]:
        """Suggest extracting duplicated code into a shared function."""
        return {
            'issue_type': issue['type'],
            'title': f"Extract common logic from '{issue.get('function1')}' and '{issue.get('function2')}'",
            'explanation': issue.get('suggestion', ''),
            'reasoning': f"These functions are {issue.get('similarity_score', 0):.1%} similar. "
                        "Extracting common logic reduces duplication and makes maintenance easier.",
            'confidence': issue.get('confidence', 0.9),
            'location': issue.get('location', ''),
            'original_code': "# Two similar functions with duplicated logic...",
            'suggested_code': "# Extract common logic into shared_function()\n"
                            "# Call it from both original functions",
            'diff': None,
            'steps': [
                "1. Identify the common logic between functions",
                "2. Extract it into a new shared function",
                "3. Update both functions to call the shared function",
                "4. Test to ensure behavior is unchanged"
            ]
        }
    
    def _suggest_split_class(self, issue: Dict, functions: List[Dict],
                            source_code: str) -> Optional[Dict]:
        """Suggest splitting a god class into smaller classes."""
        return {
            'issue_type': issue['type'],
            'title': "Split class into smaller, focused classes",
            'explanation': issue.get('suggestion', ''),
            'reasoning': "Large classes violate the Single Responsibility Principle. "
                        "Splitting them makes code more maintainable and testable.",
            'confidence': issue.get('confidence', 0.8),
            'location': issue.get('location', ''),
            'original_code': "# One large class with many methods...",
            'suggested_code': "# Split into multiple classes, each with a clear purpose",
            'diff': None,
            'steps': [
                "1. Identify distinct responsibilities in the class",
                "2. Create separate classes for each responsibility",
                "3. Move methods to appropriate classes",
                "4. Update all references to use new classes"
            ]
        }
    
    def _create_generic_suggestion(self, issue: Dict) -> Dict:
        """Create a generic suggestion for issues without specific handlers."""
        return {
            'issue_type': issue.get('type', 'unknown'),
            'title': f"Fix {issue.get('type', 'issue')}",
            'explanation': issue.get('suggestion', 'No specific suggestion available'),
            'reasoning': issue.get('message', ''),
            'confidence': issue.get('confidence', 0.5),
            'location': issue.get('location', ''),
            'original_code': None,
            'suggested_code': None,
            'diff': None,
            'steps': ["Review the issue and apply appropriate fixes"]
        }
    
    def _create_split_function_example(self, original_code: str, func_name: str) -> str:
        """
        Create an example of splitting a function.
        
        This is a simplified template. A real implementation would analyze
        the function body to find logical split points.
        """
        return f"""
# Original: One long function
# Suggested: Split into smaller functions

def {func_name}_helper_part1():
    # Extract first logical section here
    pass

def {func_name}_helper_part2():
    # Extract second logical section here
    pass

def {func_name}():
    # Main function now orchestrates the helpers
    result1 = {func_name}_helper_part1()
    result2 = {func_name}_helper_part2()
    return combine_results(result1, result2)
"""
    
    def _generate_diff(self, original: str, suggested: str) -> Optional[str]:
        """
        Generate a unified diff showing before/after changes.
        
        Diffs make it easy to see exactly what changed.
        This uses Python's difflib for simple text comparison.
        """
        if not original or not suggested:
            return None
        
        original_lines = original.splitlines(keepends=True)
        suggested_lines = suggested.splitlines(keepends=True)
        
        diff = difflib.unified_diff(
            original_lines,
            suggested_lines,
            fromfile='original',
            tofile='suggested',
            lineterm=''
        )
        
        return ''.join(diff)
    
    def _extract_function_name(self, location: str) -> Optional[str]:
        """Extract function name from location string."""
        # Location format: "function_name (line X)" or "function_name (lines X-Y)"
        match = re.search(r'(\w+)\s*\(', location)
        return match.group(1) if match else None
    
    def _find_function(self, func_name: str, functions: List[Dict]) -> Optional[Dict]:
        """Find a function by name in the functions list."""
        for func in functions:
            if func.get('name') == func_name:
                return func
        return None



"""
TreeSitter AST Parser Module

This module uses TreeSitter to parse Python source code into Abstract Syntax Trees (ASTs).
An AST is like a map of your code - it shows the structure (functions, classes, loops)
without executing anything. Think of it as a blueprint of your code.

Why this approach:
- Uses tree-sitter-languages for maximum compatibility
- Single package, no conflicts
- Works reliably on Windows + Python 3.11
- Handles all language bindings internally

What we extract:
- Functions: Their names, parameters, line numbers, complexity
- Classes: Their methods, inheritance, structure
- Control flow: If statements, loops, try/except blocks
- Variables: Assignments, usages, scopes
"""

import logging
from typing import Dict, List, Optional, Any

# Try tree-sitter-languages first (preferred, single package)
# Fallback to direct tree-sitter API if needed
try:
    from tree_sitter_languages import get_parser
    TREE_SITTER_LANGUAGES_AVAILABLE = True
    TREE_SITTER_AVAILABLE = True
except ImportError:
    TREE_SITTER_LANGUAGES_AVAILABLE = False
    get_parser = None
    # Fallback to direct API
    try:
        from tree_sitter import Parser, Language
        from tree_sitter_python import language as python_language
        TREE_SITTER_AVAILABLE = True
    except ImportError:
        TREE_SITTER_AVAILABLE = False
        Parser = None
        Language = None
        python_language = None

logger = logging.getLogger(__name__)


class ASTParser:
    """
    Parses Python code into Abstract Syntax Trees using TreeSitter.
    
    This class wraps TreeSitter functionality to make it easy to extract
    code structures. It's the foundation for all our analysis.
    
    Uses tree-sitter-languages if available, otherwise falls back to direct API.
    """
    
    def __init__(self):
        """
        Initialize the TreeSitter parser for Python.
        
        Tries tree-sitter-languages first (preferred), then falls back
        to direct tree-sitter API if needed.
        """
        if not TREE_SITTER_AVAILABLE:
            raise ImportError(
                "TreeSitter not installed. Run: pip install tree-sitter-languages"
            )
        
        try:
            if TREE_SITTER_LANGUAGES_AVAILABLE:
                # Use tree-sitter-languages (preferred - single package)
                # get_parser returns a fully configured Parser instance
                self.parser = get_parser("python")
                logger.info("TreeSitter parser initialized for Python (via tree-sitter-languages)")
            else:
                # Fallback to direct API
                lang_capsule = python_language()
                python_lang = Language(lang_capsule)
                self.parser = Parser(python_lang)
                logger.info("TreeSitter parser initialized for Python (via direct API)")
        except Exception as e:
            logger.error(f"Failed to initialize TreeSitter parser: {e}")
            if TREE_SITTER_LANGUAGES_AVAILABLE:
                raise ImportError(
                    f"Could not initialize TreeSitter parser with tree-sitter-languages. "
                    f"Error: {e}. Try: pip install --upgrade tree-sitter-languages"
                ) from e
            else:
                raise ImportError(
                    f"Could not initialize TreeSitter parser. "
                    f"Make sure tree-sitter and tree-sitter-python are installed: "
                    f"pip install tree-sitter tree-sitter-python"
                ) from e
    
    def parse(self, source_code: str) -> Optional[Any]:
        """
        Parse source code into an AST.
        
        Args:
            source_code: Python source code as a string
            
        Returns:
            TreeSitter tree object, or None if parsing failed
            
        What happens here:
        1. TreeSitter reads the code string (as bytes)
        2. It breaks it down into tokens (keywords, identifiers, operators)
        3. It builds a tree structure showing how tokens relate
        4. Returns the tree without executing anything
        """
        try:
            # Parse the code - this is pure syntax analysis, no execution
            tree = self.parser.parse(bytes(source_code, 'utf8'))
            
            if tree.root_node.has_error:
                logger.warning("Parsing completed with errors (code may be invalid)")
            
            return tree
        except Exception as e:
            logger.error(f"Error parsing source code: {e}")
            return None
    
    def extract_functions(self, tree: Any, source_code: str) -> List[Dict[str, Any]]:
        """
        Extract all function definitions from the AST.
        
        This walks through the tree looking for 'function_definition' nodes.
        For each function, we extract useful information like name, parameters,
        line numbers, and body complexity.
        
        Args:
            tree: TreeSitter AST tree
            source_code: Original source code (needed to extract function bodies)
            
        Returns:
            List of dictionaries, each containing function information
        """
        functions = []
        
        def traverse(node):
            """
            Recursive function to walk through the AST tree.
            
            This is like exploring a maze - we visit each node and check
            if it's something we're interested in (like a function).
            """
            # Check if this node is a function definition
            if node.type == 'function_definition':
                func_info = self._extract_function_info(node, source_code)
                if func_info:
                    functions.append(func_info)
            
            # Recursively visit all children
            # This ensures we find functions nested inside classes, etc.
            for child in node.children:
                traverse(child)
        
        if tree and tree.root_node:
            traverse(tree.root_node)
        
        logger.info(f"Extracted {len(functions)} functions from AST")
        return functions
    
    def _extract_function_info(self, node: Any, source_code: str) -> Optional[Dict[str, Any]]:
        """
        Extract detailed information about a single function.
        
        This is where we dig into a function node and pull out:
        - Name (what the function is called)
        - Parameters (what it accepts)
        - Line numbers (where it starts/ends)
        - Body (the actual code inside)
        - Complexity (how many branches, loops, etc.)
        """
        try:
            # Function name is the first identifier child
            name_node = None
            for child in node.children:
                if child.type == 'identifier':
                    name_node = child
                    break
            
            if not name_node:
                return None
            
            function_name = source_code[name_node.start_byte:name_node.end_byte]
            
            # Extract parameters
            parameters = []
            parameters_node = None
            for child in node.children:
                if child.type == 'parameters':
                    parameters_node = child
                    break
            
            if parameters_node:
                # Extract each parameter name
                # Parameters can be: identifier, typed_parameter, etc.
                for param_child in parameters_node.children:
                    # Handle different parameter types
                    if param_child.type == 'identifier':
                        param_name = source_code[param_child.start_byte:param_child.end_byte]
                        parameters.append(param_name)
                    elif param_child.type == 'typed_parameter':
                        # For typed parameters like "x: int", extract just the name
                        for subchild in param_child.children:
                            if subchild.type == 'identifier':
                                param_name = source_code[subchild.start_byte:subchild.end_byte]
                                parameters.append(param_name)
                                break
            
            # Extract function body
            body_node = None
            for child in node.children:
                if child.type == 'block':
                    body_node = child
                    break
            
            body_text = ""
            if body_node:
                body_text = source_code[body_node.start_byte:body_node.end_byte]
            
            # Calculate complexity (simple metric: count control flow nodes)
            complexity = self._calculate_complexity(node)
            
            # Extract line numbers (TreeSitter uses byte positions, we convert)
            start_line = node.start_point[0] + 1  # 1-indexed for user-friendly output
            end_line = node.end_point[0] + 1
            
            return {
                'name': function_name,
                'parameters': parameters,
                'start_line': start_line,
                'end_line': end_line,
                'body': body_text,
                'complexity': complexity,
                'line_count': end_line - start_line + 1
            }
            
        except Exception as e:
            logger.error(f"Error extracting function info: {e}")
            return None
    
    def extract_classes(self, tree: Any, source_code: str) -> List[Dict[str, Any]]:
        """
        Extract all class definitions from the AST.
        
        Similar to extract_functions, but looks for 'class_definition' nodes.
        We extract class name, methods, inheritance, and structure.
        """
        classes = []
        
        def traverse(node):
            if node.type == 'class_definition':
                class_info = self._extract_class_info(node, source_code)
                if class_info:
                    classes.append(class_info)
            
            for child in node.children:
                traverse(child)
        
        if tree and tree.root_node:
            traverse(tree.root_node)
        
        logger.info(f"Extracted {len(classes)} classes from AST")
        return classes
    
    def _extract_class_info(self, node: Any, source_code: str) -> Optional[Dict[str, Any]]:
        """Extract detailed information about a single class."""
        try:
            # Class name
            name_node = None
            for child in node.children:
                if child.type == 'identifier':
                    name_node = child
                    break
            
            if not name_node:
                return None
            
            class_name = source_code[name_node.start_byte:name_node.end_byte]
            
            # Extract base classes (inheritance)
            base_classes = []
            for child in node.children:
                if child.type == 'argument_list':
                    # Parse inheritance list
                    for base_child in child.children:
                        if base_child.type == 'identifier':
                            base_name = source_code[base_child.start_byte:base_child.end_byte]
                            base_classes.append(base_name)
                        elif base_child.type == 'attribute':
                            # Handle qualified names like "mypackage.MyClass"
                            base_name = source_code[base_child.start_byte:base_child.end_byte]
                            base_classes.append(base_name)
            
            # Extract methods (functions inside the class)
            methods = []
            for child in node.children:
                if child.type == 'block':
                    # Look for function definitions in the class body
                    for method_node in child.children:
                        if method_node.type == 'function_definition':
                            method_info = self._extract_function_info(method_node, source_code)
                            if method_info:
                                methods.append(method_info)
            
            start_line = node.start_point[0] + 1
            end_line = node.end_point[0] + 1
            
            return {
                'name': class_name,
                'base_classes': base_classes,
                'methods': methods,
                'method_count': len(methods),
                'start_line': start_line,
                'end_line': end_line
            }
            
        except Exception as e:
            logger.error(f"Error extracting class info: {e}")
            return None
    
    def _calculate_complexity(self, node: Any) -> int:
        """
        Calculate cyclomatic complexity of a code block.
        
        Complexity measures how many paths through the code exist.
        Higher complexity = harder to test and understand.
        
        We count:
        - if/elif statements (+1 each)
        - loops (for/while) (+1 each)
        - try/except blocks (+1 each)
        - boolean operators (and/or) (+1 each)
        """
        complexity = 1  # Base complexity (at least one path)
        
        def count_complexity_nodes(n):
            nonlocal complexity
            # Count control flow structures
            if n.type in ['if_statement', 'elif_clause', 'for_statement', 
                         'while_statement', 'try_statement', 'except_clause']:
                complexity += 1
            elif n.type == 'boolean_operator':
                complexity += 1
            
            for child in n.children:
                count_complexity_nodes(child)
        
        count_complexity_nodes(node)
        return complexity
    
    def extract_control_flow(self, tree: Any) -> List[Dict[str, Any]]:
        """
        Extract control flow structures (if, loops, try/except).
        
        These are important for understanding code complexity and
        potential refactoring opportunities.
        """
        control_flow = []
        
        def traverse(node):
            if node.type in ['if_statement', 'for_statement', 'while_statement', 
                           'try_statement', 'with_statement']:
                control_flow.append({
                    'type': node.type,
                    'start_line': node.start_point[0] + 1,
                    'end_line': node.end_point[0] + 1
                })
            
            for child in node.children:
                traverse(child)
        
        if tree and tree.root_node:
            traverse(tree.root_node)
        
        return control_flow

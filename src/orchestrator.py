"""
LangChain Orchestration Pipeline

This module uses LangChain to orchestrate the entire code analysis pipeline.
LangChain helps us chain together different stages:
1. File loading
2. AST parsing
3. Pattern detection
4. Similarity analysis
5. Refactoring suggestions

Why LangChain:
- Clean separation of concerns
- Easy to add new stages
- Built-in error handling
- Can be extended with LLMs for explanations

The pipeline is designed to be:
- Modular: Each stage is independent
- Extensible: Easy to add new analysis stages
- Safe: Never executes user code
"""

import logging
from typing import Dict, List, Any, Optional
from pathlib import Path

# Import our modules
from src.file_loader import load_files_for_analysis
from src.ast_parser import ASTParser
from src.pattern_detector import PatternDetector
from src.embeddings import CodeEmbedder
from src.refactor_engine import RefactorEngine

# LangChain imports
try:
    from langchain.chains import SimpleSequentialChain
    from langchain.base_language import BaseLanguageModel
    LANGCHAIN_AVAILABLE = True
except ImportError:
    LANGCHAIN_AVAILABLE = False
    SimpleSequentialChain = None

logger = logging.getLogger(__name__)


class AnalysisOrchestrator:
    """
    Orchestrates the complete code analysis pipeline.
    
    This class coordinates all the analysis stages:
    - Loading files safely
    - Parsing into ASTs
    - Detecting patterns
    - Finding similarities
    - Generating suggestions
    
    It uses a simple sequential pipeline - each stage feeds into the next.
    """
    
    def __init__(self):
        """Initialize all analysis components."""
        logger.info("Initializing analysis orchestrator...")
        
        # Initialize components
        self.ast_parser = ASTParser()
        self.pattern_detector = PatternDetector()
        self.code_embedder = CodeEmbedder()
        self.refactor_engine = RefactorEngine()
        
        logger.info("Orchestrator initialized successfully")
    
    def analyze_file(self, file_path: Path) -> Dict[str, Any]:
        """
        Analyze a single file.
        
        This is the main entry point for file analysis.
        It runs the complete pipeline on one file.
        
        Args:
            file_path: Path to the Python file to analyze
            
        Returns:
            Dictionary with complete analysis results
        """
        logger.info(f"Starting analysis of {file_path}")
        
        # Stage 1: Load file safely
        loaded_files = load_files_for_analysis(file_path)
        if not loaded_files:
            return {
                'error': f"Could not load file: {file_path}",
                'file_path': str(file_path)
            }
        
        file_path_obj, source_code = loaded_files[0]
        
        # Stage 2: Parse into AST
        logger.info("Parsing code into AST...")
        tree = self.ast_parser.parse(source_code)
        if not tree:
            return {
                'error': "Failed to parse code",
                'file_path': str(file_path)
            }
        
        # Stage 3: Extract structures
        logger.info("Extracting code structures...")
        functions = self.ast_parser.extract_functions(tree, source_code)
        classes = self.ast_parser.extract_classes(tree, source_code)
        control_flow = self.ast_parser.extract_control_flow(tree)
        
        # Stage 4: Detect patterns
        logger.info("Detecting anti-patterns...")
        issues = self.pattern_detector.detect_all(functions, classes, source_code)
        
        # Stage 5: Find similar code
        logger.info("Analyzing code similarity...")
        similar_code = self.code_embedder.find_similar_code(functions)
        issues.extend(similar_code)
        
        # Stage 6: Generate refactoring suggestions
        logger.info("Generating refactoring suggestions...")
        suggestions = self.refactor_engine.generate_suggestions(
            issues, functions, source_code
        )
        
        # Compile results
        results = {
            'file_path': str(file_path),
            'summary': {
                'functions': len(functions),
                'classes': len(classes),
                'control_flow_structures': len(control_flow),
                'issues_found': len(issues),
                'suggestions_generated': len(suggestions)
            },
            'functions': functions,
            'classes': classes,
            'issues': issues,
            'suggestions': suggestions
        }
        
        logger.info(f"Analysis complete: {len(issues)} issues, {len(suggestions)} suggestions")
        return results
    
    def analyze_directory(self, directory: Path) -> Dict[str, Any]:
        """
        Analyze all Python files in a directory.
        
        This runs the analysis pipeline on every Python file
        in the directory and subdirectories.
        
        Args:
            directory: Path to directory to analyze
            
        Returns:
            Dictionary with aggregated results from all files
        """
        logger.info(f"Starting directory analysis: {directory}")
        
        # Load all files
        loaded_files = load_files_for_analysis(directory)
        if not loaded_files:
            return {
                'error': f"Could not load files from: {directory}",
                'directory': str(directory)
            }
        
        logger.info(f"Found {len(loaded_files)} files to analyze")
        
        # Analyze each file
        file_results = []
        total_issues = 0
        total_suggestions = 0
        
        for file_path, source_code in loaded_files:
            try:
                result = self.analyze_file(file_path)
                if 'error' not in result:
                    file_results.append(result)
                    total_issues += len(result.get('issues', []))
                    total_suggestions += len(result.get('suggestions', []))
            except Exception as e:
                logger.error(f"Error analyzing {file_path}: {e}")
                file_results.append({
                    'file_path': str(file_path),
                    'error': str(e)
                })
        
        # Aggregate results
        aggregated = {
            'directory': str(directory),
            'summary': {
                'files_analyzed': len(file_results),
                'total_issues': total_issues,
                'total_suggestions': total_suggestions
            },
            'files': file_results
        }
        
        logger.info(f"Directory analysis complete: {len(file_results)} files analyzed")
        return aggregated
    
    def analyze_github_repo(self, repo_data: Dict) -> Dict[str, Any]:
        """
        Analyze files from a GitHub repository.
        
        This takes file contents downloaded from GitHub and analyzes them.
        The files are never stored on disk - analyzed in memory only.
        
        Args:
            repo_data: Dictionary with repository info and file contents
                      (from GitHubAnalyzer.analyze_repository)
            
        Returns:
            Dictionary with analysis results
        """
        logger.info(f"Analyzing GitHub repository: {repo_data.get('repository', {}).get('full_name')}")
        
        file_results = []
        total_issues = 0
        total_suggestions = 0
        
        # Analyze each file
        for file_info in repo_data.get('files', []):
            file_path = file_info['path']
            source_code = file_info['content']
            
            try:
                # Parse
                tree = self.ast_parser.parse(source_code)
                if not tree:
                    continue
                
                # Extract
                functions = self.ast_parser.extract_functions(tree, source_code)
                classes = self.ast_parser.extract_classes(tree, source_code)
                
                # Detect patterns
                issues = self.pattern_detector.detect_all(functions, classes, source_code)
                
                # Find similarities
                similar_code = self.code_embedder.find_similar_code(functions)
                issues.extend(similar_code)
                
                # Generate suggestions
                suggestions = self.refactor_engine.generate_suggestions(
                    issues, functions, source_code
                )
                
                file_results.append({
                    'file_path': file_path,
                    'summary': {
                        'functions': len(functions),
                        'classes': len(classes),
                        'issues': len(issues),
                        'suggestions': len(suggestions)
                    },
                    'issues': issues,
                    'suggestions': suggestions
                })
                
                total_issues += len(issues)
                total_suggestions += len(suggestions)
                
            except Exception as e:
                logger.error(f"Error analyzing {file_path}: {e}")
        
        return {
            'repository': repo_data.get('repository', {}),
            'summary': {
                'files_analyzed': len(file_results),
                'total_issues': total_issues,
                'total_suggestions': total_suggestions
            },
            'files': file_results
        }
    
    def get_explanation(self, code_block: str, context: str = "") -> str:
        """
        Generate a plain-English explanation of a code block.
        
        This is a simple implementation. In a full version, this could
        use an LLM to generate more detailed explanations.
        
        Args:
            code_block: Code to explain
            context: Additional context about the code
            
        Returns:
            Plain-English explanation
        """
        # Parse the code
        tree = self.ast_parser.parse(code_block)
        if not tree:
            return "Could not parse code block."
        
        # Extract basic information
        functions = self.ast_parser.extract_functions(tree, code_block)
        classes = self.ast_parser.extract_classes(tree, code_block)
        
        explanation_parts = []
        
        if classes:
            explanation_parts.append(f"This code defines {len(classes)} class(es): "
                                   f"{', '.join(c['name'] for c in classes)}")
        
        if functions:
            explanation_parts.append(f"It contains {len(functions)} function(s): "
                                   f"{', '.join(f['name'] for f in functions)}")
        
        if not explanation_parts:
            explanation_parts.append("This code block contains Python statements.")
        
        if context:
            explanation_parts.append(f"Context: {context}")
        
        return " ".join(explanation_parts)



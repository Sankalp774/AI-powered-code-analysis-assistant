"""
CodeBERT Embeddings Module

This module uses CodeBERT to generate embeddings (vector representations) of code.
Embeddings are like fingerprints - similar code produces similar embeddings.
We use this to detect:
- Duplicated code blocks
- Similar functions that could be merged
- Code that follows similar patterns

Why CodeBERT:
- Pre-trained on code: Understands programming concepts
- Context-aware: Considers surrounding code
- Fast: Once loaded, generates embeddings quickly

How it works:
1. Code is tokenized (broken into meaningful pieces)
2. CodeBERT processes tokens and generates a vector
3. Similar vectors = similar code
4. We compare vectors to find duplicates
"""

import logging
from typing import List, Dict, Tuple, Optional
import numpy as np

# Try to import transformers, but handle gracefully if not available
try:
    from transformers import AutoTokenizer, AutoModel
    import torch
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    AutoTokenizer = None
    AutoModel = None
    torch = None

logger = logging.getLogger(__name__)


class CodeEmbedder:
    """
    Generates embeddings for code blocks using CodeBERT.
    
    Embeddings are numerical vectors that capture the semantic meaning
    of code. Similar code produces similar vectors, which we use to
    detect duplication and similarity.
    """
    
    def __init__(self):
        """
        Initialize CodeBERT model and tokenizer.
        
        CodeBERT is a pre-trained model that understands code semantics.
        We load it once and reuse it for all embeddings.
        """
        if not TRANSFORMERS_AVAILABLE:
            logger.warning("Transformers not available. Code similarity detection will be limited.")
            self.model = None
            self.tokenizer = None
            return
        
        try:
            # Load CodeBERT model
            # This is a pre-trained model from Microsoft Research
            # It understands both code and natural language
            model_name = "microsoft/codebert-base"
            
            logger.info("Loading CodeBERT model (this may take a minute on first run)...")
            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.model = AutoModel.from_pretrained(model_name)
            
            # Set to evaluation mode (we're not training)
            self.model.eval()
            
            # Use GPU if available, otherwise CPU
            self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
            self.model.to(self.device)
            
            logger.info(f"CodeBERT loaded successfully on {self.device}")
            
        except Exception as e:
            logger.error(f"Failed to load CodeBERT: {e}")
            logger.warning("Continuing without code similarity detection")
            self.model = None
            self.tokenizer = None
    
    def generate_embedding(self, code: str) -> Optional[np.ndarray]:
        """
        Generate an embedding vector for a code block.
        
        Args:
            code: Source code string
            
        Returns:
            NumPy array representing the code embedding, or None if failed
            
        How it works:
        1. Tokenize the code (break into tokens CodeBERT understands)
        2. Convert tokens to IDs (numbers the model can process)
        3. Pass through CodeBERT model
        4. Extract the embedding vector
        5. Normalize it (make it unit length for easier comparison)
        """
        if not self.model or not self.tokenizer:
            return None
        
        if not code or len(code.strip()) == 0:
            return None
        
        try:
            # Tokenize the code
            # This breaks the code into pieces CodeBERT understands
            # max_length=512 is CodeBERT's limit
            tokens = self.tokenizer(
                code,
                return_tensors="pt",
                truncation=True,
                max_length=512,
                padding=True
            )
            
            # Move tokens to the same device as the model (GPU or CPU)
            tokens = {k: v.to(self.device) for k, v in tokens.items()}
            
            # Generate embedding
            # We don't need gradients (we're not training)
            with torch.no_grad():
                outputs = self.model(**tokens)
                # Use the [CLS] token embedding (represents the whole sequence)
                embedding = outputs.last_hidden_state[:, 0, :].cpu().numpy()[0]
            
            # Normalize the embedding (unit vector)
            # This makes cosine similarity easier to compute
            norm = np.linalg.norm(embedding)
            if norm > 0:
                embedding = embedding / norm
            
            return embedding
            
        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            return None
    
    def find_similar_code(self, functions: List[Dict], 
                         similarity_threshold: float = 0.85) -> List[Dict]:
        """
        Find similar or duplicated code blocks.
        
        This compares all function embeddings and finds pairs that are
        very similar. High similarity suggests code duplication.
        
        Args:
            functions: List of function dictionaries with 'body' field
            similarity_threshold: Minimum cosine similarity to consider similar (0-1)
            
        Returns:
            List of similar code pairs with similarity scores
        """
        if not self.model:
            logger.warning("CodeBERT not available, skipping similarity detection")
            return []
        
        similar_pairs = []
        
        # Generate embeddings for all functions
        logger.info(f"Generating embeddings for {len(functions)} functions...")
        embeddings = []
        valid_functions = []
        
        for func in functions:
            embedding = self.generate_embedding(func.get('body', ''))
            if embedding is not None:
                embeddings.append(embedding)
                valid_functions.append(func)
        
        if len(embeddings) < 2:
            return []
        
        # Compare all pairs
        logger.info("Comparing function embeddings for similarity...")
        embeddings_array = np.array(embeddings)
        
        # Compute cosine similarity matrix
        # Cosine similarity measures angle between vectors
        # 1.0 = identical, 0.0 = completely different
        similarity_matrix = np.dot(embeddings_array, embeddings_array.T)
        
        # Find pairs above threshold (avoid comparing function to itself)
        for i in range(len(valid_functions)):
            for j in range(i + 1, len(valid_functions)):
                similarity = float(similarity_matrix[i, j])
                
                if similarity >= similarity_threshold:
                    func1 = valid_functions[i]
                    func2 = valid_functions[j]
                    
                    similar_pairs.append({
                        'type': 'code_duplication',
                        'severity': 'medium',
                        'location': f"{func1['name']} and {func2['name']}",
                        'message': f"Functions '{func1['name']}' and '{func2['name']}' "
                                 f"are {similarity:.1%} similar. Consider extracting common logic.",
                        'confidence': min(0.9, similarity),
                        'similarity_score': similarity,
                        'function1': func1['name'],
                        'function2': func2['name'],
                        'suggestion': "Extract the common logic into a shared function. "
                                    "This reduces duplication and makes maintenance easier."
                    })
        
        logger.info(f"Found {len(similar_pairs)} similar code pairs")
        return similar_pairs
    
    def cosine_similarity(self, embedding1: np.ndarray, 
                         embedding2: np.ndarray) -> float:
        """
        Calculate cosine similarity between two embeddings.
        
        Cosine similarity measures the angle between two vectors.
        - 1.0 = identical (same direction)
        - 0.0 = orthogonal (perpendicular)
        - -1.0 = opposite directions
        
        Since we normalize embeddings, this is just a dot product.
        """
        if embedding1 is None or embedding2 is None:
            return 0.0
        
        return float(np.dot(embedding1, embedding2))



"""
Chunking service - splits text into semantic chunks for embedding and retrieval
"""
from typing import List, Dict
import re


class ChunkingService:
    """
    Service for chunking text into fixed-size overlapping segments
    Designed to be modular so chunking strategy can be easily changed
    """
    
    # Default chunking parameters
    DEFAULT_CHUNK_SIZE = 200  # tokens
    DEFAULT_OVERLAP = 30      # tokens
    
    # Approximate token estimation: ~4 characters per token for English text
    CHARS_PER_TOKEN = 4
    
    @staticmethod
    def estimate_tokens(text: str) -> int:
        """
        Estimate the number of tokens in a text string
        Uses simple heuristic: ~4 characters per token
        
        Args:
            text: Input text
            
        Returns:
            Estimated token count
        """
        # Remove extra whitespace for more accurate estimation
        cleaned_text = ' '.join(text.split())
        return len(cleaned_text) // ChunkingService.CHARS_PER_TOKEN
    
    @staticmethod
    def chunk_text(
        text: str,
        chunk_size: int = DEFAULT_CHUNK_SIZE,
        overlap: int = DEFAULT_OVERLAP
    ) -> List[Dict[str, any]]:
        """
        Split text into fixed-size chunks with overlap
        
        Args:
            text: Text to chunk
            chunk_size: Target size in tokens for each chunk
            overlap: Number of tokens to overlap between chunks
            
        Returns:
            List of chunk dictionaries with metadata
        """
        if not text or not text.strip():
            return []
        
        # Convert token sizes to character sizes
        chunk_size_chars = chunk_size * ChunkingService.CHARS_PER_TOKEN
        overlap_chars = overlap * ChunkingService.CHARS_PER_TOKEN
        
        # Split text into sentences for better chunk boundaries
        sentences = ChunkingService._split_into_sentences(text)
        
        chunks = []
        current_chunk = []
        current_chunk_chars = 0
        chunk_index = 0
        
        for sentence in sentences:
            sentence_length = len(sentence)
            
            # If adding this sentence exceeds chunk size, save current chunk
            if current_chunk and current_chunk_chars + sentence_length > chunk_size_chars:
                # Save the current chunk
                chunk_text = ' '.join(current_chunk)
                chunks.append({
                    'chunk_index': chunk_index,
                    'text': chunk_text,
                    'char_count': len(chunk_text),
                    'estimated_tokens': ChunkingService.estimate_tokens(chunk_text)
                })
                chunk_index += 1
                
                # Create overlap by keeping last few sentences
                overlap_chunk = []
                overlap_chars = 0
                
                # Work backwards to build overlap
                for s in reversed(current_chunk):
                    if overlap_chars + len(s) <= overlap_chars:
                        overlap_chunk.insert(0, s)
                        overlap_chars += len(s) + 1  # +1 for space
                    else:
                        break
                
                # Start new chunk with overlap
                current_chunk = overlap_chunk
                current_chunk_chars = overlap_chars
            
            # Add sentence to current chunk
            current_chunk.append(sentence)
            current_chunk_chars += sentence_length + 1  # +1 for space
        
        # Don't forget the last chunk
        if current_chunk:
            chunk_text = ' '.join(current_chunk)
            chunks.append({
                'chunk_index': chunk_index,
                'text': chunk_text,
                'char_count': len(chunk_text),
                'estimated_tokens': ChunkingService.estimate_tokens(chunk_text)
            })
        
        return chunks
    
    @staticmethod
    def _split_into_sentences(text: str) -> List[str]:
        """
        Split text into sentences for better chunking boundaries
        
        Args:
            text: Input text
            
        Returns:
            List of sentences
        """
        # Simple sentence splitting on common terminators
        # This could be enhanced with a proper NLP library later
        
        # Replace common abbreviations temporarily to avoid false splits
        text = text.replace('Dr.', 'Dr<DOT>')
        text = text.replace('Mr.', 'Mr<DOT>')
        text = text.replace('Mrs.', 'Mrs<DOT>')
        text = text.replace('Ms.', 'Ms<DOT>')
        text = text.replace('Jr.', 'Jr<DOT>')
        text = text.replace('Sr.', 'Sr<DOT>')
        text = text.replace('vs.', 'vs<DOT>')
        text = text.replace('etc.', 'etc<DOT>')
        text = text.replace('e.g.', 'eg<DOT>')
        text = text.replace('i.e.', 'ie<DOT>')
        
        # Split on sentence terminators followed by space and capital letter
        sentences = re.split(r'(?<=[.!?])\s+(?=[A-Z])', text)
        
        # Also split on newlines (paragraph breaks)
        final_sentences = []
        for sentence in sentences:
            if '\n' in sentence:
                final_sentences.extend(sentence.split('\n'))
            else:
                final_sentences.append(sentence)
        
        # Restore abbreviations and clean up
        cleaned_sentences = []
        for sentence in final_sentences:
            sentence = sentence.replace('<DOT>', '.')
            sentence = sentence.strip()
            if sentence:  # Only include non-empty sentences
                cleaned_sentences.append(sentence)
        
        return cleaned_sentences
    
    @staticmethod
    def chunk_document(
        filename: str,
        text: str,
        chunk_size: int = DEFAULT_CHUNK_SIZE,
        overlap: int = DEFAULT_OVERLAP
    ) -> List[Dict[str, any]]:
        """
        Chunk a document and include document metadata
        
        Args:
            filename: Source document filename
            text: Extracted text from document
            chunk_size: Target chunk size in tokens
            overlap: Overlap size in tokens
            
        Returns:
            List of chunks with document metadata
        """
        chunks = ChunkingService.chunk_text(text, chunk_size, overlap)
        
        # Add document metadata to each chunk
        for chunk in chunks:
            chunk['source_document'] = filename
            chunk['total_chunks'] = len(chunks)
        
        return chunks
    
    @staticmethod
    def get_chunk_statistics(chunks: List[Dict[str, any]]) -> Dict[str, any]:
        """
        Calculate statistics about a set of chunks
        
        Args:
            chunks: List of chunk dictionaries
            
        Returns:
            Dictionary with statistics
        """
        if not chunks:
            return {
                'total_chunks': 0,
                'total_characters': 0,
                'total_estimated_tokens': 0,
                'avg_chunk_size_chars': 0,
                'avg_chunk_size_tokens': 0,
                'min_chunk_size_chars': 0,
                'max_chunk_size_chars': 0
            }
        
        char_counts = [chunk['char_count'] for chunk in chunks]
        token_counts = [chunk['estimated_tokens'] for chunk in chunks]
        
        return {
            'total_chunks': len(chunks),
            'total_characters': sum(char_counts),
            'total_estimated_tokens': sum(token_counts),
            'avg_chunk_size_chars': sum(char_counts) // len(chunks),
            'avg_chunk_size_tokens': sum(token_counts) // len(chunks),
            'min_chunk_size_chars': min(char_counts),
            'max_chunk_size_chars': max(char_counts),
            'min_chunk_size_tokens': min(token_counts),
            'max_chunk_size_tokens': max(token_counts)
        }

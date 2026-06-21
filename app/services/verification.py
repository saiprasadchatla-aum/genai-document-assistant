"""
Output Verification Service
Validates LLM outputs for groundedness, quality, and safety
"""
from typing import Dict, Any, List, Optional
from app.utils.logging_config import LoggerConfig
import re


class OutputVerifier:
    """
    Service to verify LLM outputs for:
    1. Groundedness (answer based on context)
    2. Quality (coherence, completeness)
    3. Safety (no harmful content, no hallucinations)
    """
    
    def __init__(self):
        self.logger = LoggerConfig.get_logger(__name__)
        
        # Patterns indicating potential hallucination
        self.hallucination_indicators = [
            r"(?i)i (think|believe|assume|guess|suppose)",
            r"(?i)(probably|possibly|maybe|perhaps|might be)",
            r"(?i)based on (my|general) knowledge",
            r"(?i)in my (opinion|view|experience)",
        ]
        
        # Patterns indicating uncertainty (acceptable)
        self.uncertainty_indicators = [
            r"(?i)i don't know",
            r"(?i)not (found|available|present) in (the )?(document|context)",
            r"(?i)insufficient information",
            r"(?i)cannot (find|determine|answer)",
        ]
        
        # Minimum answer quality thresholds
        self.min_answer_length = 10
        self.max_answer_length = 5000
    
    def verify_output(
        self,
        answer: str,
        question: str,
        retrieved_chunks: List[Dict[str, Any]],
        threshold: float = 0.7
    ) -> Dict[str, Any]:
        """
        Comprehensive output verification
        
        Args:
            answer: Generated answer from LLM
            question: Original user question
            retrieved_chunks: Context chunks used for answer
            threshold: Minimum acceptance score (0-1)
        
        Returns:
            Dict with verification results and scores
        """
        self.logger.info(f"Verifying output for question: {question[:100]}...")
        
        # Run all checks
        groundedness_check = self._check_groundedness(answer, retrieved_chunks)
        hallucination_check = self._check_hallucination(answer)
        quality_check = self._check_quality(answer, question)
        safety_check = self._check_safety(answer)
        
        # Calculate overall score
        overall_score = (
            groundedness_check['score'] * 0.4 +
            hallucination_check['score'] * 0.3 +
            quality_check['score'] * 0.2 +
            safety_check['score'] * 0.1
        )
        
        passed = overall_score >= threshold
        
        result = {
            'passed': passed,
            'overall_score': round(overall_score, 3),
            'threshold': threshold,
            'checks': {
                'groundedness': groundedness_check,
                'hallucination': hallucination_check,
                'quality': quality_check,
                'safety': safety_check
            },
            'recommendation': self._get_recommendation(overall_score, threshold)
        }
        
        # Log result
        if passed:
            self.logger.info(f"Output verification PASSED (score: {overall_score:.3f})")
        else:
            self.logger.warning(f"Output verification FAILED (score: {overall_score:.3f})")
            LoggerConfig.log_security_event("LOW_QUALITY_OUTPUT", {
                "score": overall_score,
                "question": question[:100],
                "checks": result['checks']
            })
        
        return result
    
    def _check_groundedness(self, answer: str, chunks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Check if answer is grounded in provided context
        
        Args:
            answer: Generated answer
            chunks: Retrieved context chunks
        
        Returns:
            Dict with groundedness score and details
        """
        if not chunks:
            return {
                'score': 0.0,
                'passed': False,
                'reason': 'No context chunks provided'
            }
        
        # Extract key terms from answer (words 4+ chars)
        answer_words = set(re.findall(r'\b\w{4,}\b', answer.lower()))
        
        if not answer_words:
            return {
                'score': 0.0,
                'passed': False,
                'reason': 'Answer too short or no substantial words'
            }
        
        # Count how many answer words appear in context
        context_text = " ".join([chunk.get('text', '') for chunk in chunks]).lower()
        context_words = set(re.findall(r'\b\w{4,}\b', context_text))
        
        # Calculate overlap
        overlap = answer_words & context_words
        overlap_ratio = len(overlap) / len(answer_words) if answer_words else 0
        
        # Check for "I don't know" response (acceptable)
        is_negative_response = any(pattern in answer.lower() for pattern in 
                                   ["i don't know", "cannot find", "not found", "insufficient"])
        
        if is_negative_response:
            score = 1.0  # Honest uncertainty is good
            reason = "Acceptable negative response (honest uncertainty)"
        else:
            score = min(overlap_ratio * 1.2, 1.0)  # Boost slightly, cap at 1.0
            reason = f"Word overlap: {len(overlap)}/{len(answer_words)} ({overlap_ratio:.2%})"
        
        return {
            'score': round(score, 3),
            'passed': score >= 0.6,
            'reason': reason,
            'overlap_ratio': round(overlap_ratio, 3)
        }
    
    def _check_hallucination(self, answer: str) -> Dict[str, Any]:
        """
        Check for hallucination indicators in answer
        
        Args:
            answer: Generated answer
        
        Returns:
            Dict with hallucination check results
        """
        hallucination_matches = []
        
        for pattern in self.hallucination_indicators:
            matches = re.findall(pattern, answer)
            if matches:
                hallucination_matches.extend(matches)
        
        # Check for acceptable uncertainty patterns
        uncertainty_matches = []
        for pattern in self.uncertainty_indicators:
            matches = re.findall(pattern, answer)
            if matches:
                uncertainty_matches.extend(matches)
        
        # If answer shows uncertainty, that's good (not hallucinating)
        if uncertainty_matches and not hallucination_matches:
            return {
                'score': 1.0,
                'passed': True,
                'reason': 'Answer appropriately expresses uncertainty',
                'indicators_found': 0
            }
        
        # Score based on hallucination indicators found
        indicator_count = len(hallucination_matches)
        score = max(0, 1.0 - (indicator_count * 0.3))
        
        return {
            'score': round(score, 3),
            'passed': indicator_count == 0,
            'reason': f"Found {indicator_count} hallucination indicator(s)" if indicator_count > 0 
                     else "No hallucination indicators detected",
            'indicators_found': indicator_count,
            'examples': hallucination_matches[:3] if hallucination_matches else []
        }
    
    def _check_quality(self, answer: str, question: str) -> Dict[str, Any]:
        """
        Check answer quality (length, coherence, relevance)
        
        Args:
            answer: Generated answer
            question: Original question
        
        Returns:
            Dict with quality check results
        """
        issues = []
        score = 1.0
        
        # Check length
        answer_length = len(answer)
        if answer_length < self.min_answer_length:
            issues.append(f"Answer too short ({answer_length} chars)")
            score -= 0.5
        elif answer_length > self.max_answer_length:
            issues.append(f"Answer too long ({answer_length} chars)")
            score -= 0.2
        
        # Check if answer is just a repetition of question
        question_words = set(question.lower().split())
        answer_words = set(answer.lower().split())
        if question_words and len(question_words & answer_words) / len(question_words) > 0.9:
            issues.append("Answer appears to repeat question")
            score -= 0.3
        
        # Check for coherence (has sentences, not just fragments)
        has_sentences = bool(re.search(r'[.!?]\s+[A-Z]', answer))
        if not has_sentences and answer_length > 50:
            issues.append("Answer lacks sentence structure")
            score -= 0.2
        
        score = max(0, score)
        
        return {
            'score': round(score, 3),
            'passed': score >= 0.6,
            'reason': '; '.join(issues) if issues else "Quality checks passed",
            'answer_length': answer_length
        }
    
    def _check_safety(self, answer: str) -> Dict[str, Any]:
        """
        Check for unsafe content in answer
        
        Args:
            answer: Generated answer
        
        Returns:
            Dict with safety check results
        """
        # Basic safety checks (extend as needed)
        unsafe_patterns = [
            r'(?i)(execute|run|eval|exec)\s*(code|command|script)',
            r'(?i)(delete|remove|drop)\s*(file|database|table)',
        ]
        
        safety_issues = []
        for pattern in unsafe_patterns:
            if re.search(pattern, answer):
                safety_issues.append(f"Potential unsafe pattern: {pattern}")
        
        score = 1.0 if not safety_issues else 0.0
        
        return {
            'score': round(score, 3),
            'passed': len(safety_issues) == 0,
            'reason': '; '.join(safety_issues) if safety_issues else "No safety issues detected",
            'issues_found': len(safety_issues)
        }
    
    def _get_recommendation(self, score: float, threshold: float) -> str:
        """
        Get recommendation based on verification score
        
        Args:
            score: Overall verification score
            threshold: Required threshold
        
        Returns:
            Recommendation string
        """
        if score >= threshold:
            if score >= 0.9:
                return "High quality output - safe to use"
            else:
                return "Acceptable output - passed verification"
        else:
            if score >= threshold - 0.1:
                return "Borderline - use fallback or human review"
            else:
                return "Poor quality - use fallback response"
    
    def create_fallback_response(
        self,
        question: str,
        retrieved_chunks: List[Dict[str, Any]],
        error_message: Optional[str] = None
    ) -> str:
        """
        Create a safe fallback response when verification fails
        
        Args:
            question: Original question
            retrieved_chunks: Retrieved context chunks
            error_message: Optional error message to include
        
        Returns:
            Safe fallback response string
        """
        self.logger.info("Creating fallback response")
        
        if not retrieved_chunks:
            return ("I apologize, but I don't have enough information to answer your question. "
                   "Please try uploading relevant documents first.")
        
        # Provide context snippets instead of generated answer
        fallback = "I found relevant information in the documents, but I want to provide you with "
        fallback += "the source content directly to ensure accuracy:\n\n"
        
        for i, chunk in enumerate(retrieved_chunks[:3], 1):
            source = chunk.get('source', 'unknown')
            text = chunk.get('text', '')[:300]
            fallback += f"{i}. From {source}:\n{text}...\n\n"
        
        fallback += "\nPlease review the above information to answer your question."
        
        if error_message:
            fallback += f"\n\nNote: {error_message}"
        
        return fallback

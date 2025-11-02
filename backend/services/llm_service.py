"""
LLM service for embeddings and compliance checking
"""
import os
from typing import List, Dict, Any, Optional
import openai
import tiktoken
from backend.config import settings


class LLMService:
    """Service for LLM operations: embeddings, compliance checks, semantic search"""
    
    def __init__(self):
        self.api_key = settings.LLM_API_KEY or os.getenv("LLM_API_KEY")
        if self.api_key:
            openai.api_key = self.api_key
        self.embedding_model = "text-embedding-3-small"
        self.chat_model = "gpt-4o-mini"
        self.embedding_dimensions = 1536
    
    def is_available(self) -> bool:
        """Check if LLM service is configured"""
        return bool(self.api_key)
    
    async def generate_embedding(self, text: str) -> List[float]:
        """Generate vector embedding for text"""
        if not self.is_available():
            raise ValueError("LLM API key not configured")
        
        try:
            response = await openai.embeddings.acreate(
                model=self.embedding_model,
                input=text
            )
            return response.data[0].embedding
        except Exception as e:
            print(f"Error generating embedding: {e}")
            raise
    
    async def batch_generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts in batch"""
        if not self.is_available():
            raise ValueError("LLM API key not configured")
        
        try:
            response = await openai.embeddings.acreate(
                model=self.embedding_model,
                input=texts
            )
            return [item.embedding for item in response.data]
        except Exception as e:
            print(f"Error generating batch embeddings: {e}")
            raise
    
    def count_tokens(self, text: str) -> int:
        """Count tokens in text"""
        try:
            encoding = tiktoken.encoding_for_model(self.embedding_model)
            return len(encoding.encode(text))
        except Exception:
            # Fallback to rough estimation
            return len(text.split())
    
    async def check_compliance(
        self,
        content: str,
        check_type: str,
        criteria: Dict[str, Any],
        context: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        LLM-powered compliance check for dataset items
        
        Args:
            content: The content to check
            check_type: Type of check ("quality", "format", "content", "licensing")
            criteria: Compliance criteria to check against
            context: Optional similar items for context
        
        Returns:
            Dict with compliance results
        """
        if not self.is_available():
            # Fallback to rule-based checking
            return self._fallback_compliance_check(content, check_type, criteria)
        
        try:
            # Build prompt for compliance checking
            prompt = self._build_compliance_prompt(content, check_type, criteria, context)
            
            response = await openai.chat.completions.acreate(
                model=self.chat_model,
                messages=[
                    {"role": "system", "content": "You are a data quality and compliance expert. Analyze the provided content and determine if it meets the specified criteria."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=1000
            )
            
            result = response.choices[0].message.content
            tokens = {
                "prompt": response.usage.prompt_tokens,
                "completion": response.usage.completion_tokens
            }
            
            # Parse LLM response into structured format
            return self._parse_compliance_response(result, tokens)
        
        except Exception as e:
            print(f"Error in LLM compliance check: {e}")
            return self._fallback_compliance_check(content, check_type, criteria)
    
    def _build_compliance_prompt(
        self,
        content: str,
        check_type: str,
        criteria: Dict[str, Any],
        context: Optional[List[Dict[str, Any]]]
    ) -> str:
        """Build prompt for compliance checking"""
        prompt = f"**Content to Check:**\n{content}\n\n"
        prompt += f"**Check Type:** {check_type}\n\n"
        prompt += f"**Criteria:**\n"
        for key, value in criteria.items():
            prompt += f"- {key}: {value}\n"
        
        if context:
            prompt += f"\n**Similar Compliant Items for Reference:**\n"
            for item in context[:3]:  # Show up to 3 examples
                prompt += f"- {item.get('content', '')[:200]}...\n"
        
        prompt += "\n**Instructions:**\n"
        prompt += "1. Determine if the content is compliant (YES/NO)\n"
        prompt += "2. Provide a compliance score (0.0 to 1.0)\n"
        prompt += "3. List any issues found\n"
        prompt += "4. Suggest specific improvements\n\n"
        prompt += "Response format:\nCOMPLIANT: [YES/NO]\nSCORE: [0.0-1.0]\nISSUES: [list]\nRECOMMENDATIONS: [list]"
        
        return prompt
    
    def _parse_compliance_response(self, response: str, tokens: Dict[str, int]) -> Dict[str, Any]:
        """Parse LLM response into structured compliance result"""
        lines = response.strip().split("\n")
        result = {
            "is_compliant": False,
            "score": 0.0,
            "issues": [],
            "recommendations": [],
            "tokens": tokens
        }
        
        for line in lines:
            line = line.strip()
            if line.startswith("COMPLIANT:"):
                result["is_compliant"] = "YES" in line.upper()
            elif line.startswith("SCORE:"):
                try:
                    result["score"] = float(line.split(":")[1].strip())
                except:
                    result["score"] = 0.5
            elif line.startswith("ISSUES:"):
                issues_text = line.split(":", 1)[1].strip()
                if issues_text and issues_text.lower() not in ["none", "n/a"]:
                    result["issues"] = [issues_text]
            elif line.startswith("RECOMMENDATIONS:"):
                recs_text = line.split(":", 1)[1].strip()
                if recs_text and recs_text.lower() not in ["none", "n/a"]:
                    result["recommendations"] = [recs_text]
            elif line.startswith("-") and result["issues"] and not result["recommendations"]:
                result["issues"].append(line[1:].strip())
            elif line.startswith("-") and result["recommendations"]:
                result["recommendations"].append(line[1:].strip())
        
        return result
    
    def _fallback_compliance_check(
        self,
        content: str,
        check_type: str,
        criteria: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Rule-based fallback when LLM is unavailable"""
        issues = []
        recommendations = []
        score = 0.8  # Default decent score
        
        # Basic checks
        if not content or len(content.strip()) < 10:
            issues.append("Content is too short or empty")
            recommendations.append("Provide more detailed content")
            score = 0.3
        
        if check_type == "quality":
            min_length = criteria.get("min_length", 50)
            if len(content) < min_length:
                issues.append(f"Content length ({len(content)}) below minimum ({min_length})")
                recommendations.append(f"Expand content to at least {min_length} characters")
                score = max(0.3, len(content) / min_length)
        
        return {
            "is_compliant": len(issues) == 0,
            "score": score,
            "issues": issues,
            "recommendations": recommendations,
            "tokens": {"prompt": 0, "completion": 0}
        }


# Global service instance
llm_service = LLMService()

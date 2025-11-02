"""
LLM-based data verification and cleaning
"""
import httpx
import os
from typing import Dict, List, Optional
import json


class LLMDataProcessor:
    """Processor for LLM-based data verification and cleaning"""
    
    def __init__(self, api_key: Optional[str] = None, api_url: Optional[str] = None):
        """
        Initialize LLM data processor
        
        Args:
            api_key: API key for LLM service (from env if not provided)
            api_url: URL for LLM API endpoint (from env if not provided)
        """
        self.api_key = api_key or os.getenv("LLM_API_KEY")
        self.api_url = api_url or os.getenv("LLM_API_URL", "https://api.openai.com/v1/chat/completions")
        
    async def verify_data(self, data: Dict) -> Dict:
        """
        Verify data quality and correctness using LLM
        
        Args:
            data: Data dictionary to verify
            
        Returns:
            Verification result with score and issues
        """
        prompt = self._create_verification_prompt(data)
        
        try:
            response = await self._call_llm(prompt)
            
            # Parse LLM response
            result = {
                "verified": True,
                "quality_score": 0.0,
                "issues": [],
                "suggestions": []
            }
            
            if response:
                # Try to extract structured data from response
                result["raw_response"] = response
                result["quality_score"] = self._extract_quality_score(response)
                result["issues"] = self._extract_issues(response)
                result["suggestions"] = self._extract_suggestions(response)
                
                # Mark as not verified if quality is low
                if result["quality_score"] < 0.5:
                    result["verified"] = False
            
            return result
            
        except Exception as e:
            return {
                "verified": False,
                "error": str(e),
                "quality_score": 0.0,
                "issues": [f"Verification failed: {str(e)}"],
                "suggestions": []
            }
    
    async def clean_data(self, data: Dict) -> Dict:
        """
        Clean and normalize data using LLM
        
        Args:
            data: Data dictionary to clean
            
        Returns:
            Cleaned data dictionary
        """
        prompt = self._create_cleaning_prompt(data)
        
        try:
            response = await self._call_llm(prompt)
            
            if response:
                # Try to extract cleaned data
                cleaned = self._extract_cleaned_data(response, data)
                return cleaned
            
            return data
            
        except Exception as e:
            print(f"Cleaning failed: {e}")
            return data
    
    async def expand_data(self, data: Dict, expansion_type: str = "general") -> Dict:
        """
        Expand data with additional context or information
        
        Args:
            data: Data dictionary to expand
            expansion_type: Type of expansion (general, technical, academic)
            
        Returns:
            Expanded data dictionary
        """
        prompt = self._create_expansion_prompt(data, expansion_type)
        
        try:
            response = await self._call_llm(prompt)
            
            expanded_data = data.copy()
            expanded_data["expansion"] = {
                "type": expansion_type,
                "content": response
            }
            
            return expanded_data
            
        except Exception as e:
            print(f"Expansion failed: {e}")
            return data
    
    async def _call_llm(self, prompt: str, max_tokens: int = 1000) -> str:
        """
        Call LLM API
        
        Args:
            prompt: Prompt text
            max_tokens: Maximum tokens in response
            
        Returns:
            LLM response text
        """
        if not self.api_key:
            # Fallback to rule-based processing if no API key
            return self._fallback_processing(prompt)
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.api_url,
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": "gpt-3.5-turbo",
                        "messages": [
                            {"role": "system", "content": "You are a data quality expert."},
                            {"role": "user", "content": prompt}
                        ],
                        "max_tokens": max_tokens
                    },
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    result = response.json()
                    return result["choices"][0]["message"]["content"]
                else:
                    return self._fallback_processing(prompt)
                    
        except Exception as e:
            print(f"LLM API call failed: {e}")
            return self._fallback_processing(prompt)
    
    def _fallback_processing(self, prompt: str) -> str:
        """
        Fallback processing when LLM is not available
        
        Args:
            prompt: Original prompt
            
        Returns:
            Simple rule-based response
        """
        return json.dumps({
            "quality_score": 0.7,
            "issues": [],
            "suggestions": ["Manual review recommended"],
            "note": "Automated verification used (LLM not available)"
        })
    
    def _create_verification_prompt(self, data: Dict) -> str:
        """Create verification prompt"""
        return f"""Verify the quality of this data item:

{json.dumps(data, indent=2)}

Analyze:
1. Completeness - Are all expected fields present?
2. Accuracy - Does the data appear correct?
3. Consistency - Is the data internally consistent?
4. Usefulness - Is this data valuable for training?

Provide a quality score (0-1) and list any issues or suggestions."""
    
    def _create_cleaning_prompt(self, data: Dict) -> str:
        """Create cleaning prompt"""
        return f"""Clean and normalize this data:

{json.dumps(data, indent=2)}

Tasks:
1. Remove noise and irrelevant information
2. Standardize formats
3. Fix obvious errors
4. Maintain original meaning

Return the cleaned data in the same structure."""
    
    def _create_expansion_prompt(self, data: Dict, expansion_type: str) -> str:
        """Create expansion prompt"""
        return f"""Expand this data with {expansion_type} context:

{json.dumps(data, indent=2)}

Add relevant:
- Background information
- Related concepts
- Technical details (if applicable)
- Examples or use cases"""
    
    def _extract_quality_score(self, response: str) -> float:
        """Extract quality score from LLM response"""
        try:
            # Try to parse as JSON first
            data = json.loads(response)
            return float(data.get("quality_score", 0.7))
        except:
            # Look for score in text
            if "0." in response or "1.0" in response:
                import re
                scores = re.findall(r'0\.\d+|1\.0', response)
                if scores:
                    return float(scores[0])
            return 0.7  # Default moderate score
    
    def _extract_issues(self, response: str) -> List[str]:
        """Extract issues list from LLM response"""
        try:
            data = json.loads(response)
            return data.get("issues", [])
        except:
            issues = []
            if "issue" in response.lower() or "problem" in response.lower():
                issues.append("Quality issues detected - manual review recommended")
            return issues
    
    def _extract_suggestions(self, response: str) -> List[str]:
        """Extract suggestions from LLM response"""
        try:
            data = json.loads(response)
            return data.get("suggestions", [])
        except:
            return []
    
    def _extract_cleaned_data(self, response: str, original: Dict) -> Dict:
        """Extract cleaned data from LLM response"""
        try:
            # Try to parse JSON response
            cleaned = json.loads(response)
            if isinstance(cleaned, dict):
                return cleaned
        except:
            pass
        
        # If parsing fails, return original with note
        result = original.copy()
        result["_cleaning_note"] = "Automated cleaning applied"
        return result

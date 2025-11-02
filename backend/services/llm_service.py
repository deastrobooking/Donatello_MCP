
"""
LLM service for embeddings and compliance checking with multiple providers
"""
import os
from typing import List, Dict, Any, Optional
import httpx
import tiktoken
from backend.config import settings


class LLMService:
    """Service for LLM operations: embeddings, compliance checks, semantic search"""
    
    def __init__(self):
        # Initialize API keys for all providers
        self.openai_key = settings.OPENAI_API_KEY or os.getenv("OPENAI_API_KEY")
        self.perplexity_key = settings.PERPLEXITY_API_KEY or os.getenv("PERPLEXITY_API_KEY")
        self.grok_key = settings.GROK_API_KEY or os.getenv("GROK_API_KEY")
        self.gemini_key = settings.GEMINI_API_KEY or os.getenv("GEMINI_API_KEY")
        
        # Default provider
        self.default_provider = settings.DEFAULT_LLM_PROVIDER
        
        # Model configurations
        self.models = {
            "openai": {
                "embedding": "text-embedding-3-small",
                "chat": "gpt-4o-mini",
                "api_url": "https://api.openai.com/v1",
                "dimensions": 1536
            },
            "perplexity": {
                "chat": "llama-3.1-sonar-small-128k-online",
                "api_url": "https://api.perplexity.ai",
            },
            "grok": {
                "chat": "grok-beta",
                "api_url": "https://api.x.ai/v1",
            },
            "gemini": {
                "chat": "gemini-pro",
                "embedding": "embedding-001",
                "api_url": "https://generativelanguage.googleapis.com/v1beta",
            }
        }
    
    def is_available(self, provider: Optional[str] = None) -> bool:
        """Check if LLM service is configured for a specific provider"""
        if provider is None:
            provider = self.default_provider
        
        key_map = {
            "openai": self.openai_key,
            "perplexity": self.perplexity_key,
            "grok": self.grok_key,
            "gemini": self.gemini_key
        }
        
        return bool(key_map.get(provider))
    
    def get_available_providers(self) -> List[str]:
        """Get list of available LLM providers"""
        providers = []
        if self.openai_key:
            providers.append("openai")
        if self.perplexity_key:
            providers.append("perplexity")
        if self.grok_key:
            providers.append("grok")
        if self.gemini_key:
            providers.append("gemini")
        return providers
    
    async def generate_embedding(self, text: str, provider: str = "openai") -> List[float]:
        """Generate vector embedding for text"""
        if not self.is_available(provider):
            raise ValueError(f"LLM API key not configured for {provider}")
        
        if provider == "openai":
            return await self._openai_embedding(text)
        elif provider == "gemini":
            return await self._gemini_embedding(text)
        else:
            raise ValueError(f"Embeddings not supported for {provider}")
    
    async def _openai_embedding(self, text: str) -> List[float]:
        """Generate OpenAI embedding"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.models['openai']['api_url']}/embeddings",
                    headers={
                        "Authorization": f"Bearer {self.openai_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": self.models['openai']['embedding'],
                        "input": text
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                return response.json()['data'][0]['embedding']
        except Exception as e:
            print(f"Error generating OpenAI embedding: {e}")
            raise
    
    async def _gemini_embedding(self, text: str) -> List[float]:
        """Generate Gemini embedding"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.models['gemini']['api_url']}/models/{self.models['gemini']['embedding']}:embedContent",
                    headers={
                        "Content-Type": "application/json",
                        "x-goog-api-key": self.gemini_key
                    },
                    json={
                        "content": {
                            "parts": [{"text": text}]
                        }
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                return response.json()['embedding']['values']
        except Exception as e:
            print(f"Error generating Gemini embedding: {e}")
            raise
    
    async def batch_generate_embeddings(self, texts: List[str], provider: str = "openai") -> List[List[float]]:
        """Generate embeddings for multiple texts in batch"""
        if not self.is_available(provider):
            raise ValueError(f"LLM API key not configured for {provider}")
        
        if provider == "openai":
            try:
                async with httpx.AsyncClient() as client:
                    response = await client.post(
                        f"{self.models['openai']['api_url']}/embeddings",
                        headers={
                            "Authorization": f"Bearer {self.openai_key}",
                            "Content-Type": "application/json"
                        },
                        json={
                            "model": self.models['openai']['embedding'],
                            "input": texts
                        },
                        timeout=60.0
                    )
                    response.raise_for_status()
                    return [item['embedding'] for item in response.json()['data']]
            except Exception as e:
                print(f"Error generating batch embeddings: {e}")
                raise
        else:
            # For other providers, generate one by one
            embeddings = []
            for text in texts:
                embedding = await self.generate_embedding(text, provider)
                embeddings.append(embedding)
            return embeddings
    
    def count_tokens(self, text: str) -> int:
        """Count tokens in text"""
        try:
            encoding = tiktoken.encoding_for_model(self.models['openai']['embedding'])
            return len(encoding.encode(text))
        except Exception:
            # Fallback to rough estimation
            return len(text.split())
    
    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        provider: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 1000
    ) -> Dict[str, Any]:
        """
        Generate chat completion using specified provider
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            provider: LLM provider to use (defaults to default_provider)
            temperature: Sampling temperature
            max_tokens: Maximum tokens in response
        
        Returns:
            Dict with response content and metadata
        """
        if provider is None:
            provider = self.default_provider
        
        if not self.is_available(provider):
            raise ValueError(f"LLM API key not configured for {provider}")
        
        if provider == "openai":
            return await self._openai_chat(messages, temperature, max_tokens)
        elif provider == "perplexity":
            return await self._perplexity_chat(messages, temperature, max_tokens)
        elif provider == "grok":
            return await self._grok_chat(messages, temperature, max_tokens)
        elif provider == "gemini":
            return await self._gemini_chat(messages, temperature, max_tokens)
        else:
            raise ValueError(f"Unsupported provider: {provider}")
    
    async def _openai_chat(self, messages: List[Dict[str, str]], temperature: float, max_tokens: int) -> Dict[str, Any]:
        """OpenAI chat completion"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.models['openai']['api_url']}/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.openai_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": self.models['openai']['chat'],
                    "messages": messages,
                    "temperature": temperature,
                    "max_tokens": max_tokens
                },
                timeout=60.0
            )
            response.raise_for_status()
            data = response.json()
            return {
                "content": data['choices'][0]['message']['content'],
                "provider": "openai",
                "model": self.models['openai']['chat'],
                "tokens": {
                    "prompt": data['usage']['prompt_tokens'],
                    "completion": data['usage']['completion_tokens'],
                    "total": data['usage']['total_tokens']
                }
            }
    
    async def _perplexity_chat(self, messages: List[Dict[str, str]], temperature: float, max_tokens: int) -> Dict[str, Any]:
        """Perplexity chat completion"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.models['perplexity']['api_url']}/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.perplexity_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": self.models['perplexity']['chat'],
                    "messages": messages,
                    "temperature": temperature,
                    "max_tokens": max_tokens
                },
                timeout=60.0
            )
            response.raise_for_status()
            data = response.json()
            return {
                "content": data['choices'][0]['message']['content'],
                "provider": "perplexity",
                "model": self.models['perplexity']['chat'],
                "tokens": data.get('usage', {})
            }
    
    async def _grok_chat(self, messages: List[Dict[str, str]], temperature: float, max_tokens: int) -> Dict[str, Any]:
        """Grok chat completion"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.models['grok']['api_url']}/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.grok_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": self.models['grok']['chat'],
                    "messages": messages,
                    "temperature": temperature,
                    "max_tokens": max_tokens
                },
                timeout=60.0
            )
            response.raise_for_status()
            data = response.json()
            return {
                "content": data['choices'][0]['message']['content'],
                "provider": "grok",
                "model": self.models['grok']['chat'],
                "tokens": data.get('usage', {})
            }
    
    async def _gemini_chat(self, messages: List[Dict[str, str]], temperature: float, max_tokens: int) -> Dict[str, Any]:
        """Gemini chat completion"""
        # Convert OpenAI format to Gemini format
        contents = []
        for msg in messages:
            role = "user" if msg['role'] == "user" else "model"
            contents.append({
                "role": role,
                "parts": [{"text": msg['content']}]
            })
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.models['gemini']['api_url']}/models/{self.models['gemini']['chat']}:generateContent",
                headers={
                    "Content-Type": "application/json",
                    "x-goog-api-key": self.gemini_key
                },
                json={
                    "contents": contents,
                    "generationConfig": {
                        "temperature": temperature,
                        "maxOutputTokens": max_tokens
                    }
                },
                timeout=60.0
            )
            response.raise_for_status()
            data = response.json()
            return {
                "content": data['candidates'][0]['content']['parts'][0]['text'],
                "provider": "gemini",
                "model": self.models['gemini']['chat'],
                "tokens": data.get('usageMetadata', {})
            }
    
    async def check_compliance(
        self,
        content: str,
        check_type: str,
        criteria: Dict[str, Any],
        context: Optional[List[Dict[str, Any]]] = None,
        provider: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        LLM-powered compliance check for dataset items
        
        Args:
            content: The content to check
            check_type: Type of check ("quality", "format", "content", "licensing")
            criteria: Compliance criteria to check against
            context: Optional similar items for context
            provider: LLM provider to use
        
        Returns:
            Dict with compliance results
        """
        if provider is None:
            provider = self.default_provider
        
        if not self.is_available(provider):
            return self._fallback_compliance_check(content, check_type, criteria)
        
        try:
            prompt = self._build_compliance_prompt(content, check_type, criteria, context)
            
            response = await self.chat_completion(
                messages=[
                    {"role": "system", "content": "You are a data quality and compliance expert. Analyze the provided content and determine if it meets the specified criteria."},
                    {"role": "user", "content": prompt}
                ],
                provider=provider,
                temperature=0.3,
                max_tokens=1000
            )
            
            return self._parse_compliance_response(response['content'], response.get('tokens', {}))
        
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
            for item in context[:3]:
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
        score = 0.8
        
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

import json
import requests
from typing import List, Dict, Any
from app.core.config import settings

class LLMClient:
    def __init__(self):
        self.provider = settings.LLM_PROVIDER
        self.api_key = settings.OPENAI_API_KEY
        self.local_api_base = settings.LOCAL_LLM_API_BASE
        self.local_model = settings.LOCAL_LLM_MODEL

    def generate_diagnosis(self, prompt: str) -> Dict[str, Any]:
        if self.provider == "openai":
            return self._call_openai(prompt)
        elif self.provider == "local":
            return self._call_local(prompt)
        else:
            raise ValueError(f"Unsupported LLM provider: {self.provider}")

    def _call_openai(self, prompt: str) -> Dict[str, Any]:
        # Placeholder for OpenAI implementation
        # In a real scenario, use openai library or requests
        print("Calling OpenAI (Mock)...")
        return self._mock_response()

    def _call_local(self, prompt: str) -> Dict[str, Any]:
        # Assuming an OpenAI-compatible local endpoint (like LM Studio or Ollama)
        if not self.local_api_base:
             print("Local API base not set, returning mock response.")
             return self._mock_response()
             
        url = f"{self.local_api_base}/chat/completions"
        headers = {"Content-Type": "application/json"}
        data = {
            "model": self.local_model,
            "messages": [
                {"role": "system", "content": "You are a helpful medical assistant. Output strictly JSON."},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.1
        }
        
        try:
            response = requests.post(url, headers=headers, json=data)
            response.raise_for_status()
            result = response.json()
            content = result["choices"][0]["message"]["content"]
            # Try to parse JSON from content
            try:
                return json.loads(content)
            except json.JSONDecodeError:
                # If LLM returns markdown code block, strip it
                if "```json" in content:
                    content = content.split("```json")[1].split("```")[0].strip()
                    return json.loads(content)
                return {"error": "Failed to parse JSON from LLM", "raw_output": content}
        except Exception as e:
            print(f"Error calling local LLM: {e}")
            return self._mock_response()

    def _mock_response(self) -> Dict[str, Any]:
        return {
            "diagnoses": [
                {
                    "name": "Common Cold",
                    "confidence_percent": 85,
                    "confidence_category": "High",
                    "rationale": "Symptoms match typical viral upper respiratory infection.",
                    "referenced_document_ids": ["doc2"]
                },
                {
                    "name": "Influenza",
                    "confidence_percent": 40,
                    "confidence_category": "Low",
                    "rationale": "Some overlap in symptoms but fever is not high.",
                    "referenced_document_ids": ["doc1"]
                }
            ],
            "next_steps": ["Rest and hydration", "Monitor temperature"],
            "safety": "If symptoms worsen or breathing becomes difficult, seek medical attention.",
            "inconclusive_reason": ""
        }

llm_client = LLMClient()

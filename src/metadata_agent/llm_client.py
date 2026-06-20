"""LLM client wrapper using Databricks Foundation Model APIs."""
import json
import re
from typing import Optional
from databricks.sdk import WorkspaceClient


class LLMClient:
    def __init__(self, endpoint_name: str = "databricks-meta-llama-3-3-70b-instruct"):
        self.endpoint = endpoint_name
        self.client = WorkspaceClient().serving_endpoints.get_open_ai_client()

    def invoke(self, prompt: str, max_tokens: int = 2000, temperature: float = 0.1) -> str:
        """Send a prompt to the LLM and return the text response."""
        response = self.client.chat.completions.create(
            model=self.endpoint,
            messages=[
                {"role": "system", "content": "You are a precise data catalog assistant. Always respond with valid JSON when asked."},
                {"role": "user", "content": prompt},
            ],
            max_tokens=max_tokens,
            temperature=temperature,
        )
        return response.choices[0].message.content

    def invoke_json(self, prompt: str, max_tokens: int = 2000) -> dict:
        """Invoke and parse a JSON response, robust to markdown code fences."""
        raw = self.invoke(prompt, max_tokens=max_tokens)
        # Strip markdown code fences if present
        cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip(), flags=re.MULTILINE)
        # Find first { ... last } as a fallback
        match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if match:
            cleaned = match.group(0)
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError as e:
            raise ValueError(f"LLM did not return valid JSON. Raw output:\n{raw}") from e
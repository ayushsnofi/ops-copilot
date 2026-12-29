import logging
import os
import random
import time
from dataclasses import dataclass
from typing import Iterator

import openai
from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()
log=logging.getLogger(__name__)

# Error worth retries
RETRYABLE=(
    openai.RateLimitError,
    openai.APITimeoutError,
    openai.APIConnectionError,
    openai.InternalServerError
)

@dataclass
class LLMResponse:
    text : str
    model : str
    input_tokens : int
    output_tokens : int
    latency_ms : int

class LLMClient:
    """Provider Agnostic LLM Client. Switch provider by chaning .env"""

    def __init__(self, model=None, temperature=0.2, max_tokens=1024, timeout=30.0, max_retries= 3,on_call=None):
        self.model= model or os.environ["LLM_MODEL"]
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.max_retries = max_retries
        self._client=OpenAI(
            base_url=os.environ["LLM_BASE_URL"],
            timeout=timeout,
            max_retries=0,
            api_key=os.environ["LLM_API_KEY"]
        )        
        self.on_call=on_call


    def _messages(self,messages,system):
        return ([{"role":"system","content":system}] if system else []) + messages


    def _with_retries(self, call):
        for attempt in range(self.max_retries+1):
            try:
               return call()
            except RETRYABLE as e:
                if attempt == self.max_retries:
                    raise
                delay = 2 ** attempt + random.uniform(0,0.5)
                log.warning("LLM %s, retry %d/%d in %.1fs",
                            type(e).__name__,attempt+1,self.max_retries,delay)
                time.sleep(delay)


    def generate(self, messages, system=None, endpoint=None, **overrides) -> LLMResponse:
        start = time.perf_counter()
        try:
            resp = self._with_retries(lambda: self._client.chat.completions.create(
                model=self.model,
                messages=self._messages(messages, system),
                temperature=overrides.get("temperature", self.temperature),
                max_tokens=overrides.get("max_tokens", self.max_tokens),
            ))
        except Exception as e:
            if self.on_call:
                self.on_call(endpoint=endpoint, model=self.model, ok=False,
                            error=type(e).__name__,
                            latency_ms=int((time.perf_counter() - start) * 1000))
            raise
        usage = resp.usage
        result = LLMResponse(
            text=resp.choices[0].message.content or "",
            model=self.model,
            input_tokens=usage.prompt_tokens if usage else 0,
            output_tokens=usage.completion_tokens if usage else 0,
            latency_ms=int((time.perf_counter() - start) * 1000),
        )
        if self.on_call:
            self.on_call(endpoint=endpoint, model=result.model,
                        input_tokens=result.input_tokens, output_tokens=result.output_tokens,
                        latency_ms=result.latency_ms, ok=True)
        return result

    def stream(self,messages,system=None,**overrides)-> Iterator[str]:
        stream=self._with_retries(lambda : self._client.chat.completions.create(
            model=self.model,
            messages=self._messages(messages,system),
            temperature=overrides.get("temperature",self.temperature),

            max_tokens=overrides.get("max_tokens",self.max_tokens),
            stream=True
        ))

        for chunck in stream:
            if chunck.choices and chunck.choices[0].delta.content:
                yield chunck.choices[0].delta.content


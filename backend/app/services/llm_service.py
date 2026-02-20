"""LLM service for query generation."""
import logging
from typing import Optional, List
from app.config import settings
from app.services.privacy_monitor import PrivacyMonitor

logger = logging.getLogger(__name__)


class LLMService:
    """LLM service wrapper."""
    
    def __init__(self):
        self.provider = settings.LLM_PROVIDER
        self.base_url = settings.LLM_BASE_URL
        self.model_name = settings.LLM_MODEL_NAME
        self.temperature = settings.LLM_TEMPERATURE
        self.context_window = settings.LLM_CONTEXT_WINDOW
        self.max_tokens = settings.LLM_MAX_TOKENS
        self.llm = None
        self._initialize_llm()
    
    def _initialize_llm(self):
        """Initialize LLM based on provider."""
        if settings.USE_OPENAI_LLM:
            self._initialize_openai()
        elif self.provider == "ollama":
            self._initialize_ollama()
        elif self.provider == "vllm":
            self._initialize_vllm()
        else:
            raise ValueError(f"Unknown LLM provider: {self.provider}")
    
    def _initialize_ollama(self):
        """Initialize Ollama LLM."""
        try:
            from llama_index.llms.ollama import Ollama
            self.llm = Ollama(
                model=self.model_name,
                base_url=self.base_url,
                temperature=self.temperature,
                context_window=self.context_window,
                request_timeout=60.0,
            )
            logger.info(f"Ollama LLM initialized: {self.model_name}")
        except Exception as e:
            logger.error(f"Failed to initialize Ollama LLM: {e}")
            raise
    
    def _initialize_vllm(self):
        """Initialize vLLM (OpenAI-compatible)."""
        try:
            from llama_index.llms.openai import OpenAI
            self.llm = OpenAI(
                api_key="dummy",  # Not used for local
                base_url=f"{self.base_url}/v1",
                model=self.model_name,
                temperature=self.temperature,
                context_window=self.context_window,
                max_tokens=self.max_tokens,
            )
            logger.info(f"vLLM initialized: {self.model_name}")
        except Exception as e:
            logger.error(f"Failed to initialize vLLM: {e}")
            raise
    
    def _initialize_openai(self):
        """Initialize OpenAI LLM."""
        if not settings.OPENAI_API_KEY:
            raise ValueError("OpenAI API key not configured")
        
        try:
            from llama_index.llms.openai import OpenAI
            self.llm = OpenAI(
                api_key=settings.OPENAI_API_KEY,
                model=settings.OPENAI_MODEL,
                temperature=self.temperature,
                context_window=self.context_window,
                max_tokens=self.max_tokens,
            )
            logger.warning("Using OpenAI LLM - queries will be sent externally")
        except Exception as e:
            logger.error(f"Failed to initialize OpenAI LLM: {e}")
            raise
    
    def generate_response(
        self,
        prompt: str,
        context: Optional[str] = None,
        user_id: Optional[int] = None
    ) -> str:
        """Generate response from LLM."""
        if settings.USE_OPENAI_LLM and user_id:
            PrivacyMonitor.log_external_api_call(
                user_id=user_id,
                api_provider="openai",
                endpoint="chat/completions",
                data_summary=f"Generated response for query: {prompt[:100]}",
            )
        
        try:
            full_prompt = self._build_prompt(prompt, context)
            response = self.llm.complete(full_prompt)
            return str(response)
        except Exception as e:
            logger.error(f"LLM generation failed: {e}")
            raise
    
    def _build_prompt(self, query: str, context: Optional[str] = None) -> str:
        """Build prompt with context."""
        system_prompt = """You are a legal research assistant. Your role is to answer questions based ONLY on the provided legal documents. 

CRITICAL RULES:
1. You MUST only answer using information from the provided context documents
2. You MUST cite specific documents, page numbers, and sections for every claim
3. If the answer is not found in the provided documents, respond with: "No matching precedent/document found"
4. Do NOT make up information or cite documents that weren't provided
5. Be precise and factual in your responses

Format citations as: [Document Name, Page X, Section Y]"""

        if context:
            prompt = f"{system_prompt}\n\nContext Documents:\n{context}\n\nQuestion: {query}\n\nAnswer:"
        else:
            prompt = f"{system_prompt}\n\nQuestion: {query}\n\nAnswer:"
        
        return prompt


llm_service = LLMService()

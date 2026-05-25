import os
from typing import Optional, Dict, Any
from loguru import logger
from tenacity import retry, stop_after_attempt, wait_exponential
from app.core.config import settings
from langchain_core.runnables import Runnable

class HybridLLMRouter(Runnable):
    """
    Wraps primary and fallback LLMs to provide resilient execution.
    Uses exponential backoff for the primary LLM, and falls back to alternatives
    if quota is exhausted or API is unreachable.
    Subclasses Runnable to integrate seamlessly with LangChain's pipeline (|) operator.
    """
    def __init__(self, primary_llm, fallback_llms, agent_name):
        self.primary_llm = primary_llm
        self.fallback_llms = fallback_llms
        self.agent_name = agent_name

    @retry(wait=wait_exponential(multiplier=2, min=4, max=60), stop=stop_after_attempt(5), reraise=True)
    def _invoke_primary_sync(self, prompt, config=None, **kwargs):
        return self.primary_llm.invoke(prompt, config, **kwargs)

    @retry(wait=wait_exponential(multiplier=2, min=4, max=60), stop=stop_after_attempt(5), reraise=True)
    async def _invoke_primary(self, prompt, config=None, **kwargs):
        return await self.primary_llm.ainvoke(prompt, config, **kwargs)

    def invoke(self, input, config=None, **kwargs):
        try:
            return self._invoke_primary_sync(input, config, **kwargs)
        except Exception as e:
            logger.error(f"[{self.agent_name}] Primary LLM failed after retries: {e}. Quota exhausted or error. Falling back...")
            if self.fallback_llms:
                for fallback in self.fallback_llms:
                    try:
                        logger.info(f"[{self.agent_name}] Attempting fallback with {fallback.__class__.__name__}")
                        return fallback.invoke(input, config, **kwargs)
                    except Exception as fallback_e:
                        logger.error(f"[{self.agent_name}] Fallback failed: {fallback_e}")
            
            logger.error(f"[{self.agent_name}] All LLM providers failed.")
            raise Exception(f"All LLMs failed. Last error: {e}")

    async def ainvoke(self, input, config=None, **kwargs):
        try:
            return await self._invoke_primary(input, config, **kwargs)
        except Exception as e:
            logger.error(f"[{self.agent_name}] Primary LLM failed after retries: {e}. Quota exhausted or error. Falling back...")
            if self.fallback_llms:
                for fallback in self.fallback_llms:
                    try:
                        logger.info(f"[{self.agent_name}] Attempting fallback with {fallback.__class__.__name__}")
                        return await fallback.ainvoke(input, config, **kwargs)
                    except Exception as fallback_e:
                        logger.error(f"[{self.agent_name}] Fallback failed: {fallback_e}")
            
            logger.error(f"[{self.agent_name}] All LLM providers failed.")
            raise Exception(f"All LLMs failed. Last error: {e}")

class LLMProvider:
    @staticmethod
    def get_llm(
        agent_name: str, 
        temperature: float = 0.0, 
        response_mime_type: Optional[str] = None
    ):
        """
        Dynamically gets the appropriate LLM for an agent, supporting Gemini, Groq/Grok, 
        and local Ollama. It orders the primary and fallback LLM execution chain based on 
        settings.PRIMARY_PROVIDER.
        """
        # 1. Retrieve all API keys and config settings
        gemini_key = settings.GEMINI_API_KEY or settings.GOOGLE_API_KEY
        groq_key = getattr(settings, "GROQ_API_KEY", None) or os.environ.get("GROQ_API_KEY")
        grok_key = getattr(settings, "GROK_API_KEY", None) or os.environ.get("GROK_API_KEY")
        
        # Normalize keys (strip whitespace, ensure not placeholder)
        def clean_key(k):
            if k and "placeholder" not in str(k).lower():
                return str(k).strip()
            return None
            
        gemini_key = clean_key(gemini_key)
        groq_key = clean_key(groq_key)
        grok_key = clean_key(grok_key)

        # 2. Check key types and determine the alternative provider
        alt_provider = None
        alt_key = None
        alt_model = None
        
        if groq_key:
            alt_provider = "groq"
            alt_key = groq_key
            alt_model = getattr(settings, "GROQ_MODEL", "llama-3.3-70b-versatile")
        elif grok_key:
            # Check if grok_key starts with gsk_ (user put groq key under grok)
            if grok_key.startswith("gsk_"):
                alt_provider = "groq"
                alt_key = grok_key
                alt_model = getattr(settings, "GROQ_MODEL", "llama-3.3-70b-versatile")
            else:
                alt_provider = "grok"
                alt_key = grok_key
                alt_model = getattr(settings, "GROK_MODEL", "grok-2-1212")

        # 3. Instantiate LLMs
        
        # A. Gemini Model
        gemini_llm = None
        if gemini_key:
            from langchain_google_genai import ChatGoogleGenerativeAI
            kwargs = {}
            if response_mime_type == "application/json":
                kwargs["model_kwargs"] = {"response_mime_type": "application/json"}
            gemini_llm = ChatGoogleGenerativeAI(
                model=settings.MODEL_NAME,
                google_api_key=gemini_key,
                temperature=temperature,
                max_retries=0,
                **kwargs
            )

        # B. Groq / Grok Model
        groq_llms = []
        grok_llm = None
        if alt_provider and alt_key:
            kwargs = {}
            if response_mime_type == "application/json":
                kwargs["model_kwargs"] = {"response_format": {"type": "json_object"}}
            
            if alt_provider == "groq":
                # Multi-model pool for Groq fallbacks to handle model rate limits
                models_to_try = [
                    alt_model,
                    "llama-3.1-8b-instant",
                    "mixtral-8x7b-32768",
                    "gemma2-9b-it"
                ]
                # Deduplicate
                unique_models = []
                for m in models_to_try:
                    if m and m not in unique_models:
                        unique_models.append(m)
                
                for m in unique_models:
                    try:
                        from langchain_groq import ChatGroq
                        groq_llms.append(ChatGroq(
                            model=m,
                            groq_api_key=alt_key,
                            temperature=temperature,
                            **kwargs
                        ))
                    except ImportError:
                        logger.warning("langchain-groq not installed. Falling back to OpenAI-compatible interface.")
                        from langchain_openai import ChatOpenAI
                        groq_llms.append(ChatOpenAI(
                            model=m,
                            api_key=alt_key,
                            base_url="https://api.groq.com/openai/v1",
                            temperature=temperature,
                            **kwargs
                        ))
            else: # grok
                from langchain_openai import ChatOpenAI
                grok_llm = ChatOpenAI(
                    model=alt_model,
                    api_key=alt_key,
                    base_url="https://api.x.ai/v1",
                    temperature=temperature,
                    **kwargs
                )

        # C. Local Ollama Model
        ollama_llm = None
        if settings.OLLAMA_BASE_URL:
            import requests
            installed_models = []
            try:
                resp = requests.get(f"{settings.OLLAMA_BASE_URL}/api/tags", timeout=2)
                if resp.status_code == 200:
                    installed_models = [m["name"] for m in resp.json().get("models", [])]
            except Exception as e:
                logger.debug(f"Failed to fetch tags from Ollama: {e}")
            
            chosen_ollama_model = None
            if settings.OLLAMA_MODEL and settings.OLLAMA_MODEL in installed_models:
                chosen_ollama_model = settings.OLLAMA_MODEL
            elif installed_models:
                chosen_ollama_model = installed_models[0]
                logger.info(f"Ollama model '{settings.OLLAMA_MODEL}' not found locally. Auto-selected '{chosen_ollama_model}' from installed models: {installed_models}")
            elif settings.OLLAMA_MODEL:
                chosen_ollama_model = settings.OLLAMA_MODEL

            if chosen_ollama_model:
                try:
                    from langchain_community.chat_models import ChatOllama
                    ollama_kwargs = {}
                    if response_mime_type == "application/json":
                        ollama_kwargs["format"] = "json"
                    ollama_llm = ChatOllama(
                        model=chosen_ollama_model,
                        base_url=settings.OLLAMA_BASE_URL,
                        temperature=temperature,
                        **ollama_kwargs
                    )
                except Exception as e:
                    logger.warning(f"Could not initialize ChatOllama: {e}")

        # 4. Fallback Chain and Dynamic Ordering logic
        primary_name = (settings.PRIMARY_PROVIDER or "gemini").lower()
        
        provider_map = {
            "gemini": [gemini_llm] if gemini_llm else [],
            "groq": groq_llms,
            "grok": [grok_llm] if grok_llm else [],
            "ollama": [ollama_llm] if ollama_llm else []
        }
        
        # Handle cross-mapping if groq/grok is specified generically
        if primary_name == "groq" and groq_llms:
            provider_map["groq"] = groq_llms
        elif primary_name == "grok" and grok_llm:
            provider_map["grok"] = [grok_llm]
            
        # Determine preference order
        preferred_order = [primary_name]
        for default_provider in ["gemini", "groq", "grok", "ollama"]:
            if default_provider not in preferred_order:
                preferred_order.append(default_provider)
                
        # Gather active LLMs (flatten lists)
        active_llms = []
        for provider in preferred_order:
            llms_list = provider_map.get(provider, [])
            for llm_obj in llms_list:
                if llm_obj:
                    active_llms.append((provider, llm_obj))
                    
        if not active_llms:
            logger.warning("No active LLM provider configured! Falling back to placeholder Gemini.")
            from langchain_google_genai import ChatGoogleGenerativeAI
            return ChatGoogleGenerativeAI(
                model=settings.MODEL_NAME,
                google_api_key="PLACEHOLDER_KEY",
                temperature=temperature
            )
            
        # Separate primary and fallback models
        primary_provider, primary_llm = active_llms[0]
        fallback_llms = [llm for name, llm in active_llms[1:]]
        
        if fallback_llms:
            fallback_names = []
            for name, llm in active_llms[1:]:
                model_name = getattr(llm, "model", getattr(llm, "model_name", "unknown"))
                fallback_names.append(f"{name.upper()}({model_name})")
            logger.info(f"Agent '{agent_name}' configured with {primary_provider.upper()}({getattr(primary_llm, 'model', getattr(primary_llm, 'model_name', 'unknown'))}) (Primary) and {fallback_names} (Fallbacks)")
            return HybridLLMRouter(primary_llm, fallback_llms, agent_name)
        else:
            logger.info(f"Agent '{agent_name}' executing on {primary_provider.upper()} only")
            return HybridLLMRouter(primary_llm, [], agent_name)

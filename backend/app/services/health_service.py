import httpx
from app.core.config import settings
from app.db.redis import redis_client
from loguru import logger
import asyncio

class HealthService:
    async def check_redis(self):
        try:
            if getattr(redis_client, "is_mock", False):
                return True, "Connected (In-Memory Fallback)"
            await redis_client.redis.ping()
            return True, "Connected"
        except Exception as e:
            return False, f"Redis Error: {str(e)}"

    async def check_gemini(self):
        api_key = settings.GEMINI_API_KEY or settings.GOOGLE_API_KEY
        if not api_key or "placeholder" in api_key.lower():
            return False, "Gemini API Key is missing or placeholder"
        
        try:
            from langchain_google_genai import ChatGoogleGenerativeAI
            llm = ChatGoogleGenerativeAI(
                model=settings.MODEL_NAME,
                google_api_key=api_key.strip(),
                temperature=0
            )
            # Simple async ping call to verify credentials and connectivity
            await llm.ainvoke("ping")
            return True, "Connected"
        except Exception as e:
            return False, f"Gemini Connection Failed: {str(e)}"

    async def check_groq(self):
        key = getattr(settings, "GROQ_API_KEY", None)
        if not key or "placeholder" in key.lower():
            return False, "Unconfigured"
        try:
            from langchain_groq import ChatGroq
            llm = ChatGroq(
                model=settings.GROQ_MODEL,
                groq_api_key=key.strip(),
                temperature=0
            )
            await llm.ainvoke("ping")
            return True, "Connected"
        except Exception as e:
            return False, f"Groq Connection Failed: {str(e)}"

    async def check_grok(self):
        key = getattr(settings, "GROK_API_KEY", None)
        if not key or "placeholder" in key.lower():
            return False, "Unconfigured"
        try:
            from langchain_openai import ChatOpenAI
            llm = ChatOpenAI(
                model=settings.GROK_MODEL,
                api_key=key.strip(),
                base_url="https://api.x.ai/v1",
                temperature=0
            )
            await llm.ainvoke("ping")
            return True, "Connected"
        except Exception as e:
            return False, f"Grok Connection Failed: {str(e)}"

    async def check_ollama(self):
        if not settings.OLLAMA_MODEL or "placeholder" in settings.OLLAMA_MODEL.lower():
            return False, "Unconfigured"
        
        try:
            import ollama
            # Execute in thread executor to keep event loop fully responsive
            loop = asyncio.get_running_loop()
            models_list = await loop.run_in_executor(None, ollama.list)
            pulled_models = [m['name'] for m in models_list.get('models', [])]
            
            # Check if model matches exactly or partially
            if settings.OLLAMA_MODEL in pulled_models or any(settings.OLLAMA_MODEL in name for name in pulled_models):
                return True, f"Connected (Model: {settings.OLLAMA_MODEL})"
            else:
                return False, f"Model '{settings.OLLAMA_MODEL}' not pulled. Pulled models: {pulled_models}. Run 'ollama pull {settings.OLLAMA_MODEL}'"
        except Exception as e:
            return False, f"Ollama Connection Failed: {str(e)}"

    async def check_tavily(self):
        if not settings.TAVILY_API_KEY or "placeholder" in settings.TAVILY_API_KEY.lower():
            return False, "Tavily API Key is missing or placeholder"
        
        try:
            # We don't want to waste tokens, so we just check if it looks valid
            # or do a very simple check if possible. Tavily doesn't have a 'ping' endpoint easily.
            # For now, we just validate the key presence.
            return True, "API Key Configured"
        except Exception as e:
            return False, f"Tavily Check Failed: {str(e)}"

    async def get_system_health(self):
        redis_ok, redis_msg = await self.check_redis()
        tavily_ok, tavily_msg = await self.check_tavily()
        
        # Run LLM checks in parallel to save time
        gemini_task = self.check_gemini()
        groq_task = self.check_groq()
        grok_task = self.check_grok()
        ollama_task = self.check_ollama()
        
        gemini_ok, gemini_msg = await gemini_task
        groq_ok, groq_msg = await groq_task
        grok_ok, grok_msg = await grok_task
        ollama_ok, ollama_msg = await ollama_task
        
        # System is healthy if Redis is OK, Tavily is OK, and AT LEAST ONE LLM is working
        llm_ok = gemini_ok or groq_ok or grok_ok or ollama_ok
        system_healthy = redis_ok and tavily_ok and llm_ok
        
        return {
            "status": "healthy" if system_healthy else "degraded",
            "services": {
                "redis": {"status": "ok" if redis_ok else "error", "message": redis_msg},
                "gemini": {"status": "ok" if gemini_ok else ("error" if "missing or placeholder" not in gemini_msg else "unconfigured"), "message": gemini_msg},
                "groq": {"status": "ok" if groq_ok else ("error" if groq_msg != "Unconfigured" else "unconfigured"), "message": groq_msg},
                "grok": {"status": "ok" if grok_ok else ("error" if grok_msg != "Unconfigured" else "unconfigured"), "message": grok_msg},
                "ollama": {"status": "ok" if ollama_ok else ("error" if ollama_msg != "Unconfigured" else "unconfigured"), "message": ollama_msg},
                "tavily": {"status": "ok" if tavily_ok else "error", "message": tavily_msg}
            }
        }

health_service = HealthService()

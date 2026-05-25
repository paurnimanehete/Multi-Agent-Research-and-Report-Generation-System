import os
import sys
import asyncio
from dotenv import load_dotenv

# Ensure backend directory is in path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

load_dotenv()

from app.core.config import settings
from app.services.health_service import health_service

async def main():
    print("=== Multi-Agent Research System Gemini Migration Validator ===")
    
    # 1. Check settings validation
    print("\n[1] Validating Core Config...")
    warnings = settings.validate_keys()
    if warnings:
        print("Configuration Warnings:")
        for w in warnings:
            print(f" - {w}")
    else:
        print("[OK] Core configuration looks good!")

    api_key = settings.GEMINI_API_KEY or settings.GOOGLE_API_KEY or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not api_key or "placeholder" in api_key.lower():
        print("\n[ERROR] Neither GEMINI_API_KEY nor GOOGLE_API_KEY environment variable is set.")
        print("Please configure your API key in your backend/.env file and rerun this test.")
        return
        
    print(f"[OK] Found API Key: {api_key[:5]}...{api_key[-5:] if len(api_key) > 5 else ''}")

    # 2. Check health service status
    print("\n[2] Checking Health Service (will call LLM)...")
    gemini_ok, gemini_msg = await health_service.check_gemini()
    if gemini_ok:
        print(f"[OK] Health Service check passed: {gemini_msg}")
    else:
        print(f"[ERROR] Health Service check failed: {gemini_msg}")
        return

    # 3. Test Embeddings
    print("\n[3] Testing Google Generative AI Embeddings...")
    try:
        from langchain_google_genai import GoogleGenerativeAIEmbeddings
        embeddings = GoogleGenerativeAIEmbeddings(
            model="models/gemini-embedding-001",
            google_api_key=api_key
        )
        vector = await embeddings.aembed_query("Validate embeddings connectivity")
        print(f"[OK] Embeddings generated successfully! Dimension size: {len(vector)}")
    except Exception as e:
        print(f"[ERROR] Embeddings test failed: {e}")
        return

    # 4. Test Chat Model (JSON Mode)
    print("\n[4] Testing Chat Model JSON output...")
    try:
        from langchain_google_genai import ChatGoogleGenerativeAI
        llm = ChatGoogleGenerativeAI(
            model=settings.MODEL_NAME,
            google_api_key=api_key,
            temperature=0,
            model_kwargs={"response_mime_type": "application/json"}
        )
        response = await llm.ainvoke("Return a JSON object with 'status' key set to 'success' and 'model' key set to your model name.")
        print(f"[OK] LLM raw response: {response.content.strip()}")
    except Exception as e:
        print(f"[ERROR] Chat model JSON test failed: {e}")
        return

    print("\n=== SUCCESS: ALL TESTS PASSED! The Multi-Agent Research System is ready to run on Gemini 2.5! ===")

if __name__ == "__main__":
    asyncio.run(main())

import chromadb
from chromadb.config import Settings as ChromaSettings
from app.core.config import settings
from langchain_community.vectorstores import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from loguru import logger

class ChromaManager:
    """
    ChromaManager manages interactions with the persistent Chroma vector store,
    using Google Generative AI embeddings. Supports both standard similarity search
    and Maximal Marginal Relevance (MMR) search for diversity.
    """
    def __init__(self):
        logger.info("Initializing ChromaManager with Google Generative AI Embeddings")
        api_key = settings.GEMINI_API_KEY or settings.GOOGLE_API_KEY or "PLACEHOLDER_KEY"
        self.embeddings = GoogleGenerativeAIEmbeddings(
            model="models/gemini-embedding-001",
            google_api_key=api_key
        )
        try:
            self.client = chromadb.PersistentClient(path=settings.CHROMA_DB_PATH)
            logger.info("ChromaDB persistent client initialized")
        except Exception as e:
            logger.error(f"Failed to initialize ChromaDB: {e}")
            raise e

    def get_vector_store(self, collection_name: str) -> Chroma:
        """Returns the LangChain Chroma vector store instance."""
        return Chroma(
            client=self.client,
            collection_name=collection_name,
            embedding_function=self.embeddings,
        )

    def add_documents(self, collection_name: str, documents: list):
        """Adds a list of LangChain Document objects to Chroma."""
        vector_store = self.get_vector_store(collection_name)
        vector_store.add_documents(documents)
        logger.info(f"Added {len(documents)} documents to collection {collection_name}")

    def similarity_search(self, collection_name: str, query: str, k: int = 5, search_type: str = "similarity"):
        """
        Performs a search over the vector store.
        
        Args:
            collection_name (str): Collection to search.
            query (str): The search query string.
            k (int): Number of chunks to retrieve.
            search_type (str): "similarity" or "mmr".
            
        Returns:
            List[Document]: List of retrieved documents.
        """
        vector_store = self.get_vector_store(collection_name)
        if search_type == "mmr":
            logger.debug(f"Executing MMR search in Chroma for collection: {collection_name}")
            return vector_store.max_marginal_relevance_search(query, k=k)
        return vector_store.similarity_search(query, k=k)

chroma_manager = ChromaManager()

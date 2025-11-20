import os
from dotenv import load_dotenv
from urllib.parse import urlparse
import logging

# Get logger
logger = logging.getLogger('config')

class Config:
    """Configuration management for the application"""

    def __init__(self):
        # Load environment variables
        load_dotenv()

        # API keys
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.qdrant_api_key = os.getenv("QDRANT_API_KEY")

        # API endpoints
        self.qdrant_url = os.getenv("QDRANT_URL")

        # Search configuration
        self.collection_name = os.getenv("COLLECTION_NAME", "hybrid_rfp_rag")
        self.llm_model = os.getenv("LLM_MODEL", "gpt-4o")
        self.search_top_k = int(os.getenv("SEARCH_TOP_K", "5"))  # Default to 5 results

        # Validate configuration
        self.validate()

    def validate(self):
        """Validate that all required configuration is present and valid"""
        required_vars = ["openai_api_key", "qdrant_api_key", "qdrant_url"]
        missing = [var for var in required_vars if not getattr(self, var)]

        if missing:
            error_msg = f"Missing required environment variables: {', '.join(missing.upper())}"
            logger.error(error_msg)
            logger.info("Please ensure these variables are set in your .env file or Streamlit secrets")
            raise ValueError(error_msg)

        # Validate Qdrant URL format
        if self.qdrant_url:
            try:
                parsed_url = urlparse(self.qdrant_url)
                if not parsed_url.scheme or not parsed_url.netloc:
                    error_msg = f"Invalid QDRANT_URL format: '{self.qdrant_url}'. Must be a valid URL (e.g., https://your-cluster.qdrant.io)"
                    logger.error(error_msg)
                    raise ValueError(error_msg)

                if parsed_url.scheme not in ['http', 'https']:
                    error_msg = f"Invalid QDRANT_URL scheme: '{parsed_url.scheme}'. Must be 'http' or 'https'"
                    logger.error(error_msg)
                    raise ValueError(error_msg)

                logger.info(f"Qdrant URL validated: {self.qdrant_url}")

            except ValueError:
                raise
            except Exception as e:
                error_msg = f"Error validating QDRANT_URL: {str(e)}"
                logger.error(error_msg)
                raise ValueError(error_msg) 
        
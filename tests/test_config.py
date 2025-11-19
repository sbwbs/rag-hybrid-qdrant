"""
Unit tests for Config class
"""
import pytest
import os
from unittest.mock import patch
from config import Config


class TestConfig:
    """Test suite for Config class"""

    @pytest.mark.unit
    def test_init_with_all_env_vars(self, mock_env_vars):
        """Test Config initialization with all required environment variables"""
        config = Config()

        assert config.openai_api_key == "test-openai-key"
        assert config.qdrant_api_key == "test-qdrant-key"
        assert config.qdrant_url == "https://test-qdrant.example.com"
        assert config.collection_name == "test_collection"
        assert config.llm_model == "gpt-4o"
        assert config.search_top_k == 5

    @pytest.mark.unit
    def test_init_with_default_values(self):
        """Test Config initialization with default values for optional configs"""
        env_vars = {
            "OPENAI_API_KEY": "test-key",
            "QDRANT_API_KEY": "test-key",
            "QDRANT_URL": "https://test.example.com"
            # No COLLECTION_NAME, LLM_MODEL, SEARCH_TOP_K
        }

        with patch.dict(os.environ, env_vars, clear=True):
            config = Config()

            assert config.collection_name == "hybrid_rfp_rag"  # Default
            assert config.llm_model == "gpt-4o"  # Default
            assert config.search_top_k == 5  # Default

    @pytest.mark.unit
    def test_init_missing_openai_key(self):
        """Test Config initialization fails when OpenAI key is missing"""
        env_vars = {
            "QDRANT_API_KEY": "test-key",
            "QDRANT_URL": "https://test.example.com"
            # Missing OPENAI_API_KEY
        }

        with patch.dict(os.environ, env_vars, clear=True):
            with pytest.raises(ValueError, match="Missing required configuration"):
                Config()

    @pytest.mark.unit
    def test_init_missing_qdrant_key(self):
        """Test Config initialization fails when Qdrant key is missing"""
        env_vars = {
            "OPENAI_API_KEY": "test-key",
            "QDRANT_URL": "https://test.example.com"
            # Missing QDRANT_API_KEY
        }

        with patch.dict(os.environ, env_vars, clear=True):
            with pytest.raises(ValueError, match="Missing required configuration"):
                Config()

    @pytest.mark.unit
    def test_init_missing_qdrant_url(self):
        """Test Config initialization fails when Qdrant URL is missing"""
        env_vars = {
            "OPENAI_API_KEY": "test-key",
            "QDRANT_API_KEY": "test-key"
            # Missing QDRANT_URL
        }

        with patch.dict(os.environ, env_vars, clear=True):
            with pytest.raises(ValueError, match="Missing required configuration"):
                Config()

    @pytest.mark.unit
    def test_init_missing_multiple_required_vars(self):
        """Test Config initialization fails with multiple missing required vars"""
        with patch.dict(os.environ, {}, clear=True):
            with pytest.raises(ValueError, match="Missing required configuration"):
                Config()

    @pytest.mark.unit
    def test_search_top_k_converts_to_int(self):
        """Test that SEARCH_TOP_K is properly converted to integer"""
        env_vars = {
            "OPENAI_API_KEY": "test-key",
            "QDRANT_API_KEY": "test-key",
            "QDRANT_URL": "https://test.example.com",
            "SEARCH_TOP_K": "10"  # String value
        }

        with patch.dict(os.environ, env_vars, clear=True):
            config = Config()

            assert config.search_top_k == 10
            assert isinstance(config.search_top_k, int)

    @pytest.mark.unit
    def test_custom_collection_name(self):
        """Test Config with custom collection name"""
        env_vars = {
            "OPENAI_API_KEY": "test-key",
            "QDRANT_API_KEY": "test-key",
            "QDRANT_URL": "https://test.example.com",
            "COLLECTION_NAME": "custom_collection"
        }

        with patch.dict(os.environ, env_vars, clear=True):
            config = Config()

            assert config.collection_name == "custom_collection"

    @pytest.mark.unit
    def test_custom_llm_model(self):
        """Test Config with custom LLM model"""
        env_vars = {
            "OPENAI_API_KEY": "test-key",
            "QDRANT_API_KEY": "test-key",
            "QDRANT_URL": "https://test.example.com",
            "LLM_MODEL": "gpt-4-turbo"
        }

        with patch.dict(os.environ, env_vars, clear=True):
            config = Config()

            assert config.llm_model == "gpt-4-turbo"

    @pytest.mark.unit
    def test_validate_method_checks_required_fields(self):
        """Test that validate method properly checks required fields"""
        env_vars = {
            "OPENAI_API_KEY": "test-key",
            "QDRANT_API_KEY": "test-key",
            "QDRANT_URL": "https://test.example.com"
        }

        with patch.dict(os.environ, env_vars, clear=True):
            config = Config()

            # Should not raise exception
            config.validate()

            # Now remove a required field
            config.openai_api_key = None

            with pytest.raises(ValueError, match="Missing required configuration"):
                config.validate()

    @pytest.mark.unit
    def test_validate_identifies_all_missing_fields(self):
        """Test that validate identifies all missing required fields"""
        with patch.dict(os.environ, {}, clear=True):
            with pytest.raises(ValueError) as exc_info:
                Config()

            error_message = str(exc_info.value)
            assert "openai_api_key" in error_message
            assert "qdrant_api_key" in error_message
            assert "qdrant_url" in error_message

    @pytest.mark.unit
    def test_env_file_loading(self, tmp_path):
        """Test that .env file is properly loaded"""
        # Create a temporary .env file
        env_file = tmp_path / ".env"
        env_content = """
OPENAI_API_KEY=env-file-openai-key
QDRANT_API_KEY=env-file-qdrant-key
QDRANT_URL=https://env-file.example.com
COLLECTION_NAME=env_collection
LLM_MODEL=gpt-3.5-turbo
SEARCH_TOP_K=7
"""
        env_file.write_text(env_content)

        # Change to tmp directory so .env is found
        original_dir = os.getcwd()
        try:
            os.chdir(tmp_path)

            # Clear environment and reload
            with patch.dict(os.environ, {}, clear=True):
                config = Config()

                assert config.openai_api_key == "env-file-openai-key"
                assert config.qdrant_api_key == "env-file-qdrant-key"
                assert config.qdrant_url == "https://env-file.example.com"
                assert config.collection_name == "env_collection"
                assert config.llm_model == "gpt-3.5-turbo"
                assert config.search_top_k == 7
        finally:
            os.chdir(original_dir)

    @pytest.mark.unit
    def test_empty_string_values_treated_as_missing(self):
        """Test that empty string values are treated as missing"""
        env_vars = {
            "OPENAI_API_KEY": "",  # Empty string
            "QDRANT_API_KEY": "test-key",
            "QDRANT_URL": "https://test.example.com"
        }

        with patch.dict(os.environ, env_vars, clear=True):
            with pytest.raises(ValueError, match="Missing required configuration"):
                Config()

    @pytest.mark.unit
    def test_config_attributes_accessible(self, mock_env_vars):
        """Test that all config attributes are accessible"""
        config = Config()

        # Required attributes
        assert hasattr(config, 'openai_api_key')
        assert hasattr(config, 'qdrant_api_key')
        assert hasattr(config, 'qdrant_url')

        # Optional attributes with defaults
        assert hasattr(config, 'collection_name')
        assert hasattr(config, 'llm_model')
        assert hasattr(config, 'search_top_k')

    @pytest.mark.unit
    def test_config_immutability_not_enforced(self, mock_env_vars):
        """Test that config values can be modified after initialization"""
        config = Config()

        original_value = config.search_top_k
        config.search_top_k = 10

        assert config.search_top_k == 10
        assert config.search_top_k != original_value

    @pytest.mark.unit
    def test_multiple_config_instances(self, mock_env_vars):
        """Test creating multiple Config instances"""
        config1 = Config()
        config2 = Config()

        # Both should have the same values from environment
        assert config1.openai_api_key == config2.openai_api_key
        assert config1.qdrant_url == config2.qdrant_url
        assert config1.collection_name == config2.collection_name

        # But should be different instances
        assert config1 is not config2


class TestConfigIntegration:
    """Integration tests for Config class"""

    @pytest.mark.integration
    def test_config_used_throughout_application(self, mock_env_vars):
        """Test that Config can be used across different modules"""
        config = Config()

        # Config should work with search engine initialization
        from search_engine import HybridSearchEngine
        with patch('search_engine.OpenAI'), \
             patch('search_engine.QdrantClient'), \
             patch('search_engine.SparseTextEmbedding'):

            engine = HybridSearchEngine(config)
            assert engine.collection_name == config.collection_name
            assert engine.llm_model == config.llm_model

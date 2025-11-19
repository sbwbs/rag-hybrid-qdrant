"""
Unit tests for HybridSearchEngine class
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
from search_engine import HybridSearchEngine


class TestHybridSearchEngine:
    """Test suite for HybridSearchEngine"""

    @pytest.mark.unit
    def test_init(self, mock_search_engine):
        """Test HybridSearchEngine initialization"""
        assert mock_search_engine is not None
        assert isinstance(mock_search_engine, HybridSearchEngine)
        assert mock_search_engine.collection_name == "test_collection"
        assert mock_search_engine.llm_model == "gpt-4o"

    @pytest.mark.unit
    def test_setup_collection_creates_when_not_exists(self, mock_config, mock_qdrant_client):
        """Test collection creation when it doesn't exist"""
        mock_qdrant_client.collection_exists.return_value = False

        with patch('search_engine.OpenAI'), \
             patch('search_engine.QdrantClient', return_value=mock_qdrant_client), \
             patch('search_engine.SparseTextEmbedding'):

            engine = HybridSearchEngine(mock_config)

            mock_qdrant_client.collection_exists.assert_called_once()
            mock_qdrant_client.create_collection.assert_called_once()

    @pytest.mark.unit
    def test_setup_collection_skips_when_exists(self, mock_config, mock_qdrant_client):
        """Test collection setup skips creation when collection exists"""
        mock_qdrant_client.collection_exists.return_value = True

        with patch('search_engine.OpenAI'), \
             patch('search_engine.QdrantClient', return_value=mock_qdrant_client), \
             patch('search_engine.SparseTextEmbedding'):

            engine = HybridSearchEngine(mock_config)

            mock_qdrant_client.collection_exists.assert_called_once()
            mock_qdrant_client.create_collection.assert_not_called()

    @pytest.mark.unit
    def test_get_dense_embedding(self, mock_search_engine):
        """Test dense embedding generation"""
        text = "What is our security policy?"
        embedding = mock_search_engine.get_dense_embedding(text)

        assert embedding is not None
        assert isinstance(embedding, list)
        assert len(embedding) == 512
        mock_search_engine.openai_client.embeddings.create.assert_called_once()

    @pytest.mark.unit
    def test_get_dense_embedding_removes_newlines(self, mock_search_engine):
        """Test that newlines are removed from text before embedding"""
        text = "What is\nour\nsecurity policy?"
        mock_search_engine.get_dense_embedding(text)

        # Check that the call was made with text without newlines
        call_args = mock_search_engine.openai_client.embeddings.create.call_args
        assert "\n" not in call_args.kwargs['input'][0]

    @pytest.mark.unit
    def test_get_dense_embedding_handles_error(self, mock_search_engine):
        """Test error handling in dense embedding generation"""
        mock_search_engine.openai_client.embeddings.create.side_effect = Exception("API Error")

        with pytest.raises(Exception, match="API Error"):
            mock_search_engine.get_dense_embedding("test text")

    @pytest.mark.unit
    def test_get_sparse_embedding(self, mock_search_engine):
        """Test sparse embedding generation"""
        text = "What is our security policy?"
        embedding = mock_search_engine.get_sparse_embedding(text)

        assert embedding is not None
        assert hasattr(embedding, 'indices')
        assert hasattr(embedding, 'values')

    @pytest.mark.unit
    def test_get_sparse_embedding_handles_error(self, mock_search_engine):
        """Test error handling in sparse embedding generation"""
        mock_search_engine.sparse_model.embed.side_effect = Exception("Model Error")

        with pytest.raises(Exception, match="Model Error"):
            mock_search_engine.get_sparse_embedding("test text")

    @pytest.mark.unit
    def test_index_document(self, mock_search_engine, sample_document):
        """Test indexing a single document"""
        result = mock_search_engine.index_document(sample_document)

        assert result is not None
        mock_search_engine.qdrant_client.upsert.assert_called_once()

    @pytest.mark.unit
    def test_index_document_generates_id_if_missing(self, mock_search_engine):
        """Test that document ID is generated if not provided"""
        doc = {
            "question": "What is the question?",
            "answer": "This is the answer"
        }
        result = mock_search_engine.index_document(doc)

        # Should generate a UUID
        assert result is not None
        assert isinstance(result, str)

    @pytest.mark.unit
    def test_index_document_uses_provided_id(self, mock_search_engine):
        """Test that provided document ID is used"""
        doc = {
            "id": "custom-id-123",
            "question": "What is the question?",
            "answer": "This is the answer"
        }
        result = mock_search_engine.index_document(doc)

        assert result == "custom-id-123"

    @pytest.mark.unit
    def test_index_document_handles_optional_fields(self, mock_search_engine, sample_document):
        """Test indexing document with all optional fields"""
        result = mock_search_engine.index_document(sample_document)

        # Verify upsert was called with correct metadata
        call_args = mock_search_engine.qdrant_client.upsert.call_args
        point = call_args.kwargs['points'][0]
        assert point.payload['summary'] == sample_document['summary']
        assert point.payload['answer_type'] == sample_document['answer_type']
        assert point.payload['date'] == sample_document['date']

    @pytest.mark.unit
    def test_bulk_index_documents(self, mock_search_engine, sample_documents):
        """Test bulk indexing multiple documents"""
        result = mock_search_engine.bulk_index_documents(sample_documents)

        assert result == 3
        mock_search_engine.qdrant_client.upsert.assert_called_once()

        # Verify all documents were included
        call_args = mock_search_engine.qdrant_client.upsert.call_args
        points = call_args.kwargs['points']
        assert len(points) == 3

    @pytest.mark.unit
    def test_bulk_index_documents_empty_list(self, mock_search_engine):
        """Test bulk indexing with empty list"""
        result = mock_search_engine.bulk_index_documents([])

        assert result == 0
        mock_search_engine.qdrant_client.upsert.assert_called_once_with(
            collection_name="test_collection",
            points=[]
        )

    @pytest.mark.unit
    def test_hybrid_search(self, mock_search_engine):
        """Test hybrid search functionality"""
        query = "What is our security policy?"
        results = mock_search_engine.hybrid_search(query, top_k=5)

        assert results is not None
        assert isinstance(results, list)
        assert len(results) == 2  # Based on mock setup

        # Verify result structure
        for result in results:
            assert 'id' in result
            assert 'score' in result
            assert 'payload' in result

    @pytest.mark.unit
    def test_hybrid_search_custom_top_k(self, mock_search_engine):
        """Test hybrid search with custom top_k parameter"""
        query = "What is our policy?"
        results = mock_search_engine.hybrid_search(query, top_k=3)

        # Verify query_points was called with correct limit
        call_args = mock_search_engine.qdrant_client.query_points.call_args
        assert call_args.kwargs['limit'] == 3

    @pytest.mark.unit
    def test_generate_answer_with_results(self, mock_search_engine):
        """Test answer generation with search results"""
        query = "What is our security policy?"
        search_results = [
            {
                'id': 'test-1',
                'score': 0.95,
                'payload': {
                    'question': 'What is our security?',
                    'answer': 'We use encryption',
                    'summary': 'Security',
                    'answer_type': 'security',
                    'date': '2024-01-01'
                }
            }
        ]

        result = mock_search_engine.generate_answer(query, search_results, top_k=5)

        assert result is not None
        assert 'answer' in result
        assert 'confidence' in result
        assert 'confidence_breakdown' in result
        assert isinstance(result['confidence'], float)
        assert 0 <= result['confidence'] <= 1

    @pytest.mark.unit
    def test_generate_answer_no_results(self, mock_search_engine):
        """Test answer generation with no search results"""
        query = "What is the question?"
        result = mock_search_engine.generate_answer(query, [], top_k=5)

        assert result['answer'] == "No relevant information found."
        assert result['confidence'] == 0.0
        assert result['confidence_breakdown']['relevance'] == 0.0

    @pytest.mark.unit
    def test_generate_answer_confidence_breakdown(self, mock_search_engine):
        """Test that confidence breakdown includes all components"""
        query = "What is security?"
        search_results = [
            {
                'id': 'test-1',
                'score': 0.95,
                'payload': {
                    'question': 'What is security?',
                    'answer': 'Encryption',
                    'summary': 'Security',
                    'answer_type': 'security',
                    'date': '2024-01-01'
                }
            }
        ]

        result = mock_search_engine.generate_answer(query, search_results)

        breakdown = result['confidence_breakdown']
        assert 'relevance' in breakdown
        assert 'diversity' in breakdown
        assert 'agreement' in breakdown
        assert 'coverage' in breakdown

        # All components should be between 0 and 1
        for value in breakdown.values():
            assert 0 <= value <= 1

    @pytest.mark.unit
    def test_search_and_answer_complete_pipeline(self, mock_search_engine):
        """Test complete search and answer pipeline"""
        query = "What is our security policy?"
        result = mock_search_engine.search_and_answer(query, top_k=5)

        assert result is not None
        assert 'query' in result
        assert 'search_results' in result
        assert 'answer' in result
        assert 'confidence' in result
        assert 'confidence_breakdown' in result

        assert result['query'] == query
        assert isinstance(result['search_results'], list)
        assert isinstance(result['answer'], str)

    @pytest.mark.unit
    def test_index_documents_from_csv(self, mock_search_engine, sample_csv_file):
        """Test indexing documents directly from CSV"""
        result = mock_search_engine.index_documents_from_csv(sample_csv_file)

        assert result['success'] is True
        assert result['indexed_count'] == 3
        assert result['total_processed'] == 3
        assert 'message' in result

    @pytest.mark.unit
    def test_index_documents_from_csv_file_not_found(self, mock_search_engine):
        """Test CSV indexing with non-existent file"""
        result = mock_search_engine.index_documents_from_csv("/nonexistent/file.csv")

        assert result['success'] is False
        assert result['indexed_count'] == 0
        assert 'error' in result
        assert result['error'] == "File not found"

    @pytest.mark.unit
    def test_index_documents_from_csv_invalid_csv(self, mock_search_engine, tmp_path):
        """Test CSV indexing with invalid CSV format"""
        csv_file = tmp_path / "invalid.csv"
        csv_file.write_text("not,proper\ncsv,format,missing,answer\n")

        result = mock_search_engine.index_documents_from_csv(str(csv_file))

        assert result['success'] is False
        assert result['indexed_count'] == 0


class TestHybridSearchEngineIntegration:
    """Integration tests for HybridSearchEngine requiring mocked external services"""

    @pytest.mark.integration
    @pytest.mark.requires_api
    def test_full_document_lifecycle(self, mock_search_engine, sample_document):
        """Test complete document lifecycle: index, search, answer"""
        # Index document
        doc_id = mock_search_engine.index_document(sample_document)
        assert doc_id is not None

        # Search for document
        results = mock_search_engine.hybrid_search(sample_document['question'])
        assert len(results) > 0

        # Generate answer
        answer_result = mock_search_engine.search_and_answer(sample_document['question'])
        assert answer_result['answer'] is not None
        assert answer_result['confidence'] > 0

    @pytest.mark.integration
    @pytest.mark.requires_api
    def test_bulk_index_and_search(self, mock_search_engine, sample_documents):
        """Test bulk indexing followed by search"""
        # Bulk index
        count = mock_search_engine.bulk_index_documents(sample_documents)
        assert count == len(sample_documents)

        # Search across indexed documents
        for doc in sample_documents:
            results = mock_search_engine.hybrid_search(doc['question'], top_k=3)
            assert len(results) > 0

"""
Unit tests for DocumentProcessor class
"""
import pytest
import json
import pandas as pd
from pathlib import Path
from document_processor import DocumentProcessor


class TestDocumentProcessor:
    """Test suite for DocumentProcessor"""

    def test_init(self, document_processor):
        """Test DocumentProcessor initialization"""
        assert document_processor is not None
        assert isinstance(document_processor, DocumentProcessor)

    @pytest.mark.unit
    def test_validate_document_valid(self, document_processor, sample_document):
        """Test validation of a valid document"""
        assert document_processor.validate_document(sample_document) is True

    @pytest.mark.unit
    def test_validate_document_missing_question(self, document_processor):
        """Test validation fails when question is missing"""
        invalid_doc = {
            "answer": "This is an answer",
            "summary": "Summary"
        }
        assert document_processor.validate_document(invalid_doc) is False

    @pytest.mark.unit
    def test_validate_document_missing_answer(self, document_processor):
        """Test validation fails when answer is missing"""
        invalid_doc = {
            "question": "What is the question?",
            "summary": "Summary"
        }
        assert document_processor.validate_document(invalid_doc) is False

    @pytest.mark.unit
    def test_validate_document_empty_question(self, document_processor):
        """Test validation fails when question is empty"""
        invalid_doc = {
            "question": "",
            "answer": "This is an answer"
        }
        assert document_processor.validate_document(invalid_doc) is False

    @pytest.mark.unit
    def test_validate_document_empty_answer(self, document_processor):
        """Test validation fails when answer is empty"""
        invalid_doc = {
            "question": "What is the question?",
            "answer": ""
        }
        assert document_processor.validate_document(invalid_doc) is False

    @pytest.mark.unit
    def test_validate_document_wrong_type_question(self, document_processor):
        """Test validation fails when question is not a string"""
        invalid_doc = {
            "question": 123,
            "answer": "This is an answer"
        }
        assert document_processor.validate_document(invalid_doc) is False

    @pytest.mark.unit
    def test_validate_document_wrong_type_answer(self, document_processor):
        """Test validation fails when answer is not a string"""
        invalid_doc = {
            "question": "What is the question?",
            "answer": 123
        }
        assert document_processor.validate_document(invalid_doc) is False

    @pytest.mark.unit
    def test_validate_document_optional_fields_valid(self, document_processor):
        """Test validation passes with valid optional fields"""
        doc = {
            "question": "What is the question?",
            "answer": "This is an answer",
            "summary": "Summary text",
            "answer_type": "general",
            "date": "2024-01-01"
        }
        assert document_processor.validate_document(doc) is True

    @pytest.mark.unit
    def test_validate_document_optional_fields_invalid_type(self, document_processor):
        """Test validation fails when optional field has wrong type"""
        doc = {
            "question": "What is the question?",
            "answer": "This is an answer",
            "summary": 123  # Should be string
        }
        assert document_processor.validate_document(doc) is False

    @pytest.mark.unit
    def test_clean_document_strips_whitespace(self, document_processor):
        """Test that clean_document strips whitespace"""
        doc = {
            "question": "  What is the question?  ",
            "answer": "  This is an answer  ",
            "summary": "  Summary  "
        }
        cleaned = document_processor.clean_document(doc)
        assert cleaned["question"] == "What is the question?"
        assert cleaned["answer"] == "This is an answer"
        assert cleaned["summary"] == "Summary"

    @pytest.mark.unit
    def test_clean_document_adds_defaults(self, document_processor):
        """Test that clean_document adds default values for optional fields"""
        doc = {
            "question": "What is the question?",
            "answer": "This is an answer"
        }
        cleaned = document_processor.clean_document(doc)
        assert cleaned["summary"] == ""
        assert cleaned["answer_type"] == "general"
        assert cleaned["date"] == ""

    @pytest.mark.unit
    def test_clean_document_preserves_existing_optional_fields(self, document_processor):
        """Test that clean_document preserves existing optional fields"""
        doc = {
            "question": "What is the question?",
            "answer": "This is an answer",
            "summary": "Custom summary",
            "answer_type": "security",
            "date": "2024-01-01"
        }
        cleaned = document_processor.clean_document(doc)
        assert cleaned["summary"] == "Custom summary"
        assert cleaned["answer_type"] == "security"
        assert cleaned["date"] == "2024-01-01"

    @pytest.mark.unit
    def test_validate_and_clean_multiple_documents(self, document_processor, sample_documents):
        """Test validation and cleaning of multiple documents"""
        result = document_processor.validate_and_clean(sample_documents)
        assert len(result) == 3
        assert all(doc["question"] for doc in result)
        assert all(doc["answer"] for doc in result)

    @pytest.mark.unit
    def test_validate_and_clean_filters_invalid_documents(self, document_processor):
        """Test that invalid documents are filtered out"""
        documents = [
            {"question": "Valid question?", "answer": "Valid answer"},
            {"question": "Missing answer?"},  # Invalid
            {"answer": "Missing question"},  # Invalid
            {"question": "Another valid?", "answer": "Another answer"}
        ]
        result = document_processor.validate_and_clean(documents)
        assert len(result) == 2
        assert result[0]["question"] == "Valid question?"
        assert result[1]["question"] == "Another valid?"

    @pytest.mark.unit
    def test_process_json_file_valid(self, document_processor, sample_json_file):
        """Test processing a valid JSON file"""
        result = document_processor.process_json_file(sample_json_file)
        assert len(result) == 3
        assert all("question" in doc for doc in result)
        assert all("answer" in doc for doc in result)

    @pytest.mark.unit
    def test_process_json_file_missing_documents_key(self, document_processor, tmp_path):
        """Test processing JSON file missing 'documents' key"""
        json_file = tmp_path / "invalid.json"
        with open(json_file, 'w') as f:
            json.dump({"data": []}, f)

        with pytest.raises(ValueError, match="Invalid JSON format"):
            document_processor.process_json_file(str(json_file))

    @pytest.mark.unit
    def test_process_json_file_malformed_json(self, document_processor, malformed_json_file):
        """Test processing malformed JSON file"""
        with pytest.raises(ValueError, match="Invalid JSON file"):
            document_processor.process_json_file(malformed_json_file)

    @pytest.mark.unit
    def test_process_json_file_not_found(self, document_processor):
        """Test processing non-existent JSON file"""
        with pytest.raises(FileNotFoundError):
            document_processor.process_json_file("/nonexistent/file.json")

    @pytest.mark.unit
    def test_process_csv_file_valid(self, document_processor, sample_csv_file):
        """Test processing a valid CSV file"""
        result = document_processor.process_csv_file(sample_csv_file)
        assert len(result) == 3
        assert all("question" in doc for doc in result)
        assert all("answer" in doc for doc in result)

    @pytest.mark.unit
    def test_process_csv_file_missing_required_columns(self, document_processor, tmp_path):
        """Test processing CSV file missing required columns"""
        csv_file = tmp_path / "invalid.csv"
        df = pd.DataFrame({
            "question": ["What?"],
            # Missing "answer" column
        })
        df.to_csv(csv_file, index=False)

        with pytest.raises(ValueError, match="Missing required columns"):
            document_processor.process_csv_file(str(csv_file))

    @pytest.mark.unit
    def test_process_csv_file_empty(self, document_processor, tmp_path):
        """Test processing empty CSV file"""
        csv_file = tmp_path / "empty.csv"
        csv_file.write_text("question,answer\n")

        with pytest.raises(ValueError, match="CSV file is empty"):
            document_processor.process_csv_file(str(csv_file))

    @pytest.mark.unit
    def test_process_csv_file_not_found(self, document_processor):
        """Test processing non-existent CSV file"""
        with pytest.raises(FileNotFoundError):
            document_processor.process_csv_file("/nonexistent/file.csv")

    @pytest.mark.unit
    def test_process_csv_file_with_optional_columns(self, document_processor, tmp_path):
        """Test processing CSV with all optional columns"""
        csv_file = tmp_path / "full.csv"
        df = pd.DataFrame({
            "question": ["What is security?"],
            "answer": ["We use encryption"],
            "summary": ["Security info"],
            "answer_type": ["security"],
            "date": ["2024-01-01"],
            "id": ["custom-id-123"]
        })
        df.to_csv(csv_file, index=False)

        result = document_processor.process_csv_file(str(csv_file))
        assert len(result) == 1
        assert result[0]["summary"] == "Security info"
        assert result[0]["answer_type"] == "security"
        assert result[0]["date"] == "2024-01-01"

    @pytest.mark.unit
    def test_process_csv_file_filters_invalid_rows(self, document_processor, tmp_path):
        """Test that invalid CSV rows are filtered out"""
        csv_file = tmp_path / "mixed.csv"
        df = pd.DataFrame({
            "question": ["Valid question?", "", "Another valid?", None],
            "answer": ["Valid answer", "Answer", "Another answer", "Answer"]
        })
        df.to_csv(csv_file, index=False)

        result = document_processor.process_csv_file(str(csv_file))
        # Should only get valid rows (rows 0 and 2)
        assert len(result) == 2

    @pytest.mark.unit
    def test_process_csv_file_handles_encoding(self, document_processor, tmp_path):
        """Test CSV processing handles different encodings"""
        csv_file = tmp_path / "encoded.csv"
        df = pd.DataFrame({
            "question": ["What is the policy?"],
            "answer": ["Standard answer"]
        })
        # Save with UTF-8
        df.to_csv(csv_file, index=False, encoding='utf-8')

        result = document_processor.process_csv_file(str(csv_file))
        assert len(result) == 1
        assert result[0]["question"] == "What is the policy?"

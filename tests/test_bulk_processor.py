"""
Unit tests for BulkProcessor class
"""
import pytest
import pandas as pd
from pathlib import Path
from bulk_processor import BulkProcessor
from unittest.mock import Mock, patch


class TestBulkProcessor:
    """Test suite for BulkProcessor"""

    @pytest.mark.unit
    def test_init_with_valid_search_engine(self, mock_search_engine):
        """Test BulkProcessor initialization with valid search engine"""
        processor = BulkProcessor(mock_search_engine)
        assert processor is not None
        assert processor.search_engine == mock_search_engine

    @pytest.mark.unit
    def test_init_without_search_engine(self):
        """Test BulkProcessor initialization fails without search engine"""
        with pytest.raises(ValueError, match="Search engine is required"):
            BulkProcessor(None)

    @pytest.mark.unit
    def test_validate_input_file_csv_valid(self, mock_bulk_processor, sample_questions_csv):
        """Test validation of valid CSV file"""
        result = mock_bulk_processor.validate_input_file(sample_questions_csv)

        assert result['is_valid'] is True
        assert 'questions' in result
        assert result['total_questions'] == 3
        assert len(result['questions']) == 3

    @pytest.mark.unit
    def test_validate_input_file_excel_valid(self, mock_bulk_processor, tmp_path):
        """Test validation of valid Excel file"""
        excel_file = tmp_path / "questions.xlsx"
        df = pd.DataFrame({
            'question': ['What is security?', 'What are terms?', 'How to contact?']
        })
        df.to_excel(excel_file, index=False)

        result = mock_bulk_processor.validate_input_file(str(excel_file))

        assert result['is_valid'] is True
        assert result['total_questions'] == 3

    @pytest.mark.unit
    def test_validate_input_file_not_found(self, mock_bulk_processor):
        """Test validation with non-existent file"""
        result = mock_bulk_processor.validate_input_file("/nonexistent/file.csv")

        assert result['is_valid'] is False
        assert 'error' in result
        assert 'does not exist' in result['error']

    @pytest.mark.unit
    def test_validate_input_file_unsupported_format(self, mock_bulk_processor, tmp_path):
        """Test validation with unsupported file format"""
        txt_file = tmp_path / "questions.txt"
        txt_file.write_text("question\nWhat is this?")

        result = mock_bulk_processor.validate_input_file(str(txt_file))

        assert result['is_valid'] is False
        assert 'Unsupported file format' in result['error']

    @pytest.mark.unit
    def test_validate_input_file_empty_csv(self, mock_bulk_processor, tmp_path):
        """Test validation with empty CSV file"""
        csv_file = tmp_path / "empty.csv"
        csv_file.write_text("question\n")

        result = mock_bulk_processor.validate_input_file(str(csv_file))

        assert result['is_valid'] is False
        assert 'empty' in result['error'].lower()

    @pytest.mark.unit
    def test_validate_input_file_missing_question_column(self, mock_bulk_processor, tmp_path):
        """Test validation with CSV missing question column"""
        csv_file = tmp_path / "invalid.csv"
        df = pd.DataFrame({
            'query': ['What is this?', 'How does it work?']  # Wrong column name
        })
        df.to_csv(csv_file, index=False)

        result = mock_bulk_processor.validate_input_file(str(csv_file))

        assert result['is_valid'] is False
        assert 'Missing required columns' in result['error']

    @pytest.mark.unit
    def test_validate_input_file_too_many_questions(self, mock_bulk_processor, tmp_path):
        """Test validation with file exceeding question limit"""
        csv_file = tmp_path / "too_many.csv"
        questions = [f"Question {i}?" for i in range(1001)]
        df = pd.DataFrame({'question': questions})
        df.to_csv(csv_file, index=False)

        result = mock_bulk_processor.validate_input_file(str(csv_file))

        assert result['is_valid'] is False
        assert 'exceeds limit' in result['error']
        assert '1000' in result['error']

    @pytest.mark.unit
    def test_validate_input_file_removes_empty_questions(self, mock_bulk_processor, tmp_path):
        """Test that empty questions are removed during validation"""
        csv_file = tmp_path / "with_empty.csv"
        df = pd.DataFrame({
            'question': ['Valid question?', '', '   ', 'Another valid?', None]
        })
        df.to_csv(csv_file, index=False)

        result = mock_bulk_processor.validate_input_file(str(csv_file))

        assert result['is_valid'] is True
        assert result['total_questions'] == 2  # Only 2 valid questions

    @pytest.mark.unit
    def test_validate_input_file_no_valid_questions_after_cleaning(self, mock_bulk_processor, tmp_path):
        """Test validation when no valid questions remain after cleaning"""
        csv_file = tmp_path / "all_empty.csv"
        df = pd.DataFrame({
            'question': ['', '   ', None]
        })
        df.to_csv(csv_file, index=False)

        result = mock_bulk_processor.validate_input_file(str(csv_file))

        assert result['is_valid'] is False
        assert 'No valid questions' in result['error']

    @pytest.mark.unit
    def test_process_questions_single_question(self, mock_bulk_processor):
        """Test processing a single question"""
        questions = [{'question': 'What is our security policy?'}]

        results = mock_bulk_processor.process_questions(questions, max_workers=1)

        assert len(results) == 1
        assert results[0]['question'] == 'What is our security policy?'
        assert 'answer' in results[0]
        assert 'confidence' in results[0]
        assert results[0]['status'] == 'success'

    @pytest.mark.unit
    def test_process_questions_multiple_questions(self, mock_bulk_processor):
        """Test processing multiple questions"""
        questions = [
            {'question': 'What is security?'},
            {'question': 'What are terms?'},
            {'question': 'How to contact?'}
        ]

        results = mock_bulk_processor.process_questions(questions, max_workers=2)

        assert len(results) == 3
        assert all(r['status'] == 'success' for r in results)
        assert all('answer' in r for r in results)
        assert all('confidence' in r for r in results)

    @pytest.mark.unit
    def test_process_questions_parallel_execution(self, mock_bulk_processor):
        """Test that questions are processed in parallel"""
        questions = [{'question': f'Question {i}?'} for i in range(5)]

        results = mock_bulk_processor.process_questions(questions, max_workers=3)

        # All questions should be processed
        assert len(results) == 5

        # Order should be preserved (sorted to match input order)
        for i, result in enumerate(results):
            assert result['question'] == f'Question {i}?'

    @pytest.mark.unit
    def test_process_questions_handles_errors(self, mock_search_engine):
        """Test error handling during question processing"""
        # Make search_and_answer raise an exception
        mock_search_engine.search_and_answer.side_effect = Exception("Processing error")

        processor = BulkProcessor(mock_search_engine)
        questions = [{'question': 'What is this?'}]

        results = processor.process_questions(questions)

        assert len(results) == 1
        assert results[0]['status'] == 'error'
        assert results[0]['answer'] is None
        assert results[0]['confidence'] == 0.0
        assert 'error_message' in results[0]

    @pytest.mark.unit
    def test_process_questions_includes_source_documents(self, mock_bulk_processor):
        """Test that results include source documents"""
        questions = [{'question': 'What is security?'}]

        results = mock_bulk_processor.process_questions(questions)

        assert len(results) == 1
        assert 'source_documents' in results[0]
        assert isinstance(results[0]['source_documents'], list)

    @pytest.mark.unit
    def test_process_questions_includes_confidence_breakdown(self, mock_bulk_processor):
        """Test that results include confidence breakdown"""
        questions = [{'question': 'What is security?'}]

        results = mock_bulk_processor.process_questions(questions)

        assert len(results) == 1
        assert 'confidence_breakdown' in results[0]

    @pytest.mark.unit
    def test_export_results_csv(self, mock_bulk_processor, tmp_path):
        """Test exporting results to CSV format"""
        results = [
            {
                'question': 'What is security?',
                'answer': 'We use encryption',
                'confidence': 0.95,
                'confidence_breakdown': {'relevance': 0.9},
                'source_documents': [{'content': 'doc1'}],
                'status': 'success'
            }
        ]

        with patch('bulk_processor.Path.mkdir'):
            export_result = mock_bulk_processor.export_results(results, format='csv')

        assert 'file_name' in export_result
        assert export_result['file_name'].endswith('.csv')
        assert 'file_data' in export_result
        assert export_result['mime_type'] == 'text/csv'

    @pytest.mark.unit
    def test_export_results_excel(self, mock_bulk_processor, tmp_path):
        """Test exporting results to Excel format"""
        results = [
            {
                'question': 'What is security?',
                'answer': 'We use encryption',
                'confidence': 0.95,
                'confidence_breakdown': {'relevance': 0.9},
                'source_documents': [{'content': 'doc1'}],
                'status': 'success'
            }
        ]

        with patch('bulk_processor.Path.mkdir'):
            export_result = mock_bulk_processor.export_results(results, format='excel')

        assert 'file_name' in export_result
        assert export_result['file_name'].endswith('.excel')
        assert 'file_data' in export_result
        assert 'openxmlformats' in export_result['mime_type']

    @pytest.mark.unit
    def test_export_results_converts_json_fields(self, mock_bulk_processor):
        """Test that JSON fields are properly serialized during export"""
        results = [
            {
                'question': 'What is security?',
                'answer': 'Encryption',
                'confidence': 0.95,
                'confidence_breakdown': {'relevance': 0.9, 'coverage': 0.85},
                'source_documents': [{'content': 'doc1', 'score': 0.95}],
                'status': 'success'
            }
        ]

        with patch('bulk_processor.Path.mkdir'):
            export_result = mock_bulk_processor.export_results(results, format='csv')

        # Verify file_data contains serialized JSON
        file_data = export_result['file_data'].decode('utf-8')
        assert 'relevance' in file_data or '{' in file_data  # JSON serialization

    @pytest.mark.unit
    def test_export_results_handles_multiple_results(self, mock_bulk_processor):
        """Test exporting multiple results"""
        results = [
            {
                'question': f'Question {i}?',
                'answer': f'Answer {i}',
                'confidence': 0.9,
                'confidence_breakdown': None,
                'source_documents': [],
                'status': 'success'
            }
            for i in range(5)
        ]

        with patch('bulk_processor.Path.mkdir'):
            export_result = mock_bulk_processor.export_results(results, format='csv')

        file_data = export_result['file_data'].decode('utf-8')
        lines = file_data.strip().split('\n')
        # Should have header + 5 data rows
        assert len(lines) == 6


class TestBulkProcessorIntegration:
    """Integration tests for BulkProcessor"""

    @pytest.mark.integration
    def test_full_bulk_processing_workflow(self, mock_bulk_processor, sample_questions_csv):
        """Test complete bulk processing workflow"""
        # Validate file
        validation = mock_bulk_processor.validate_input_file(sample_questions_csv)
        assert validation['is_valid'] is True

        # Process questions
        results = mock_bulk_processor.process_questions(
            validation['questions'],
            max_workers=2
        )
        assert len(results) == validation['total_questions']
        assert all(r['status'] == 'success' for r in results)

        # Export results
        with patch('bulk_processor.Path.mkdir'):
            export = mock_bulk_processor.export_results(results, format='csv')
        assert export['file_data'] is not None

    @pytest.mark.integration
    @pytest.mark.slow
    def test_large_batch_processing(self, mock_bulk_processor, tmp_path):
        """Test processing a large batch of questions"""
        # Create file with 100 questions
        csv_file = tmp_path / "large_batch.csv"
        questions = [f"Question {i}?" for i in range(100)]
        df = pd.DataFrame({'question': questions})
        df.to_csv(csv_file, index=False)

        # Validate
        validation = mock_bulk_processor.validate_input_file(str(csv_file))
        assert validation['is_valid'] is True
        assert validation['total_questions'] == 100

        # Process with higher worker count
        results = mock_bulk_processor.process_questions(
            validation['questions'],
            max_workers=10
        )
        assert len(results) == 100

    @pytest.mark.integration
    def test_bulk_processing_with_mixed_success_and_errors(self, mock_search_engine):
        """Test bulk processing with some successful and some failed questions"""
        # Mock search_and_answer to fail for specific questions
        def mock_search_side_effect(question):
            if "error" in question.lower():
                raise Exception("Simulated error")
            return {
                'query': question,
                'search_results': [],
                'answer': 'Test answer',
                'confidence': 0.8,
                'confidence_breakdown': {}
            }

        mock_search_engine.search_and_answer.side_effect = mock_search_side_effect

        processor = BulkProcessor(mock_search_engine)
        questions = [
            {'question': 'Valid question 1?'},
            {'question': 'This will error'},
            {'question': 'Valid question 2?'}
        ]

        results = processor.process_questions(questions)

        assert len(results) == 3
        assert results[0]['status'] == 'success'
        assert results[1]['status'] == 'error'
        assert results[2]['status'] == 'success'

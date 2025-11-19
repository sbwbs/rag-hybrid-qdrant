# Test Suite Documentation

This directory contains the comprehensive test suite for the RAG Hybrid Qdrant application.

## 📋 Table of Contents

- [Installation](#installation)
- [Running Tests](#running-tests)
- [Test Organization](#test-organization)
- [Test Markers](#test-markers)
- [Coverage Reports](#coverage-reports)
- [Writing New Tests](#writing-new-tests)
- [Continuous Integration](#continuous-integration)

## 🚀 Installation

### Install Test Dependencies

```bash
# Install all dependencies including test dependencies
pip install -r requirements.txt

# Or install just test dependencies
pip install pytest pytest-cov pytest-mock pytest-asyncio
```

### Verify Installation

```bash
pytest --version
```

## 🧪 Running Tests

### Run All Tests

```bash
# From project root directory
pytest

# With verbose output
pytest -v

# With detailed output including print statements
pytest -vv -s
```

### Run Specific Test Files

```bash
# Run tests for a specific module
pytest tests/test_document_processor.py
pytest tests/test_search_engine.py
pytest tests/test_bulk_processor.py
pytest tests/test_config.py
```

### Run Specific Test Classes or Functions

```bash
# Run a specific test class
pytest tests/test_document_processor.py::TestDocumentProcessor

# Run a specific test function
pytest tests/test_document_processor.py::TestDocumentProcessor::test_validate_document_valid
```

### Run Tests by Marker

```bash
# Run only unit tests (fast, no external dependencies)
pytest -m unit

# Run only integration tests
pytest -m integration

# Run tests that don't require API access
pytest -m "not requires_api"

# Run fast tests only (exclude slow tests)
pytest -m "not slow"
```

### Run Tests with Coverage

```bash
# Run with coverage report
pytest --cov

# Generate HTML coverage report
pytest --cov --cov-report=html

# Then open the report
open htmlcov/index.html  # macOS
xdg-open htmlcov/index.html  # Linux
start htmlcov/index.html  # Windows
```

### Run Tests in Parallel (faster)

```bash
# Install pytest-xdist first
pip install pytest-xdist

# Run tests in parallel with auto-detect CPUs
pytest -n auto

# Run with specific number of workers
pytest -n 4
```

## 📁 Test Organization

### Test Structure

```
tests/
├── __init__.py                    # Test package initialization
├── conftest.py                    # Shared fixtures and configuration
├── test_config.py                 # Tests for config.py
├── test_document_processor.py     # Tests for document_processor.py
├── test_search_engine.py          # Tests for search_engine.py
├── test_bulk_processor.py         # Tests for bulk_processor.py
├── test_data/                     # Test data files (auto-generated)
└── README.md                      # This file
```

### Test File Naming Convention

- All test files start with `test_`
- Test files mirror the module they test (e.g., `test_config.py` tests `config.py`)
- Test classes start with `Test` (e.g., `TestDocumentProcessor`)
- Test functions start with `test_` (e.g., `test_validate_document_valid`)

## 🏷️ Test Markers

Tests are organized using pytest markers for easy filtering:

### Available Markers

| Marker | Description | Example Usage |
|--------|-------------|---------------|
| `@pytest.mark.unit` | Fast unit tests, no external dependencies | `pytest -m unit` |
| `@pytest.mark.integration` | Tests multiple components together | `pytest -m integration` |
| `@pytest.mark.slow` | Tests that take >5 seconds | `pytest -m "not slow"` |
| `@pytest.mark.requires_api` | Tests requiring OpenAI/Qdrant APIs | `pytest -m "not requires_api"` |

### Examples

```python
# Unit test - fast, isolated
@pytest.mark.unit
def test_validate_document_valid(document_processor, sample_document):
    assert document_processor.validate_document(sample_document) is True

# Integration test - tests multiple components
@pytest.mark.integration
def test_full_bulk_processing_workflow(mock_bulk_processor, sample_questions_csv):
    # Test complete workflow
    pass

# Slow test - might take several seconds
@pytest.mark.slow
def test_large_batch_processing(mock_bulk_processor):
    # Process 100 questions
    pass

# Requires API - needs external services
@pytest.mark.requires_api
def test_with_real_openai_api(search_engine):
    # Calls actual OpenAI API
    pass
```

## 📊 Coverage Reports

### Generate Coverage Report

```bash
# Terminal report with missing lines
pytest --cov --cov-report=term-missing

# HTML report (most detailed)
pytest --cov --cov-report=html

# XML report (for CI systems)
pytest --cov --cov-report=xml
```

### Understanding Coverage

```bash
# Example output
Name                       Stmts   Miss  Cover   Missing
--------------------------------------------------------
config.py                     15      0   100%
document_processor.py         98      5    95%   45-47, 112, 156
search_engine.py             156     12    92%   234-245
bulk_processor.py            125      8    94%   178-185
--------------------------------------------------------
TOTAL                        394     25    94%
```

- **Stmts**: Total number of statements
- **Miss**: Number of statements not covered by tests
- **Cover**: Percentage of code covered
- **Missing**: Line numbers not covered

### Coverage Goals

- **Minimum**: 80% overall coverage
- **Target**: 90% overall coverage
- **Critical modules**: 95%+ coverage (config, document_processor)

## ✍️ Writing New Tests

### Test Template

```python
import pytest
from your_module import YourClass

class TestYourClass:
    """Test suite for YourClass"""

    @pytest.mark.unit
    def test_basic_functionality(self):
        """Test basic functionality of the class"""
        # Arrange
        obj = YourClass()

        # Act
        result = obj.method()

        # Assert
        assert result == expected_value

    @pytest.mark.unit
    def test_error_handling(self):
        """Test error handling"""
        obj = YourClass()

        with pytest.raises(ValueError, match="Expected error message"):
            obj.method_that_raises()

    @pytest.mark.integration
    def test_integration_with_other_component(self, mock_dependency):
        """Test integration with another component"""
        # Integration test code
        pass
```

### Using Fixtures

Fixtures are defined in `conftest.py` and automatically available to all tests:

```python
def test_with_fixtures(document_processor, sample_document):
    """Test using pre-defined fixtures"""
    result = document_processor.validate_document(sample_document)
    assert result is True
```

### Available Fixtures

- `sample_document`: Single valid document
- `sample_documents`: List of valid documents
- `invalid_document`: Document missing required fields
- `sample_json_file`: Temporary JSON file with documents
- `sample_csv_file`: Temporary CSV file with documents
- `sample_excel_file`: Temporary Excel file with documents
- `sample_questions_csv`: CSV file with just questions
- `mock_openai_client`: Mocked OpenAI client
- `mock_qdrant_client`: Mocked Qdrant client
- `mock_sparse_model`: Mocked FastEmbed model
- `mock_config`: Mocked Config object
- `document_processor`: DocumentProcessor instance
- `mock_search_engine`: Mocked HybridSearchEngine
- `mock_bulk_processor`: Mocked BulkProcessor

### Best Practices

1. **Test one thing per test** - Each test should verify one specific behavior
2. **Use descriptive names** - Test names should explain what they're testing
3. **Follow AAA pattern** - Arrange, Act, Assert
4. **Use fixtures** - Don't duplicate test data setup
5. **Mock external dependencies** - Don't call real APIs in unit tests
6. **Add docstrings** - Explain what the test does
7. **Keep tests fast** - Unit tests should run in milliseconds
8. **Test edge cases** - Empty inputs, None values, large data, etc.

## 🔧 Troubleshooting

### Common Issues

#### Import Errors

```bash
# Make sure you're running from project root
cd /path/to/rag-hybrid-qdrant
pytest

# Or set PYTHONPATH
export PYTHONPATH=/path/to/rag-hybrid-qdrant:$PYTHONPATH
pytest
```

#### Environment Variable Issues

Tests use mocked environment variables by default. If you see config errors:

```python
# Check conftest.py has mock_env_vars fixture
# It should be applied automatically with autouse=True
```

#### Fixture Not Found

```bash
# Error: fixture 'sample_document' not found
# Solution: Make sure conftest.py is in the tests/ directory
```

### Debug Tests

```bash
# Run with pdb (Python debugger) on failure
pytest --pdb

# Stop at first failure
pytest -x

# Show local variables on failure
pytest -l

# Increase verbosity
pytest -vv
```

## 🔄 Continuous Integration

### GitHub Actions Example

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest

    steps:
    - uses: actions/checkout@v2

    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: '3.11'

    - name: Install dependencies
      run: |
        pip install -r requirements.txt

    - name: Run tests
      run: |
        pytest --cov --cov-report=xml

    - name: Upload coverage
      uses: codecov/codecov-action@v2
      with:
        file: ./coverage.xml
```

### Pre-commit Hook

Add to `.git/hooks/pre-commit`:

```bash
#!/bin/bash
# Run unit tests before committing
pytest -m unit --tb=short
if [ $? -ne 0 ]; then
    echo "Unit tests failed. Commit aborted."
    exit 1
fi
```

Make it executable:
```bash
chmod +x .git/hooks/pre-commit
```

## 📈 Test Metrics

### Current Coverage

Run this to see current test coverage:

```bash
pytest --cov --cov-report=term-missing
```

### Test Performance

```bash
# See which tests are slowest
pytest --durations=10

# See all test durations
pytest --durations=0
```

## 🎯 Quick Reference

```bash
# Most common commands

# Run all tests with coverage
pytest --cov

# Run fast unit tests only
pytest -m unit

# Run tests and stop at first failure
pytest -x

# Run tests with verbose output
pytest -v

# Run specific test file
pytest tests/test_config.py

# Run tests in parallel (faster)
pytest -n auto

# Generate HTML coverage report
pytest --cov --cov-report=html && open htmlcov/index.html
```

## 📚 Additional Resources

- [Pytest Documentation](https://docs.pytest.org/)
- [Pytest Fixtures](https://docs.pytest.org/en/stable/fixture.html)
- [Pytest Markers](https://docs.pytest.org/en/stable/how-to/mark.html)
- [Coverage.py](https://coverage.readthedocs.io/)
- [Python Testing Best Practices](https://docs.python-guide.org/writing/tests/)

## 🤝 Contributing

When adding new features:

1. Write tests first (TDD approach)
2. Ensure tests pass: `pytest`
3. Check coverage: `pytest --cov`
4. Aim for >90% coverage on new code
5. Add appropriate markers (`@pytest.mark.unit`, etc.)
6. Update this README if adding new test patterns

## 📞 Support

If you encounter issues with tests:

1. Check this README for common solutions
2. Review test output carefully for error messages
3. Run tests with `-vv` for detailed output
4. Check that all dependencies are installed
5. Ensure you're running from project root directory

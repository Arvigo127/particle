import pytest
import os
from unittest.mock import patch, MagicMock
from app.services.fact_checker import search_with_serper, rank_facts_by_falsehood, check_facts_in_article  # Update with actual module name

@pytest.fixture
def mock_env():
    with patch.dict(os.environ, {"SERPER_API_KEY": "test_serper_key", "OPENAI_API_KEY": "test_openai_key"}):
        yield

@patch("app.services.fact_checker.requests.post")
def test_search_with_serper(mock_post, mock_env):
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "organic": [
            {"snippet": "Fact 1 details"},
            {"snippet": "Fact 2 details"}
        ]
    }
    mock_post.return_value = mock_response
    
    result = search_with_serper("Test query")
    assert "Fact 1 details Fact 2 details" in result

@patch("app.services.fact_checker.completion")
def test_rank_facts_by_falsehood(mock_completion):
    mock_completion.return_value = {"choices": [{"message": {"content": "Fact 1\nFact 2"}}]}
    
    facts = ["Fact 1", "Fact 2", "Fact 3"]
    ranked = rank_facts_by_falsehood(facts, "openai/gpt-4o-mini")
    
    assert isinstance(ranked, list)
    assert "Fact 1" in ranked
    assert "Fact 2" in ranked

@patch("app.services.fact_checker.completion")
def test_check_facts_in_article(mock_completion, mock_env):
    mock_completion.side_effect = [
        {"choices": [{"message": {"content": "Fact 1\nFact 2"}}]},  
        {"choices": [{"message": {"content": "Fact 1 is false\nFact 2 is true"}}]},  
        {"choices": [{"message": {"content": "Updated article text"}}]} 
    ]
    
    article = "Some article text with potential misinformation."
    updated_article = check_facts_in_article(article, "openai/gpt-4o-mini")
    
    assert "Updated article text" in updated_article

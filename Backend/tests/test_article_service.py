from litellm import completion
import os
import sys
# from app.services.get_latest_news import get_latest_news
from dotenv import load_dotenv
import random
from fpdf import FPDF
import uuid
import datetime
import re
import unicodedata
import requests
import json
import pytest
from unittest.mock import patch, MagicMock

from app.services.article_service import master_text_to_twitter_thread, master_text_to_newspaper_article

def ask_deepseek_litellm():
    response = completion(
        model="deepseek/deepseek-chat", 
        messages=[
        {"role": "user", "content": "hello from litellm"}
        ],
    )
    print(response.choices[0].message.content)

def ask_openai_litellm():
    response = completion(
        model="openai/gpt-4o-mini",
        messages=[
        {"role": "user", "content": "hello from litellm"}
        ],
    )
    print(response.choices[0].message.content)

def ask_gemini_litellm():
    load_dotenv()
    
    prompt = "What is the capital of France?"

    messages = [
        {"role": "user", "content": prompt}
    ]
    
    response = completion(
        model="gemini/gemini-2.0-flash",
        messages=messages
    )

    print(response.choices[0].message.content)

def test_master_text_to_twitter_thread(llm_provider_index: int):
    """
    Test the master_text_to_twitter_thread function with different LLM providers.
    Creates a sample text file if it doesn't exist.
    
    Parameters:
        llm_provider_index (int): Index to select the LLM provider (0: OpenAI, 1: Deepseek, 2: Gemini)
    """
    file_path = "app/temp_files/temp_master_text.txt"
    
    try:
        with open(file_path, "r") as file:
            master_text = file.read()
    except FileNotFoundError:
        print(f"Error: Test file not found at {file_path}")
        return
    
    print("Testing master_text_to_twitter_thread...")
    
    provider_names = ["OpenAI", "Deepseek", "Gemini"]
    model_keys = ["OPENAI_API_KEY", "DEEPSEEK_API_KEY", "GEMINI_API_KEY"]
    
    load_dotenv()
    
    # Validate provider index
    if llm_provider_index not in range(len(provider_names)):
        print(f"Error: Invalid provider index {llm_provider_index}. Choose from 0-{len(provider_names)-1}")
        return
    
    api_key = os.getenv(model_keys[llm_provider_index])
    if not api_key:
        print(f"Skipping {provider_names[llm_provider_index]}: API key not found in environment variables")
        return
            
    print(f"Testing with {provider_names[llm_provider_index]}...")
    try:
        pdf_path = master_text_to_twitter_thread(master_text, llm_provider_index, "app/temp_files")
        print(f"Twitter thread PDF created at: Backend/app/temp_files/{pdf_path}")
    except Exception as e:
        print(f"Error with {provider_names[llm_provider_index]}: {str(e)}")

def test_master_text_to_newspaper_article(llm_provider_index: int = 0):
    """
    Test the master_text_to_newspaper_article function with a specific LLM provider.
    
    Parameters:
        llm_provider_index (int): Index to select the LLM provider:
            0 - OpenAI (default)
            1 - Deepseek
            2 - Gemini
    
    Returns:
        None
    """
    file_path = "app/temp_files/temp_master_text.txt"
    
    try:
        with open(file_path, "r") as file:
            master_text = file.read()
    except FileNotFoundError:
        print(f"Error: Test file not found at {file_path}")
        return
    
    provider_names = ["OpenAI", "Deepseek", "Gemini"]
    model_keys = ["OPENAI_API_KEY", "DEEPSEEK_API_KEY", "GEMINI_API_KEY"]
    
    # Validate provider index
    if llm_provider_index not in range(len(provider_names)):
        print(f"Error: Invalid provider index {llm_provider_index}. Choose from 0-{len(provider_names)-1}")
        return
    
    load_dotenv()
    
    # Check if API key exists
    api_key = os.getenv(model_keys[llm_provider_index])
    if not api_key:
        print(f"Error: {provider_names[llm_provider_index]} API key not found in environment variables")
        return
    
    print(f"Testing master_text_to_newspaper_article with {provider_names[llm_provider_index]}...")
    
    try:
        pdf_path = master_text_to_newspaper_article(master_text, llm_provider_index, "app/temp_files")
        print(f"Newspaper article PDF created at: {pdf_path}")
    except Exception as e:
        print(f"Error with {provider_names[llm_provider_index]}: {str(e)}")

# Sample test data
SAMPLE_MASTER_TEXT = """This is a sample master text that would typically be about 1.5 pages long.
It contains multiple paragraphs and discusses a specific topic in detail.

This is the second paragraph with more information about the topic.
It continues with relevant details and explanations.

This is the third paragraph that provides additional context.
The text would normally be much longer, but this is sufficient for testing purposes."""

MOCK_LLM_RESPONSE = {
    'choices': [{
        'message': {
            'content': 'This is a mocked response from the LLM API.'
        }
    }]
}

@pytest.fixture
def mock_completion():
    with patch('app.services.article_service.completion') as mock:
        mock.return_value = MOCK_LLM_RESPONSE
        yield mock

@pytest.fixture
def mock_pdf():
    with patch('app.services.article_service.FPDF') as mock:
        pdf_instance = MagicMock()
        pdf_instance.get_y.return_value = 10
        pdf_instance.get_x.return_value = 10
        mock.return_value = pdf_instance
        yield mock

@pytest.fixture
def mock_env_vars():
    env_vars = {
        'OPENAI_API_KEY': 'fake-openai-key',
        'DEEPSEEK_API_KEY': 'fake-deepseek-key',
        'GEMINI_API_KEY': 'fake-gemini-key'
    }
    with patch.dict('os.environ', env_vars, clear=True):
        yield

def test_master_text_to_newspaper_article(mock_completion, mock_pdf, mock_env_vars):
    """
    Test the newspaper article generation function with mocked external dependencies
    """
    result = master_text_to_newspaper_article(
        master_text=SAMPLE_MASTER_TEXT,
        model="openai/gpt-4o-mini",
        image_dir="app/temp_files"
    )
    
    # Verify the completion API was called with expected parameters
    mock_completion.assert_called()
    calls = mock_completion.call_args_list
    
    # Should be called 3 times: for content, title, and summary
    assert len(calls) == 3
    
    # Verify PDF was created
    assert isinstance(result, str)
    assert result.endswith('.pdf')

def test_master_text_to_twitter_thread(mock_completion, mock_pdf, mock_env_vars):
    """
    Test the Twitter thread generation function with mocked external dependencies
    """
    result = master_text_to_twitter_thread(
        master_text=SAMPLE_MASTER_TEXT,
        model="openai/gpt-4o-mini",
        image_dir="app/temp_files"
    )
    
    # Verify the completion API was called
    mock_completion.assert_called_once()
    
    # Check the parameters passed to completion
    call_args = mock_completion.call_args
    assert call_args[1]['model'] == "openai/gpt-4o-mini"
    assert isinstance(call_args[1]['messages'], list)
    
    # Verify PDF was created
    assert isinstance(result, str)
    assert result.endswith('.pdf')

def test_newspaper_article_with_different_model(mock_completion, mock_pdf, mock_env_vars):
    """
    Test newspaper article generation with a different model
    """
    result = master_text_to_newspaper_article(
        master_text=SAMPLE_MASTER_TEXT,
        model="deepseek/deepseek-chat",
        image_dir="app/temp_files"
    )
    
    # Verify the model parameter was passed correctly
    calls = mock_completion.call_args_list
    for call in calls:
        assert call[1]['model'] == "deepseek/deepseek-chat"
    
    assert isinstance(result, str)
    assert result.endswith('.pdf')

def test_twitter_thread_with_different_model(mock_completion, mock_pdf, mock_env_vars):
    """
    Test Twitter thread generation with a different model
    """
    result = master_text_to_twitter_thread(
        master_text=SAMPLE_MASTER_TEXT,
        model="deepseek/deepseek-chat",
        image_dir="app/temp_files"
    )
    
    # Verify the model parameter was passed correctly
    call_args = mock_completion.call_args
    assert call_args[1]['model'] == "deepseek/deepseek-chat"
    
    assert isinstance(result, str)
    assert result.endswith('.pdf')

def test_invalid_model_newspaper_article(mock_env_vars):
    """
    Test newspaper article generation with an invalid model
    """
    with pytest.raises(ValueError) as exc_info:
        master_text_to_newspaper_article(
            master_text=SAMPLE_MASTER_TEXT,
            model="invalid/model",
            image_dir="app/temp_files"
        )
    assert "Unsupported model" in str(exc_info.value)

def test_invalid_model_twitter_thread(mock_env_vars):
    """
    Test Twitter thread generation with an invalid model
    """
    with pytest.raises(ValueError) as exc_info:
        master_text_to_twitter_thread(
            master_text=SAMPLE_MASTER_TEXT,
            model="invalid/model",
            image_dir="app/temp_files"
        )
    assert "Unsupported model" in str(exc_info.value)

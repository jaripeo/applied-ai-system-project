import pytest
import sys
import os

# Add the src directory to the path so we can import our modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from agent import parse_llm_json

def test_parse_valid_json():
    """Test that valid JSON is parsed correctly."""
    text = '{"genre": "pop", "mood": "happy", "energy": 0.8}'
    result = parse_llm_json(text)
    assert result['genre'] == "pop"
    assert result['mood'] == "happy"
    assert result['energy'] == 0.8

def test_parse_markdown_json():
    """Test that markdown-wrapped JSON is stripped and parsed correctly."""
    text = '```json\n{"genre": "rock", "mood": "angry", "energy": 0.9}\n```'
    result = parse_llm_json(text)
    assert result['genre'] == "rock"
    assert result['mood'] == "angry"

def test_parse_truncated_json():
    """Test that a truncated JSON string is repaired and parsed."""
    text = '{\n  "genre": "electronic",\n  "mood": "energetic",\n  "energy": 0.9'
    result = parse_llm_json(text)
    assert result['genre'] == "electronic"
    assert result['energy'] == 0.9

def test_parse_invalid_garbage():
    """Test that complete garbage text falls back to the default profile safely."""
    text = 'Sorry, I am an AI and I cannot do that. No music for you.'
    result = parse_llm_json(text)
    assert result['genre'] == "Unknown"
    assert result['mood'] == "Unknown"
    assert result['energy'] == 0.5

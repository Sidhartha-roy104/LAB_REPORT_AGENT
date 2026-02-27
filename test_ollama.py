#!/usr/bin/env python3
"""Test Ollama connection directly."""

import requests
import json

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "llama3:latest"

print(f"Testing Ollama at: {OLLAMA_URL}")
print(f"Model: {MODEL}\n")

try:
    # Simple test prompt
    payload = {
        "model": MODEL,
        "prompt": "What is 2+2?",
        "stream": False,
        "options": {
            "temperature": 0.1,
            "num_predict": 100
        }
    }
    
    print("Sending request to Ollama...")
    response = requests.post(OLLAMA_URL, json=payload, timeout=30)
    
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print("✓ Ollama is responding!")
        print(f"Response: {result.get('response')}")
    else:
        print(f"✗ Error response: {response.text}")
        
except requests.exceptions.ConnectionError as e:
    print(f"✗ Connection Error: {e}")
    print("Ollama might not be running or listening on port 11434")
except requests.exceptions.Timeout:
    print("✗ Timeout: Ollama took too long to respond")
except Exception as e:
    print(f"✗ Error: {e}")

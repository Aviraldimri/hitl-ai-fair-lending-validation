#!/usr/bin/env python3
"""
Setup script to create .env file with Gemini API key.
"""

import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

import os
from pathlib import Path

# Your Gemini API Key
GEMINI_API_KEY = "AIzaSyBwNVGPmCH_KuXrspJrk_wcichncAmS7UU"

# Path to .env file
env_file = Path(__file__).parent / ".env"

# Create .env content
env_content = f"""# Gemini API Configuration
GEMINI_API_KEY={GEMINI_API_KEY}
GEMINI_MODEL=gemini-2.0-flash

# Application Settings
DEBUG=True
ENVIRONMENT=development

# Database (SQLite for development)
DATABASE_URL=sqlite:///./fairlending.db

# CORS Origins (for frontend)
CORS_ORIGINS=["http://localhost:3000", "http://localhost:3001"]
"""

# Write .env file
try:
    with open(env_file, 'w', encoding='utf-8') as f:
        f.write(env_content)
    print(f"[OK] Created .env file at: {env_file}")
    print(f"[OK] Gemini API Key configured: {GEMINI_API_KEY[:20]}...")
    print("\nThe API key is now ready to use for GenAI profile generation!")
except Exception as e:
    print(f"[ERROR] Error creating .env file: {e}")
    print(f"\nPlease create .env file manually with this content:")
    print("\n" + "="*60)
    print(env_content)
    print("="*60)


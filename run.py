#!/usr/bin/env python3
"""
Development server runner script.

This script provides a convenient way to run the development server
with proper environment setup and configuration.
"""

import os
import sys
import uvicorn
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Check if .env file exists
env_file = project_root / ".env"
if not env_file.exists():
    print("⚠️  Warning: .env file not found. Using default configuration.")
    print("   Copy .env.example to .env and configure your settings.")
    print()

# Import application settings
try:
    from app.core.config import settings
    print(f"🚀 Starting {settings.app_name} v{settings.app_version}")
    print(f"📍 Server: http://{settings.host}:{settings.port}")
    print(f"🔧 Debug mode: {settings.debug}")
    if settings.debug:
        print(f"📚 Documentation: http://{settings.host}:{settings.port}/docs")
    print()
except ImportError as e:
    print(f"❌ Error importing application: {e}")
    print("   Make sure you're in the virtual environment and dependencies are installed.")
    sys.exit(1)

if __name__ == "__main__":
    try:
        uvicorn.run(
            "app.main:app",
            host=settings.host,
            port=settings.port,
            reload=settings.debug,
            log_level=settings.log_level.lower(),
            access_log=True
        )
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user")
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        sys.exit(1)

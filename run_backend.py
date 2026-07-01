"""
Startup script for Universal Data Copilot backend.
Run this from the project root: python run_backend.py
"""
import sys
import os
from pathlib import Path

# Add backend directory to Python path
backend_dir = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_dir))

# Set environment variable to point to .env in backend directory
env_file = backend_dir / ".env"
os.environ["ENV_FILE"] = str(env_file)

# Change to backend directory
os.chdir(backend_dir)

# Now start uvicorn
import uvicorn

if __name__ == "__main__":
    print("=" * 80)
    print("Starting Universal Data Copilot Backend")
    print("=" * 80)
    print(f"Backend directory: {backend_dir}")
    print(f"Python path: {sys.path[0]}")
    print("=" * 80)
    print()

    uvicorn.run(
        "app.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
        log_level="info"
    )

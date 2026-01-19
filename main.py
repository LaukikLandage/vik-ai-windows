#!/usr/bin/env python3
"""
Finance GraphRAG Main Entry Point
Runs the FastAPI backend server with proper initialization
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

if __name__ == "__main__":
    # Import and run the FastAPI app
    from app import app
    import uvicorn
    
    print("=" * 70)
    print("Finance GraphRAG - Starting Backend Server")
    print("=" * 70)
    print()
    print("Server Configuration:")
    print("   - Host: 0.0.0.0 (all network interfaces)")
    print("   - Port: 8000")
    print("   - API Docs: http://localhost:8000/docs")
    print("   - ReDoc: http://localhost:8000/redoc")
    print()
    print("=" * 70)
    print()
    
    # Run the FastAPI server
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )

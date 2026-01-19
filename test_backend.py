#!/usr/bin/env python3
"""
Simple backend test script
"""
import sys
from pathlib import Path
import os
sys.path.insert(0, str(Path(__file__).parent / 'src'))

import uvicorn

if __name__ == "__main__":
    # Run with reload disabled for stability
    uvicorn.run(
        "src.app:app",
        host="127.0.0.1",
        port=8000,
        log_level="info",
        access_log=True
    )

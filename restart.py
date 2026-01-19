#!/usr/bin/env python3
"""
Cross-platform development restart script
Automatically restarts backend and frontend on code changes
"""

import os
import sys
import subprocess
import time
import platform
import signal
import threading
from pathlib import Path
from urllib.request import urlopen
from urllib.error import URLError

SCRIPT_DIR = Path(__file__).parent.absolute()
os.chdir(SCRIPT_DIR)

backend_process = None
streamlit_process = None

def log_info(msg):
    print(f"[INFO] {msg}")

def log_success(msg):
    print(f"[SUCCESS] {msg}")

def log_error(msg):
    print(f"[ERROR] {msg}")

def kill_process_on_port(port):
    """Kill process on specified port"""
    system = platform.system()
    
    if system == 'Windows':
        try:
            subprocess.run(
                f'netstat -ano | findstr :{port}',
                shell=True,
                capture_output=True,
                text=True
            )
        except:
            pass
    else:
        try:
            subprocess.run(
                f'lsof -ti:{port} | xargs kill -9',
                shell=True,
                capture_output=True
            )
        except:
            pass

def start_backend():
    """Start the FastAPI backend with auto-reload"""
    global backend_process
    
    log_info("Starting FastAPI backend with auto-reload...")
    
    # Kill any existing process on port 8000
    kill_process_on_port(8000)
    time.sleep(1)
    
    try:
        backend_process = subprocess.Popen(
            [sys.executable, '-m', 'uvicorn', 'src.app:app', '--reload', '--host', '0.0.0.0', '--port', '8000'],
            cwd=SCRIPT_DIR
        )
        log_success(f"Backend started (PID: {backend_process.pid})")
        return True
    except Exception as e:
        log_error(f"Failed to start backend: {e}")
        return False

def start_streamlit():
    """Start Streamlit with auto-reload"""
    global streamlit_process
    
    log_info("Starting Streamlit frontend...")
    
    # Kill any existing process on port 8501
    kill_process_on_port(8501)
    time.sleep(1)
    
    try:
        streamlit_process = subprocess.Popen(
            [sys.executable, '-m', 'streamlit', 'run', 'src/streamlit_app.py'],
            cwd=SCRIPT_DIR
        )
        log_success(f"Streamlit started (PID: {streamlit_process.pid})")
        return True
    except Exception as e:
        log_error(f"Failed to start Streamlit: {e}")
        return False

def wait_for_backend():
    """Wait for backend to be ready"""
    for i in range(30):
        try:
            urlopen('http://localhost:8000/health', timeout=1)
            log_success("Backend is ready!")
            return True
        except:
            pass
        time.sleep(1)
    
    log_error("Backend failed to start")
    return False

def cleanup():
    """Clean up processes on exit"""
    global backend_process, streamlit_process
    
    log_info("Shutting down...")
    
    if backend_process:
        try:
            backend_process.terminate()
            backend_process.wait(timeout=5)
        except:
            backend_process.kill()
    
    if streamlit_process:
        try:
            streamlit_process.terminate()
            streamlit_process.wait(timeout=5)
        except:
            streamlit_process.kill()
    
    log_success("Shutdown complete")

def signal_handler(sig, frame):
    """Handle Ctrl+C"""
    print("\n")
    cleanup()
    sys.exit(0)

def main():
    """Main function"""
    print("\n" + "="*60)
    print("Finance GraphRAG - Development Restart Script")
    print("="*60 + "\n")
    
    # Setup signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Start services
    if not start_backend():
        sys.exit(1)
    
    if not wait_for_backend():
        cleanup()
        sys.exit(1)
    
    if not start_streamlit():
        cleanup()
        sys.exit(1)
    
    print("\n" + "="*60)
    print("✅ All services running!")
    print("="*60)
    print(f"Backend API: http://localhost:8000/docs")
    print(f"Streamlit:   http://localhost:8501")
    print(f"Logs:        {Path.home() / '.finance_graphrag'}")
    print("\nPress Ctrl+C to stop all services\n")
    
    # Keep main thread alive
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n")
        cleanup()

if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""
Cross-platform startup script for Finance GraphRAG
Replaces start.sh for Windows and Unix compatibility
"""

import os
import sys
import subprocess
import time
import platform
import signal
from pathlib import Path
from urllib.request import urlopen
from urllib.error import URLError

# Get the script directory
SCRIPT_DIR = Path(__file__).parent.absolute()
os.chdir(SCRIPT_DIR)

# Color codes for output (works on Windows 10+, minimal on older Windows)
class Colors:
    """ANSI color codes"""
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'

def colored(text, color):
    """Print colored text if supported"""
    if platform.system() == 'Windows':
        # Enable ANSI escape sequences on Windows 10+
        os.system('color')
    return f"{color}{text}{Colors.END}"

def log_info(msg):
    """Log info message"""
    print(f"{colored('[INFO]', Colors.BLUE)} {msg}")

def log_success(msg):
    """Log success message"""
    print(f"{colored('[OK]', Colors.GREEN)} {msg}")

def log_error(msg):
    """Log error message"""
    print(f"{colored('[ERROR]', Colors.RED)} {msg}")

def log_warning(msg):
    """Log warning message"""
    print(f"{colored('[WARN]', Colors.YELLOW)} {msg}")

def is_port_in_use(port):
    """Check if a port is in use"""
    try:
        urlopen(f'http://localhost:{port}/health', timeout=1)
        return True
    except URLError:
        return False
    except Exception:
        return False

def kill_process_on_port(port):
    """Kill process on specified port (cross-platform)"""
    system = platform.system()
    
    if system == 'Windows':
        try:
            result = subprocess.run(
                ['netstat', '-ano'],
                capture_output=True,
                text=True,
                check=False
            )
            for line in result.stdout.split('\n'):
                if f':{port}' in line and 'LISTENING' in line:
                    parts = line.split()
                    if len(parts) > 0:
                        pid = parts[-1]
                        subprocess.run(['taskkill', '/PID', pid, '/F'], 
                                     capture_output=True, check=False)
                        log_info(f"Killed process {pid} on port {port}")
                        return True
        except Exception as e:
            log_warning(f"Could not kill process on port {port}: {e}")
            return False
    else:
        # Unix-like systems (macOS, Linux)
        try:
            result = subprocess.run(
                ['lsof', '-ti', f':{port}'],
                capture_output=True,
                text=True,
                check=False
            )
            pids = result.stdout.strip().split('\n')
            for pid in pids:
                if pid:
                    subprocess.run(['kill', '-9', pid], 
                                 capture_output=True, check=False)
                    log_info(f"Killed process {pid} on port {port}")
            return True
        except Exception as e:
            log_warning(f"Could not kill process on port {port}: {e}")
            return False

def main():
    """Main startup function"""
    print("\n" + "="*60)
    print("[STARTUP] Finance GraphRAG Startup Script")
    print("="*60 + "\n")
    
    # Check Python version
    if sys.version_info < (3, 8):
        log_error(f"Python 3.8+ required, but you have {sys.version}")
        sys.exit(1)
    
    # Clean up existing processes
    print("\n[CLEANUP] Cleaning up existing processes...")
    kill_process_on_port(8000)
    time.sleep(1)
    
    # Start backend
    print("\n[BACKEND] Starting FastAPI backend...")
    try:
        # Prepare log file
        log_dir = Path.home() / '.finance_graphrag'
        log_dir.mkdir(parents=True, exist_ok=True)
        log_file = log_dir / 'backend.log'
        
        # Set up environment with UTF-8 encoding for Windows compatibility
        env = os.environ.copy()
        env['PYTHONIOENCODING'] = 'utf-8'
        
        # Start backend process using uvicorn with correct module path
        with open(log_file, 'w', encoding='utf-8') as logf:
            backend_process = subprocess.Popen(
                [sys.executable, '-m', 'uvicorn', 'src.app:app', '--host', '0.0.0.0', '--port', '8000'],
                stdout=logf,
                stderr=subprocess.STDOUT,
                cwd=SCRIPT_DIR,
                env=env
            )
        
        log_success(f"Backend started with PID {backend_process.pid}")
        log_info(f"Logs: {log_file}")
        
    except Exception as e:
        log_error(f"Failed to start backend: {e}")
        sys.exit(1)
    
    # Wait for backend to be ready
    print("\n[WAITING] Waiting for backend to be ready...")
    max_retries = 30
    for i in range(1, max_retries + 1):
        try:
            response = urlopen('http://localhost:8000/health', timeout=2)
            if response.status == 200:
                log_success("Backend is ready!")
                break
        except URLError:
            pass
        except Exception:
            pass
        
        if i == max_retries:
            log_error("Backend failed to start within 30 seconds")
            log_warning(f"Check logs at: {log_file}")
            try:
                backend_process.terminate()
            except:
                pass
            sys.exit(1)
        
        print(f"  Attempt {i}/{max_retries}...", end='\r')
        time.sleep(1)
    
    print("\n")
    
    # Start Streamlit
    print("[FRONTEND] Starting Streamlit frontend...")
    log_info("Frontend available at: http://localhost:8501")
    log_info("Backend API docs at: http://localhost:8000/docs\n")
    
    try:
        streamlit_process = subprocess.Popen(
            [sys.executable, '-m', 'streamlit', 'run', 'src/streamlit_app.py'],
            cwd=SCRIPT_DIR
        )
        
        # Keep processes alive
        def signal_handler(sig, frame):
            """Handle Ctrl+C gracefully"""
            print("\n\n[SHUTDOWN] Shutting down services...")
            try:
                backend_process.terminate()
                backend_process.wait(timeout=5)
            except:
                backend_process.kill()
            
            try:
                streamlit_process.terminate()
                streamlit_process.wait(timeout=5)
            except:
                streamlit_process.kill()
            
            log_success("Shutdown complete")
            sys.exit(0)
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
        
        # Wait for processes
        streamlit_process.wait()
        
    except KeyboardInterrupt:
        print("\n")
        signal_handler(None, None)
    except Exception as e:
        log_error(f"Failed to start Streamlit: {e}")
        try:
            backend_process.terminate()
        except:
            pass
        sys.exit(1)

if __name__ == '__main__':
    main()

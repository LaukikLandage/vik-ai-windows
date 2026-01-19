Windows Setup Guide - Finance GraphRAG
======================================

This guide walks you through setting up Finance GraphRAG on Windows.

## Prerequisites

1. **Python 3.8+** (download from https://www.python.org)
   - During installation, check: "Add Python to PATH"

2. **Git** (optional, for version control)

3. **Docker Desktop** (for Neo4j database)
   - Download from: https://www.docker.com/products/docker-desktop
   - Install and run Docker Desktop

## Step-by-Step Installation

### 1. Clone or Extract the Repository

Extract Finance_GraphRAG to a location WITHOUT spaces if possible:
```
C:\Users\YourUsername\Finance_GraphRAG
```
Or with spaces (Windows handles this fine):
```
C:\Users\YourUsername\Documents\Finance_GraphRAG
```

### 2. Open Command Prompt or PowerShell

Navigate to the Finance_GraphRAG folder:
```powershell
cd C:\Users\YourUsername\Finance_GraphRAG
```

### 3. Create Virtual Environment

Create a Python virtual environment (recommended):

**Using PowerShell:**
```powershell
python -m venv venv
```

**Using Command Prompt (cmd):**
```cmd
python -m venv venv
```

### 4. Activate Virtual Environment

**Using PowerShell:**
```powershell
venv\Scripts\Activate.ps1
```

If you get an execution policy error, run:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

Then try again:
```powershell
venv\Scripts\Activate.ps1
```

**Using Command Prompt (cmd):**
```cmd
venv\Scripts\activate.bat
```

After activation, you should see `(venv)` at the start of your terminal line.

### 5. Install Dependencies

```
pip install --upgrade pip
pip install -r requirements.txt
```

This may take 2-5 minutes depending on your internet speed.

### 6. Start Neo4j Database (Docker)

Make sure Docker Desktop is running, then:

**Using PowerShell:**
```powershell
docker run -d `
  --name neo4j `
  -p 7474:7474 -p 7687:7687 `
  -e NEO4J_AUTH=neo4j/password `
  neo4j:latest
```

**Using Command Prompt (cmd):**
```cmd
docker run -d ^
  --name neo4j ^
  -p 7474:7474 -p 7687:7687 ^
  -e NEO4J_AUTH=neo4j/password ^
  neo4j:latest
```

### 7. Configure Environment Variables

Copy the environment template:
```
copy .env.backup .env
```

Edit `.env` with a text editor and set your API keys:
- `OPENAI_API_KEY` - Get from https://platform.openai.com/api-keys
- `NEO4J_PASSWORD` - Should match what you set above (default: password)
- `TAVILY_API_KEY` - Optional, for web search

### 8. Start the Application

**Option A: Simple Startup (recommended for first run)**
```powershell
python start.py
```

**Option B: Development Mode (with auto-reload)**
```powershell
python restart.py
```

### 9. Access the Application

Once you see:
```
✅ All services running!
```

Open your browser to:
- **Frontend:** http://localhost:8501
- **Backend API:** http://localhost:8000/docs
- **Neo4j Browser:** http://localhost:7474

## Troubleshooting

### Issue: "Python not recognized"
**Solution:** Python isn't in your PATH. Either:
1. Reinstall Python and check "Add Python to PATH"
2. Use the full path: `C:\Python312\python.exe -m pip install -r requirements.txt`

### Issue: "Permission denied" or "cannot access venv"
**Solution:** PowerShell execution policy. Run:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Issue: "Docker not found" or "cannot start Neo4j"
**Solution:** Make sure Docker Desktop is running:
1. Start Docker Desktop application
2. Wait for it to fully load (see icon in system tray)
3. Try the docker command again

### Issue: "Cannot connect to localhost:8000"
**Solution:** Backend failed to start. Check:
1. Another app is using port 8000: `netstat -ano | findstr :8000`
2. Kill any existing process: `taskkill /PID <PID> /F`
3. Check logs: `C:\Users\YourUsername\.finance_graphrag\backend.log`

### Issue: "uvicorn not found"
**Solution:** Virtual environment not activated. Make sure you see `(venv)` at the terminal start:
```powershell
venv\Scripts\Activate.ps1
```

## Development Workflow

### During Development

1. Keep backend running with auto-reload:
```powershell
python restart.py
```

2. Or run services separately:
```powershell
# Terminal 1: Backend
python -m uvicorn src.app:app --reload --host 0.0.0.0 --port 8000

# Terminal 2: Frontend
python -m streamlit run src/streamlit_app.py
```

3. Logs are saved to: `%USERPROFILE%\.finance_graphrag\`

### Database Management

Access Neo4j:
```
URL: http://localhost:7474
Username: neo4j
Password: password (or what you set in .env)
```

## Performance Tips

1. **Allocate enough RAM**: Close other applications
2. **Use SSD**: Much faster than HDD for database operations
3. **Local Models**: For privacy, use Ollama (set `RUN_MODE=LOCAL`)
4. **Cache**: System caches queries automatically

## Cleanup

### Stop Services
Press `Ctrl+C` in the terminal running `start.py` or `restart.py`

### Deactivate Virtual Environment
```powershell
deactivate
```

### Stop and Remove Neo4j
```
docker stop neo4j
docker rm neo4j
```

## Next Steps

1. Read the main README.md for feature overview
2. Check `.env.backup` for all configuration options
3. Review the Agent workflows in `src/agents/`
4. Explore the API documentation at http://localhost:8000/docs

## Support

For issues:
1. Check the logs: `.finance_graphrag/backend.log`
2. Review the troubleshooting section above
3. Check repository issues/documentation

Happy analyzing! 🚀

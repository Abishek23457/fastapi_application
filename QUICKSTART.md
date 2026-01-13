# Quick Start Guide - Local Development

## 🚀 Running the Project

### Single Command (Easiest!)
Simply double-click `run.bat` or run in terminal:
```cmd
run.bat
```
This opens two new windows - one for backend, one for frontend.

### Alternative: PowerShell Scripts
**Start everything:**
```powershell
.\start.ps1
```

**Or start separately:**
```powershell
# Terminal 1 - Backend
.\run_backend.ps1

# Terminal 2 - Frontend  
.\run_frontend.ps1
```

## 🌐 Access URLs

| Service | URL |
|---------|-----|
| **Frontend** | http://localhost:5173 |
| **Backend API** | http://localhost:8000 |
| **API Documentation** | http://localhost:8000/docs |
| **Alternative Docs** | http://localhost:8000/redoc |

## 🔐 Default Login Credentials

- **Email:** `admin@example.com`
- **Password:** `changethis`

*(These are defined in the `.env` file)*

## 💾 Database

- **Type:** SQLite
- **Location:** `backend/sql_app.db`
- **No separate database server required**

The database file is created automatically when you first run the backend.

## 🛠️ Troubleshooting

### Backend won't start
1. Make sure you're in the project root directory
2. Check that the virtual environment exists: `backend\.venv`
3. If missing, run: `cd backend; uv sync`

### Frontend won't start
1. Make sure Node.js is installed
2. Check that `node_modules` exists in `frontend/`
3. If missing, run: `cd frontend; npm install`

### Can't log in
1. Verify the backend is running at http://localhost:8000
2. Check the API docs at http://localhost:8000/docs
3. Ensure the database has been initialized (check for `backend/sql_app.db`)

## 📝 Notes

- The backend uses **hot reload** - changes to Python files will automatically restart the server
- The frontend uses **Vite dev server** - changes to React files will automatically refresh the browser
- Both servers must be running for the full application to work

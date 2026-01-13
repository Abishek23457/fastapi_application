# Quick Start Guide - New Features

## Getting Started in 5 Minutes

### Step 1: Run Database Migration

```bash
cd backend
alembic revision --autogenerate -m "Add enhanced features"
alembic upgrade head
```

### Step 2: Start the Backend

```bash
# Make sure you're in the backend directory
uvicorn app.main:app --reload
```

### Step 3: Test the Features

#### 🏥 Health Check
```bash
curl http://localhost:8000/api/v1/health
```

Expected response:
```json
{
  "status": "healthy",
  "service": "FastAPI Backend",
  "timestamp": 1705147200.0
}
```

#### 📁 File Upload

First, get your access token by logging in, then:

```bash
# Upload a file
curl -X POST http://localhost:8000/api/v1/files \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -F "file=@/path/to/your/file.pdf"

# List your files
curl http://localhost:8000/api/v1/files \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

#### 🔔 Notifications

```bash
# Get unread count
curl http://localhost:8000/api/v1/notifications/unread-count \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"

# List notifications
curl http://localhost:8000/api/v1/notifications \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

#### 📊 Audit Logs (Admin Only)

```bash
# View audit logs
curl http://localhost:8000/api/v1/audit \
  -H "Authorization: Bearer ADMIN_ACCESS_TOKEN"
```

### Step 4: Explore API Documentation

Open your browser and visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

All new endpoints are documented with:
- Request/response schemas
- Try-it-out functionality
- Authentication requirements

---

## What's New?

### ✨ 6 Major Features Added

1. **Health Checks** - Monitor system status
2. **File Uploads** - Upload and manage files
3. **Audit Logging** - Track all user actions
4. **Notifications** - In-app notification system
5. **Security Headers** - Enhanced security
6. **Rate Limiting** - Prevent abuse

### 📊 New Database Tables

- `fileupload` - File metadata
- `auditlog` - Action tracking
- `notification` - User notifications

### 🔒 Security Enhancements

- Multiple security headers added
- Rate limiting (100 req/min)
- File upload validation
- Comprehensive audit trail

---

## Common Tasks

### Upload a File via Python

```python
import requests

url = "http://localhost:8000/api/v1/files"
headers = {"Authorization": "Bearer YOUR_TOKEN"}

with open("document.pdf", "rb") as f:
    files = {"file": f}
    response = requests.post(url, files=files, headers=headers)
    
print(response.json())
```

### Create a Notification

```python
import requests

url = "http://localhost:8000/api/v1/notifications"
headers = {"Authorization": "Bearer YOUR_TOKEN"}
data = {
    "title": "Welcome!",
    "message": "Thanks for using our app",
    "notification_type": "success",
    "user_id": "YOUR_USER_ID"
}

response = requests.post(url, json=data, headers=headers)
print(response.json())
```

### Check Rate Limiting

```bash
# Make 150 requests quickly to trigger rate limit
for i in {1..150}; do
  curl http://localhost:8000/api/v1/health
  echo "Request $i"
done
```

After 100 requests, you'll see:
```json
{
  "detail": "Rate limit exceeded. Please try again later."
}
```

---

## Troubleshooting

### Migration Fails

```bash
# Check current migration status
alembic current

# If needed, stamp the database
alembic stamp head

# Then try again
alembic upgrade head
```

### Import Errors

Make sure you're in the backend directory:
```bash
cd backend
python -c "from app.models import FileUpload"
```

### File Upload Fails

Check:
1. File size < 10MB
2. File extension is allowed
3. `uploads/` directory exists
4. You're authenticated

---

## Next Steps

1. **Test all endpoints** using Swagger UI at `/docs`
2. **Create frontend components** for file upload and notifications
3. **Review audit logs** to see tracked actions
4. **Customize rate limits** in `main.py` if needed

---

## Need Help?

- 📖 Full documentation: [ENHANCEMENTS.md](ENHANCEMENTS.md)
- 🗄️ Migration guide: [MIGRATION_GUIDE.md](MIGRATION_GUIDE.md)
- 📝 Walkthrough: See artifacts in `.gemini/antigravity/brain/`
- 🔍 API docs: http://localhost:8000/docs

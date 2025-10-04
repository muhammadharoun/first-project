# 🖥️ Server Configuration

## Running Servers

### Current Status ✅

Both servers are currently **RUNNING**:

| Server | Port | URL | Status |
|--------|------|-----|--------|
| **Frontend** | 8080 | http://localhost:8080 | ✅ Running |
| **Backend API** | 8000 | http://localhost:8000 | ✅ Running |

---

## Quick Access

### 🎨 Frontend Application
**URL:** http://localhost:8080

- Main application interface
- User registration/login
- Profile management
- Payment methods

### 🔧 Backend API
**URL:** http://localhost:8000

- RESTful API endpoints
- JWT authentication
- Database operations

**API Documentation:** http://localhost:8000/docs
- Interactive Swagger UI
- Test all endpoints
- View request/response schemas

---

## Infrastructure Services

| Service | Port | Access | Credentials |
|---------|------|--------|-------------|
| **PostgreSQL** | 5432 | localhost:5432 | user: `haroon`<br>pass: `haroon123` |
| **Redis** | 6379 | localhost:6379 | (no auth) |
| **RabbitMQ** | 5672 | localhost:5672 | user: `haroon`<br>pass: `haroon123` |
| **RabbitMQ UI** | 15672 | http://localhost:15672 | user: `haroon`<br>pass: `haroon123` |

---

## Starting Servers

### Automated (Recommended)
```bash
# Double-click or run:
start.bat
```
This will:
1. Check Docker services
2. Start Backend API (port 8000)
3. Start Frontend Server (port 8080)
4. Open browser automatically

### Manual Start

**Backend Server:**
```bash
cd backend
python main.py
```

**Frontend Server:**
```bash
python serve_frontend.py
```

---

## Stopping Servers

### If started with start.bat:
- Close the terminal windows titled:
  - "Backend API"
  - "Frontend Server"

### If started manually:
- Press `Ctrl+C` in each terminal

### Stop Infrastructure:
```bash
docker-compose down
```

---

## Testing the Connection

### Frontend → Backend
1. Open http://localhost:8080
2. Try to register/login
3. Check browser console (F12) for API calls
4. Should see requests to http://localhost:8000

### Direct API Test
```bash
# Health check
curl http://localhost:8000/health

# API root
curl http://localhost:8000/
```

---

## Troubleshooting

### Port Already in Use

**Frontend (8080):**
```bash
# Windows: Find process
netstat -ano | findstr :8080

# Kill process
taskkill /PID <process_id> /F
```

**Backend (8000):**
```bash
# Windows: Find process
netstat -ano | findstr :8000

# Kill process
taskkill /PID <process_id> /F
```

### Frontend Can't Reach Backend

1. **Check both servers are running:**
   ```bash
   netstat -an | findstr ":8000 :8080"
   ```

2. **Verify CORS is enabled:**
   - Check browser console for CORS errors
   - Backend config.py has CORS_ORIGINS set

3. **Check API URL in frontend:**
   - Open `frontend/js/app.js`
   - Verify `API_BASE = 'http://localhost:8000/api/v1'`

### Database Connection Issues

```bash
# Check PostgreSQL is running
docker exec -it haroon_postgres psql -U haroon -d communication_patterns

# Inside PostgreSQL, list tables:
\dt
```

---

## Server Logs

### Backend API Logs
- Shown in the "Backend API" terminal window
- Or check the terminal where you ran `python main.py`

### Frontend Server Logs
- Shown in the "Frontend Server" terminal window
- Or check the terminal where you ran `python serve_frontend.py`

### Docker Services Logs
```bash
# All services
docker-compose logs

# Specific service
docker-compose logs postgres
docker-compose logs redis
docker-compose logs rabbitmq
```

---

## Performance

### Expected Response Times
- Frontend load: < 50ms
- API health check: < 20ms
- Authentication: 50-100ms
- Profile operations: 30-60ms

### Monitoring
- Frontend: Browser DevTools → Network tab
- Backend: Terminal logs show each request
- Database: PostgreSQL slow query log (if enabled)

---

## Development Mode

Both servers run in **development mode** with:
- ✅ Auto-reload on file changes (backend)
- ✅ Detailed error messages
- ✅ CORS enabled for local development
- ✅ Debug mode active

For **production**, you would need:
- Disable debug mode
- Use production WSGI server (gunicorn)
- Configure proper CORS origins
- Use environment variables for secrets
- Enable HTTPS
- Add rate limiting

---

## Quick Commands Reference

```bash
# Start everything
start.bat

# Check all ports
netstat -an | findstr ":8000 :8080 :5432 :6379 :5672"

# View API docs
start http://localhost:8000/docs

# View frontend
start http://localhost:8080

# Check Docker services
docker-compose ps

# Restart Docker services
docker-compose restart

# View database
docker exec -it haroon_postgres psql -U haroon -d communication_patterns
```

---

**Current Status:** ✅ All servers operational and ready for testing!

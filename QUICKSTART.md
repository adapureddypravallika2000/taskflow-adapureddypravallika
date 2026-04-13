# Quick Start Commands

## Run the Application

```powershell
# 1. Navigate to the project directory
cd "c:\Users\chand\OneDrive\Documents\GitHub\Greening-India-Assingment"

# 2. Copy the environment file
Copy-Item -Path .env.example -Destination .env

# 3. Build and start all services
docker compose up --build

# Wait for "Database seeded successfully!" message
# This may take 2-3 minutes on first run
```

The application will be available at:
- **Frontend (UI)**: http://localhost:3000
- **Backend API**: http://localhost:5000

## Test the Application

Open your browser and go to: **http://localhost:3000**

Login with test credentials:
- Email: `test@example.com`
- Password: `password123`

## Stop the Application

```powershell
# Stop all services
docker compose down

# Stop and remove all data (fresh start)
docker compose down -v
```

## View Logs

```powershell
# View all logs
docker compose logs

# View specific service logs
docker compose logs backend
docker compose logs frontend
docker compose logs db

# Follow logs in real-time
docker compose logs -f
```

## Rebuild After Changes

```powershell
# Rebuild and restart
docker compose up --build

# Rebuild specific service
docker compose up --build backend
```

## Common Issues

### Port already in use
If port 3000, 5000, or 5432 is already in use:
```powershell
# Find and stop the process using the port
netstat -ano | findstr :3000
taskkill /PID <PID> /F
```

### Database connection errors
```powershell
# Reset everything
docker compose down -v
docker compose up --build
```

### Frontend not loading
```powershell
# Clear browser cache and refresh
# Or try incognito/private mode
```

## Access Database Directly

```powershell
# Connect to PostgreSQL
docker exec -it taskflow_db psql -U taskflow_user -d taskflow

# Inside psql:
\dt                          # List tables
SELECT * FROM users;         # View users
SELECT * FROM projects;      # View projects  
SELECT * FROM tasks;         # View tasks
\q                          # Quit
```

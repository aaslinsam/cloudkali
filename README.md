# Cloud OS - Cloud-Based Operating System Platform

A comprehensive cloud-based operating system platform that provides instant access to multiple operating systems through your web browser. Built with React, FastAPI, Docker, and Nginx.

## 🌟 Features

- **Multi-OS Support**: Access Ubuntu, Kali Linux, and Windows environments
- **Web-Based VNC**: Full desktop experience directly in your browser
- **JWT Authentication**: Secure user authentication and session management
- **Docker Containerization**: Isolated, scalable container environments
- **Real-Time Sessions**: Create, manage, and destroy OS instances on demand
- **Professional UI**: Dark-themed, responsive interface with green accents

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────┐    ┌─────────────┐
│   Frontend      │    │   Nginx     │    │   Backend    │
│   (React)       │◄──►│ (Reverse    │◄──►│  (FastAPI)   │
│   Port: 3000    │    │  Proxy)     │    │  Port: 8000  │
└─────────────────┘    │  Port: 80   │    └─────────────┘
                       └─────────────┘             │
                                                        ▼
                                              ┌─────────────┐
                                              │   Docker    │
                                              │  Containers │
                                              │ (Kali/Ubuntu)│
                                              └─────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Docker Desktop installed and running
- Node.js 18+ 
- Python 3.11+
- Git

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/cloudkali.git
   cd cloudkali
   ```

2. **Build Kali Docker image**
   ```bash
   docker build -t cloudkali/kali-desktop ./images/kali-desktop
   ```

3. **Start all services**
   ```bash
   docker-compose up --build
   ```

4. **Access the application**
   - Frontend: http://localhost:3000
   - API Docs: http://localhost:8000/docs
   - Health Check: http://localhost:8000/health

### Default Credentials

- **Username**: admin
- **Password**: admin123

## 📁 Project Structure

```
cloudkali/
├── backend/                 # FastAPI backend
│   ├── main.py             # Main application
│   ├── requirements.txt    # Python dependencies
│   ├── Dockerfile          # Backend container
│   └── .env               # Environment variables
├── frontend/               # React frontend
│   ├── src/
│   │   ├── pages/         # React pages
│   │   ├── App.tsx        # Main app component
│   │   └── App.css        # Styles
│   ├── Dockerfile         # Frontend container
│   └── package.json       # Node dependencies
├── nginx/                  # Nginx configuration
│   └── nginx.conf         # Reverse proxy config
├── ansible/                # Ansible playbooks
│   ├── inventory.ini      # Server inventory
│   └── playbooks/         # Deployment scripts
├── .github/workflows/      # GitHub Actions
│   └── deploy.yml         # CI/CD pipeline
├── docker-compose.yml      # Multi-container setup
└── deploy.sh              # Deployment script
```

## 🔧 Environment Variables

### Backend (.env)

```env
JWT_SECRET=cloudkali-super-secret-key-2024
MAX_SESSIONS=10
SESSION_TIMEOUT_HOURS=2
```

### Frontend

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## 📚 API Documentation

### Authentication

#### POST /auth/login
```json
{
  "username": "admin",
  "password": "admin123"
}
```

#### Response
```json
{
  "access_token": "eyJ...",
  "token_type": "bearer"
}
```

### Sessions

#### POST /sessions
```json
{
  "os_type": "kali"
}
```

#### Response
```json
{
  "session_id": "uuid",
  "novnc_url": "http://localhost:7522/vnc.html"
}
```

#### GET /sessions
Returns all active sessions for the authenticated user.

#### DELETE /sessions/{id}
Stops and removes a specific session.

### Health Check

#### GET /health
```json
{
  "status": "ok",
  "timestamp": "2024-04-28T11:45:00Z",
  "uptime": {
    "seconds": 3600,
    "hours": 1,
    "minutes": 0
  },
  "sessions": {
    "active": 2,
    "max_allowed": 10
  },
  "docker": {
    "running": true,
    "status": "Docker daemon is running"
  }
}
```

## 🐳 Docker Commands

### Build Images
```bash
# Backend
docker build -t cloudos-backend ./backend

# Frontend
docker build -t cloudos-frontend ./frontend

# Kali Desktop
docker build -t cloudkali/kali-desktop ./images/kali-desktop
```

### Run Services
```bash
# Start all services
docker-compose up -d

# Stop all services
docker-compose down

# View logs
docker-compose logs -f

# Rebuild and start
docker-compose up -d --build
```

## 🔄 Deployment

### Manual Deployment
```bash
chmod +x deploy.sh
./deploy.sh
```

### Ansible Deployment
```bash
# Setup server
ansible-playbook -i ansible/inventory.ini ansible/playbooks/setup_server.yml

# Deploy application
ansible-playbook -i ansible/inventory.ini ansible/playbooks/deploy_app.yml

# Manage packages
ansible-playbook -i ansible/inventory.ini ansible/playbooks/manage_packages.yml

# Backup data
ansible-playbook -i ansible/inventory.ini ansible/playbooks/backup.yml
```

### CI/CD Deployment
- Push to main branch triggers automatic deployment
- GitHub Actions handles the deployment process
- Health checks verify successful deployment

## 🔒 Security Features

- JWT-based authentication
- Session isolation using Docker containers
- Automatic session timeout (2 hours)
- Port range management (7000-8000)
- Firewalled access points
- Environment variable protection

## 🛠️ Development

### Frontend Development
```bash
cd frontend
npm install
npm start
```

### Backend Development
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### Testing
```bash
# Frontend tests
cd frontend
npm test

# Backend tests
cd backend
pytest
```

## 📊 Monitoring

### Health Metrics
- Active sessions count
- Docker daemon status
- Server uptime
- Port availability

### Logs
- Application logs: `docker-compose logs`
- Nginx logs: `/var/log/nginx/`
- System logs: `/var/log/syslog`

## 🚨 Troubleshooting

### Common Issues

1. **Docker not running**
   ```bash
   # Start Docker Desktop
   # Or start Docker service
   sudo systemctl start docker
   ```

2. **Port conflicts**
   ```bash
   # Check port usage
   netstat -tulpn | grep :8000
   
   # Kill conflicting processes
   sudo kill -9 <PID>
   ```

3. **Container won't start**
   ```bash
   # Check container logs
   docker logs <container_name>
   
   # Rebuild container
   docker-compose up -d --build
   ```

4. **Authentication issues**
   ```bash
   # Check JWT secret
   grep JWT_SECRET backend/.env
   
   # Reset user database (dev only)
   rm backend/users.db
   ```

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📞 Support

For support and questions:
- Create an issue on GitHub
- Check the troubleshooting section
- Review the API documentation

---

**Built with ❤️ for cloud computing enthusiasts**

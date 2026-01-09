# Evaly Learning Management System (LMS)

A comprehensive multi-team Learning Management System designed for credit risk training and assessment. This system enables internal teams to create text-based learning content with assessments, track learner progress with detailed time analytics, maintain complete audit trails, and provide data-driven insights through analytics dashboards.

## 🚀 Features

- **Content Management**: Create and manage text-based learning modules with rich content
- **Assessment System**: Build assessments with randomized questions from question banks
- **Time Tracking**: Comprehensive time tracking at page and question levels
- **Role-Based Access**: Multi-team support with role-based permissions
- **Analytics Dashboard**: Detailed analytics and reporting capabilities
- **Audit Trails**: Complete audit logging for compliance and accountability
- **Enrollment System**: Assign modules to learners with due dates and progress tracking
- **File Upload**: Support for various file types with secure storage

## 🛠 Technology Stack

- **Frontend**: React 18 + TypeScript + Vite + TailwindCSS + React Query
- **Backend**: Python 3.11 + FastAPI + SQLAlchemy + Pydantic
- **Database**: SQLite (development) with migration path to PostgreSQL
- **Authentication**: JWT-based with role-based access control
- **Development**: Docker Compose for containerized development
- **Background Jobs**: Python APScheduler for analytics aggregation

## 📋 Prerequisites

- **Docker**: Version 20.10 or higher
- **Docker Compose**: Version 2.0 or higher
- **Git**: For cloning the repository
- **Node.js**: 18+ (for local development)
- **Python**: 3.11+ (for local development)

## 🚀 Quick Start

### 1. Clone the Repository
```bash
git clone https://github.com/MrVish/evaly-lms.git
cd evaly-lms
```

### 2. Environment Setup
```bash
# Copy environment template
cp .env.example .env

# Edit .env file with your settings (optional for development)
# The default values work for local development
```

### 3. Start with Docker Compose (Recommended)
```bash
# Start all services
docker-compose up --build

# Or run in background
docker-compose up -d --build
```

This will start:
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **ReDoc Documentation**: http://localhost:8000/redoc

### 4. Initialize Sample Data
```bash
# Create sample credit risk training data
docker-compose exec backend python reset_and_create_clean_data.py
```

## 🔐 Default Login Credentials

### Admin Account
- **Email**: `admin@creditrisk.com`
- **Password**: `admin123`
- **Role**: Platform Admin
- **Capabilities**: Full system administration, user management, content creation

### Manager Account
- **Email**: `manager@creditrisk.com`
- **Password**: `manager123`
- **Role**: Manager
- **Capabilities**: Team management, analytics viewing

### Content Author Account
- **Email**: `author@creditrisk.com`
- **Password**: `author123`
- **Role**: Content Author
- **Capabilities**: Create and manage learning content

### Sample Learner Accounts (Password: `learner123`)
- `sarah.johnson@bank.com` - Credit Analyst
- `michael.chen@bank.com` - Senior Credit Officer
- `emily.rodriguez@bank.com` - Risk Assessment Specialist
- `david.thompson@bank.com` - Commercial Lending Officer
- `lisa.wang@bank.com` - Credit Risk Manager
- `james.miller@bank.com` - Credit Underwriter
- `maria.garcia@bank.com` - Portfolio Risk Analyst
- `robert.davis@bank.com` - Credit Risk Specialist
- `jennifer.brown@bank.com` - Senior Risk Analyst
- `kevin.lee@bank.com` - Credit Risk Associate

## 📁 Project Structure

```
evaly-lms/
├── frontend/                    # React frontend application
│   ├── src/
│   │   ├── components/         # Reusable UI components
│   │   ├── pages/             # Page components
│   │   ├── services/          # API service layer
│   │   └── main.tsx           # Application entry point
│   ├── package.json
│   └── vite.config.ts
├── backend/                     # FastAPI backend application
│   ├── app/
│   │   ├── api/               # API routes
│   │   ├── core/              # Core configuration
│   │   ├── db/                # Database configuration
│   │   ├── models/            # SQLAlchemy models
│   │   ├── schemas/           # Pydantic schemas
│   │   └── services/          # Business logic services
│   ├── requirements.txt
│   ├── reset_and_create_clean_data.py  # Sample data creation
│   └── various test files
├── data/                        # SQLite database storage
├── uploads/                     # File upload storage
├── docker-compose.yml          # Development environment
├── docker-compose.prod.yml     # Production environment
└── Documentation files
```

## 🔧 Alternative Local Development Setup

### Backend Setup
```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate

pip install -r requirements.txt
cp .env.example .env

# Start backend server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

## 📊 Sample Training Modules

The system comes with pre-configured credit risk training modules:

1. **Fundamentals of Credit Risk**
   - Introduction to credit risk concepts
   - Types of credit risk
   - The 5 C's of Credit framework

2. **Financial Statement Analysis for Credit Risk**
   - Balance sheet analysis and key ratios
   - Cash flow analysis techniques
   - Red flag identification

3. **Credit Scoring and Rating Models**
   - Credit scoring methodologies
   - Rating agency frameworks
   - Model validation techniques

4. **Regulatory Framework and Basel Accords**
   - Basel III capital requirements
   - Credit risk mitigation techniques
   - Regulatory compliance

## 🔗 API Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/api/v1/openapi.json

### Key API Endpoints

#### Authentication
- `POST /api/v1/auth/login` - User login
- `POST /api/v1/auth/logout` - User logout
- `POST /api/v1/auth/refresh` - Refresh token

#### Content Management
- `GET/POST /api/v1/content/modules` - List/create modules
- `GET /api/v1/content/modules/{module_id}` - Get module details
- `POST /api/v1/content/modules/{module_id}/publish` - Publish module

#### Learning & Assessment
- `POST /api/v1/learning/modules/{module_id}/sessions` - Start learning session
- `POST /api/v1/learning/assessments/{assessment_id}/attempts` - Start assessment
- `POST /api/v1/learning/attempts/{attempt_id}/answers` - Submit answer

#### Enrollment
- `POST /api/v1/enrollment/assignments` - Assign module to user
- `POST /api/v1/enrollment/assignments/bulk` - Bulk assign
- `GET /api/v1/enrollment/my-assignments` - Get user's assignments

## 🏗 Production Deployment

### Using Docker Compose
```bash
# Copy production environment template
cp .env.production .env

# Edit .env with production values
# IMPORTANT: Change SECRET_KEY, DATABASE_URL, and other sensitive values

# Start production services
docker-compose -f docker-compose.prod.yml up -d

# With SSL support
docker-compose -f docker-compose.prod.yml --profile with-ssl up -d
```

### Environment Variables

Key environment variables to configure:

```bash
# Security
SECRET_KEY=your-secret-key-change-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=480

# Database
DATABASE_URL=sqlite:///./data/lms.db
# For PostgreSQL: DATABASE_URL=postgresql://user:password@localhost:5432/lms

# CORS
BACKEND_CORS_ORIGINS=https://yourdomain.com,https://www.yourdomain.com

# Rate Limiting
ENABLE_RATE_LIMITING=true
RATE_LIMIT_REQUESTS=100
RATE_LIMIT_WINDOW=60
```

## 🗄 Database Management

### Backup Database
```bash
# Windows
scripts\backup-database.bat

# Linux/Mac
./scripts/backup-database.sh
```

### Restore Database
```bash
# Windows
scripts\restore-database.bat backup-file.db

# Linux/Mac
./scripts/restore-database.sh backup-file.db
```

### Reset Database with Sample Data
```bash
docker-compose exec backend python reset_and_create_clean_data.py
```

## 🔒 Security Features

- **JWT Authentication**: Secure token-based authentication
- **Role-Based Access Control**: Platform Admin, Team Admin, Content Author, Manager, Learner roles
- **Password Hashing**: bcrypt for secure password storage
- **Rate Limiting**: Configurable rate limiting on API endpoints
- **CORS Protection**: Configurable CORS origins
- **Input Validation**: Comprehensive input validation and sanitization
- **Audit Logging**: Complete audit trail of all system activities

## 📈 Analytics & Reporting

- **Completion Rates**: Track module and assessment completion
- **Performance Metrics**: Average scores, pass rates, time analytics
- **Question Analysis**: Question effectiveness and difficulty metrics
- **Time Tracking**: Detailed engagement time at page and question levels
- **Export Capabilities**: Data export for external reporting

## 🧪 Testing

### Run Backend Tests
```bash
cd backend
pytest
```

### Run Specific Tests
```bash
# Test authentication
pytest test_security_final.py

# Test enrollment system
pytest test_enrollment_api.py

# Test assessment functionality
pytest test_assessment_start.py
```

## 📚 Additional Documentation

- **[API Documentation](API_DOCUMENTATION.md)** - Complete API reference
- **[Deployment Guide](DEPLOYMENT.md)** - Detailed deployment instructions
- **[Enrollment System](ENROLLMENT_IMPLEMENTATION.md)** - Enrollment and assignment details
- **[Runbooks](RUNBOOKS.md)** - Operational procedures

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 Development Guidelines

- Follow existing code structure and naming conventions
- Use TypeScript for all frontend code
- Follow FastAPI best practices for backend development
- Write comprehensive tests for new features
- Update documentation when adding new functionality

## 🐛 Troubleshooting

### Common Issues

1. **Database Connection Issues**
   ```bash
   # Check database file permissions
   ls -la ./data/lms.db
   
   # Reset database
   rm ./data/lms.db
   docker-compose restart backend
   ```

2. **Container Issues**
   ```bash
   # Check container status
   docker-compose ps
   
   # View logs
   docker-compose logs backend
   docker-compose logs frontend
   
   # Restart services
   docker-compose restart
   ```

3. **Permission Issues**
   ```bash
   # Fix permissions (Linux/Mac)
   sudo chown -R $USER:$USER ./data ./uploads
   ```

## 📞 Support

For issues and questions:
1. Check the documentation files in the repository
2. Review the API documentation at `/docs`
3. Check existing GitHub issues
4. Create a new issue with detailed information

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

**Repository**: https://github.com/MrVish/evaly-lms.git

**Developed with ❤️ for effective learning management and credit risk training**
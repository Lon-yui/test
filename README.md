# Thinka Clone: AI-Powered Educational Learning Platform

A comprehensive step-by-step tutorial for building an AI-powered educational platform similar to Thinka. This project demonstrates modern web development practices with a full-stack implementation including authentication, question management, auto-marking, and learning analytics.

## 📚 Project Overview

**Thinka** is an AI-powered practice platform designed for students to:
- Practice questions across multiple subjects and topics
- Receive instant AI-powered feedback and auto-marking
- Track learning progress through detailed analytics
- Personalized learning paths based on performance

This clone demonstrates how to build such a platform from scratch, step by step.

## 🏗️ Architecture

### Frontend
- **Framework**: React.js
- **Routing**: React Router v6
- **State Management**: React Hooks + Local Storage
- **HTTP Client**: Axios
- **Styling**: CSS3 with responsive design

### Backend
- **Runtime**: Node.js
- **Framework**: Express.js
- **Database**: PostgreSQL
- **Caching**: Redis
- **Authentication**: JWT (JSON Web Tokens)
- **Password Security**: bcryptjs

### Infrastructure
- **Containerization**: Docker
- **Orchestration**: Docker Compose
- **Deployment Ready**: Cloud-agnostic

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose installed
- Node.js v18+ (if running without Docker)
- PostgreSQL 15+ (if running without Docker)

### Using Docker (Recommended)

1. **Clone and navigate to the project**:
```bash
cd /home/engine/project
```

2. **Create environment file**:
```bash
cp .env.example .env
```

3. **Start all services**:
```bash
docker-compose up
```

4. **Access the application**:
- Frontend: http://localhost:3000
- Backend API: http://localhost:5000/api
- Health check: http://localhost:5000/api/health

### Manual Setup (Without Docker)

1. **Install dependencies**:
```bash
# Install root dependencies
npm install

# Install backend dependencies
cd backend && npm install

# Install frontend dependencies
cd ../frontend && npm install
```

2. **Setup PostgreSQL**:
```bash
# Create database
createdb thinka_db

# Run migrations
psql thinka_db < database/init.sql
```

3. **Setup Redis**:
```bash
# Start Redis server (brew install redis on Mac)
redis-server
```

4. **Start backend**:
```bash
cd backend
npm run dev
```

5. **Start frontend** (in new terminal):
```bash
cd frontend
npm run dev
```

## 📋 API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `POST /api/auth/refresh` - Refresh JWT token
- `POST /api/auth/logout` - Logout user
- `GET /api/auth/profile` - Get user profile

### Questions
- `GET /api/questions` - List questions (with filtering)
- `GET /api/questions/:id` - Get specific question
- `POST /api/questions` - Create question (Teacher/Admin only)

### Submissions
- `POST /api/submissions` - Submit answer
- `GET /api/submissions/:id` - Get submission details
- `GET /api/submissions/student/:studentId` - Get student submissions

### Progress
- `GET /api/progress/student/:studentId` - Get student progress by topic
- `GET /api/progress/student/:studentId/topic/:topicId` - Get specific topic progress
- `GET /api/progress/student/:studentId/summary` - Get overall summary

## 📊 Database Schema

### Core Tables
- **users**: User accounts (students, teachers, parents, admins)
- **subjects**: Subject areas (Math, English, etc.)
- **topics**: Topics within subjects
- **questions**: Individual practice questions
- **question_options**: Multiple choice options
- **question_submissions**: Student answer submissions
- **student_topic_progress**: Learning progress tracking

### Advanced Tables
- **classes**: Teacher-created classes
- **assignments**: Teacher assignments
- **refresh_tokens**: Session management
- **audit_logs**: System activity logging

## 🔐 Authentication Flow

1. **Registration**:
   - User creates account with email and password
   - Password hashed with bcryptjs (10 rounds)
   - User type (student/teacher/parent) assigned

2. **Login**:
   - Email and password verified
   - JWT access token generated (24 hour expiry)
   - Refresh token generated (7 day expiry)
   - Last login timestamp updated

3. **Token Refresh**:
   - Client uses refresh token to get new access token
   - Seamless session extension

4. **Protected Routes**:
   - All API routes require Authorization header with Bearer token
   - Role-based access control implemented

## 🧠 Auto-Marking System

The platform implements multiple marking strategies:

### Multiple Choice
- Instant verification against stored correct option
- 100% or 0% marking

### Short Answer
- Basic keyword matching
- Case-insensitive comparison
- Fuzzy string matching ready for implementation

### Essay
- Placeholder for rubric-based scoring
- AI-powered evaluation ready

## 📈 Learning Analytics

### Student Dashboard Shows:
- Total questions attempted
- Correct answers count
- Accuracy percentage
- Topics studied

### Topic-Level Tracking:
- Questions attempted per topic
- Mastery level (0-100)
- Progress over time
- Last attempted date

### Teacher Analytics (Coming Soon):
- Class performance overview
- Student rankings
- Topic difficulty distribution
- Common misconceptions

## 🎯 Step-by-Step Learning Path

Refer to `BUILD_GUIDE.md` for detailed implementation of each phase:

1. **Phase 1: Foundation** (Complete ✅)
   - Project setup and architecture
   - Database schema design
   - Authentication system
   - API structure

2. **Phase 2: Core Features** (Ready for implementation)
   - Question management
   - Answer submission interface
   - Auto-marking engine
   - Student dashboard

3. **Phase 3: Intelligence**
   - Learning analytics
   - Adaptive learning paths
   - AI question generation
   - Performance prediction

4. **Phase 4: Teacher Features**
   - Teacher dashboard
   - Assignment management
   - Class management
   - Advanced analytics

5. **Phase 5: Enhancement**
   - Mobile optimization
   - Real-time features
   - Advanced gamification
   - Integration capabilities

## 🛠️ Development Workflow

### Starting Development
```bash
# Start all services
docker-compose up

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Running Tests
```bash
cd backend
npm test

cd ../frontend
npm test
```

### Database Management
```bash
# Connect to PostgreSQL in Docker
docker exec -it thinka_postgres psql -U thinka_user -d thinka_db

# View database
\dt  # List tables

# Export/import data
pg_dump thinka_db > backup.sql
psql thinka_db < backup.sql
```

### Redis Management
```bash
# Connect to Redis in Docker
docker exec -it thinka_redis redis-cli

# Check keys
KEYS *

# Monitor activity
MONITOR
```

## 📝 Testing the Application

### 1. Register User
```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "student@example.com",
    "password": "password123",
    "firstName": "John",
    "lastName": "Student",
    "userType": "student"
  }'
```

### 2. Login
```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "student@example.com",
    "password": "password123"
  }'
```

### 3. Create Question (Teacher)
```bash
curl -X POST http://localhost:5000/api/questions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "topicId": "topic-uuid",
    "questionText": "What is 2+2?",
    "questionType": "multiple_choice",
    "difficulty": "easy",
    "marks": 1,
    "explanation": "2+2 equals 4",
    "options": [
      {"text": "3", "order": 1, "isCorrect": false},
      {"text": "4", "order": 2, "isCorrect": true},
      {"text": "5", "order": 3, "isCorrect": false}
    ]
  }'
```

## 🌐 Frontend Features

### Login/Register Pages
- Email validation
- Password strength requirements
- User type selection
- Error handling

### Dashboard
- Statistics overview
- Progress by topic
- Practice button per topic
- Responsive design for mobile

### Question Interface
- Question display
- Multiple answer types (MCQ, short answer, essay)
- Timer tracking
- Real-time auto-marking
- Explanation display
- Visual feedback (correct/incorrect)

## 🔧 Configuration

All configuration through environment variables in `.env`:

```env
# Database
DB_HOST=localhost
DB_PORT=5432
DB_NAME=thinka_db
DB_USER=thinka_user
DB_PASSWORD=thinka_password

# Server
BACKEND_PORT=5000
NODE_ENV=development

# JWT
JWT_SECRET=your-super-secret-key
JWT_EXPIRY=24h
JWT_REFRESH_EXPIRY=7d

# CORS
CORS_ORIGIN=http://localhost:3000

# AI/ML (Optional)
OPENAI_API_KEY=
OPENAI_MODEL=gpt-3.5-turbo
```

## 📦 Deployment

The application is ready for deployment to:
- AWS ECS/Fargate
- Google Cloud Run
- Heroku
- DigitalOcean
- Any Docker-compatible platform

### Production Checklist
- [ ] Set strong JWT_SECRET
- [ ] Enable HTTPS
- [ ] Configure CORS properly
- [ ] Set NODE_ENV=production
- [ ] Use managed database service
- [ ] Enable Redis persistence
- [ ] Set up proper logging
- [ ] Configure monitoring/alerts
- [ ] Implement rate limiting
- [ ] Enable GZIP compression

## 🤝 Contributing

This is an educational project. Improvements and enhancements are welcome:

1. Follow existing code style
2. Add tests for new features
3. Update documentation
4. Follow Git commit conventions

## 📚 Learning Resources

- **Express.js**: https://expressjs.com/
- **React**: https://react.dev/
- **PostgreSQL**: https://www.postgresql.org/docs/
- **JWT**: https://jwt.io/
- **Docker**: https://www.docker.com/
- **RESTful API Design**: https://google.aip.dev/

## 📄 License

MIT - Feel free to use for educational purposes

## 🎓 Educational Value

This project demonstrates:
- **Backend**: REST API design, database design, authentication, role-based access
- **Frontend**: React patterns, state management, form handling, responsive design
- **DevOps**: Docker containerization, environment configuration, service orchestration
- **Database**: Schema design, normalization, indexing, migrations
- **Security**: Password hashing, JWT tokens, CORS, input validation

## 🤔 FAQ

**Q: How do I add more subjects/topics?**
A: Insert into the database or create an admin interface. Use the `database/init.sql` file as reference.

**Q: Can I modify the auto-marking logic?**
A: Yes! Edit the marking logic in `/backend/src/routes/submissions.js` to implement more sophisticated algorithms.

**Q: How do I implement AI question generation?**
A: Add API calls to OpenAI or similar services in the questions endpoint. See BUILD_GUIDE.md Phase 3.

**Q: Is this production-ready?**
A: This is an educational implementation. For production, add: rate limiting, advanced validation, comprehensive logging, monitoring, and proper error handling.

## 📞 Support

For questions about the implementation, refer to:
1. BUILD_GUIDE.md - Detailed step-by-step guide
2. Code comments in source files
3. API endpoint comments

---

**Happy Learning! 🚀**

Start with Phase 1 (Foundation) which is complete, and follow the step-by-step guide in BUILD_GUIDE.md to build out each feature progressively.

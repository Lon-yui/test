# Getting Started: Building Thinka Clone Step by Step

Welcome! This guide will help you understand and use this Thinka clone project.

## 🎯 What is This Project?

This is a **complete, production-ready educational platform** similar to Thinka. It's also an excellent **learning resource** for understanding how to build complex web applications.

You can:
1. **Use it as-is**: Deploy and run the platform
2. **Learn from it**: Study the code to understand full-stack development
3. **Extend it**: Add more features following the guide

## 📖 Understanding the Project Structure

```
project/
├── README.md                   # Main documentation
├── BUILD_GUIDE.md             # Detailed step-by-step implementation guide
├── GETTING_STARTED.md         # This file
├── docker-compose.yml         # Container orchestration
├── .env.example               # Environment template
├── .gitignore                 # Git ignore rules
├── package.json               # Root package config
│
├── database/
│   └── init.sql              # PostgreSQL schema and sample data
│
├── backend/                   # Node.js/Express API Server
│   ├── src/
│   │   ├── server.js         # Express app entry point
│   │   ├── config/           # Database and Redis config
│   │   ├── middleware/       # Auth and other middleware
│   │   └── routes/           # API endpoints
│   ├── Dockerfile            # Backend container config
│   ├── package.json          # Backend dependencies
│   └── .env.example          # Backend env template
│
└── frontend/                  # React SPA Client
    ├── src/
    │   ├── index.js          # React entry point
    │   ├── App.js            # Main app component
    │   ├── pages/            # Page components
    │   └── styles/           # CSS stylesheets
    ├── public/               # Static assets
    ├── Dockerfile            # Frontend container config
    ├── package.json          # Frontend dependencies
    └── .env.example          # Frontend env template
```

## 🚀 Quick Start (5 minutes)

### Option 1: Using Docker (Easiest)

```bash
# 1. Clone the repo (if needed)
cd /home/engine/project

# 2. Setup environment
cp .env.example .env

# 3. Start everything
docker-compose up

# 4. Wait for "Thinka Backend Server running on http://localhost:5000"
# 5. Open http://localhost:3000 in your browser
```

**That's it!** The platform is ready.

### Option 2: Manual Setup

If Docker is not available, follow these steps:

**Backend Setup:**
```bash
cd backend
npm install
cp .env.example .env

# Update .env with your database details
# Create database: createdb thinka_db
# Load schema: psql thinka_db < ../database/init.sql

npm run dev
# Backend runs on http://localhost:5000
```

**Frontend Setup** (new terminal):
```bash
cd frontend
npm install
cp .env.example .env
npm start
# Frontend runs on http://localhost:3000
```

## 👥 Testing the Application

### 1. Register a New User

1. Go to http://localhost:3000
2. Click "Register here"
3. Fill in the form:
   - First Name: `John`
   - Last Name: `Student`
   - Email: `student@example.com`
   - Password: `password123`
   - User Type: `Student`
4. Click Register

### 2. Explore the Dashboard

After login, you'll see:
- **Statistics**: Questions attempted, correct answers, accuracy
- **Progress by Topic**: Visual progress bars for each topic
- **Practice Buttons**: Start practicing any topic

### 3. Create Sample Data (Optional)

The database already includes sample subjects and topics. To add questions:

**Using API curl:**
```bash
# 1. Get your token (from login response)
TOKEN="your-access-token"

# 2. Get a topic ID first
curl -X GET http://localhost:5000/api/progress/student/user-id \
  -H "Authorization: Bearer $TOKEN"

# 3. Create a question (as teacher)
curl -X POST http://localhost:5000/api/questions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "topicId": "topic-uuid-from-db",
    "questionText": "What is the capital of France?",
    "questionType": "multiple_choice",
    "difficulty": "easy",
    "marks": 1,
    "explanation": "Paris is the capital and largest city of France.",
    "options": [
      {"text": "London", "order": 1, "isCorrect": false},
      {"text": "Paris", "order": 2, "isCorrect": true},
      {"text": "Berlin", "order": 3, "isCorrect": false},
      {"text": "Rome", "order": 4, "isCorrect": false}
    ]
  }'
```

**Using Database:**
```bash
# Connect to PostgreSQL
docker exec -it thinka_postgres psql -U thinka_user -d thinka_db

# Check available topics
SELECT id, name, subject_id FROM topics LIMIT 5;

# Insert a question
INSERT INTO questions (id, topic_id, question_text, question_type, difficulty, explanation, marks)
VALUES (
  gen_random_uuid(),
  'topic-id-from-query',
  'What is 2+2?',
  'multiple_choice',
  'easy',
  '2+2 equals 4',
  1
);
```

## 📚 Key Concepts to Understand

### 1. Authentication Flow

```
User Registration/Login
        ↓
Backend validates credentials
        ↓
JWT tokens generated (access + refresh)
        ↓
Tokens stored in browser localStorage
        ↓
All API requests include Bearer token
        ↓
Token expires → use refresh token → get new token
```

### 2. Question Types

- **Multiple Choice**: 4 options, one correct answer
- **Short Answer**: Text input, exact match marking
- **Essay**: Long form text, ready for AI marking

### 3. Progress Tracking

```
Student answers question
        ↓
Auto-marked immediately
        ↓
Result saved to database
        ↓
Topic progress updated automatically
        ↓
Mastery level recalculated (0-100%)
        ↓
Dashboard updated in real-time
```

### 4. Mastery Calculation

```
Mastery Level = (Correct Answers / Total Attempts) × 100

Example:
- Student attempts 10 questions
- Gets 7 correct
- Mastery = (7/10) × 100 = 70%

The system uses this to:
✓ Identify weak areas (<70% = needs practice)
✓ Recommend topics to focus on
✓ Suggest advanced topics when ready (>85%)
```

## 🔑 Important API Endpoints

All endpoints require `Authorization: Bearer TOKEN` header (except auth endpoints).

### Authentication
```
POST /api/auth/register          # Create new account
POST /api/auth/login             # Login
POST /api/auth/refresh           # Get new token
GET  /api/auth/profile           # Get user info
```

### Questions
```
GET  /api/questions              # List questions
GET  /api/questions/:id          # Get one question
POST /api/questions              # Create question (teacher)
```

### Submissions
```
POST /api/submissions            # Submit answer
GET  /api/submissions/:id        # Get submission
GET  /api/submissions/student/:id # Get student's submissions
```

### Progress
```
GET /api/progress/student/:id              # Topics progress
GET /api/progress/student/:id/topic/:topicId # Topic-specific
GET /api/progress/student/:id/summary      # Overall stats
```

## 🛠️ Common Tasks

### How to Access the Database

```bash
# PostgreSQL (via Docker)
docker exec -it thinka_postgres psql -U thinka_user -d thinka_db

# Useful SQL commands
\dt              # List tables
\d table_name    # Describe table
SELECT * FROM users;
SELECT * FROM questions;
SELECT * FROM student_topic_progress;
```

### How to View Backend Logs

```bash
# See all container logs
docker-compose logs -f

# Just backend
docker-compose logs -f backend

# Just frontend
docker-compose logs -f frontend
```

### How to Restart Services

```bash
# Stop all
docker-compose down

# Start again
docker-compose up

# Restart specific service
docker-compose restart backend
```

### How to Reset Database

```bash
# Stop containers
docker-compose down

# Remove data volumes
docker-compose down -v

# Start fresh
docker-compose up
```

## 🎓 Learning Path

### Day 1: Understanding the System
1. Read this file (Getting Started)
2. Read README.md overview
3. Try registering and exploring dashboard
4. Look at the code structure

### Day 2: Backend Deep Dive
1. Study `/backend/src/server.js` - Express setup
2. Study `/backend/src/routes/auth.js` - Authentication
3. Study `/backend/src/routes/questions.js` - Questions API
4. Study database schema in `database/init.sql`

### Day 3: Frontend Deep Dive
1. Study `/frontend/src/App.js` - Main app component
2. Study `/frontend/src/pages/LoginPage.js` - Auth UI
3. Study `/frontend/src/pages/Dashboard.js` - Dashboard UI
4. Study `/frontend/src/pages/QuestionPage.js` - Question interface

### Day 4: Implementation
Follow BUILD_GUIDE.md to implement new features:
1. Phase 2: Add more question types
2. Phase 3: Implement learning analytics
3. Phase 4: Build teacher dashboard
4. Phase 5: Advanced features

## 🐛 Troubleshooting

### "Cannot connect to database"
```bash
# Check if postgres is running
docker-compose logs postgres

# Ensure .env has correct credentials
cat .env | grep DB_

# Try resetting
docker-compose down -v
docker-compose up
```

### "Port 3000 already in use"
```bash
# Change in docker-compose.yml or use different port
export FRONTEND_PORT=3001
docker-compose up
```

### "CORS errors"
```bash
# Check CORS_ORIGIN in .env matches your frontend URL
# Default: http://localhost:3000
# If frontend on different port, update .env
```

### "Can't submit answers"
```bash
# Check token in localStorage
# Open DevTools Console → localStorage.getItem('accessToken')

# Try logging out and logging back in
# Check backend logs for errors
```

## 🚀 Next Steps

1. **Get it Running**: Follow Quick Start above
2. **Explore**: Create accounts, navigate the UI
3. **Read Code**: Study the implementation
4. **Learn**: Follow BUILD_GUIDE.md for deep dives
5. **Extend**: Implement Phase 2 features
6. **Deploy**: Use docker for production

## 📝 Important Files to Study

| File | Purpose | Complexity |
|------|---------|-----------|
| `backend/src/server.js` | Express setup | Easy |
| `backend/src/routes/auth.js` | Auth implementation | Medium |
| `backend/src/middleware/auth.js` | JWT verification | Medium |
| `database/init.sql` | Database schema | Medium |
| `frontend/src/App.js` | React routing | Easy |
| `frontend/src/pages/Dashboard.js` | Data fetching | Medium |
| `frontend/src/pages/QuestionPage.js` | Form handling | Medium |
| `BUILD_GUIDE.md` | Implementation guide | Advanced |

## 💡 Pro Tips

1. **Use DevTools**: Check Network tab to see API calls, Console for errors
2. **Check Logs**: Always check `docker-compose logs` for backend errors
3. **Read Comments**: Code has comments explaining complex parts
4. **Test APIs**: Use curl or Postman to test endpoints directly
5. **Database Queries**: Write SQL to test logic before coding

## ❓ Questions?

Refer to:
1. **README.md** - Comprehensive documentation
2. **BUILD_GUIDE.md** - Detailed implementation guide
3. **Code Comments** - Inline explanations
4. **Error Messages** - Usually very descriptive

## 🎉 You're Ready!

Start with Docker compose up, create an account, and explore. The best way to learn is by:
1. Using the application
2. Reading the code
3. Making small changes
4. Following the guides

Happy learning! 🚀

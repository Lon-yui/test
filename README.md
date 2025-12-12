# Project Structure for AI-Powered Learning Platform

This is a comprehensive educational platform similar to Thinka, featuring:

- AI-powered question generation
- Adaptive learning paths
- Auto-marking system
- Progress analytics
- Multi-user support (students, teachers, parents)

## Project Structure

```
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py         # FastAPI application
│   │   ├── database.py     # Database connection
│   │   ├── models/         # SQLAlchemy models
│   │   ├── schemas/        # Pydantic schemas
│   │   ├── routers/        # API routes
│   │   ├── services/       # Business logic
│   │   ├── ai/            # AI integration
│   │   └── utils/         # Utility functions
│   ├── alembic/           # Database migrations
│   └── tests/
├── frontend/              # Next.js frontend
│   ├── components/
│   ├── pages/
│   ├── styles/
│   └── utils/
└── docker-compose.yml     # Development setup
```

## Getting Started

1. Set up environment variables (see .env.example)
2. Install dependencies: `pip install -r requirements.txt`
3. Run database migrations
4. Start the development server

## Key Features Implemented

### 1. AI Question Generation
- Uses OpenAI GPT to generate unlimited questions
- Supports multiple subjects and difficulty levels
- Generates various question types (MCQ, short answer, essay)

### 2. Adaptive Learning
- Analyzes student performance patterns
- Identifies knowledge gaps
- Adjusts difficulty and content accordingly

### 3. Auto-Marking System
- AI-powered answer evaluation
- Detailed feedback and explanations
- Grade-level appropriate comments

### 4. Progress Analytics
- Real-time performance tracking
- Topic-wise strength/weakness analysis
- Learning path recommendations

### 5. Teacher Tools
- Class management
- Assignment creation and distribution
- Student progress monitoring
- Performance analytics
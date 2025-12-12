# Thinka Clone: Architecture & Design Patterns

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        CLIENT TIER (Frontend)                        │
│  ┌────────────────────────────────────────────────────────────────┐ │
│  │ React.js Single Page Application (SPA)                        │ │
│  │ ├─ Authentication Pages (Login, Register)                     │ │
│  │ ├─ Student Dashboard (Progress, Statistics)                   │ │
│  │ ├─ Question Interface (Answer, Feedback)                      │ │
│  │ ├─ Teacher Dashboard (TBD)                                    │ │
│  │ └─ Real-time Synchronization via Axios & LocalStorage        │ │
│  └────────────────────────────────────────────────────────────────┘ │
│                         Browser (3000)                               │
└──────────────────────────────┬──────────────────────────────────────┘
                               │ HTTP/REST
                               ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      APPLICATION TIER (Backend)                      │
│  ┌────────────────────────────────────────────────────────────────┐ │
│  │ Express.js REST API Server                                    │ │
│  │                                                                │ │
│  │ Routes:                         Middleware:                   │ │
│  │ ├─ /api/auth/*                  ├─ CORS                      │ │
│  │ ├─ /api/questions/*             ├─ JWT Auth                  │ │
│  │ ├─ /api/submissions/*           ├─ Role-based Access        │ │
│  │ ├─ /api/progress/*              ├─ Request Validation       │ │
│  │ └─ /api/health                  └─ Error Handler            │ │
│  │                                                                │ │
│  │ Services:                                                     │ │
│  │ ├─ Authentication Service                                    │ │
│  │ ├─ Question Service                                          │ │
│  │ ├─ Marking Engine (Auto-Marking)                            │ │
│  │ ├─ Progress Calculator                                       │ │
│  │ └─ Analytics Service                                         │ │
│  └────────────────────────────────────────────────────────────────┘ │
│                         Node.js (5000)                               │
└──────────────────────┬────────────────────────┬──────────────────────┘
                       │                        │
          SQL Queries  │                        │ Caching
                       ▼                        ▼
┌────────────────────────────────┐  ┌──────────────────────────────┐
│   DATA TIER (Persistence)      │  │   CACHE TIER (Performance)   │
│                                │  │                              │
│  PostgreSQL 15                 │  │  Redis                       │
│  ├─ 16 Tables                  │  │  ├─ Session Cache           │ 
│  ├─ Relationships              │  │  ├─ User Tokens            │
│  ├─ Triggers for Progress      │  │  ├─ Question Cache         │
│  ├─ Indexes for Performance    │  │  └─ Analytics Cache        │
│  └─ Audit Logging              │  └──────────────────────────────┘
│                                │
│  Key Tables:                   │
│  ├─ users (5)                  │
│  ├─ subjects (1)               │
│  ├─ topics (4)                 │
│  ├─ questions (4)              │
│  ├─ question_options (1)       │
│  ├─ question_submissions (8)   │
│  ├─ student_topic_progress (3) │
│  ├─ classes (2)                │
│  ├─ assignments (3)            │
│  ├─ refresh_tokens (2)         │
│  └─ audit_logs (4)             │
└────────────────────────────────┘
```

## Data Flow Diagrams

### 1. Registration & Authentication Flow

```
User (Frontend)
    │
    ├─→ Fill Registration Form
    │
    ├─→ POST /api/auth/register
    │   {email, password, firstName, lastName, userType}
    │
    ├──────→ Backend Processing
    │        ├─ Validate Input (email format, password strength)
    │        ├─ Check Email Uniqueness
    │        ├─ Hash Password (bcryptjs)
    │        ├─ Generate UUID for user ID
    │        ├─ Insert into users table
    │        └─ Generate JWT Tokens
    │
    ├─← 201 Created Response
    │   {user, accessToken, refreshToken}
    │
    └─→ Store in LocalStorage
        ├─ localStorage.accessToken
        ├─ localStorage.refreshToken
        └─ localStorage.user

Dashboard loads automatically on redirect
```

### 2. Question Answering & Auto-Marking

```
Student Views Question
    │
    ├─→ GET /api/questions/{id}
    │
    ├──────→ Backend
    │        ├─ Fetch from questions table
    │        ├─ If MCQ: fetch question_options
    │        └─ Return with formatting
    │
    ├─← Question Data with options/format
    │
    └─→ Display in UI
        ├─ Show question text
        ├─ Show difficulty/marks badges
        ├─ Show appropriate input (MCQ/text/textarea)
        └─ Start timer (optional)

Student Submits Answer
    │
    ├─→ POST /api/submissions
    │   {questionId, submittedAnswer, timeTakenSeconds}
    │
    ├──────→ Backend Auto-Marking
    │        ├─ Get Question Details
    │        ├─ Get Correct Answer
    │        │
    │        ├─ Mark Based on Type:
    │        │  ├─ MCQ: exact match
    │        │  ├─ Short: keyword matching
    │        │  └─ Essay: TBD (AI)
    │        │
    │        ├─ Create submission record
    │        ├─ Calculate score
    │        └─ Trigger update_student_topic_progress
    │
    ├─← 201 Created + Result
    │   {isCorrect, score}
    │
    ├─→ Trigger Stored Procedure
    │   ├─ Find topic_id from question_id
    │   ├─ UPDATE student_topic_progress
    │   │   ├─ questions_attempted + 1
    │   │   ├─ questions_correct += (if correct)
    │   │   └─ mastery_level = (correct/attempted)*100
    │   └─ Update timestamp
    │
    └─→ Show Feedback to Student
        ├─ Correct/Incorrect badge
        ├─ Score display
        ├─ Explanation
        └─ Button to next question or dashboard
```

### 3. Progress Retrieval & Analytics

```
Student Opens Dashboard
    │
    ├─→ GET /api/progress/student/{studentId}
    │
    ├──────→ Backend Query
    │        SELECT * FROM student_topic_progress
    │        JOIN topics ON ...
    │        JOIN subjects ON ...
    │        WHERE student_id = ?
    │        ORDER BY mastery_level DESC
    │
    ├─← Array of Progress Records
    │   [{
    │     id, student_id, topic_id,
    │     topic_name, subject_name,
    │     questions_attempted, questions_correct,
    │     mastery_level, last_attempted_at
    │   }, ...]
    │
    ├─→ GET /api/progress/student/{studentId}/summary
    │
    ├──────→ Backend Aggregation
    │        ├─ Count topics_studied
    │        ├─ Sum total_questions_attempted
    │        ├─ Sum total_questions_correct
    │        ├─ Calculate average_mastery_level
    │        └─ Calculate accuracy_percentage
    │
    ├─← Summary Statistics
    │   {
    │     topics_studied, total_questions_attempted,
    │     total_questions_correct, average_mastery_level,
    │     accuracy_percentage
    │   }
    │
    └─→ Render Dashboard
        ├─ Display stat cards
        ├─ Show progress bars per topic
        ├─ Enable practice buttons
        └─ Show growth trends
```

## Database Schema Design

### Entity Relationship Model

```
                              ┌──────────────┐
                              │    Users     │
                              └──────────────┘
                                    │
                  ┌─────────────────┼─────────────────┐
                  │                 │                 │
         (teacher/creator)  (student)           (parent)
                  │                 │                 │
                  ▼                 ▼                 ▼
            ┌──────────┐    ┌─────────────────┐  ┌─────────┐
            │ Teachers │    │ Student/Topic   │  │ Parents │
            │(Classes) │    │ Progress        │  │(Monitor)│
            └──────────┘    └─────────────────┘  └─────────┘
                  │                 ▲
                  │                 │
                  ▼                 │
            ┌──────────┐    ┌───────────────┐
            │ Classes  │◄──┤ Enrollments   │
            └──────────┘    └───────────────┘
                  │
                  ▼
         ┌────────────────┐
         │ Assignments    │
         └────────────────┘
                  │
                  ▼
         ┌────────────────────────┐
         │ Assignment Classes     │
         └────────────────────────┘

         ┌──────────┐
         │ Subjects │
         └──────────┘
              │
              ▼
         ┌────────┐
         │ Topics │◄──┬────────────────────┐
         └────────┘   │ (prerequisites)    │
              │       └────────────────────┘
              │
              ▼
         ┌───────────┐
         │ Questions │
         └───────────┘
              │
              ├─→ Question Options (for MCQ)
              │
              ▼
    ┌──────────────────────┐
    │ Question Submissions │
    │ + Auto-Marking       │
    └──────────────────────┘
```

### Key Relationships

**One-to-Many**:
- User → Classes (teacher creates many classes)
- User → Submissions (student submits many answers)
- Subject → Topics
- Topic → Questions
- Question → Submissions
- Class → Enrollments

**Many-to-Many** (via Junction Tables):
- Classes ↔ Assignments (through assignment_classes)
- Classes ↔ Students (through class_enrollments)

**Self-Referencing**:
- Topics → Topics (prerequisite_topic_ids)

## Authentication & Security

### JWT Token Architecture

```
┌─ Access Token ─────────────────┐
│  Payload:                       │
│  {                              │
│    id: "user-uuid",            │
│    user_type: "student",       │
│    iat: timestamp,             │
│    exp: timestamp + 24h        │
│  }                              │
│  Secret: JWT_SECRET            │
│  Algorithm: HS256              │
└─────────────────────────────────┘
           ▼ (when expired)
┌─ Refresh Token ────────────────┐
│  Payload:                       │
│  {                              │
│    id: "user-uuid",            │
│    iat: timestamp,             │
│    exp: timestamp + 7d         │
│  }                              │
│  Used to get new access token  │
│  Stored in refresh_tokens table│
└─────────────────────────────────┘
```

### Request Authentication Flow

```
Client Stores Token in LocalStorage
    │
    ▼
Each API Request:
    Header: Authorization: Bearer <token>
    │
    ▼
Backend authMiddleware:
    ├─ Extract token from header
    ├─ Verify signature with JWT_SECRET
    ├─ Check expiration
    ├─ If valid: attach user to req.user
    └─ If invalid: return 401 Unauthorized
    │
    ▼
Route Handler (has user context):
    ├─ Use req.user.id for authorization
    ├─ Use req.user.user_type for role checks
    └─ Process request securely
```

## API Design Patterns

### RESTful Endpoint Structure

```
Resource-Based URLs:
  GET    /api/questions              # List all
  GET    /api/questions/:id          # Get one
  POST   /api/questions              # Create (auth required)
  PUT    /api/questions/:id          # Update (future)
  DELETE /api/questions/:id          # Delete (future)

Nested Resources:
  GET    /api/progress/student/:id
  GET    /api/progress/student/:id/topic/:topicId

Consistency:
  - HTTP methods match CRUD operations
  - Status codes are standard (201 for create, 200 for success, etc.)
  - Error responses have consistent format: {error: "message"}
  - Pagination with limit/offset for large datasets
```

### Error Handling Pattern

```
Try-Catch Pattern in Routes:
    try {
        // Validation
        // Database operation
        // Response
        res.status(201).json(result);
    } catch (err) {
        console.error('Operation error:', err);
        res.status(500).json({error: 'Internal server error'});
    }

Standard HTTP Status Codes:
  200 OK              - Success
  201 Created         - Resource created
  400 Bad Request     - Validation failed
  401 Unauthorized    - Auth failed
  403 Forbidden       - Insufficient permissions
  404 Not Found       - Resource doesn't exist
  409 Conflict        - Duplicate (e.g., email taken)
  500 Server Error    - Unexpected error
```

## Frontend Component Architecture

### Component Hierarchy

```
App (Main Router)
├─ LoginPage
│  └─ Form
│     └─ Input Fields
├─ RegisterPage
│  └─ Form
│     └─ Input Fields
└─ Protected Routes
   ├─ Dashboard
   │  ├─ Navbar
   │  ├─ Stats Cards Grid
   │  └─ Progress Items List
   │     └─ Progress Bar
   └─ QuestionPage
      ├─ Navbar
      └─ Question Card
         ├─ Meta (Difficulty, Marks)
         ├─ Question Text
         ├─ Answer Input
         │  ├─ MCQ Options
         │  ├─ Text Input
         │  └─ Textarea
         ├─ Submit Button
         └─ Result Display
            ├─ Correct/Incorrect Badge
            ├─ Score
            └─ Explanation
```

### State Management Pattern

```
Local Component State:
  ├─ Form inputs (email, password, etc.)
  ├─ Loading states (submitting, fetching)
  ├─ Error messages
  └─ UI state (modal open, tab selected)

LocalStorage (Persistent Client State):
  ├─ accessToken (JWT)
  ├─ refreshToken (JWT)
  └─ user (User object)

Server State (API):
  ├─ User profile
  ├─ Questions
  ├─ Progress data
  └─ Submission results

Flow:
  Login → Store tokens in localStorage
  Page load → Read tokens from localStorage
  API call → Include token in header
  Response → Update component state
  Logout → Clear localStorage
```

## Performance Optimizations

### Database Level
- Indexes on frequently queried columns (user_id, question_id, submitted_at)
- Foreign key constraints for referential integrity
- Triggers for automatic calculations
- Connection pooling in Node.js driver

### Application Level
- Async/await for non-blocking operations
- Error handling prevents crashes
- Pagination for large datasets (limit/offset)
- caching with Redis (ready for implementation)

### Frontend Level
- React Router for client-side routing (no full page reloads)
- LocalStorage for token persistence
- Responsive CSS for mobile optimization
- Lazy loading structure ready for implementation

## Scalability Considerations

### Horizontal Scaling
- Stateless API design (no session affinity needed)
- JWT tokens for distributed auth
- Redis for shared cache layer
- Database connection pooling

### Vertical Scaling
- Efficient SQL queries with proper indexes
- Pagination to limit data transfers
- Compression-ready response format

### Future Enhancements
- Load balancer (nginx, AWS ELB)
- Database read replicas for analytics
- Message queue (RabbitMQ) for async operations
- CDN for static assets
- API rate limiting

## Security Architecture

### Input Validation
```
All user inputs validated:
├─ Email format validation
├─ Password strength (min 8 chars)
├─ SQL injection prevention (parameterized queries)
├─ XSS prevention (no HTML injection)
└─ Rate limiting (ready for implementation)
```

### Password Security
```
Registration → Hash with bcryptjs (10 rounds)
Storage → Only hash stored, never plain text
Login → Compare hash with stored hash
Transmission → Always over HTTPS (production)
```

### Token Management
```
Access Token:
├─ 24 hour expiration
├─ Contains only id and user_type
└─ Verified on each request

Refresh Token:
├─ 7 day expiration
├─ Used only for token refresh
├─ Stored in database (can be revoked)
└─ Separate from access token
```

## Testing Strategy

### Unit Testing (Backend)
```
Routes: Test each endpoint with valid/invalid inputs
Models: Test database queries and calculations
Middleware: Test JWT verification
```

### Integration Testing (Backend)
```
Auth flow: Register → Login → Access protected route
Question flow: Create → Submit → Mark
Progress flow: Submit answers → Calculate mastery
```

### Frontend Testing
```
Components: Test rendering with different data
Forms: Test validation and submission
Auth flow: Test login/logout cycle
Routing: Test page navigation
```

## Deployment Architecture

### Docker Compose (Development)
```
Services:
├─ postgres (database)
├─ redis (cache)
├─ backend (API server)
└─ frontend (web server)

Networking:
├─ Internal network for service-to-service
└─ Exposed ports for client access
```

### Production Deployment (Recommended)
```
├─ Managed Database (AWS RDS, GCP Cloud SQL)
├─ Managed Cache (AWS ElastiCache, GCP Memorystore)
├─ Container Orchestration (Kubernetes, ECS)
├─ Load Balancer (AWS ALB, GCP LB)
├─ CDN (CloudFront, Cloudflare)
└─ Monitoring (CloudWatch, Datadog)
```

---

This architecture provides a solid foundation for an educational platform with room for growth and enhancement.

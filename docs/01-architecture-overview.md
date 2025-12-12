# Part 1: Understanding Modern Web Application Architecture

## Overview

Modern web applications like app.thinka.hk follow a client-server architecture with multiple layers. Understanding this architecture is crucial before building your own application.

## The Big Picture

```
┌─────────────────────────────────────────────────────────┐
│                        Users                             │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│                  Frontend (Client)                       │
│  ┌─────────────────────────────────────────────────┐   │
│  │  React/Vue/Angular Application                   │   │
│  │  - User Interface                                │   │
│  │  - Client-side Logic                             │   │
│  │  - State Management                              │   │
│  └─────────────────────────────────────────────────┘   │
└────────────────────┬────────────────────────────────────┘
                     │ HTTP/HTTPS Requests
                     │ (REST API / GraphQL)
┌────────────────────▼────────────────────────────────────┐
│                  Backend (Server)                        │
│  ┌─────────────────────────────────────────────────┐   │
│  │  Node.js / Python / Java Application            │   │
│  │  - API Endpoints                                 │   │
│  │  - Business Logic                                │   │
│  │  - Authentication                                │   │
│  └─────────────────────────────────────────────────┘   │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│                   Database                               │
│  ┌─────────────────────────────────────────────────┐   │
│  │  PostgreSQL / MongoDB / MySQL                    │   │
│  │  - Data Storage                                  │   │
│  │  - Data Retrieval                                │   │
│  └─────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
```

## Key Components

### 1. Frontend (Client-Side)

The frontend is what users see and interact with in their web browser.

**Responsibilities:**
- Display user interface
- Handle user interactions
- Make requests to the backend
- Manage application state
- Validate user input

**Technologies:**
- HTML, CSS, JavaScript/TypeScript
- Frontend frameworks (React, Vue, Angular)
- State management (Redux, Vuex, Context API)
- Build tools (Webpack, Vite)

### 2. Backend (Server-Side)

The backend handles the business logic and data processing.

**Responsibilities:**
- Process client requests
- Enforce business rules
- Authenticate and authorize users
- Interact with databases
- Handle file uploads/downloads
- Send notifications

**Technologies:**
- Runtime environments (Node.js, Python, Java)
- Web frameworks (Express, FastAPI, Spring)
- Authentication libraries (Passport, JWT)
- API design (REST, GraphQL)

### 3. Database

The database stores all application data persistently.

**Responsibilities:**
- Store user data
- Store application data
- Handle queries efficiently
- Maintain data integrity
- Backup and recovery

**Technologies:**
- Relational databases (PostgreSQL, MySQL)
- NoSQL databases (MongoDB, Redis)
- ORMs (Prisma, TypeORM, Sequelize)

### 4. Additional Services

Modern applications often include:

**File Storage:**
- AWS S3, Google Cloud Storage
- Store images, documents, videos

**Authentication Services:**
- Auth0, Firebase Auth
- Handle user login/signup

**CDN (Content Delivery Network):**
- CloudFlare, AWS CloudFront
- Deliver static assets quickly

**Caching:**
- Redis, Memcached
- Speed up responses

## Communication Flow

### Example: User Login Process

1. **User Action**: User enters email and password, clicks "Login"
2. **Frontend**: Validates input, sends POST request to `/api/auth/login`
3. **Backend**: 
   - Receives request
   - Validates credentials against database
   - Creates session/token
   - Returns authentication token
4. **Frontend**: 
   - Stores token (localStorage or cookie)
   - Redirects to dashboard
5. **Subsequent Requests**: Include token in headers for authorization

## Architecture Patterns

### Single Page Application (SPA)

Modern apps load once and dynamically update content:

**Benefits:**
- Fast, responsive user experience
- Reduced server load
- Mobile app-like feel

**Challenges:**
- SEO considerations
- Initial load time
- Complex state management

### RESTful API

Backend exposes endpoints following REST principles:

```
GET    /api/users       - Get all users
GET    /api/users/:id   - Get specific user
POST   /api/users       - Create new user
PUT    /api/users/:id   - Update user
DELETE /api/users/:id   - Delete user
```

### Microservices (Advanced)

Large applications split functionality into separate services:

```
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│   Auth       │  │   Payment    │  │   Notification│
│   Service    │  │   Service    │  │   Service     │
└──────────────┘  └──────────────┘  └──────────────┘
```

## Deployment Architecture

```
                    ┌─────────────┐
                    │   CDN       │
                    │  (Static)   │
                    └─────────────┘
                          │
┌─────────────────────────┼─────────────────────────┐
│                         │                          │
│                    Load Balancer                   │
│                         │                          │
│         ┌───────────────┼───────────────┐         │
│         │               │               │         │
│    ┌────▼────┐    ┌────▼────┐    ┌────▼────┐    │
│    │ Server 1│    │ Server 2│    │ Server 3│    │
│    └─────────┘    └─────────┘    └─────────┘    │
│                         │                         │
│                    ┌────▼────┐                    │
│                    │Database │                    │
│                    └─────────┘                    │
└───────────────────────────────────────────────────┘
```

## Key Principles

### 1. Separation of Concerns
Each layer handles specific responsibilities:
- Frontend: User interface
- Backend: Business logic
- Database: Data storage

### 2. Stateless Backend
Backend doesn't store client state; uses tokens for authentication.

### 3. API-First Design
Backend exposes well-defined API that any client can use.

### 4. Scalability
Design allows adding more servers as traffic grows.

### 5. Security Layers
- HTTPS encryption
- Authentication & authorization
- Input validation
- SQL injection prevention
- XSS protection

## Next Steps

Now that you understand the architecture, let's explore the specific technologies you'll use in [Part 2: Technology Stack](./02-technology-stack.md).

## Summary

- Modern web apps use three-tier architecture: Frontend, Backend, Database
- Frontend handles UI, Backend handles logic, Database stores data
- Communication happens through HTTP APIs (usually REST or GraphQL)
- Additional services handle specialized tasks (auth, storage, caching)
- Proper architecture ensures scalability, maintainability, and security

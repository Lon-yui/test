# Part 2: Technology Stack

## Choosing Your Tech Stack

For building a modern web application similar to app.thinka.hk, you need to choose technologies for each layer. This guide presents recommended options with pros and cons.

## Recommended Stack (MERN/PERN)

This tutorial will focus on a popular, beginner-friendly stack:

```
Frontend:  React + TypeScript
Backend:   Node.js + Express
Database:  PostgreSQL
Hosting:   Vercel (Frontend) + Railway/Heroku (Backend)
```

## Frontend Technologies

### Core Language: TypeScript

**Why TypeScript over JavaScript?**
- Type safety catches errors before runtime
- Better IDE autocomplete and documentation
- Easier to maintain large codebases
- Industry standard for modern apps

```typescript
// JavaScript - prone to errors
function addUser(user) {
  return user.name + " " + user.age;
}

// TypeScript - catches errors
interface User {
  name: string;
  age: number;
}

function addUser(user: User): string {
  return `${user.name} is ${user.age} years old`;
}
```

### Framework: React

**Why React?**
- Most popular frontend framework
- Large community and ecosystem
- Backed by Meta (Facebook)
- Reusable components
- Great for SPAs

**Alternatives:**
- **Vue.js**: Easier to learn, great for smaller teams
- **Angular**: Full-featured, better for large enterprises
- **Svelte**: Faster, smaller bundle sizes

### UI Component Library

Choose one to speed up development:

**Recommended: Material-UI (MUI)**
```bash
npm install @mui/material @emotion/react @emotion/styled
```

**Alternatives:**
- **Ant Design**: Comprehensive, enterprise-level
- **Chakra UI**: Simple, accessible
- **Tailwind CSS**: Utility-first CSS framework

### State Management

**For Simple Apps: React Context + Hooks**
```typescript
import { createContext, useContext, useState } from 'react';
```

**For Complex Apps: Redux Toolkit**
```bash
npm install @reduxjs/toolkit react-redux
```

**Alternative: Zustand** (simpler than Redux)

### HTTP Client: Axios

```bash
npm install axios
```

Makes API calls easier than native fetch:
```typescript
import axios from 'axios';

const response = await axios.get('/api/users');
const users = response.data;
```

### Routing: React Router

```bash
npm install react-router-dom
```

### Form Handling: React Hook Form

```bash
npm install react-hook-form
```

## Backend Technologies

### Runtime: Node.js

**Why Node.js?**
- JavaScript on both frontend and backend
- Fast, non-blocking I/O
- Massive npm ecosystem
- Great for real-time applications

**When to consider alternatives:**
- **Python (FastAPI)**: If you prefer Python or need ML integration
- **Go**: If you need maximum performance
- **Java (Spring Boot)**: If you need enterprise features

### Framework: Express.js

**Why Express?**
- Minimal and flexible
- Industry standard for Node.js
- Middleware ecosystem
- Easy to learn

```typescript
import express from 'express';

const app = express();

app.get('/api/users', (req, res) => {
  res.json({ users: [] });
});

app.listen(3000);
```

**Alternatives:**
- **Fastify**: Faster than Express
- **NestJS**: Enterprise, Angular-like structure
- **Koa**: From Express creators, more modern

### API Design: REST

For most applications, REST is sufficient:
```
GET    /api/users
POST   /api/users
GET    /api/users/:id
PUT    /api/users/:id
DELETE /api/users/:id
```

**Alternative: GraphQL** (for complex data requirements)

### Authentication: JWT + Passport

```bash
npm install jsonwebtoken passport passport-local bcrypt
```

**JWT (JSON Web Tokens)**: Stateless authentication
```typescript
import jwt from 'jsonwebtoken';

const token = jwt.sign({ userId: 123 }, 'secret');
```

### Validation: Zod

```bash
npm install zod
```

Validates incoming data:
```typescript
import { z } from 'zod';

const userSchema = z.object({
  email: z.string().email(),
  password: z.string().min(8),
  age: z.number().min(18)
});
```

### ORM: Prisma

**Why Prisma?**
- Type-safe database access
- Great developer experience
- Auto-generated queries
- Database migrations

```bash
npm install prisma @prisma/client
```

```typescript
// Define schema
model User {
  id        Int      @id @default(autoincrement())
  email     String   @unique
  name      String
  createdAt DateTime @default(now())
}

// Use in code
const users = await prisma.user.findMany();
```

**Alternative: TypeORM** (more traditional ORM approach)

## Database

### Primary Database: PostgreSQL

**Why PostgreSQL?**
- Reliable and mature
- ACID compliant
- Supports JSON for flexibility
- Free and open source
- Great for most applications

**When to use alternatives:**
- **MongoDB**: Flexible schema, rapid prototyping
- **MySQL**: Simpler, good for smaller apps
- **SQLite**: Development/testing

### Caching: Redis (Optional)

For performance optimization:
```bash
npm install redis
```

## Development Tools

### Package Manager: npm or pnpm

**npm** (comes with Node.js):
```bash
npm install package-name
```

**pnpm** (faster, saves disk space):
```bash
pnpm install package-name
```

### Build Tool: Vite

For frontend development:
```bash
npm create vite@latest my-app -- --template react-ts
```

**Why Vite?**
- Much faster than Webpack
- Modern, optimized builds
- Great development experience

### Code Quality

**ESLint** (linting):
```bash
npm install --save-dev eslint
```

**Prettier** (formatting):
```bash
npm install --save-dev prettier
```

**TypeScript** (type checking):
```bash
npm install --save-dev typescript
```

### Testing

**Jest + React Testing Library**:
```bash
npm install --save-dev jest @testing-library/react
```

**Playwright** (E2E testing):
```bash
npm install --save-dev @playwright/test
```

## Additional Services

### Email: Nodemailer or SendGrid

```bash
npm install nodemailer
```

### File Upload: Multer

```bash
npm install multer
```

### Real-time: Socket.io

```bash
npm install socket.io socket.io-client
```

### Payments: Stripe

```bash
npm install stripe
```

## Deployment & Hosting

### Frontend Hosting

**Vercel** (Recommended):
- Free tier available
- Automatic deployments from Git
- Global CDN
- Perfect for React/Next.js

**Alternatives:**
- **Netlify**: Similar to Vercel
- **AWS S3 + CloudFront**: More control, more complex

### Backend Hosting

**Railway** (Recommended):
- Easy to use
- Free tier
- Supports PostgreSQL
- Automatic deployments

**Alternatives:**
- **Heroku**: User-friendly, limited free tier
- **AWS EC2**: Full control, more complex
- **DigitalOcean**: Good balance of simplicity and control
- **Render**: Similar to Railway

### Database Hosting

Often bundled with backend hosting:
- **Railway**: Includes PostgreSQL
- **Supabase**: PostgreSQL with additional features
- **PlanetScale**: Serverless MySQL
- **MongoDB Atlas**: For MongoDB

## Environment Variables

Use **dotenv** to manage configuration:
```bash
npm install dotenv
```

```env
# .env file
DATABASE_URL=postgresql://...
JWT_SECRET=your-secret-key
API_URL=https://api.example.com
```

## Complete Package.json Example

### Frontend (React)
```json
{
  "name": "my-app-frontend",
  "version": "1.0.0",
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-router-dom": "^6.20.0",
    "axios": "^1.6.0",
    "@mui/material": "^5.14.0",
    "react-hook-form": "^7.48.0"
  },
  "devDependencies": {
    "@types/react": "^18.2.0",
    "@types/react-dom": "^18.2.0",
    "@vitejs/plugin-react": "^4.2.0",
    "typescript": "^5.3.0",
    "vite": "^5.0.0"
  }
}
```

### Backend (Express)
```json
{
  "name": "my-app-backend",
  "version": "1.0.0",
  "scripts": {
    "dev": "tsx watch src/index.ts",
    "build": "tsc",
    "start": "node dist/index.js"
  },
  "dependencies": {
    "express": "^4.18.0",
    "@prisma/client": "^5.7.0",
    "jsonwebtoken": "^9.0.0",
    "bcrypt": "^5.1.0",
    "zod": "^3.22.0",
    "cors": "^2.8.5",
    "dotenv": "^16.3.0"
  },
  "devDependencies": {
    "@types/express": "^4.17.0",
    "@types/node": "^20.10.0",
    "prisma": "^5.7.0",
    "tsx": "^4.7.0",
    "typescript": "^5.3.0"
  }
}
```

## Summary

**Recommended Full Stack:**
- **Frontend**: React + TypeScript + MUI + Vite
- **Backend**: Node.js + Express + TypeScript
- **Database**: PostgreSQL + Prisma
- **Auth**: JWT + bcrypt
- **Hosting**: Vercel (frontend) + Railway (backend)

This stack is:
✅ Beginner-friendly
✅ Industry-standard
✅ Well-documented
✅ Scalable
✅ Free to start

## Next Steps

Now that you know the technologies, let's set up your development environment in [Part 3: Development Setup](./03-development-setup.md).

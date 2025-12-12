# Part 4: Building the Backend

## Overview

In this section, we'll build a complete backend API with authentication, database integration, and CRUD operations.

## Database Schema Design

### 1. Define Prisma Schema

**Edit `prisma/schema.prisma`:**

```prisma
generator client {
  provider = "prisma-client-js"
}

datasource db {
  provider = "postgresql"
  url      = env("DATABASE_URL")
}

model User {
  id        Int      @id @default(autoincrement())
  email     String   @unique
  password  String
  name      String
  avatar    String?
  createdAt DateTime @default(now())
  updatedAt DateTime @updatedAt
  posts     Post[]
  comments  Comment[]
}

model Post {
  id        Int       @id @default(autoincrement())
  title     String
  content   String
  published Boolean   @default(false)
  authorId  Int
  author    User      @relation(fields: [authorId], references: [id], onDelete: Cascade)
  createdAt DateTime  @default(now())
  updatedAt DateTime  @updatedAt
  comments  Comment[]
  tags      Tag[]
}

model Comment {
  id        Int      @id @default(autoincrement())
  content   String
  authorId  Int
  postId    Int
  author    User     @relation(fields: [authorId], references: [id], onDelete: Cascade)
  post      Post     @relation(fields: [postId], references: [id], onDelete: Cascade)
  createdAt DateTime @default(now())
  updatedAt DateTime @updatedAt
}

model Tag {
  id    Int    @id @default(autoincrement())
  name  String @unique
  posts Post[]
}
```

### 2. Generate Migration

```bash
npx prisma migrate dev --name init
npx prisma generate
```

This creates the database tables and generates the Prisma client.

## Project Structure Setup

```bash
cd backend/src
mkdir -p controllers routes middleware services utils types
```

### Create Type Definitions

**`src/types/index.ts`:**
```typescript
import { Request } from 'express';

export interface AuthRequest extends Request {
  userId?: number;
}

export interface LoginInput {
  email: string;
  password: string;
}

export interface RegisterInput {
  email: string;
  password: string;
  name: string;
}

export interface CreatePostInput {
  title: string;
  content: string;
  tags?: string[];
}
```

## Utilities

### Password Hashing

**`src/utils/password.ts`:**
```typescript
import bcrypt from 'bcrypt';

const SALT_ROUNDS = 10;

export async function hashPassword(password: string): Promise<string> {
  return bcrypt.hash(password, SALT_ROUNDS);
}

export async function comparePassword(
  password: string,
  hash: string
): Promise<boolean> {
  return bcrypt.compare(password, hash);
}
```

### JWT Token Management

**`src/utils/jwt.ts`:**
```typescript
import jwt from 'jsonwebtoken';

const JWT_SECRET = process.env.JWT_SECRET || 'your-secret-key';
const JWT_EXPIRES_IN = '7d';

export interface TokenPayload {
  userId: number;
}

export function generateToken(userId: number): string {
  return jwt.sign({ userId }, JWT_SECRET, { expiresIn: JWT_EXPIRES_IN });
}

export function verifyToken(token: string): TokenPayload {
  return jwt.verify(token, JWT_SECRET) as TokenPayload;
}
```

### Error Handling

**`src/utils/errors.ts`:**
```typescript
export class AppError extends Error {
  constructor(
    public statusCode: number,
    public message: string
  ) {
    super(message);
    this.name = 'AppError';
  }
}

export class ValidationError extends AppError {
  constructor(message: string) {
    super(400, message);
    this.name = 'ValidationError';
  }
}

export class UnauthorizedError extends AppError {
  constructor(message: string = 'Unauthorized') {
    super(401, message);
    this.name = 'UnauthorizedError';
  }
}

export class NotFoundError extends AppError {
  constructor(message: string = 'Resource not found') {
    super(404, message);
    this.name = 'NotFoundError';
  }
}
```

## Middleware

### Authentication Middleware

**`src/middleware/auth.ts`:**
```typescript
import { Response, NextFunction } from 'express';
import { AuthRequest } from '../types';
import { verifyToken } from '../utils/jwt';
import { UnauthorizedError } from '../utils/errors';

export function authenticate(
  req: AuthRequest,
  res: Response,
  next: NextFunction
) {
  try {
    const authHeader = req.headers.authorization;

    if (!authHeader || !authHeader.startsWith('Bearer ')) {
      throw new UnauthorizedError('No token provided');
    }

    const token = authHeader.substring(7);
    const payload = verifyToken(token);

    req.userId = payload.userId;
    next();
  } catch (error) {
    next(new UnauthorizedError('Invalid token'));
  }
}
```

### Error Handler Middleware

**`src/middleware/errorHandler.ts`:**
```typescript
import { Request, Response, NextFunction } from 'express';
import { AppError } from '../utils/errors';

export function errorHandler(
  err: Error,
  req: Request,
  res: Response,
  next: NextFunction
) {
  console.error('Error:', err);

  if (err instanceof AppError) {
    return res.status(err.statusCode).json({
      error: err.message,
    });
  }

  res.status(500).json({
    error: 'Internal server error',
  });
}
```

### Request Validation Middleware

**`src/middleware/validate.ts`:**
```typescript
import { Request, Response, NextFunction } from 'express';
import { z, ZodSchema } from 'zod';
import { ValidationError } from '../utils/errors';

export function validate(schema: ZodSchema) {
  return (req: Request, res: Response, next: NextFunction) => {
    try {
      schema.parse(req.body);
      next();
    } catch (error) {
      if (error instanceof z.ZodError) {
        const message = error.errors.map(e => e.message).join(', ');
        next(new ValidationError(message));
      } else {
        next(error);
      }
    }
  };
}
```

## Services

### Database Service

**`src/services/db.ts`:**
```typescript
import { PrismaClient } from '@prisma/client';

export const prisma = new PrismaClient({
  log: process.env.NODE_ENV === 'development' ? ['query', 'error'] : ['error'],
});

export async function connectDatabase() {
  try {
    await prisma.$connect();
    console.log('✅ Database connected');
  } catch (error) {
    console.error('❌ Database connection failed:', error);
    process.exit(1);
  }
}

export async function disconnectDatabase() {
  await prisma.$disconnect();
}
```

### Authentication Service

**`src/services/authService.ts`:**
```typescript
import { prisma } from './db';
import { hashPassword, comparePassword } from '../utils/password';
import { generateToken } from '../utils/jwt';
import { ValidationError, UnauthorizedError } from '../utils/errors';
import { RegisterInput, LoginInput } from '../types';

export async function register(input: RegisterInput) {
  const existingUser = await prisma.user.findUnique({
    where: { email: input.email },
  });

  if (existingUser) {
    throw new ValidationError('Email already registered');
  }

  const hashedPassword = await hashPassword(input.password);

  const user = await prisma.user.create({
    data: {
      email: input.email,
      password: hashedPassword,
      name: input.name,
    },
    select: {
      id: true,
      email: true,
      name: true,
      createdAt: true,
    },
  });

  const token = generateToken(user.id);

  return { user, token };
}

export async function login(input: LoginInput) {
  const user = await prisma.user.findUnique({
    where: { email: input.email },
  });

  if (!user) {
    throw new UnauthorizedError('Invalid email or password');
  }

  const validPassword = await comparePassword(input.password, user.password);

  if (!validPassword) {
    throw new UnauthorizedError('Invalid email or password');
  }

  const token = generateToken(user.id);

  return {
    user: {
      id: user.id,
      email: user.email,
      name: user.name,
    },
    token,
  };
}
```

### Post Service

**`src/services/postService.ts`:**
```typescript
import { prisma } from './db';
import { NotFoundError } from '../utils/errors';
import { CreatePostInput } from '../types';

export async function createPost(userId: number, input: CreatePostInput) {
  return prisma.post.create({
    data: {
      title: input.title,
      content: input.content,
      authorId: userId,
      tags: {
        connectOrCreate: input.tags?.map(tag => ({
          where: { name: tag },
          create: { name: tag },
        })),
      },
    },
    include: {
      author: {
        select: { id: true, name: true, email: true },
      },
      tags: true,
    },
  });
}

export async function getPosts(published?: boolean) {
  return prisma.post.findMany({
    where: published !== undefined ? { published } : undefined,
    include: {
      author: {
        select: { id: true, name: true, email: true },
      },
      tags: true,
      _count: {
        select: { comments: true },
      },
    },
    orderBy: { createdAt: 'desc' },
  });
}

export async function getPostById(id: number) {
  const post = await prisma.post.findUnique({
    where: { id },
    include: {
      author: {
        select: { id: true, name: true, email: true },
      },
      tags: true,
      comments: {
        include: {
          author: {
            select: { id: true, name: true },
          },
        },
        orderBy: { createdAt: 'desc' },
      },
    },
  });

  if (!post) {
    throw new NotFoundError('Post not found');
  }

  return post;
}

export async function updatePost(
  id: number,
  userId: number,
  input: Partial<CreatePostInput>
) {
  const post = await prisma.post.findUnique({ where: { id } });

  if (!post) {
    throw new NotFoundError('Post not found');
  }

  if (post.authorId !== userId) {
    throw new UnauthorizedError('Not authorized to update this post');
  }

  return prisma.post.update({
    where: { id },
    data: {
      title: input.title,
      content: input.content,
    },
    include: {
      author: {
        select: { id: true, name: true, email: true },
      },
      tags: true,
    },
  });
}

export async function deletePost(id: number, userId: number) {
  const post = await prisma.post.findUnique({ where: { id } });

  if (!post) {
    throw new NotFoundError('Post not found');
  }

  if (post.authorId !== userId) {
    throw new UnauthorizedError('Not authorized to delete this post');
  }

  await prisma.post.delete({ where: { id } });
}
```

## Controllers

### Auth Controller

**`src/controllers/authController.ts`:**
```typescript
import { Request, Response, NextFunction } from 'express';
import * as authService from '../services/authService';
import { z } from 'zod';

export const registerSchema = z.object({
  email: z.string().email('Invalid email format'),
  password: z.string().min(8, 'Password must be at least 8 characters'),
  name: z.string().min(2, 'Name must be at least 2 characters'),
});

export const loginSchema = z.object({
  email: z.string().email('Invalid email format'),
  password: z.string().min(1, 'Password is required'),
});

export async function register(
  req: Request,
  res: Response,
  next: NextFunction
) {
  try {
    const result = await authService.register(req.body);
    res.status(201).json(result);
  } catch (error) {
    next(error);
  }
}

export async function login(req: Request, res: Response, next: NextFunction) {
  try {
    const result = await authService.login(req.body);
    res.json(result);
  } catch (error) {
    next(error);
  }
}
```

### Post Controller

**`src/controllers/postController.ts`:**
```typescript
import { Response, NextFunction } from 'express';
import { AuthRequest } from '../types';
import * as postService from '../services/postService';
import { z } from 'zod';

export const createPostSchema = z.object({
  title: z.string().min(1, 'Title is required'),
  content: z.string().min(1, 'Content is required'),
  tags: z.array(z.string()).optional(),
});

export async function createPost(
  req: AuthRequest,
  res: Response,
  next: NextFunction
) {
  try {
    const post = await postService.createPost(req.userId!, req.body);
    res.status(201).json(post);
  } catch (error) {
    next(error);
  }
}

export async function getPosts(
  req: AuthRequest,
  res: Response,
  next: NextFunction
) {
  try {
    const published = req.query.published === 'true' ? true : undefined;
    const posts = await postService.getPosts(published);
    res.json(posts);
  } catch (error) {
    next(error);
  }
}

export async function getPost(
  req: AuthRequest,
  res: Response,
  next: NextFunction
) {
  try {
    const post = await postService.getPostById(Number(req.params.id));
    res.json(post);
  } catch (error) {
    next(error);
  }
}

export async function updatePost(
  req: AuthRequest,
  res: Response,
  next: NextFunction
) {
  try {
    const post = await postService.updatePost(
      Number(req.params.id),
      req.userId!,
      req.body
    );
    res.json(post);
  } catch (error) {
    next(error);
  }
}

export async function deletePost(
  req: AuthRequest,
  res: Response,
  next: NextFunction
) {
  try {
    await postService.deletePost(Number(req.params.id), req.userId!);
    res.status(204).send();
  } catch (error) {
    next(error);
  }
}
```

## Routes

### Auth Routes

**`src/routes/authRoutes.ts`:**
```typescript
import { Router } from 'express';
import * as authController from '../controllers/authController';
import { validate } from '../middleware/validate';

const router = Router();

router.post(
  '/register',
  validate(authController.registerSchema),
  authController.register
);

router.post(
  '/login',
  validate(authController.loginSchema),
  authController.login
);

export default router;
```

### Post Routes

**`src/routes/postRoutes.ts`:**
```typescript
import { Router } from 'express';
import * as postController from '../controllers/postController';
import { authenticate } from '../middleware/auth';
import { validate } from '../middleware/validate';

const router = Router();

router.get('/', postController.getPosts);
router.get('/:id', postController.getPost);

router.use(authenticate); // All routes below require authentication

router.post(
  '/',
  validate(postController.createPostSchema),
  postController.createPost
);

router.put('/:id', postController.updatePost);
router.delete('/:id', postController.deletePost);

export default router;
```

## Main Application

**Update `src/index.ts`:**
```typescript
import express from 'express';
import cors from 'cors';
import helmet from 'helmet';
import dotenv from 'dotenv';
import { connectDatabase, disconnectDatabase } from './services/db';
import { errorHandler } from './middleware/errorHandler';
import authRoutes from './routes/authRoutes';
import postRoutes from './routes/postRoutes';

dotenv.config();

const app = express();
const PORT = process.env.PORT || 3001;

// Middleware
app.use(helmet());
app.use(cors());
app.use(express.json());

// Routes
app.get('/health', (req, res) => {
  res.json({ status: 'ok', message: 'Server is running' });
});

app.use('/api/auth', authRoutes);
app.use('/api/posts', postRoutes);

// Error handling
app.use(errorHandler);

// Start server
async function start() {
  await connectDatabase();

  app.listen(PORT, () => {
    console.log(`🚀 Server running on http://localhost:${PORT}`);
  });
}

// Graceful shutdown
process.on('SIGTERM', async () => {
  console.log('SIGTERM received, shutting down gracefully');
  await disconnectDatabase();
  process.exit(0);
});

start().catch((error) => {
  console.error('Failed to start server:', error);
  process.exit(1);
});
```

## Testing the API

### Using curl

**Register:**
```bash
curl -X POST http://localhost:3001/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password123","name":"Test User"}'
```

**Login:**
```bash
curl -X POST http://localhost:3001/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password123"}'
```

**Create Post:**
```bash
curl -X POST http://localhost:3001/api/posts \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{"title":"My First Post","content":"Hello World","tags":["intro"]}'
```

**Get Posts:**
```bash
curl http://localhost:3001/api/posts
```

## Next Steps

Your backend is complete! Next, we'll build the frontend interface in [Part 5: Frontend Development](./05-frontend-development.md).

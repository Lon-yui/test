# Part 7: Authentication & Security

## Authentication Overview

Authentication verifies *who* you are. Authorization determines *what* you can do.

## Password Security

### Hashing Passwords

**Never store plain-text passwords!** Always hash them.

```typescript
import bcrypt from 'bcrypt';

// Hash password (when user registers)
const saltRounds = 10;
const hashedPassword = await bcrypt.hash(plainPassword, saltRounds);

// Verify password (when user logs in)
const isValid = await bcrypt.compare(plainPassword, hashedPassword);
```

**Why bcrypt?**
- Computationally expensive (slows down brute force attacks)
- Automatically handles salting
- Adjustable difficulty (salt rounds)

### Password Requirements

Enforce strong passwords:

```typescript
import { z } from 'zod';

const passwordSchema = z
  .string()
  .min(8, 'Password must be at least 8 characters')
  .regex(/[A-Z]/, 'Password must contain uppercase letter')
  .regex(/[a-z]/, 'Password must contain lowercase letter')
  .regex(/[0-9]/, 'Password must contain number')
  .regex(/[^A-Za-z0-9]/, 'Password must contain special character');
```

## JWT (JSON Web Tokens)

### How JWT Works

1. User logs in with credentials
2. Server validates credentials
3. Server generates JWT token
4. Client stores token (localStorage/cookie)
5. Client sends token with each request
6. Server validates token

### JWT Structure

```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VySWQiOjEyMywidXNlcm5hbWUiOiJqb2huIn0.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c

Header.Payload.Signature
```

**Header:**
```json
{
  "alg": "HS256",
  "typ": "JWT"
}
```

**Payload:**
```json
{
  "userId": 123,
  "username": "john",
  "iat": 1516239022,
  "exp": 1516242622
}
```

### Implementing JWT

**Generate Token:**
```typescript
import jwt from 'jsonwebtoken';

const JWT_SECRET = process.env.JWT_SECRET!;
const JWT_EXPIRES_IN = '7d';

function generateToken(userId: number): string {
  return jwt.sign(
    { userId },
    JWT_SECRET,
    { expiresIn: JWT_EXPIRES_IN }
  );
}
```

**Verify Token:**
```typescript
function verifyToken(token: string) {
  try {
    const payload = jwt.verify(token, JWT_SECRET);
    return payload;
  } catch (error) {
    throw new Error('Invalid token');
  }
}
```

**Middleware:**
```typescript
import { Request, Response, NextFunction } from 'express';

interface AuthRequest extends Request {
  userId?: number;
}

export function authenticate(
  req: AuthRequest,
  res: Response,
  next: NextFunction
) {
  const authHeader = req.headers.authorization;

  if (!authHeader?.startsWith('Bearer ')) {
    return res.status(401).json({ error: 'No token provided' });
  }

  const token = authHeader.substring(7);

  try {
    const payload = verifyToken(token);
    req.userId = payload.userId;
    next();
  } catch (error) {
    res.status(401).json({ error: 'Invalid token' });
  }
}
```

### JWT Best Practices

1. **Use strong secrets**: Generate with `openssl rand -base64 32`
2. **Set expiration**: Don't make tokens last forever
3. **Use HTTPS**: Prevent token interception
4. **Store securely**: Use httpOnly cookies or secure storage
5. **Refresh tokens**: Implement refresh token flow for long sessions

### Refresh Token Pattern

```typescript
interface RefreshToken {
  id: string;
  userId: number;
  token: string;
  expiresAt: Date;
}

// Login returns both tokens
function login(email: string, password: string) {
  // ... validate credentials
  
  const accessToken = generateToken(user.id, '15m');
  const refreshToken = generateRefreshToken(user.id, '7d');
  
  return { accessToken, refreshToken };
}

// Refresh endpoint
app.post('/api/auth/refresh', async (req, res) => {
  const { refreshToken } = req.body;
  
  // Verify refresh token
  const storedToken = await prisma.refreshToken.findUnique({
    where: { token: refreshToken }
  });
  
  if (!storedToken || storedToken.expiresAt < new Date()) {
    return res.status(401).json({ error: 'Invalid refresh token' });
  }
  
  // Generate new access token
  const accessToken = generateToken(storedToken.userId, '15m');
  
  res.json({ accessToken });
});
```

## Session-Based Authentication (Alternative)

### Using express-session

```typescript
import session from 'express-session';
import RedisStore from 'connect-redis';
import { createClient } from 'redis';

const redisClient = createClient();

app.use(
  session({
    store: new RedisStore({ client: redisClient }),
    secret: process.env.SESSION_SECRET!,
    resave: false,
    saveUninitialized: false,
    cookie: {
      secure: process.env.NODE_ENV === 'production',
      httpOnly: true,
      maxAge: 1000 * 60 * 60 * 24 * 7, // 7 days
    },
  })
);
```

### Login/Logout

```typescript
// Login
app.post('/api/auth/login', async (req, res) => {
  const { email, password } = req.body;
  
  // Validate credentials
  const user = await validateUser(email, password);
  
  req.session.userId = user.id;
  res.json({ user });
});

// Logout
app.post('/api/auth/logout', (req, res) => {
  req.session.destroy((err) => {
    if (err) {
      return res.status(500).json({ error: 'Logout failed' });
    }
    res.json({ message: 'Logged out' });
  });
});

// Auth middleware
function requireAuth(req, res, next) {
  if (!req.session.userId) {
    return res.status(401).json({ error: 'Unauthorized' });
  }
  next();
}
```

## OAuth 2.0 / Social Login

### Using Passport.js

```bash
npm install passport passport-google-oauth20 passport-github2
```

**Google OAuth:**
```typescript
import passport from 'passport';
import { Strategy as GoogleStrategy } from 'passport-google-oauth20';

passport.use(
  new GoogleStrategy(
    {
      clientID: process.env.GOOGLE_CLIENT_ID!,
      clientSecret: process.env.GOOGLE_CLIENT_SECRET!,
      callbackURL: '/api/auth/google/callback',
    },
    async (accessToken, refreshToken, profile, done) => {
      // Find or create user
      let user = await prisma.user.findUnique({
        where: { email: profile.emails[0].value },
      });

      if (!user) {
        user = await prisma.user.create({
          data: {
            email: profile.emails[0].value,
            name: profile.displayName,
            googleId: profile.id,
          },
        });
      }

      done(null, user);
    }
  )
);

// Routes
app.get(
  '/api/auth/google',
  passport.authenticate('google', { scope: ['profile', 'email'] })
);

app.get(
  '/api/auth/google/callback',
  passport.authenticate('google', { session: false }),
  (req, res) => {
    const token = generateToken(req.user.id);
    res.redirect(`${FRONTEND_URL}?token=${token}`);
  }
);
```

## Authorization (Role-Based Access Control)

### Database Schema

```prisma
enum Role {
  USER
  MODERATOR
  ADMIN
}

model User {
  id   Int  @id @default(autoincrement())
  role Role @default(USER)
}
```

### Middleware

```typescript
function requireRole(...allowedRoles: Role[]) {
  return async (req: AuthRequest, res: Response, next: NextFunction) => {
    const user = await prisma.user.findUnique({
      where: { id: req.userId },
    });

    if (!user || !allowedRoles.includes(user.role)) {
      return res.status(403).json({ error: 'Forbidden' });
    }

    next();
  };
}

// Usage
app.delete(
  '/api/posts/:id',
  authenticate,
  requireRole('ADMIN', 'MODERATOR'),
  deletePost
);
```

### Resource-Based Authorization

```typescript
async function canEditPost(userId: number, postId: number): Promise<boolean> {
  const post = await prisma.post.findUnique({
    where: { id: postId },
  });

  if (!post) return false;

  const user = await prisma.user.findUnique({
    where: { id: userId },
  });

  // User can edit if they're the author or an admin
  return post.authorId === userId || user?.role === 'ADMIN';
}

// In controller
async function updatePost(req: AuthRequest, res: Response) {
  const postId = Number(req.params.id);

  if (!(await canEditPost(req.userId!, postId))) {
    return res.status(403).json({ error: 'Forbidden' });
  }

  // Update post
}
```

## Security Best Practices

### 1. Input Validation

Always validate and sanitize input:

```typescript
import { z } from 'zod';

const userSchema = z.object({
  email: z.string().email().max(255),
  name: z.string().min(2).max(100),
  age: z.number().int().min(13).max(120),
});

// Sanitize HTML
import DOMPurify from 'isomorphic-dompurify';

const cleanContent = DOMPurify.sanitize(userInput);
```

### 2. SQL Injection Prevention

Use parameterized queries (Prisma handles this):

```typescript
// ✅ Safe (Prisma uses parameters)
await prisma.user.findMany({
  where: { email: userEmail },
});

// ❌ Never do this (raw SQL)
await prisma.$queryRaw`SELECT * FROM User WHERE email = '${userEmail}'`;

// ✅ Safe raw SQL
await prisma.$queryRaw`SELECT * FROM User WHERE email = ${userEmail}`;
```

### 3. XSS Prevention

**Frontend:**
- React automatically escapes content
- Use `dangerouslySetInnerHTML` only for trusted content
- Sanitize user HTML with DOMPurify

**Backend:**
```typescript
import helmet from 'helmet';

app.use(helmet()); // Sets security headers
```

### 4. CSRF Protection

```bash
npm install csurf
```

```typescript
import csrf from 'csurf';

const csrfProtection = csrf({ cookie: true });

app.use(csrfProtection);

app.get('/api/form', (req, res) => {
  res.json({ csrfToken: req.csrfToken() });
});
```

### 5. Rate Limiting

```bash
npm install express-rate-limit
```

```typescript
import rateLimit from 'express-rate-limit';

const limiter = rateLimit({
  windowMs: 15 * 60 * 1000, // 15 minutes
  max: 100, // limit each IP to 100 requests per windowMs
  message: 'Too many requests',
});

app.use('/api/', limiter);

// Stricter for auth
const authLimiter = rateLimit({
  windowMs: 15 * 60 * 1000,
  max: 5,
  message: 'Too many login attempts',
});

app.use('/api/auth/login', authLimiter);
```

### 6. CORS Configuration

```typescript
import cors from 'cors';

app.use(
  cors({
    origin: process.env.FRONTEND_URL,
    credentials: true,
    methods: ['GET', 'POST', 'PUT', 'DELETE'],
  })
);
```

### 7. HTTPS Only

```typescript
// Force HTTPS in production
if (process.env.NODE_ENV === 'production') {
  app.use((req, res, next) => {
    if (req.header('x-forwarded-proto') !== 'https') {
      res.redirect(`https://${req.header('host')}${req.url}`);
    } else {
      next();
    }
  });
}
```

### 8. Secure Headers

```typescript
import helmet from 'helmet';

app.use(
  helmet({
    contentSecurityPolicy: {
      directives: {
        defaultSrc: ["'self'"],
        styleSrc: ["'self'", "'unsafe-inline'"],
        scriptSrc: ["'self'"],
        imgSrc: ["'self'", 'data:', 'https:'],
      },
    },
    hsts: {
      maxAge: 31536000,
      includeSubDomains: true,
      preload: true,
    },
  })
);
```

### 9. Environment Variables

Never commit secrets:

```env
# .env
DATABASE_URL=postgresql://...
JWT_SECRET=your-super-secret-key
SESSION_SECRET=another-secret
GOOGLE_CLIENT_ID=...
GOOGLE_CLIENT_SECRET=...
```

**`.gitignore`:**
```
.env
.env.local
.env.production
```

### 10. Logging & Monitoring

```typescript
import winston from 'winston';

const logger = winston.createLogger({
  level: 'info',
  format: winston.format.json(),
  transports: [
    new winston.transports.File({ filename: 'error.log', level: 'error' }),
    new winston.transports.File({ filename: 'combined.log' }),
  ],
});

// Log security events
logger.info('User login attempt', { email, ip: req.ip });
logger.error('Failed authentication', { email, ip: req.ip });
```

## Two-Factor Authentication (2FA)

```bash
npm install speakeasy qrcode
```

```typescript
import speakeasy from 'speakeasy';
import QRCode from 'qrcode';

// Enable 2FA
app.post('/api/auth/2fa/enable', authenticate, async (req, res) => {
  const secret = speakeasy.generateSecret({
    name: `MyApp (${req.user.email})`,
  });

  await prisma.user.update({
    where: { id: req.userId },
    data: { twoFactorSecret: secret.base32 },
  });

  const qrCode = await QRCode.toDataURL(secret.otpauth_url);

  res.json({ qrCode });
});

// Verify 2FA token
app.post('/api/auth/2fa/verify', authenticate, async (req, res) => {
  const { token } = req.body;

  const user = await prisma.user.findUnique({
    where: { id: req.userId },
  });

  const verified = speakeasy.totp.verify({
    secret: user.twoFactorSecret,
    encoding: 'base32',
    token,
  });

  if (verified) {
    await prisma.user.update({
      where: { id: req.userId },
      data: { twoFactorEnabled: true },
    });
    res.json({ success: true });
  } else {
    res.status(400).json({ error: 'Invalid token' });
  }
});
```

## Security Checklist

- [ ] Hash all passwords with bcrypt
- [ ] Use HTTPS in production
- [ ] Implement rate limiting
- [ ] Validate all input
- [ ] Sanitize HTML content
- [ ] Use parameterized queries
- [ ] Set secure HTTP headers (helmet)
- [ ] Implement CSRF protection
- [ ] Configure CORS properly
- [ ] Use environment variables for secrets
- [ ] Implement proper error handling (don't leak info)
- [ ] Log security events
- [ ] Keep dependencies updated
- [ ] Use security linters (eslint-plugin-security)
- [ ] Regular security audits (`npm audit`)

## Next Steps

Learn how to deploy your application in [Part 8: Deployment](./08-deployment.md).

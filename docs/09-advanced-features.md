# Part 9: Advanced Features

## Real-Time Features with WebSockets

### Setting Up Socket.io

**Backend:**
```bash
npm install socket.io
```

```typescript
import { Server } from 'socket.io';
import { createServer } from 'http';

const httpServer = createServer(app);
const io = new Server(httpServer, {
  cors: {
    origin: process.env.FRONTEND_URL,
    credentials: true,
  },
});

// Authentication middleware for Socket.io
io.use((socket, next) => {
  const token = socket.handshake.auth.token;
  
  try {
    const payload = verifyToken(token);
    socket.data.userId = payload.userId;
    next();
  } catch (error) {
    next(new Error('Authentication error'));
  }
});

// Connection handling
io.on('connection', (socket) => {
  console.log('User connected:', socket.data.userId);
  
  // Join user-specific room
  socket.join(`user:${socket.data.userId}`);
  
  // Handle real-time messaging
  socket.on('message:send', async (data) => {
    const message = await prisma.message.create({
      data: {
        content: data.content,
        senderId: socket.data.userId,
        receiverId: data.receiverId,
      },
      include: {
        sender: {
          select: { id: true, name: true },
        },
      },
    });
    
    // Send to receiver
    io.to(`user:${data.receiverId}`).emit('message:new', message);
    
    // Confirm to sender
    socket.emit('message:sent', message);
  });
  
  // Typing indicators
  socket.on('typing:start', (data) => {
    io.to(`user:${data.receiverId}`).emit('typing:user', {
      userId: socket.data.userId,
      isTyping: true,
    });
  });
  
  socket.on('typing:stop', (data) => {
    io.to(`user:${data.receiverId}`).emit('typing:user', {
      userId: socket.data.userId,
      isTyping: false,
    });
  });
  
  socket.on('disconnect', () => {
    console.log('User disconnected:', socket.data.userId);
  });
});

httpServer.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`);
});
```

**Frontend:**
```bash
npm install socket.io-client
```

```typescript
import { io, Socket } from 'socket.io-client';
import { useEffect, useState } from 'react';

let socket: Socket | null = null;

export function useSocket() {
  const [connected, setConnected] = useState(false);

  useEffect(() => {
    const token = localStorage.getItem('token');
    
    if (!token) return;

    socket = io(import.meta.env.VITE_API_URL, {
      auth: { token },
    });

    socket.on('connect', () => {
      setConnected(true);
      console.log('Connected to server');
    });

    socket.on('disconnect', () => {
      setConnected(false);
      console.log('Disconnected from server');
    });

    return () => {
      socket?.disconnect();
    };
  }, []);

  return { socket, connected };
}

// Usage in component
function ChatComponent() {
  const { socket, connected } = useSocket();
  const [messages, setMessages] = useState([]);

  useEffect(() => {
    if (!socket) return;

    socket.on('message:new', (message) => {
      setMessages((prev) => [...prev, message]);
    });

    return () => {
      socket.off('message:new');
    };
  }, [socket]);

  const sendMessage = (content: string, receiverId: number) => {
    socket?.emit('message:send', { content, receiverId });
  };

  return (
    <div>
      {connected ? 'Connected' : 'Disconnected'}
      {/* Chat UI */}
    </div>
  );
}
```

### Real-Time Notifications

```typescript
// Backend: Send notification
io.to(`user:${userId}`).emit('notification', {
  type: 'like',
  message: 'Someone liked your post',
  postId: 123,
});

// Frontend: Receive notification
socket.on('notification', (notification) => {
  toast.info(notification.message);
  
  // Update notification count
  setNotificationCount((prev) => prev + 1);
});
```

## File Upload

### Backend Setup

```bash
npm install multer
```

```typescript
import multer from 'multer';
import path from 'path';

// Local storage
const storage = multer.diskStorage({
  destination: './uploads/',
  filename: (req, file, cb) => {
    const uniqueSuffix = Date.now() + '-' + Math.round(Math.random() * 1e9);
    cb(null, uniqueSuffix + path.extname(file.originalname));
  },
});

const upload = multer({
  storage,
  limits: { fileSize: 5 * 1024 * 1024 }, // 5MB
  fileFilter: (req, file, cb) => {
    const allowedTypes = /jpeg|jpg|png|gif/;
    const extname = allowedTypes.test(
      path.extname(file.originalname).toLowerCase()
    );
    const mimetype = allowedTypes.test(file.mimetype);

    if (extname && mimetype) {
      cb(null, true);
    } else {
      cb(new Error('Only images are allowed'));
    }
  },
});

// Single file upload
app.post('/api/upload', authenticate, upload.single('file'), (req, res) => {
  if (!req.file) {
    return res.status(400).json({ error: 'No file uploaded' });
  }

  res.json({
    filename: req.file.filename,
    url: `/uploads/${req.file.filename}`,
  });
});

// Multiple files
app.post('/api/upload/multiple', authenticate, upload.array('files', 5), (req, res) => {
  const files = req.files as Express.Multer.File[];
  
  res.json({
    files: files.map((file) => ({
      filename: file.filename,
      url: `/uploads/${file.filename}`,
    })),
  });
});

// Serve uploaded files
app.use('/uploads', express.static('uploads'));
```

### Cloud Storage (AWS S3)

```bash
npm install @aws-sdk/client-s3 @aws-sdk/s3-request-presigner multer-s3
```

```typescript
import { S3Client } from '@aws-sdk/client-s3';
import multerS3 from 'multer-s3';

const s3 = new S3Client({
  region: process.env.AWS_REGION,
  credentials: {
    accessKeyId: process.env.AWS_ACCESS_KEY_ID!,
    secretAccessKey: process.env.AWS_SECRET_ACCESS_KEY!,
  },
});

const upload = multer({
  storage: multerS3({
    s3,
    bucket: process.env.AWS_BUCKET_NAME!,
    metadata: (req, file, cb) => {
      cb(null, { fieldName: file.fieldname });
    },
    key: (req, file, cb) => {
      const uniqueSuffix = Date.now() + '-' + Math.round(Math.random() * 1e9);
      cb(null, uniqueSuffix + path.extname(file.originalname));
    },
  }),
  limits: { fileSize: 10 * 1024 * 1024 }, // 10MB
});

app.post('/api/upload', authenticate, upload.single('file'), (req, res) => {
  const file = req.file as any;
  res.json({ url: file.location });
});
```

### Frontend Upload

```typescript
import { useState } from 'react';
import { Button, LinearProgress, Box } from '@mui/material';
import axios from 'axios';

function FileUpload() {
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [progress, setProgress] = useState(0);

  const handleUpload = async () => {
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);

    setUploading(true);

    try {
      const response = await axios.post('/api/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
        onUploadProgress: (progressEvent) => {
          const percentCompleted = Math.round(
            (progressEvent.loaded * 100) / (progressEvent.total || 1)
          );
          setProgress(percentCompleted);
        },
      });

      console.log('Uploaded:', response.data.url);
    } catch (error) {
      console.error('Upload failed:', error);
    } finally {
      setUploading(false);
      setProgress(0);
    }
  };

  return (
    <Box>
      <input
        type="file"
        onChange={(e) => setFile(e.target.files?.[0] || null)}
        accept="image/*"
      />
      
      <Button
        onClick={handleUpload}
        disabled={!file || uploading}
        variant="contained"
      >
        Upload
      </Button>

      {uploading && (
        <LinearProgress variant="determinate" value={progress} />
      )}
    </Box>
  );
}
```

## Email Notifications

### Nodemailer Setup

```bash
npm install nodemailer
```

```typescript
import nodemailer from 'nodemailer';

const transporter = nodemailer.createTransport({
  host: process.env.SMTP_HOST,
  port: Number(process.env.SMTP_PORT),
  secure: true,
  auth: {
    user: process.env.SMTP_USER,
    pass: process.env.SMTP_PASS,
  },
});

export async function sendEmail(to: string, subject: string, html: string) {
  await transporter.sendMail({
    from: process.env.SMTP_FROM,
    to,
    subject,
    html,
  });
}

// Welcome email
export async function sendWelcomeEmail(user: { email: string; name: string }) {
  const html = `
    <h1>Welcome ${user.name}!</h1>
    <p>Thanks for signing up.</p>
  `;
  
  await sendEmail(user.email, 'Welcome to MyApp', html);
}

// Password reset
export async function sendPasswordResetEmail(
  email: string,
  resetToken: string
) {
  const resetUrl = `${process.env.FRONTEND_URL}/reset-password?token=${resetToken}`;
  
  const html = `
    <h1>Reset Your Password</h1>
    <p>Click the link below to reset your password:</p>
    <a href="${resetUrl}">Reset Password</a>
    <p>This link expires in 1 hour.</p>
  `;
  
  await sendEmail(email, 'Reset Your Password', html);
}
```

### Using SendGrid

```bash
npm install @sendgrid/mail
```

```typescript
import sgMail from '@sendgrid/mail';

sgMail.setApiKey(process.env.SENDGRID_API_KEY!);

export async function sendEmail(to: string, subject: string, html: string) {
  await sgMail.send({
    to,
    from: process.env.SENDGRID_FROM!,
    subject,
    html,
  });
}
```

## Search Functionality

### Simple Search with Prisma

```typescript
app.get('/api/search', async (req, res) => {
  const { q } = req.query;

  const results = await prisma.post.findMany({
    where: {
      OR: [
        { title: { contains: q as string, mode: 'insensitive' } },
        { content: { contains: q as string, mode: 'insensitive' } },
      ],
    },
    include: {
      author: {
        select: { id: true, name: true },
      },
    },
  });

  res.json(results);
});
```

### Full-Text Search (PostgreSQL)

```typescript
// Raw SQL for full-text search
const results = await prisma.$queryRaw`
  SELECT *, ts_rank(to_tsvector('english', title || ' ' || content), plainto_tsquery('english', ${query})) as rank
  FROM "Post"
  WHERE to_tsvector('english', title || ' ' || content) @@ plainto_tsquery('english', ${query})
  ORDER BY rank DESC
  LIMIT 20
`;
```

### Elasticsearch Integration

```bash
npm install @elastic/elasticsearch
```

```typescript
import { Client } from '@elastic/elasticsearch';

const client = new Client({ node: process.env.ELASTICSEARCH_URL });

// Index post
export async function indexPost(post: Post) {
  await client.index({
    index: 'posts',
    id: post.id.toString(),
    document: {
      title: post.title,
      content: post.content,
      authorName: post.author.name,
      createdAt: post.createdAt,
    },
  });
}

// Search posts
export async function searchPosts(query: string) {
  const result = await client.search({
    index: 'posts',
    query: {
      multi_match: {
        query,
        fields: ['title^2', 'content', 'authorName'],
      },
    },
  });

  return result.hits.hits.map((hit) => hit._source);
}
```

## Caching Strategies

### In-Memory Caching

```typescript
const cache = new Map();

function getCacheKey(req: Request): string {
  return `${req.method}:${req.url}`;
}

function cacheMiddleware(ttl: number) {
  return (req: Request, res: Response, next: NextFunction) => {
    const key = getCacheKey(req);
    const cached = cache.get(key);

    if (cached && Date.now() < cached.expires) {
      return res.json(cached.data);
    }

    const originalJson = res.json.bind(res);
    res.json = (data: any) => {
      cache.set(key, {
        data,
        expires: Date.now() + ttl,
      });
      return originalJson(data);
    };

    next();
  };
}

// Usage
app.get('/api/posts', cacheMiddleware(60000), async (req, res) => {
  const posts = await prisma.post.findMany();
  res.json(posts);
});
```

### Redis Caching

```bash
npm install ioredis
```

```typescript
import Redis from 'ioredis';

const redis = new Redis(process.env.REDIS_URL);

export async function getCached<T>(
  key: string,
  fetcher: () => Promise<T>,
  ttl: number = 300
): Promise<T> {
  // Try to get from cache
  const cached = await redis.get(key);
  
  if (cached) {
    return JSON.parse(cached);
  }

  // Fetch fresh data
  const data = await fetcher();

  // Store in cache
  await redis.set(key, JSON.stringify(data), 'EX', ttl);

  return data;
}

// Usage
app.get('/api/posts', async (req, res) => {
  const posts = await getCached(
    'posts:all',
    () => prisma.post.findMany(),
    300 // 5 minutes
  );
  
  res.json(posts);
});

// Invalidate cache
app.post('/api/posts', authenticate, async (req, res) => {
  const post = await prisma.post.create({ data: req.body });
  
  // Invalidate cache
  await redis.del('posts:all');
  
  res.json(post);
});
```

## Background Jobs

### Bull (Redis-based queue)

```bash
npm install bull
```

```typescript
import Queue from 'bull';

const emailQueue = new Queue('email', process.env.REDIS_URL!);

// Process jobs
emailQueue.process(async (job) => {
  const { to, subject, html } = job.data;
  await sendEmail(to, subject, html);
});

// Add job
export async function queueEmail(
  to: string,
  subject: string,
  html: string
) {
  await emailQueue.add(
    { to, subject, html },
    {
      attempts: 3,
      backoff: { type: 'exponential', delay: 2000 },
    }
  );
}

// Usage
app.post('/api/auth/register', async (req, res) => {
  const user = await createUser(req.body);
  
  // Queue welcome email (don't wait)
  await queueEmail(user.email, 'Welcome!', welcomeHtml);
  
  res.json({ user });
});
```

## Pagination

### Offset-based Pagination

```typescript
app.get('/api/posts', async (req, res) => {
  const page = Number(req.query.page) || 1;
  const limit = Number(req.query.limit) || 10;
  const skip = (page - 1) * limit;

  const [posts, total] = await Promise.all([
    prisma.post.findMany({
      skip,
      take: limit,
      orderBy: { createdAt: 'desc' },
    }),
    prisma.post.count(),
  ]);

  res.json({
    posts,
    pagination: {
      page,
      limit,
      total,
      totalPages: Math.ceil(total / limit),
    },
  });
});
```

### Cursor-based Pagination

```typescript
app.get('/api/posts', async (req, res) => {
  const cursor = req.query.cursor ? Number(req.query.cursor) : undefined;
  const limit = 10;

  const posts = await prisma.post.findMany({
    take: limit + 1,
    ...(cursor && {
      cursor: { id: cursor },
      skip: 1,
    }),
    orderBy: { id: 'desc' },
  });

  const hasMore = posts.length > limit;
  const result = hasMore ? posts.slice(0, -1) : posts;
  const nextCursor = hasMore ? result[result.length - 1].id : null;

  res.json({
    posts: result,
    nextCursor,
    hasMore,
  });
});
```

## Internationalization (i18n)

### Backend

```bash
npm install i18next i18next-fs-backend
```

```typescript
import i18next from 'i18next';
import Backend from 'i18next-fs-backend';

i18next.use(Backend).init({
  lng: 'en',
  fallbackLng: 'en',
  backend: {
    loadPath: './locales/{{lng}}/{{ns}}.json',
  },
});

app.use((req, res, next) => {
  const lang = req.headers['accept-language']?.split(',')[0] || 'en';
  req.language = lang;
  next();
});

// Usage
app.get('/api/welcome', (req, res) => {
  res.json({
    message: i18next.t('welcome.message', { lng: req.language }),
  });
});
```

### Frontend

```bash
npm install react-i18next i18next
```

```typescript
import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';

i18n.use(initReactI18next).init({
  resources: {
    en: {
      translation: {
        welcome: 'Welcome',
        login: 'Login',
      },
    },
    zh: {
      translation: {
        welcome: '歡迎',
        login: '登入',
      },
    },
  },
  lng: 'en',
  fallbackLng: 'en',
});

// Usage
import { useTranslation } from 'react-i18next';

function Component() {
  const { t, i18n } = useTranslation();

  return (
    <div>
      <h1>{t('welcome')}</h1>
      <button onClick={() => i18n.changeLanguage('zh')}>中文</button>
    </div>
  );
}
```

## Payment Integration (Stripe)

```bash
npm install stripe
```

```typescript
import Stripe from 'stripe';

const stripe = new Stripe(process.env.STRIPE_SECRET_KEY!, {
  apiVersion: '2023-10-16',
});

// Create payment intent
app.post('/api/payment/create-intent', authenticate, async (req, res) => {
  const { amount } = req.body;

  const paymentIntent = await stripe.paymentIntents.create({
    amount: amount * 100, // Convert to cents
    currency: 'usd',
    metadata: { userId: req.userId },
  });

  res.json({ clientSecret: paymentIntent.client_secret });
});

// Webhook handler
app.post('/api/payment/webhook', express.raw({ type: 'application/json' }), async (req, res) => {
  const sig = req.headers['stripe-signature']!;

  try {
    const event = stripe.webhooks.constructEvent(
      req.body,
      sig,
      process.env.STRIPE_WEBHOOK_SECRET!
    );

    if (event.type === 'payment_intent.succeeded') {
      const paymentIntent = event.data.object;
      // Handle successful payment
      await handleSuccessfulPayment(paymentIntent);
    }

    res.json({ received: true });
  } catch (error) {
    res.status(400).send(`Webhook Error: ${error.message}`);
  }
});
```

## Summary

You've learned about:
- Real-time features with WebSockets
- File uploads (local and cloud)
- Email notifications
- Search functionality
- Caching strategies
- Background jobs
- Pagination patterns
- Internationalization
- Payment integration

## Next Steps

- Experiment with these features
- Build a complete application
- Deploy to production
- Monitor and optimize
- Keep learning!

## Additional Resources

- [MDN Web Docs](https://developer.mozilla.org/)
- [React Documentation](https://react.dev/)
- [Node.js Documentation](https://nodejs.org/docs/)
- [Prisma Documentation](https://www.prisma.io/docs/)
- [TypeScript Documentation](https://www.typescriptlang.org/docs/)

# Part 8: Deployment

## Deployment Overview

We'll cover deploying to various platforms, from easiest to most complex.

## Pre-Deployment Checklist

### 1. Environment Variables

Create `.env.production`:
```env
NODE_ENV=production
DATABASE_URL=postgresql://...
JWT_SECRET=your-production-secret
FRONTEND_URL=https://your-app.com
```

### 2. Build Configuration

**Backend `package.json`:**
```json
{
  "scripts": {
    "build": "tsc",
    "start": "node dist/index.js",
    "postinstall": "prisma generate"
  },
  "engines": {
    "node": ">=18.0.0"
  }
}
```

**Frontend `package.json`:**
```json
{
  "scripts": {
    "build": "tsc && vite build",
    "preview": "vite preview"
  }
}
```

### 3. Security

- [ ] Change all secrets
- [ ] Enable HTTPS
- [ ] Configure CORS properly
- [ ] Add rate limiting
- [ ] Set secure headers

### 4. Database

- [ ] Run migrations: `npx prisma migrate deploy`
- [ ] Backup database
- [ ] Set up connection pooling

## Frontend Deployment

### Option 1: Vercel (Recommended)

**Why Vercel?**
- Free for personal projects
- Automatic deployments from Git
- Global CDN
- Zero configuration for Vite/React

**Steps:**

1. **Install Vercel CLI:**
```bash
npm install -g vercel
```

2. **Deploy:**
```bash
cd frontend
vercel
```

3. **Configure Environment Variables:**
- Go to vercel.com dashboard
- Project Settings → Environment Variables
- Add: `VITE_API_URL=https://your-backend.com`

4. **Automatic Deployments:**
- Connect GitHub repository
- Push to main → automatic deployment

**`vercel.json` (optional):**
```json
{
  "buildCommand": "npm run build",
  "outputDirectory": "dist",
  "devCommand": "npm run dev",
  "installCommand": "npm install",
  "framework": "vite"
}
```

### Option 2: Netlify

1. **Install Netlify CLI:**
```bash
npm install -g netlify-cli
```

2. **Build configuration (`netlify.toml`):**
```toml
[build]
  command = "npm run build"
  publish = "dist"

[[redirects]]
  from = "/*"
  to = "/index.html"
  status = 200
```

3. **Deploy:**
```bash
netlify deploy --prod
```

### Option 3: AWS S3 + CloudFront

**Build and upload:**
```bash
npm run build

aws s3 sync dist/ s3://your-bucket-name

aws cloudfront create-invalidation \
  --distribution-id YOUR_DISTRIBUTION_ID \
  --paths "/*"
```

### Option 4: Docker + Self-Host

**`Dockerfile`:**
```dockerfile
FROM node:18-alpine AS builder

WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

**`nginx.conf`:**
```nginx
server {
    listen 80;
    server_name localhost;
    root /usr/share/nginx/html;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }
}
```

**Build and run:**
```bash
docker build -t my-frontend .
docker run -p 80:80 my-frontend
```

## Backend Deployment

### Option 1: Railway (Recommended)

**Why Railway?**
- Free $5/month credit
- PostgreSQL included
- Automatic deployments
- Simple configuration

**Steps:**

1. **Install Railway CLI:**
```bash
npm install -g @railway/cli
```

2. **Login:**
```bash
railway login
```

3. **Initialize:**
```bash
cd backend
railway init
```

4. **Add PostgreSQL:**
```bash
railway add postgresql
```

5. **Deploy:**
```bash
railway up
```

6. **Set Environment Variables:**
```bash
railway variables set JWT_SECRET=your-secret
railway variables set NODE_ENV=production
```

**`railway.json`:**
```json
{
  "build": {
    "builder": "NIXPACKS"
  },
  "deploy": {
    "startCommand": "npm run start",
    "restartPolicyType": "ON_FAILURE",
    "restartPolicyMaxRetries": 10
  }
}
```

### Option 2: Heroku

1. **Install Heroku CLI:**
```bash
npm install -g heroku
```

2. **Create app:**
```bash
heroku create my-app-backend
```

3. **Add PostgreSQL:**
```bash
heroku addons:create heroku-postgresql:mini
```

4. **Configure:**
```bash
heroku config:set JWT_SECRET=your-secret
heroku config:set NODE_ENV=production
```

5. **Create `Procfile`:**
```
web: npm run start
release: npx prisma migrate deploy
```

6. **Deploy:**
```bash
git push heroku main
```

### Option 3: DigitalOcean App Platform

1. **Create app** in DigitalOcean dashboard

2. **Connect GitHub repository**

3. **Configure build:**
- Build Command: `npm run build`
- Run Command: `npm run start`

4. **Add database:**
- Create PostgreSQL database
- Add `DATABASE_URL` environment variable

5. **Deploy** automatically on push

### Option 4: AWS EC2 (Advanced)

**1. Launch EC2 Instance:**
- Ubuntu Server 22.04
- t2.micro (free tier)
- Security Group: Allow ports 22, 80, 443

**2. Connect and setup:**
```bash
ssh -i your-key.pem ubuntu@your-ip

# Install Node.js
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt-get install -y nodejs

# Install PostgreSQL
sudo apt-get install postgresql postgresql-contrib

# Install Nginx
sudo apt-get install nginx

# Install PM2
sudo npm install -g pm2
```

**3. Deploy application:**
```bash
# Clone repository
git clone https://github.com/your-username/your-repo.git
cd your-repo/backend

# Install dependencies
npm ci --production

# Setup environment
cp .env.example .env
nano .env  # Edit with production values

# Run migrations
npx prisma migrate deploy

# Start with PM2
pm2 start dist/index.js --name backend
pm2 startup
pm2 save
```

**4. Configure Nginx:**
```nginx
server {
    listen 80;
    server_name api.your-domain.com;

    location / {
        proxy_pass http://localhost:3001;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}
```

**5. Setup SSL with Let's Encrypt:**
```bash
sudo apt-get install certbot python3-certbot-nginx
sudo certbot --nginx -d api.your-domain.com
```

### Option 5: Docker Deployment

**Backend `Dockerfile`:**
```dockerfile
FROM node:18-alpine AS builder

WORKDIR /app
COPY package*.json ./
COPY prisma ./prisma/
RUN npm ci
COPY . .
RUN npm run build
RUN npx prisma generate

FROM node:18-alpine

WORKDIR /app
COPY --from=builder /app/dist ./dist
COPY --from=builder /app/node_modules ./node_modules
COPY --from=builder /app/prisma ./prisma
COPY package*.json ./

EXPOSE 3001
CMD ["npm", "run", "start"]
```

**`docker-compose.yml`:**
```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "3001:3001"
    environment:
      DATABASE_URL: postgresql://postgres:postgres@db:5432/myapp
      JWT_SECRET: ${JWT_SECRET}
      NODE_ENV: production
    depends_on:
      - db
    restart: unless-stopped

  db:
    image: postgres:15-alpine
    environment:
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres
      POSTGRES_DB: myapp
    volumes:
      - postgres_data:/var/lib/postgresql/data
    restart: unless-stopped

  frontend:
    build: ./frontend
    ports:
      - "80:80"
    depends_on:
      - backend
    restart: unless-stopped

volumes:
  postgres_data:
```

**Deploy:**
```bash
docker-compose up -d
```

## Database Deployment

### Option 1: Railway PostgreSQL

Included with Railway backend deployment.

### Option 2: Supabase

1. Create project at [supabase.com](https://supabase.com)
2. Get connection string
3. Update `DATABASE_URL` in backend

**Benefits:**
- PostgreSQL with extensions
- Built-in authentication
- Real-time subscriptions
- Storage for files

### Option 3: PlanetScale (MySQL)

1. Create database at [planetscale.com](https://planetscale.com)
2. Update Prisma schema:
```prisma
datasource db {
  provider = "mysql"
  url      = env("DATABASE_URL")
  relationMode = "prisma"
}
```

### Option 4: AWS RDS

**Create RDS instance:**
```bash
aws rds create-db-instance \
  --db-instance-identifier myapp-db \
  --db-instance-class db.t3.micro \
  --engine postgres \
  --master-username admin \
  --master-user-password YourPassword \
  --allocated-storage 20
```

## Domain and DNS

### 1. Buy Domain

- [Namecheap](https://www.namecheap.com/)
- [Google Domains](https://domains.google/)
- [Cloudflare Registrar](https://www.cloudflare.com/products/registrar/)

### 2. Configure DNS

**For Vercel frontend:**
```
Type    Name    Value
A       @       76.76.21.21
CNAME   www     cname.vercel-dns.com
```

**For Railway backend:**
```
Type    Name    Value
CNAME   api     your-app.up.railway.app
```

### 3. Enable SSL

Most platforms (Vercel, Railway, Netlify) handle SSL automatically.

## CI/CD Pipeline

### GitHub Actions

**`.github/workflows/deploy.yml`:**
```yaml
name: Deploy

on:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-node@v3
        with:
          node-version: 18
      
      - name: Install dependencies
        run: npm ci
      
      - name: Run tests
        run: npm test
      
      - name: Run linting
        run: npm run lint

  deploy-frontend:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-node@v3
      
      - name: Deploy to Vercel
        uses: amondnet/vercel-action@v20
        with:
          vercel-token: ${{ secrets.VERCEL_TOKEN }}
          vercel-org-id: ${{ secrets.VERCEL_ORG_ID }}
          vercel-project-id: ${{ secrets.VERCEL_PROJECT_ID }}

  deploy-backend:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Deploy to Railway
        uses: bervProject/railway-deploy@main
        with:
          railway_token: ${{ secrets.RAILWAY_TOKEN }}
          service: backend
```

## Monitoring

### 1. Application Monitoring

**Sentry (Error tracking):**
```bash
npm install @sentry/node
```

```typescript
import * as Sentry from '@sentry/node';

Sentry.init({
  dsn: process.env.SENTRY_DSN,
  environment: process.env.NODE_ENV,
});

// Use in error handler
app.use((err, req, res, next) => {
  Sentry.captureException(err);
  res.status(500).json({ error: 'Internal server error' });
});
```

### 2. Performance Monitoring

**New Relic:**
```bash
npm install newrelic
```

### 3. Uptime Monitoring

- [UptimeRobot](https://uptimerobot.com/) - Free
- [Pingdom](https://www.pingdom.com/)
- [Better Stack](https://betterstack.com/)

### 4. Logging

**Logtail:**
```bash
npm install @logtail/node
```

```typescript
import { Logtail } from '@logtail/node';

const logtail = new Logtail(process.env.LOGTAIL_TOKEN);

logtail.info('User logged in', { userId: 123 });
logtail.error('Database error', { error: err.message });
```

## Scaling

### Horizontal Scaling

**Add more servers:**
- Railway: Increase replicas in settings
- AWS: Auto Scaling Groups
- Docker: `docker-compose scale backend=3`

### Database Scaling

**Connection pooling:**
```env
DATABASE_URL="postgresql://user:pass@host:5432/db?connection_limit=10&pool_timeout=10"
```

**Read replicas:**
```prisma
datasource db {
  provider = "postgresql"
  url      = env("DATABASE_URL")
}

// For reads
datasource dbRead {
  provider = "postgresql"
  url      = env("DATABASE_READ_URL")
}
```

### Caching

**Redis:**
```typescript
import Redis from 'ioredis';

const redis = new Redis(process.env.REDIS_URL);

// Cache posts
app.get('/api/posts', async (req, res) => {
  const cached = await redis.get('posts');
  
  if (cached) {
    return res.json(JSON.parse(cached));
  }
  
  const posts = await prisma.post.findMany();
  await redis.set('posts', JSON.stringify(posts), 'EX', 300); // 5 min
  
  res.json(posts);
});
```

### CDN

Use CDN for static assets:
- Cloudflare (free)
- AWS CloudFront
- Fastly

## Cost Optimization

### Free Tier Options

**Frontend:**
- Vercel: Free for personal
- Netlify: 100GB bandwidth/month

**Backend:**
- Railway: $5/month credit
- Render: Free tier (sleeps after inactivity)
- Fly.io: Free tier

**Database:**
- Supabase: 500MB free
- PlanetScale: 5GB free
- Neon: 3GB free

### Production Costs (Estimate)

**Small App (<10k users):**
- Frontend (Vercel): $0
- Backend (Railway): $5-10/month
- Database (Supabase): $0-25/month
- **Total: ~$10/month**

**Medium App (10k-100k users):**
- Frontend (Vercel Pro): $20/month
- Backend (Railway): $20-50/month
- Database: $25-100/month
- **Total: ~$100/month**

## Deployment Checklist

- [ ] Update environment variables for production
- [ ] Run database migrations
- [ ] Enable HTTPS
- [ ] Configure CORS
- [ ] Set up monitoring
- [ ] Configure logging
- [ ] Set up backups
- [ ] Add custom domain
- [ ] Test in production
- [ ] Set up CI/CD
- [ ] Document deployment process
- [ ] Monitor performance and errors

## Next Steps

Learn about advanced features in [Part 9: Advanced Features](./09-advanced-features.md).

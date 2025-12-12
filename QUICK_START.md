# Quick Start Guide

This guide will get you building a web application like app.thinka.hk in the shortest time possible.

## What You'll Build

A full-stack web application with:
- ✅ User authentication (register, login, logout)
- ✅ Create, read, update, delete posts
- ✅ User profiles
- ✅ Modern, responsive UI
- ✅ RESTful API
- ✅ Database integration
- ✅ Production-ready deployment

## Prerequisites

Install these first:
- [Node.js](https://nodejs.org/) (v18 or higher)
- [Git](https://git-scm.com/)
- [Visual Studio Code](https://code.visualstudio.com/) (recommended)
- [PostgreSQL](https://www.postgresql.org/) (or use cloud service)

## 30-Minute Setup

### Step 1: Create Project (2 minutes)

```bash
# Create project directory
mkdir my-app
cd my-app
```

### Step 2: Setup Backend (10 minutes)

```bash
# Create backend
mkdir backend
cd backend
npm init -y

# Install dependencies
npm install express cors dotenv @prisma/client bcrypt jsonwebtoken zod
npm install -D typescript @types/node @types/express @types/cors tsx prisma @types/bcrypt @types/jsonwebtoken

# Initialize TypeScript
npx tsc --init

# Initialize Prisma
npx prisma init

# Copy backend code from tutorial Part 4
# Or clone starter template:
# git clone https://github.com/your-template/backend-starter.git .
```

**Edit `.env`:**
```env
DATABASE_URL="postgresql://postgres:postgres@localhost:5432/myapp"
JWT_SECRET="your-secret-change-this"
PORT=3001
```

**Quick schema (`prisma/schema.prisma`):**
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
  createdAt DateTime @default(now())
  posts     Post[]
}

model Post {
  id        Int      @id @default(autoincrement())
  title     String
  content   String
  authorId  Int
  author    User     @relation(fields: [authorId], references: [id])
  createdAt DateTime @default(now())
  updatedAt DateTime @updatedAt
}
```

```bash
# Create database
npx prisma migrate dev --name init

# Start backend
npm run dev
```

### Step 3: Setup Frontend (10 minutes)

```bash
# Go back to project root
cd ..

# Create frontend with Vite
npm create vite@latest frontend -- --template react-ts
cd frontend

# Install dependencies
npm install
npm install react-router-dom axios @mui/material @emotion/react @emotion/styled

# Copy frontend code from tutorial Part 5
# Or clone starter template
```

**Edit `.env`:**
```env
VITE_API_URL=http://localhost:3001
```

```bash
# Start frontend
npm run dev
```

### Step 4: Test (5 minutes)

1. Visit `http://localhost:5173`
2. Register a new account
3. Create a post
4. View posts

### Step 5: Deploy (10 minutes)

**Backend to Railway:**
```bash
cd backend
npm install -g @railway/cli
railway login
railway init
railway add postgresql
railway up
```

**Frontend to Vercel:**
```bash
cd frontend
npm install -g vercel
vercel
```

Done! Your app is live! 🎉

## Next Steps

1. **Customize your app:**
   - Change branding and colors
   - Add more features from Part 9
   - Improve UI/UX

2. **Learn the details:**
   - Read [Part 1: Architecture](./docs/01-architecture-overview.md)
   - Follow complete tutorial sequentially

3. **Enhance security:**
   - Read [Part 7: Security](./docs/07-authentication-security.md)
   - Implement rate limiting
   - Add 2FA

4. **Scale your app:**
   - Add caching (Redis)
   - Implement search
   - Add real-time features

## Troubleshooting

### Port Already in Use
```bash
# Kill process on port 3001
lsof -i :3001
kill -9 <PID>
```

### Database Connection Failed
```bash
# Check PostgreSQL is running
pg_isready

# Or use free cloud database:
# - Supabase: https://supabase.com
# - Railway: https://railway.app
```

### Module Not Found
```bash
rm -rf node_modules package-lock.json
npm install
```

## Learning Path

**Beginner:** Follow Quick Start → Read Part 1-5

**Intermediate:** Start with Part 3 → Build custom features

**Advanced:** Jump to Part 6-9 → Add advanced features

## Templates & Starters

Speed up development with these templates:

- **Full-Stack Template:** Complete MERN/PERN stack
- **Backend Template:** Express + TypeScript + Prisma
- **Frontend Template:** React + TypeScript + Material-UI

(Coming soon...)

## Getting Help

- Read the full tutorials in `/docs`
- Check common issues in [Part 3](./docs/03-development-setup.md)
- Search Stack Overflow with relevant tags

## Useful Commands Reference

**Backend:**
```bash
npm run dev          # Start development server
npm run build        # Build for production
npm run start        # Start production server
npx prisma studio    # Open database GUI
npx prisma migrate   # Run migrations
```

**Frontend:**
```bash
npm run dev          # Start development server
npm run build        # Build for production
npm run preview      # Preview production build
```

**Database:**
```bash
npx prisma migrate dev       # Create migration
npx prisma migrate deploy    # Deploy migrations
npx prisma db seed          # Seed database
npx prisma studio           # Open database GUI
```

## What's Different from Other Tutorials?

✅ **Production-ready:** Not just a toy project
✅ **Modern stack:** Latest tools and best practices
✅ **Complete:** Frontend + Backend + Database + Deployment
✅ **Type-safe:** TypeScript throughout
✅ **Scalable:** Designed to grow with your needs
✅ **Secure:** Security built-in, not an afterthought

## Estimated Time to Proficiency

- **Basic app working:** 30 minutes (this guide)
- **Comfortable with stack:** 1-2 weeks
- **Build complex features:** 1-2 months
- **Production-ready apps:** 3-6 months

## Success Stories

After completing this tutorial, you'll be able to build:
- Social networks
- E-commerce platforms
- SaaS applications
- Content management systems
- Real-time collaboration tools
- And much more!

---

**Ready to dive deeper?** Start with [Part 1: Architecture Overview](./docs/01-architecture-overview.md)

**Want to build right away?** Follow the 30-minute setup above!

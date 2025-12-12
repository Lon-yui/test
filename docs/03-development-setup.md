# Part 3: Development Environment Setup

## Prerequisites Installation

### 1. Install Node.js

Node.js is required for both frontend and backend development.

**Check if already installed:**
```bash
node --version
npm --version
```

**Installation:**

**macOS:**
```bash
# Using Homebrew
brew install node

# Or download from nodejs.org
```

**Windows:**
- Download installer from [nodejs.org](https://nodejs.org/)
- Choose LTS (Long Term Support) version
- Run installer with default settings

**Linux (Ubuntu/Debian):**
```bash
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt-get install -y nodejs
```

**Recommended: Use nvm (Node Version Manager):**
```bash
# Install nvm
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.0/install.sh | bash

# Install Node.js
nvm install 20
nvm use 20
```

### 2. Install Git

**Check if installed:**
```bash
git --version
```

**Installation:**

**macOS:**
```bash
brew install git
```

**Windows:**
- Download from [git-scm.com](https://git-scm.com/)

**Linux:**
```bash
sudo apt-get install git
```

### 3. Install Visual Studio Code

**Recommended IDE:** [code.visualstudio.com](https://code.visualstudio.com/)

**Essential Extensions:**
1. **ESLint** - JavaScript linting
2. **Prettier** - Code formatting
3. **TypeScript** - TypeScript support
4. **Prisma** - Database schema support
5. **ES7+ React/Redux/React-Native snippets** - React snippets
6. **GitLens** - Git integration
7. **Thunder Client** or **REST Client** - API testing

### 4. Install Database (PostgreSQL)

**Option A: Local Installation**

**macOS:**
```bash
brew install postgresql@15
brew services start postgresql@15
```

**Windows:**
- Download from [postgresql.org](https://www.postgresql.org/download/)

**Linux:**
```bash
sudo apt-get install postgresql postgresql-contrib
sudo systemctl start postgresql
```

**Option B: Use Docker (Recommended)**
```bash
# Install Docker Desktop first
docker run --name postgres-dev \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=myapp \
  -p 5432:5432 \
  -d postgres:15
```

**Option C: Use Cloud Service**
- [Supabase](https://supabase.com/) - Free PostgreSQL database
- [Railway](https://railway.app/) - Free tier available
- [Neon](https://neon.tech/) - Serverless PostgreSQL

### 5. Install Additional Tools

**pnpm (Optional, faster than npm):**
```bash
npm install -g pnpm
```

**TypeScript (Global installation):**
```bash
npm install -g typescript
```

**Prisma CLI:**
```bash
npm install -g prisma
```

## Project Structure Setup

### Create Project Directory

```bash
mkdir my-fullstack-app
cd my-fullstack-app
```

### Initialize Git Repository

```bash
git init
echo "node_modules\n.env\ndist\nbuild\n.DS_Store" > .gitignore
```

## Backend Setup

### 1. Create Backend Directory

```bash
mkdir backend
cd backend
```

### 2. Initialize Node.js Project

```bash
npm init -y
```

### 3. Install Dependencies

```bash
# Core dependencies
npm install express cors dotenv
npm install @prisma/client

# Development dependencies
npm install -D typescript @types/node @types/express @types/cors
npm install -D tsx prisma

# Security and validation
npm install bcrypt jsonwebtoken zod
npm install -D @types/bcrypt @types/jsonwebtoken

# Additional utilities
npm install helmet express-rate-limit
```

### 4. Initialize TypeScript

```bash
npx tsc --init
```

**Edit `tsconfig.json`:**
```json
{
  "compilerOptions": {
    "target": "ES2020",
    "module": "commonjs",
    "lib": ["ES2020"],
    "outDir": "./dist",
    "rootDir": "./src",
    "strict": true,
    "esModuleInterop": true,
    "skipLibCheck": true,
    "forceConsistentCasingInFileNames": true,
    "resolveJsonModule": true,
    "moduleResolution": "node"
  },
  "include": ["src/**/*"],
  "exclude": ["node_modules"]
}
```

### 5. Initialize Prisma

```bash
npx prisma init
```

This creates:
- `prisma/schema.prisma` - Database schema
- `.env` - Environment variables

**Edit `.env`:**
```env
DATABASE_URL="postgresql://postgres:postgres@localhost:5432/myapp?schema=public"
JWT_SECRET="your-super-secret-jwt-key-change-this"
PORT=3001
NODE_ENV=development
```

### 6. Setup Backend Structure

```bash
mkdir -p src/{controllers,routes,middleware,services,utils}
```

**Create `src/index.ts`:**
```typescript
import express from 'express';
import cors from 'cors';
import helmet from 'helmet';
import dotenv from 'dotenv';

dotenv.config();

const app = express();
const PORT = process.env.PORT || 3001;

app.use(helmet());
app.use(cors());
app.use(express.json());

app.get('/health', (req, res) => {
  res.json({ status: 'ok', message: 'Server is running' });
});

app.listen(PORT, () => {
  console.log(`Server running on http://localhost:${PORT}`);
});
```

### 7. Update `package.json` Scripts

```json
{
  "scripts": {
    "dev": "tsx watch src/index.ts",
    "build": "tsc",
    "start": "node dist/index.js",
    "prisma:generate": "prisma generate",
    "prisma:migrate": "prisma migrate dev",
    "prisma:studio": "prisma studio"
  }
}
```

### 8. Test Backend

```bash
npm run dev
```

Visit `http://localhost:3001/health` - should see: `{"status":"ok"}`

## Frontend Setup

### 1. Create Frontend with Vite

```bash
# From project root
cd ..
npm create vite@latest frontend -- --template react-ts
cd frontend
```

### 2. Install Dependencies

```bash
# Core dependencies
npm install react-router-dom axios

# UI Framework
npm install @mui/material @emotion/react @emotion/styled
npm install @mui/icons-material

# Form handling
npm install react-hook-form

# State management (if needed)
npm install zustand
# or
npm install @reduxjs/toolkit react-redux
```

### 3. Setup Environment Variables

**Create `.env`:**
```env
VITE_API_URL=http://localhost:3001
```

### 4. Update Frontend Structure

```bash
mkdir -p src/{components,pages,services,hooks,utils,types}
```

**Create `src/services/api.ts`:**
```typescript
import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:3001';

export const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export default api;
```

### 5. Update `src/App.tsx`

```typescript
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { ThemeProvider, createTheme } from '@mui/material';

const theme = createTheme();

function App() {
  return (
    <ThemeProvider theme={theme}>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<div>Home Page</div>} />
        </Routes>
      </BrowserRouter>
    </ThemeProvider>
  );
}

export default App;
```

### 6. Update `package.json` Scripts

```json
{
  "scripts": {
    "dev": "vite",
    "build": "tsc && vite build",
    "preview": "vite preview",
    "lint": "eslint . --ext ts,tsx --report-unused-disable-directives --max-warnings 0"
  }
}
```

### 7. Test Frontend

```bash
npm run dev
```

Visit `http://localhost:5173`

## Development Workflow Setup

### 1. Setup ESLint & Prettier

**Backend `.eslintrc.json`:**
```json
{
  "parser": "@typescript-eslint/parser",
  "extends": [
    "eslint:recommended",
    "plugin:@typescript-eslint/recommended"
  ],
  "rules": {
    "no-console": "warn"
  }
}
```

**Install Prettier:**
```bash
npm install -D prettier
```

**Create `.prettierrc`:**
```json
{
  "semi": true,
  "trailingComma": "es5",
  "singleQuote": true,
  "printWidth": 80,
  "tabWidth": 2
}
```

### 2. Setup VS Code Workspace

**Create `.vscode/settings.json` (in project root):**
```json
{
  "editor.defaultFormatter": "esbenp.prettier-vscode",
  "editor.formatOnSave": true,
  "editor.codeActionsOnSave": {
    "source.fixAll.eslint": true
  },
  "typescript.tsdk": "node_modules/typescript/lib"
}
```

### 3. Setup Git Hooks (Optional)

```bash
npm install -D husky lint-staged
npx husky install
```

**Add to `package.json`:**
```json
{
  "lint-staged": {
    "*.{ts,tsx}": ["eslint --fix", "prettier --write"]
  }
}
```

## Final Project Structure

```
my-fullstack-app/
├── backend/
│   ├── src/
│   │   ├── controllers/
│   │   ├── routes/
│   │   ├── middleware/
│   │   ├── services/
│   │   ├── utils/
│   │   └── index.ts
│   ├── prisma/
│   │   └── schema.prisma
│   ├── .env
│   ├── package.json
│   └── tsconfig.json
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── hooks/
│   │   ├── utils/
│   │   ├── types/
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── .env
│   ├── package.json
│   ├── tsconfig.json
│   └── vite.config.ts
├── .gitignore
└── README.md
```

## Verify Everything Works

### Test Backend:
```bash
cd backend
npm run dev
# Should see: Server running on http://localhost:3001
```

### Test Frontend:
```bash
cd frontend
npm run dev
# Should see: Local: http://localhost:5173
```

### Test Database:
```bash
cd backend
npx prisma studio
# Should open database GUI in browser
```

## Common Issues & Solutions

### Issue: Port Already in Use
```bash
# Find process on port
lsof -i :3001  # macOS/Linux
netstat -ano | findstr :3001  # Windows

# Kill process
kill -9 <PID>  # macOS/Linux
taskkill /PID <PID> /F  # Windows
```

### Issue: PostgreSQL Connection Failed
- Check PostgreSQL is running: `pg_isready`
- Verify DATABASE_URL in .env
- Check credentials

### Issue: Module Not Found
```bash
# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install
```

## Next Steps

Your development environment is ready! Next, we'll build the backend API in [Part 4: Backend Development](./04-backend-development.md).

## Quick Start Commands

**Start Development:**
```bash
# Terminal 1 - Backend
cd backend && npm run dev

# Terminal 2 - Frontend
cd frontend && npm run dev

# Terminal 3 - Database GUI (optional)
cd backend && npx prisma studio
```

# Part 6: Database Design

## Database Design Principles

### Normalization

Database normalization reduces data redundancy and improves data integrity.

**First Normal Form (1NF):**
- Each column contains atomic values
- Each column contains values of a single type
- Each column has a unique name

**Second Normal Form (2NF):**
- Meets 1NF requirements
- All non-key attributes are fully dependent on the primary key

**Third Normal Form (3NF):**
- Meets 2NF requirements
- No transitive dependencies

## Entity Relationships

### One-to-Many Relationship

Example: User → Posts (one user has many posts)

```prisma
model User {
  id    Int    @id @default(autoincrement())
  posts Post[]
}

model Post {
  id       Int  @id @default(autoincrement())
  authorId Int
  author   User @relation(fields: [authorId], references: [id])
}
```

### Many-to-Many Relationship

Example: Posts ↔ Tags (posts have many tags, tags have many posts)

```prisma
model Post {
  id   Int   @id @default(autoincrement())
  tags Tag[]
}

model Tag {
  id    Int    @id @default(autoincrement())
  posts Post[]
}
```

Prisma creates implicit join table. For explicit control:

```prisma
model Post {
  id       Int        @id @default(autoincrement())
  postTags PostTag[]
}

model Tag {
  id       Int        @id @default(autoincrement())
  postTags PostTag[]
}

model PostTag {
  postId Int
  tagId  Int
  post   Post @relation(fields: [postId], references: [id])
  tag    Tag  @relation(fields: [tagId], references: [id])
  
  @@id([postId, tagId])
}
```

### One-to-One Relationship

Example: User ↔ Profile (one user has one profile)

```prisma
model User {
  id      Int      @id @default(autoincrement())
  profile Profile?
}

model Profile {
  id     Int  @id @default(autoincrement())
  userId Int  @unique
  user   User @relation(fields: [userId], references: [id])
}
```

## Common Schema Patterns

### Timestamps

Always include creation and update timestamps:

```prisma
model Post {
  id        Int      @id @default(autoincrement())
  createdAt DateTime @default(now())
  updatedAt DateTime @updatedAt
}
```

### Soft Deletes

Keep deleted records for audit/recovery:

```prisma
model Post {
  id        Int       @id @default(autoincrement())
  deletedAt DateTime?
}
```

Query only non-deleted:
```typescript
const posts = await prisma.post.findMany({
  where: { deletedAt: null }
});
```

### Enums

For fixed set of values:

```prisma
enum Role {
  USER
  ADMIN
  MODERATOR
}

enum PostStatus {
  DRAFT
  PUBLISHED
  ARCHIVED
}

model User {
  id   Int  @id @default(autoincrement())
  role Role @default(USER)
}

model Post {
  id     Int        @id @default(autoincrement())
  status PostStatus @default(DRAFT)
}
```

### JSON Fields

For flexible, unstructured data:

```prisma
model User {
  id       Int  @id @default(autoincrement())
  metadata Json
}
```

```typescript
await prisma.user.create({
  data: {
    metadata: {
      preferences: { theme: 'dark' },
      settings: { notifications: true }
    }
  }
});
```

## Indexing for Performance

### Single Column Index

```prisma
model User {
  id    Int    @id @default(autoincrement())
  email String @unique // Creates index
  name  String
  
  @@index([name]) // Manual index
}
```

### Composite Index

For queries filtering by multiple columns:

```prisma
model Post {
  id        Int      @id @default(autoincrement())
  authorId  Int
  published Boolean
  createdAt DateTime
  
  @@index([authorId, published])
  @@index([published, createdAt])
}
```

Optimizes queries like:
```typescript
// Uses index [authorId, published]
await prisma.post.findMany({
  where: { authorId: 1, published: true }
});

// Uses index [published, createdAt]
await prisma.post.findMany({
  where: { published: true },
  orderBy: { createdAt: 'desc' }
});
```

### Full-Text Search

```prisma
model Post {
  id      Int    @id @default(autoincrement())
  title   String
  content String
  
  @@index([title, content], type: Hash) // PostgreSQL
}
```

## Advanced Patterns

### Self-Referencing Relations

Example: Comments with replies

```prisma
model Comment {
  id        Int       @id @default(autoincrement())
  content   String
  parentId  Int?
  parent    Comment?  @relation("CommentReplies", fields: [parentId], references: [id])
  replies   Comment[] @relation("CommentReplies")
}
```

Usage:
```typescript
// Create reply
await prisma.comment.create({
  data: {
    content: 'This is a reply',
    parentId: 1
  }
});

// Get comment with replies
const comment = await prisma.comment.findUnique({
  where: { id: 1 },
  include: {
    replies: {
      include: {
        replies: true // Nested replies
      }
    }
  }
});
```

### Polymorphic Relations (Workaround)

Since Prisma doesn't support true polymorphic relations:

```prisma
model Like {
  id        Int      @id @default(autoincrement())
  userId    Int
  postId    Int?
  commentId Int?
  user      User     @relation(fields: [userId], references: [id])
  post      Post?    @relation(fields: [postId], references: [id])
  comment   Comment? @relation(fields: [commentId], references: [id])
}
```

### Audit Logs

Track all changes:

```prisma
model AuditLog {
  id         Int      @id @default(autoincrement())
  userId     Int
  action     String   // CREATE, UPDATE, DELETE
  entityType String   // Post, User, etc.
  entityId   Int
  changes    Json
  createdAt  DateTime @default(now())
}
```

## Data Integrity

### Cascading Deletes

```prisma
model User {
  id    Int    @id @default(autoincrement())
  posts Post[]
}

model Post {
  id       Int  @id @default(autoincrement())
  authorId Int
  author   User @relation(fields: [authorId], references: [id], onDelete: Cascade)
}
```

Options:
- `Cascade`: Delete related records
- `SetNull`: Set foreign key to null
- `Restrict`: Prevent deletion if related records exist
- `NoAction`: Database default

### Check Constraints

```prisma
model Product {
  id    Int @id @default(autoincrement())
  price Int
  
  @@check(price >= 0, name: "price_positive")
}
```

### Unique Constraints

```prisma
model User {
  id       Int    @id @default(autoincrement())
  email    String @unique
  username String @unique
  
  @@unique([firstName, lastName])
}
```

## Query Optimization

### Select Only Needed Fields

```typescript
// ❌ Fetch all fields
const users = await prisma.user.findMany();

// ✅ Select specific fields
const users = await prisma.user.findMany({
  select: {
    id: true,
    name: true,
    email: true
  }
});
```

### Use Include Wisely

```typescript
// ❌ Over-fetching
const post = await prisma.post.findUnique({
  where: { id: 1 },
  include: {
    author: true,
    comments: {
      include: {
        author: true,
        replies: {
          include: {
            author: true
          }
        }
      }
    }
  }
});

// ✅ Fetch only what you need
const post = await prisma.post.findUnique({
  where: { id: 1 },
  include: {
    author: {
      select: { id: true, name: true }
    },
    _count: {
      select: { comments: true }
    }
  }
});
```

### Pagination

```typescript
// Offset pagination
const posts = await prisma.post.findMany({
  skip: 20,
  take: 10,
  orderBy: { createdAt: 'desc' }
});

// Cursor pagination (better for large datasets)
const posts = await prisma.post.findMany({
  take: 10,
  cursor: { id: lastPostId },
  skip: 1, // Skip the cursor
  orderBy: { id: 'asc' }
});
```

### Batch Operations

```typescript
// ❌ Multiple queries
for (const user of users) {
  await prisma.post.create({
    data: { title: '...', authorId: user.id }
  });
}

// ✅ Single batch query
await prisma.post.createMany({
  data: users.map(user => ({
    title: '...',
    authorId: user.id
  }))
});
```

## Transactions

### Simple Transaction

```typescript
await prisma.$transaction([
  prisma.user.create({ data: { email: 'user@example.com' }}),
  prisma.post.create({ data: { title: 'Post', authorId: 1 }})
]);
```

### Interactive Transaction

```typescript
await prisma.$transaction(async (tx) => {
  const user = await tx.user.create({
    data: { email: 'user@example.com' }
  });
  
  await tx.post.create({
    data: {
      title: 'First Post',
      authorId: user.id
    }
  });
});
```

## Migrations

### Create Migration

```bash
npx prisma migrate dev --name add_user_bio
```

### Apply Migration to Production

```bash
npx prisma migrate deploy
```

### Reset Database (Development)

```bash
npx prisma migrate reset
```

### Create Migration Without Applying

```bash
npx prisma migrate dev --create-only
```

## Seeding Database

**`prisma/seed.ts`:**
```typescript
import { PrismaClient } from '@prisma/client';
import bcrypt from 'bcrypt';

const prisma = new PrismaClient();

async function main() {
  // Create users
  const hashedPassword = await bcrypt.hash('password123', 10);
  
  const user1 = await prisma.user.create({
    data: {
      email: 'john@example.com',
      name: 'John Doe',
      password: hashedPassword,
    },
  });
  
  const user2 = await prisma.user.create({
    data: {
      email: 'jane@example.com',
      name: 'Jane Smith',
      password: hashedPassword,
    },
  });

  // Create posts
  await prisma.post.create({
    data: {
      title: 'First Post',
      content: 'This is the content of the first post',
      published: true,
      authorId: user1.id,
      tags: {
        create: [
          { name: 'technology' },
          { name: 'programming' }
        ]
      }
    },
  });

  console.log('✅ Database seeded');
}

main()
  .catch((e) => {
    console.error(e);
    process.exit(1);
  })
  .finally(async () => {
    await prisma.$disconnect();
  });
```

**Add to `package.json`:**
```json
{
  "prisma": {
    "seed": "tsx prisma/seed.ts"
  }
}
```

**Run seed:**
```bash
npx prisma db seed
```

## Best Practices

1. **Always use transactions** for operations that must succeed together
2. **Index foreign keys** for join performance
3. **Use pagination** for large result sets
4. **Add timestamps** to all models
5. **Validate data** at application level before database
6. **Use migrations** never modify database directly
7. **Back up before migrations** in production
8. **Monitor query performance** use Prisma logging in development
9. **Use connection pooling** for production
10. **Regular backups** automate database backups

## Next Steps

Learn how to secure your application in [Part 7: Authentication & Security](./07-authentication-security.md).

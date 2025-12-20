// prisma/schema.prisma
// Database schema with vector embeddings for semantic search

datasource db {
  provider = "postgresql"
  url      = env("DATABASE_URL")
  directUrl = env("DIRECT_URL")
}

generator client {
  provider = "prisma-client-js"
}

// Page/Tab context data
model Page {
  id        String   @id @default(cuid())
  title     String
  slug      String   @unique
  content   String   @db.Text
  metadata  Json?
  createdAt DateTime @default(now())
  updatedAt DateTime @updatedAt

  // Relations
  sections  Section[]
  contextDocs ContextDocument[]

  @@index([slug])
}

// Sub-sections within pages
model Section {
  id        String   @id @default(cuid())
  pageId    String
  title     String
  content   String   @db.Text
  order     Int
  createdAt DateTime @default(now())
  updatedAt DateTime @updatedAt

  // Relations
  page      Page     @relation(fields: [pageId], references: [id], onDelete: Cascade)
  docs      ContextDocument[]

  @@index([pageId])
}

// Vector embeddings for semantic search
model ContextDocument {
  id        String   @id @default(cuid())
  pageId    String
  sectionId String?
  text      String   @db.Text
  embedding Unsupported("vector(1536)")?
  metadata  Json?
  createdAt DateTime @default(now())
  updatedAt DateTime @updatedAt

  // Relations
  page      Page     @relation(fields: [pageId], references: [id], onDelete: Cascade)
  section   Section? @relation(fields: [sectionId], references: [id], onDelete: SetNull)
  agenthits AgentHit[]

  @@index([pageId])
  @@index([sectionId])
}

// Agent interaction history
model AgentConversation {
  id        String   @id @default(cuid())
  userId    String?
  topic     String
  createdAt DateTime @default(now())
  updatedAt DateTime @updatedAt

  // Relations
  messages  AgentMessage[]
  contextUsed AgentHit[]
}

// Individual messages in conversation
model AgentMessage {
  id             String   @id @default(cuid())
  conversationId String
  role           String   // "user" | "assistant"
  content        String   @db.Text
  tokens         Int      @default(0)
  createdAt      DateTime @default(now())

  // Relations
  conversation   AgentConversation @relation(fields: [conversationId], references: [id], onDelete: Cascade)

  @@index([conversationId])
}

// Track which context docs were used in agent responses
model AgentHit {
  id             String   @id @default(cuid())
  conversationId String
  documentId     String
  relevanceScore Float
  usedAt         DateTime @default(now())

  // Relations
  conversation   AgentConversation @relation(fields: [conversationId], references: [id], onDelete: Cascade)
  document       ContextDocument   @relation(fields: [documentId], references: [id], onDelete: Cascade)

  @@index([conversationId])
  @@index([documentId])
}

// Agent configuration per page/context
model AgentConfig {
  id              String   @id @default(cuid())
  pageSlug        String   @unique
  systemPrompt    String   @db.Text
  temperature     Float    @default(0.7)
  maxTokens       Int      @default(2000)
  topK            Int      @default(5) // For similarity search
  embeddingModel  String   @default("text-embedding-3-small")
  completionModel String   @default("gpt-4o")
  createdAt       DateTime @default(now())
  updatedAt       DateTime @updatedAt

  @@index([pageSlug])
}
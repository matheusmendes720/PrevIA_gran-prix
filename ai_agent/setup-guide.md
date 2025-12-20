# Next.js + Prisma + Supabase + AI Agent - Complete Setup Guide

## 📋 Project Structure

```
my-ai-agent-app/
├── prisma/
│   └── schema.prisma          # Database schema with embeddings
├── src/
│   ├── app/
│   │   ├── api/
│   │   │   ├── agent/         # AI agent endpoints
│   │   │   ├── embeddings/    # Embedding generation
│   │   │   └── context/       # Context retrieval
│   │   ├── pages/             # Next.js pages (tabs)
│   │   └── components/        # React components
│   ├── lib/
│   │   ├── prisma.ts          # Prisma client instance
│   │   ├── supabase.ts        # Supabase client
│   │   ├── openai.ts          # OpenAI integration
│   │   └── embeddings.ts      # Embedding utilities
│   └── types/
│       └── index.ts           # TypeScript types
├── .env.local                 # Environment variables
├── prisma.schema              # Database schema
└── package.json               # Dependencies
```

## 🚀 Quick Start

### 1. Install Dependencies
```bash
npm install next react react-dom prisma @prisma/client @supabase/supabase-js openai langchain @langchain/openai dotenv
npm install -D typescript @types/node
```

### 2. Setup Environment Variables (.env.local)
```
DATABASE_URL="postgresql://user:password@host:5432/dbname?schema=public&sslmode=require&pgbouncer=true&connection_limit=1"
DIRECT_URL="postgresql://user:password@host:5432/dbname?schema=public"
SUPABASE_URL="https://xxx.supabase.co"
SUPABASE_ANON_KEY="xxx"
OPENAI_API_KEY="sk-xxx"
```

### 3. Initialize Prisma
```bash
npx prisma init
npx prisma db push
```

### 4. Run Server
```bash
npm run dev
```

## 📚 Key Features Implemented

- ✅ **Vector Embeddings Storage**: Semantic search via pgvector
- ✅ **Prisma ORM**: Type-safe database queries
- ✅ **Tab/Page Context**: Dynamic context for different pages
- ✅ **Real-time Database Queries**: Supabase integration
- ✅ **AI Agent Intelligence**: OpenAI + LangChain integration
- ✅ **API Routes**: Serverless edge functions
- ✅ **Type Safety**: Full TypeScript support

## 📡 API Endpoints

- `POST /api/agent/chat` - Send message to agent
- `POST /api/embeddings/generate` - Generate embeddings
- `GET /api/context/page/:pageId` - Retrieve page context
- `POST /api/context/create` - Create new context

## 🔧 Configuration

See detailed files below for complete implementation.

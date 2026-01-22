# 🚀 LANGBASE PRODUCTION DEPLOYMENT GUIDE

> **Purpose:** This guide provides hard-coded steps, coding examples, and production configuration for deploying the Nova Corrente Master Intelligence Agent to Langbase's serverless platform.

---

## 📋 TABLE OF CONTENTS

1. [Prerequisites](#1-prerequisites)
2. [Langbase Architecture Overview](#2-langbase-architecture-overview)
3. [Step 1: Create Pipes (Agents)](#3-step-1-create-pipes-agents)
4. [Step 2: Configure Memory (RAG)](#4-step-2-configure-memory-rag)
5. [Step 3: Upload Knowledge Base](#5-step-3-upload-knowledge-base)
6. [Step 4: SDK Integration](#6-step-4-sdk-integration)
7. [Step 5: Production Deployment](#7-step-5-production-deployment)
8. [Coding Next Steps](#8-coding-next-steps)

---

## 1. PREREQUISITES

### Required Accounts & Tools

- [ ] **Langbase Account:** [Sign up](https://langbase.com)
- [ ] **Node.js:** v18+ installed
- [ ] **API Keys:**
  - Langbase API Key (from dashboard)
  - OpenAI API Key (for GPT-4o model)

### Environment Variables

Create a `.env.local` file:

```env
LANGBASE_API_KEY=your_langbase_api_key
OPENAI_API_KEY=your_openai_api_key
```

---

## 2. LANGBASE ARCHITECTURE OVERVIEW

Langbase uses **Pipes** (agents) and **Memory** (RAG) as core primitives:

```
┌─────────────────────────────────────────────────────────────┐
│                    LANGBASE SERVERLESS                      │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│   ┌─────────────┐     ┌─────────────┐     ┌─────────────┐  │
│   │    PIPE     │     │   MEMORY    │     │   TOOL      │  │
│   │   (Agent)   │────▶│    (RAG)    │────▶│  (Action)   │  │
│   └─────────────┘     └─────────────┘     └─────────────┘  │
│         │                    │                    │         │
│         ▼                    ▼                    ▼         │
│   System Prompt        Knowledge Base       API Calls       │
│   + Model Config       + Documents          + Webhooks      │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### Our Architecture

- **Pipe:** `master-intelligence-advisor` (GPT-4o, temp 0.35)
- **Memory:** `nova-corrente-knowledge` (RAG with 54+ MD files)
- **Context:** `docs/AGENT_PROMPT_CONTEXT.md`

---

## 3. STEP 1: CREATE PIPES (AGENTS)

### Option A: Via Langbase Dashboard

1. Go to [Langbase Dashboard](https://langbase.com/dashboard)
2. Click **Create Pipe**
3. Configure:
   - **Name:** `master-intelligence-advisor`
   - **Model:** `openai/gpt-4o`
   - **System Prompt:** Copy from `docs/AGENT_PROMPT_CONTEXT.md`

### Option B: Via API (Programmatic)

```typescript
// scripts/langbase/create-pipe.ts
import { Langbase } from 'langbase';

const langbase = new Langbase({
  apiKey: process.env.LANGBASE_API_KEY!,
});

const pipeConfig = {
  name: 'master-intelligence-advisor',
  description: 'Strategic Market Intelligence Consultant for Nova Corrente',
  model: 'openai/gpt-4o',
  temperature: 0.35,
  top_p: 0.95,
  frequency_penalty: 0.2,
  messages: [
    {
      role: 'system',
      content: `You are the Nova Corrente Master Intelligence Consultant...
      // Paste full system prompt from AGENT_PROMPT_CONTEXT.md
      `,
    },
  ],
};

async function createPipe() {
  const pipe = await langbase.pipes.create(pipeConfig);
  console.log('✅ Pipe created:', pipe.id);
}

createPipe();
```

---

## 4. STEP 2: CONFIGURE MEMORY (RAG)

### Create Memory Agent

```typescript
// scripts/langbase/create-memory.ts
import { Langbase } from 'langbase';

const langbase = new Langbase({
  apiKey: process.env.LANGBASE_API_KEY!,
});

async function createMemory() {
  const memory = await langbase.memory.create({
    name: 'nova-corrente-knowledge',
    description: 'Hybrid RAG Knowledge Base for Nova Corrente ML Intelligence',
  });
  console.log('✅ Memory created:', memory.id);
  return memory.id;
}

createMemory();
```

---

## 5. STEP 3: UPLOAD KNOWLEDGE BASE

### Knowledge Sources (From MASTER_KNOWLEDGE_INDEX.md)

- **TIER 1 (Local):** `processing_summary.json`, `enrichment_summary.json`
- **TIER 2 (Industry):** `telecom_data_story.md`, `supply_chain_data_story.md`
- **TIER 3 (Context):** External factors JSONs

### Upload Script

```typescript
// scripts/langbase/upload-knowledge.ts
import { Langbase } from 'langbase';
import fs from 'fs';
import path from 'path';

const langbase = new Langbase({
  apiKey: process.env.LANGBASE_API_KEY!,
});

const MEMORY_ID = 'your-memory-id'; // From Step 2

const knowledgeFiles = [
  // TIER 1 - Local Client
  'data/outputs/nova_corrente/processing_summary.json',
  'data/outputs/nova_corrente/enrichment_summary.json',
  'docs/mathematics/NOVA_CORRENTE_ML_TECHNICAL_NOTE.md',
  'docs/AGENT_PROMPT_CONTEXT.md',
  'docs/MASTER_KNOWLEDGE_INDEX.md',
  
  // TIER 2 - Industry
  'data/ml_market_intelligence/data_storytelling/telecom_data_story_20251125.md',
  'data/ml_market_intelligence/data_storytelling/supply_chain_data_story_20251125.md',
  'data/ml_market_intelligence/alerts/alerts_report_20251125_101552.md',
  'data/ml_market_intelligence/custom_reports/comprehensive_manual_reports/executive_summary_report.md',
  'data/ml_market_intelligence/custom_reports/comprehensive_manual_reports/business_impact_report.md',
  'data/ml_market_intelligence/custom_reports/deep_analysis/cross-phase_comprehensive_analysis_20251125.md',
  'data/ml_market_intelligence/custom_reports/LEAD_TIME_SLA_ML_METRICS_MASTER_SUMMARY.md',
  
  // TIER 3 - Prescriptive
  'data/outputs/nova_corrente/comprehensive_prescriptive_20251111_135842.json',
];

async function uploadKnowledge() {
  for (const filePath of knowledgeFiles) {
    const content = fs.readFileSync(path.resolve(filePath), 'utf-8');
    const fileName = path.basename(filePath);
    
    await langbase.memory.documents.create({
      memoryId: MEMORY_ID,
      document: {
        name: fileName,
        content: content,
        metadata: {
          tier: filePath.includes('nova_corrente') ? 'LOCAL' : 'INDUSTRY',
          source: filePath,
        },
      },
    });
    
    console.log(`✅ Uploaded: ${fileName}`);
  }
}

uploadKnowledge();
```

---

## 6. STEP 4: SDK INTEGRATION

### Install Langbase SDK

```bash
npm install langbase
```

### Call the Agent (Production Code)

```typescript
// lib/ai/agent.ts
import { Langbase } from 'langbase';

const langbase = new Langbase({
  apiKey: process.env.LANGBASE_API_KEY!,
});

export async function askMasterAgent(userQuery: string): Promise<string> {
  const response = await langbase.pipes.run({
    name: 'master-intelligence-advisor',
    messages: [
      {
        role: 'user',
        content: userQuery,
      },
    ],
    // Enable RAG from Memory
    memory: {
      name: 'nova-corrente-knowledge',
    },
  });

  return response.completion;
}

// Example usage:
// const answer = await askMasterAgent('Qual é o MAPE para Material Elétrico?');
```

---

## 7. STEP 5: PRODUCTION DEPLOYMENT

### Vercel / Next.js Integration

```typescript
// app/api/agent/route.ts
import { NextRequest, NextResponse } from 'next/server';
import { askMasterAgent } from '@/lib/ai/agent';

export async function POST(request: NextRequest) {
  const { query } = await request.json();

  if (!query) {
    return NextResponse.json({ error: 'Query is required' }, { status: 400 });
  }

  try {
    const response = await askMasterAgent(query);
    return NextResponse.json({ response });
  } catch (error) {
    console.error('Agent error:', error);
    return NextResponse.json({ error: 'Agent failed' }, { status: 500 });
  }
}
```

### Environment Variables (Vercel)

```
LANGBASE_API_KEY=lb_...
OPENAI_API_KEY=sk-...
```

---

## 8. CODING NEXT STEPS

### Phase 1: Immediate (Post Agent Builder)

- [ ] **Run `extract-knowledge.ts`:** Extract local knowledge to JSON format.
- [ ] **Run `upload-knowledge.ts`:** Upload all 54+ MD files to Langbase Memory.
- [ ] **Test Pipe:** Verify agent responds in PT-BR with correct context.

### Phase 2: API Integration

- [ ] **Create `/api/agent` endpoint:** As shown in Step 5.
- [ ] **Add Streaming:** Use `langbase.pipes.stream()` for real-time responses.
- [ ] **Add Authentication:** Protect the endpoint with API key or session.

### Phase 3: Frontend Integration

- [ ] **Build Chat UI:** React component with input and message history.
- [ ] **Add Context Switching:** Allow user to select "Executive" vs "Technical" mode.
- [ ] **Show Sources:** Display which documents were retrieved by RAG.

### Phase 4: Advanced Features

- [ ] **Add Tools:** Internet search, database queries (virtual tools as real actions).
- [ ] **Add Webhooks:** Trigger alerts when agent detects critical issues.
- [ ] **Multi-Agent:** Create specialized sub-agents (Finance, Engineering) that the Master can delegate to.

---

## 📁 FILE REFERENCES

| File | Purpose |
|------|---------|
| `docs/AGENT_PROMPT_CONTEXT.md` | Master System Prompt |
| `docs/MASTER_KNOWLEDGE_INDEX.md` | Knowledge Base Catalog |
| `scripts/langbase/pipes/master-intelligence-advisor.json` | Pipe Configuration |
| `scripts/langbase/extract-knowledge.ts` | Knowledge Extraction Script |
| `scripts/langbase/upload-knowledge.ts` | Knowledge Upload Script |

---

**Guide Generated:** 2026-01-19
**Version:** 1.0
**Author:** Antigravity Agent

# 🚀 QUICK START: Langbase Serverless Agents (30 Minutes)

## ⚡ TLDR - Copy & Paste Commands

```bash
# Step 1: Install
npm install @langbase/sdk

# Step 2: Setup env
cat > .env.local << 'EOF'
LANGBASE_API_KEY=your_key_here
LANGBASE_PROJECT_ID=your_project_id
NEXT_PUBLIC_LANGBASE_API_KEY=your_public_key
EOF

# Step 3: Create files (copy from templates below)
# Step 4: Upload to Langbase
# Step 5: Deploy to Vercel
```

---

## 📋 MINIMAL SETUP (Absolute Minimum)

### 1️⃣ Create `lib/langbase-client.ts` (5 lines)

```typescript
import { Langbase } from '@langbase/sdk'

export default new Langbase({
  apiKey: process.env.LANGBASE_API_KEY!,
  projectId: process.env.LANGBASE_PROJECT_ID!,
})
```

### 2️⃣ Create `app/api/agent/route.ts` (30 lines)

```typescript
import { NextRequest, NextResponse } from 'next/server'
import langbase from '@/lib/langbase-client'

export async function POST(req: NextRequest) {
  const { message, pageContext, conversationId } = await req.json()

  const pipes: Record<string, string> = {
    documentation: 'documentation-advisor',
    faq: 'faq-advisor',
    pricing: 'pricing-advisor',
    features: 'features-advisor',
  }

  try {
    const response = await langbase.pipes.run({
      name: pipes[pageContext],
      messages: [{ role: 'user', content: message }],
      threadId: conversationId || `session_${Date.now()}`,
    })

    return NextResponse.json({
      response: response.completion,
      conversationId,
    })
  } catch (error) {
    console.error('Error:', error)
    return NextResponse.json({ error: 'Failed' }, { status: 500 })
  }
}
```

### 3️⃣ Create `app/components/ChatWidget.tsx` (40 lines)

```typescript
'use client'

import { useState } from 'react'

export default function ChatWidget({ context }: { context: string }) {
  const [input, setInput] = useState('')
  const [messages, setMessages] = useState<Array<{ role: string; content: string }>>([])
  const [loading, setLoading] = useState(false)

  const handleSend = async () => {
    if (!input.trim()) return
    setLoading(true)

    setMessages(prev => [...prev, { role: 'user', content: input }])

    try {
      const res = await fetch('/api/agent', {
        method: 'POST',
        body: JSON.stringify({ message: input, pageContext: context }),
        headers: { 'Content-Type': 'application/json' },
      })

      const data = await res.json()
      setMessages(prev => [...prev, { role: 'assistant', content: data.response }])
    } catch (error) {
      setMessages(prev => [...prev, { role: 'assistant', content: 'Error occurred' }])
    }

    setInput('')
    setLoading(false)
  }

  return (
    <div className="flex flex-col gap-4 p-4 border rounded-lg">
      <div className="h-64 overflow-y-auto space-y-2">
        {messages.map((msg, i) => (
          <div key={i} className={msg.role === 'user' ? 'text-right' : 'text-left'}>
            <span className={msg.role === 'user' ? 'bg-blue-500 text-white' : 'bg-gray-200'} 
                  className="px-3 py-1 rounded">
              {msg.content}
            </span>
          </div>
        ))}
      </div>
      <div className="flex gap-2">
        <input value={input} onChange={(e) => setInput(e.target.value)} 
               placeholder="Ask..." className="flex-1 px-3 py-2 border rounded" />
        <button onClick={handleSend} disabled={loading} className="px-4 py-2 bg-blue-500 text-white rounded">
          Send
        </button>
      </div>
    </div>
  )
}
```

### 4️⃣ Update `app/page.tsx`

```typescript
import ChatWidget from './components/ChatWidget'

export default function Home() {
  return (
    <main className="p-8">
      <h1 className="text-4xl font-bold mb-8">AI Advisor</h1>
      <div className="grid grid-cols-2 gap-6">
        <ChatWidget context="documentation" />
        <ChatWidget context="faq" />
        <ChatWidget context="pricing" />
        <ChatWidget context="features" />
      </div>
    </main>
  )
}
```

---

## 🔧 LANGBASE SETUP (In Langbase Dashboard)

### Create 4 Pipes in Langbase UI:

1. **Documentation Advisor**
   - Name: `documentation-advisor`
   - Model: GPT-4 Turbo
   - System Prompt:
     ```
     You are a technical documentation expert. 
     Provide accurate, detailed answers based on the knowledge base.
     Always cite which section you're referencing.
     ```
   - Knowledge Base: Connect to your docs KB
   - Temperature: 0.7

2. **FAQ Assistant**
   - Name: `faq-advisor`
   - System Prompt: `You are a helpful FAQ assistant. Answer clearly and concisely.`
   - Temperature: 0.6

3. **Pricing Advisor**
   - Name: `pricing-advisor`
   - System Prompt: `You are a pricing specialist. Help explain value and ROI.`
   - Temperature: 0.7

4. **Features Advisor**
   - Name: `features-advisor`
   - System Prompt: `You are a product features expert. Highlight benefits and use cases.`
   - Temperature: 0.7

---

## 📚 KNOWLEDGE BASE SETUP

### Upload your data to Langbase:

```json
// documentation.json
{
  "documents": [
    {
      "title": "Getting Started",
      "content": "How to set up and deploy agents..."
    },
    {
      "title": "Advanced Features",
      "content": "Multi-turn conversations, tool calling, streaming..."
    }
  ]
}
```

Do the same for FAQ, pricing, and features data.

---

## 🌐 DEPLOY TO VERCEL

```bash
# 1. Push to GitHub
git add .
git commit -m "Add Langbase agents"
git push origin main

# 2. In Vercel:
# - Import repo
# - Add env vars:
#   LANGBASE_API_KEY=...
#   LANGBASE_PROJECT_ID=...
# - Deploy

# That's it! 🎉
```

---

## ✅ TEST LOCALLY

```bash
# 1. Start dev server
npm run dev

# 2. Visit http://localhost:3000

# 3. Ask a question in any chat widget

# 4. Response should come from Langbase pipe
```

---

## 📊 WHAT YOU GET

| Metric | Before | After |
|--------|--------|-------|
| **Backend Code** | 600 lines | 50 lines |
| **Infrastructure** | 3 services | 1 service |
| **Deployment Time** | 30 mins | 5 mins |
| **Maintenance** | High | None |
| **Scaling** | Manual | Auto |
| **Cost** | $50-100/mo | $0-99/mo |

---

## 🐛 TROUBLESHOOTING

### Q: "Failed to run pipe"
**A:** Check Langbase API key in `.env.local`

### Q: "Unknown pipe"
**A:** Pipe name mismatch. Verify in Langbase dashboard

### Q: "No knowledge base found"
**A:** Upload KB first, then reference correct name in pipe config

### Q: "Timeout error"
**A:** Langbase free tier has rate limits. Use Pro for higher throughput

---

## 🎯 NEXT STEPS

1. ✅ Copy 3 files above (client, route, component)
2. ✅ Create 4 pipes in Langbase UI
3. ✅ Upload knowledge bases
4. ✅ Test locally
5. ✅ Deploy to Vercel
6. ✅ Delete old backend code
7. ✅ Celebrate! 🎉

---

## 📖 NEED MORE HELP?

- **Full Codebase**: See `02-COMPLETE-LANGBASE-CODEBASE.md`
- **Migration Guide**: See `03-MIGRATION-GUIDE.md`
- **Architecture Analysis**: See `01-LANGBASE-CONVERSION-ANALYSIS.md`
- **Langbase Docs**: https://langbase.com/docs

---

**Total setup time: 30 minutes** ⚡

Go build amazing things! 🚀

# Langbase Quickstart Guide

## Get Running in 30 Minutes

This is the fastest path from zero to deployed Langbase agents.

---

## Prerequisites

- [ ] Node.js 18+ installed
- [ ] GitHub account
- [ ] 30 minutes of time

---

## Step 1: Create Langbase Account (5 minutes)

```bash
# 1. Visit https://langbase.com
# 2. Sign up with GitHub
# 3. Create workspace: "nova-corrente"
# 4. Generate API key (Settings > API Keys)
# 5. Copy key: lb_sk_xxxxxxxxxx
```

**Save your API key!** You'll need it in Step 3.

---

## Step 2: Extract Knowledge Bases (2 minutes)

```bash
# Navigate to scripts
cd scripts/langbase

# Run extraction
npx tsx extract-knowledge.ts

# ✓ Output: data/langbase-kb/*.json (4 files created)
```

---

## Step 3: Configure Environment (2 minutes)

```bash
# Create .env.local in frontend/
cd ../../frontend

# Create file
cat > .env.local << EOF
LANGBASE_API_KEY=lb_sk_xxxxxxxxxx
LANGBASE_PROJECT_ID=your_project_id
NEXT_PUBLIC_LANGBASE_ENABLED=true
EOF
```

**Replace** `lb_sk_xxxxxxxxxx` with your actual API key from Step 1!

---

## Step 4: Create Pipes in Langbase (10 minutes)

### Via Langbase Dashboard

1. **Go to:** https://langbase.com/dashboard
2. **Click:** "Create Pipe"
3. **For EACH of these 4 pipes:**

#### Pipe 1: documentation-advisor
- **Name:** `documentation-advisor`
- **Model:** `gpt-4-turbo`
- **System Prompt:** Copy from `scripts/langbase/pipes/documentation-advisor.json`
- **Temperature:** `0.7`
- **Max Tokens:** `2000`
- **Memory:** `auto`
- **Click:** "Create"

#### Pipe 2: faq-advisor
- **Name:** `faq-advisor`
- **Model:** `gpt-4-turbo`
- **System Prompt:** Copy from `scripts/langbase/pipes/faq-advisor.json`
- **Temperature:** `0.6`
- **Max Tokens:** `1500`
- **Memory:** `auto`
- **Click:** "Create"

#### Pipe 3: pricing-advisor
- **Name:** `pricing-advisor`
- **Model:** `gpt-4-turbo`
- **System Prompt:** Copy from `scripts/langbase/pipes/pricing-advisor.json`
- **Temperature:** `0.7`
- **Max Tokens:** `1800`
- **Memory:** `auto`
- **Click:** "Create"

#### Pipe 4: features-advisor
- **Name:** `features-advisor`
- **Model:** `gpt-4-turbo`
- **System Prompt:** Copy from `scripts/langbase/pipes/features-advisor.json`
- **Temperature:** `0.7`
- **Max Tokens:** `1800`
- **Memory:** `auto`
- **Click:** "Create"

---

## Step 5: Upload Knowledge Bases (8 minutes)

### Via Langbase Dashboard

For EACH knowledge base (documentation, faq, pricing, features):

1. **Navigate to:** "Knowledge Bases" in sidebar
2. **Click:** "Create Knowledge Base"
3. **Name:** `documentation-kb` (or faq-kb, pricing-kb, features-kb)
4. **Upload:** Click "Upload Documents"
5. **Select file:** `data/langbase-kb/documentation.json` (or respective file)
6. **Settings:**
   - Chunk Size: `1000`
   - Chunk Overlap: `200`
   - Embedding Model: `text-embedding-3-small`
7. **Click:** "Create"
8. **Wait:** 1-2 minutes for indexing

---

## Step 6: Link Pipes to Knowledge Bases (3 minutes)

For EACH pipe:

1. **Navigate to:** "Pipes" in Langbase Dashboard
2. **Click on:** pipe name (e.g., `documentation-advisor`)
3. **Scroll to:** "Knowledge Base" section
4. **Select:** `documentation-kb` from dropdown
5. **Click:** "Save Changes"

**Repeat for all 4 pipes:**
- `documentation-advisor` → `documentation-kb`
- `faq-advisor` → `faq-kb`
- `pricing-advisor` → `pricing-kb`
- `features-advisor` → `features-kb`

---

## Step 7: Test Locally (5 minutes)

```bash
# Start dev server
cd frontend
npm run dev

# Visit in browser
# http://localhost:3003/ai-assistant

# Test each agent context:
# - Documentation
# - FAQ
# - Pricing
# - Features
```

**Expected:** All 4 agents respond with relevant answers!

---

## Step 8: Deploy to Vercel (5 minutes)

### 8.1 Set Environment Variables in Vercel

1. **Go to:** Vercel Dashboard
2. **Select:** Your project
3. **Navigate to:** Settings > Environment Variables
4. **Add:**
   ```
   LANGBASE_API_KEY=lb_sk_xxxxxxxxxx
   LANGBASE_PROJECT_ID=your_project_id
   NEXT_PUBLIC_LANGBASE_ENABLED=true
   ```

### 8.2 Deploy

```bash
# Commit everything
git add .
git commit -m "feat: implement Langbase serverless agents"
git push origin main

# Vercel auto-deploys!
# Wait 2-3 minutes for deployment
```

### 8.3 Verify Production

```bash
# Test production API
curl -X POST https://your-app.vercel.app/api/langbase-agent \
  -H "Content-Type: application/json" \
  -d '{"message":"Hello","pageContext":"documentation"}'

# Expected: JSON response with agent answer
```

---

## ✅ Done!

You now have:
- ✅ 4 production-grade AI agents
- ✅ Universal AI assistant interface
- ✅ Auto conversation memory
- ✅ Source citations
- ✅ Monitoring enabled
- ✅ Deployed to production

**Total time:** 30 minutes  
**Code written:** Already done for you!  
**Infrastructure to manage:** None

---

## What to Do Next

### Immediate (Today)
1. Test all 4 agent contexts
2. Share demo link with team
3. Gather initial feedback

### This Week
1. Fine-tune system prompts based on usage
2. Add more content to knowledge bases
3. Monitor usage in Langbase Dashboard
4. Plan additional integrations

### This Month
1. Integrate into existing pages (see INTEGRATION_EXAMPLES.md)
2. Add advanced features (streaming, tools)
3. Scale knowledge bases
4. Team training session

---

## Troubleshooting

### "Langbase SDK not initialized"

**Fix:**
```bash
# Check environment variables
cat frontend/.env.local

# Should have:
# LANGBASE_API_KEY=lb_sk_...
```

### "Pipe not found"

**Fix:**
1. Check pipe names in Langbase Dashboard
2. Verify they match exactly:
   - `documentation-advisor`
   - `faq-advisor`
   - `pricing-advisor`
   - `features-advisor`

### "No sources in response"

**Fix:**
1. Verify pipe is linked to knowledge base
2. Check knowledge base has been indexed
3. Wait 1-2 minutes for indexing to complete

---

## Support

**Documentation:**
- This directory: `docs/langbase-migration/`
- Langbase Docs: https://langbase.com/docs

**Help:**
- Langbase Support: support@langbase.com
- Community: https://langbase.com/community

---

## Success Checklist

After completing this guide:

- [ ] Langbase account created ✓
- [ ] 4 pipes created ✓
- [ ] 4 knowledge bases uploaded ✓
- [ ] Local testing successful ✓
- [ ] Deployed to production ✓
- [ ] All 4 agent contexts working ✓

**If all checked:** 🎉 **You're production-ready!**

---

*Total time: 30 minutes*  
*Difficulty: Easy*  
*Status: Complete! 🚀*




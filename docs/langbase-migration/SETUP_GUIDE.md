# Langbase Account Setup Guide

## Quick Start

This guide will help you set up your Langbase account and get your API keys in under 10 minutes.

---

## Step 1: Create Langbase Account

### 1.1 Sign Up

1. **Visit:** https://langbase.com
2. **Click:** "Sign Up" or "Get Started"
3. **Choose:** GitHub SSO (recommended) or Email

**With GitHub:**
- Click "Continue with GitHub"
- Authorize Langbase application
- ✅ Account created!

**With Email:**
- Enter email and password
- Verify email address
- ✅ Account created!

### 1.2 Create Workspace

1. **After signup**, you'll be prompted to create a workspace
2. **Workspace Name:** `nova-corrente-agents` (or your company name)
3. **Workspace Type:** Select "Development" or "Production"
4. **Click:** "Create Workspace"

---

## Step 2: Generate API Keys

### 2.1 Navigate to API Keys

1. Click on your profile (top right)
2. Select "Settings"
3. Navigate to "API Keys"

### 2.2 Generate Keys

**Personal API Key (for CLI/local development):**
1. Click "Generate New Key"
2. Name: `Personal - Development`
3. Scope: `Full Access`
4. Click "Generate"
5. **Copy and save:** `lb_sk_personal_xxxxxxxxxxxxxxxxxxxx`

**Project API Key (for production):**
1. Click "Generate New Key"  
2. Name: `Production - Nova Corrente`
3. Scope: `Full Access`
4. Click "Generate"
5. **Copy and save:** `lb_sk_prod_xxxxxxxxxxxxxxxxxxxx`

**⚠️ IMPORTANT:** Copy these keys immediately! You won't be able to see them again.

### 2.3 Save Keys Securely

**Option A: Environment Variables (Recommended)**
```bash
# Add to frontend/.env.local
LANGBASE_API_KEY=lb_sk_prod_xxxxxxxxxxxxxxxxxxxx
LANGBASE_PROJECT_ID=your_project_id_here
```

**Option B: Password Manager**
- Save in 1Password, LastPass, or similar
- Label clearly: "Langbase Production API Key"

**Option C: Encrypted File**
```bash
# Create encrypted file
echo "LANGBASE_API_KEY=lb_sk_prod_xxx" > .env.production
chmod 600 .env.production
```

---

## Step 3: Configure Project

### 3.1 Get Project ID

1. In Langbase Dashboard, navigate to "Projects"
2. You should see your default project
3. **Copy the Project ID** (format: `proj_xxxxxxxxxxxx`)

### 3.2 Update Environment Variables

```bash
# frontend/.env.local
LANGBASE_API_KEY=lb_sk_prod_xxxxxxxxxxxxxxxxxxxx
LANGBASE_PROJECT_ID=proj_xxxxxxxxxxxx  # ← Add this
NEXT_PUBLIC_LANGBASE_ENABLED=true
```

---

## Step 4: Create Pipes

### 4.1 Via Langbase Dashboard (Recommended for First Time)

1. Navigate to "Pipes" in sidebar
2. Click "Create New Pipe"

**For each pipe (documentation, faq, pricing, features):**

1. **Basic Settings:**
   - Name: `documentation-advisor` (or faq/pricing/features)
   - Description: Brief description
   - Model: `gpt-4-turbo`

2. **System Prompt:**
   - Copy from: `scripts/langbase/pipes/[name].json`
   - Paste entire system prompt

3. **Configuration:**
   - Temperature: `0.7` (0.6 for FAQ)
   - Max Tokens: `2000` (1500 for FAQ, 1800 for pricing/features)
   - Memory: `auto`

4. **Retrieval:**
   - Top K: `5` (3 for FAQ, 4 for pricing/features)
   - Similarity Threshold: `0.75` (0.70 for FAQ)

5. Click "Create Pipe"

6. **Repeat for all 4 pipes**

### 4.2 Via Langbase CLI (Advanced)

```bash
# Install Langbase CLI
npm install -g @langbase/cli

# Login
langbase login

# Create pipes from config files
cd scripts/langbase/pipes
langbase pipes create --config documentation-advisor.json
langbase pipes create --config faq-advisor.json
langbase pipes create --config pricing-advisor.json
langbase pipes create --config features-advisor.json
```

---

## Step 5: Create Knowledge Bases

### 5.1 Prepare Knowledge Base Files

```bash
# Run extraction script
cd scripts/langbase
npx tsx extract-knowledge.ts

# Output: data/langbase-kb/
#   ✓ documentation.json
#   ✓ faq.json
#   ✓ pricing.json
#   ✓ features.json
```

### 5.2 Upload via Dashboard

**For each knowledge base:**

1. Navigate to "Knowledge Bases" in sidebar
2. Click "Create Knowledge Base"
3. **Name:** `documentation-kb` (or faq-kb/pricing-kb/features-kb)
4. **Upload:** Click "Upload Documents"
5. **Select:** `data/langbase-kb/documentation.json`
6. **Settings:**
   - Chunk Size: `1000`
   - Chunk Overlap: `200`
   - Embedding Model: `text-embedding-3-small`
7. Click "Create"

8. **Wait for indexing** (usually 1-2 minutes)

9. **Repeat for all 4 knowledge bases**

### 5.3 Upload via Script (Advanced)

```bash
# Set API key
export LANGBASE_API_KEY=lb_sk_prod_xxxxxxxxxxxx

# Run upload script
cd scripts/langbase
npx tsx upload-knowledge.ts

# Expected output:
# ✓ Uploaded documentation-kb
# ✓ Uploaded faq-kb
# ✓ Uploaded pricing-kb
# ✓ Uploaded features-kb
```

---

## Step 6: Link Pipes to Knowledge Bases

### 6.1 Edit Each Pipe

1. Navigate to "Pipes" in Langbase Dashboard
2. Click on pipe name (e.g., `documentation-advisor`)
3. **Scroll to "Knowledge Base" section**
4. **Select:** `documentation-kb` from dropdown
5. Click "Save Changes"

**Repeat for:**
- `faq-advisor` → `faq-kb`
- `pricing-advisor` → `pricing-kb`
- `features-advisor` → `features-kb`

---

## Step 7: Test Your Setup

### 7.1 Test in Langbase Playground

1. Navigate to "Pipes"
2. Click on `documentation-advisor`
3. Click "Playground" tab
4. **Test message:** "How do I get started?"
5. **Expected:** Detailed response with sources cited

### 7.2 Test via API

```bash
curl -X POST https://api.langbase.com/v1/pipes/run \
  -H "Authorization: Bearer lb_sk_prod_xxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "documentation-advisor",
    "messages": [
      {"role": "user", "content": "How do I get started?"}
    ],
    "threadId": "test-thread-123"
  }'

# Expected: JSON response with completion
```

### 7.3 Test Local Development

```bash
cd frontend

# Start dev server
npm run dev

# Visit: http://localhost:3003/ai-assistant

# Test each context
```

---

## Step 8: Production Checklist

Before going live, verify:

- [ ] Production API key generated
- [ ] All 4 pipes created and configured
- [ ] All 4 knowledge bases uploaded and indexed
- [ ] Pipes linked to correct knowledge bases
- [ ] Tested in Langbase Playground
- [ ] Environment variables set in Vercel
- [ ] Local development working
- [ ] Production deployment successful

---

## Troubleshooting

### Issue: "Invalid API Key"

**Solution:**
- Verify key starts with `lb_sk_`
- Check key hasn't expired
- Regenerate if necessary

### Issue: "Pipe not found"

**Solution:**
- Verify pipe name matches exactly (case-sensitive)
- Check pipe is in correct workspace
- Confirm pipe creation completed

### Issue: "Knowledge base not indexed"

**Solution:**
- Wait 1-2 minutes for indexing
- Check knowledge base status in dashboard
- Verify JSON file format is correct
- Try re-uploading if stuck

### Issue: "No sources in response"

**Solution:**
- Verify pipe is linked to knowledge base
- Check retrieval settings (topK, threshold)
- Ensure knowledge base has content
- Try lowering similarity threshold

---

## API Key Management Best Practices

### Security

1. **Never commit API keys to git**
   ```bash
   # Add to .gitignore
   .env.local
   .env.production
   ```

2. **Use environment variables**
   - Development: `.env.local`
   - Production: Vercel dashboard

3. **Rotate keys regularly**
   - Every 90 days minimum
   - Immediately if compromised

4. **Use different keys per environment**
   - Development: Personal API key
   - Production: Project API key

### Organization

**Recommended naming convention:**
- `Personal - Development - [Your Name]`
- `Production - Nova Corrente - [Environment]`
- `Staging - Nova Corrente - Testing`

---

## Pricing & Usage

### Free Tier

- **10,000 requests/month**
- Community support
- Basic features
- Perfect for development

### Pro Tier ($99/month)

- **100,000+ requests/month**
- Priority support
- Advanced features
- Team collaboration

### Enterprise (Custom)

- Unlimited requests
- Dedicated support
- Custom SLA
- On-premise options

**Monitor usage:** Langbase Dashboard > Usage

---

## Next Steps

✅ **Setup Complete!**

Now you can:
1. Continue with Migration Guide
2. Deploy to Vercel
3. Integrate into existing pages
4. Monitor usage and performance

---

## Support

**Langbase Documentation:**
- Docs: https://langbase.com/docs
- API Reference: https://langbase.com/docs/api
- Community: https://langbase.com/community

**Need Help?**
- Email: support@langbase.com
- Discord: https://langbase.com/discord
- GitHub: https://github.com/LangbaseInc

---

*Last Updated: December 2025*
*Version: 1.0.0*




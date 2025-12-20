# Production Deployment Guide

## Overview

This guide provides step-by-step instructions for deploying your Langbase-powered application to production on Vercel.

**Deployment Time:** 15-30 minutes  
**Downtime:** Zero (blue-green deployment)  
**Rollback Time:** < 5 minutes

---

## Prerequisites

- [ ] Langbase account with API keys
- [ ] Vercel account
- [ ] GitHub repository
- [ ] All code committed and pushed
- [ ] Local testing completed

---

## Step 1: Prepare for Deployment

### 1.1 Verify Local Build

```bash
cd frontend

# Test build locally
npm run build

# Expected: No errors, successful build
```

### 1.2 Verify Environment Variables

Ensure `.env.local` has all required variables:

```bash
# Required
LANGBASE_API_KEY=lb_sk_prod_xxxxxxxxxxxxx
LANGBASE_PROJECT_ID=your_project_id_here

# Optional
NEXT_PUBLIC_LANGBASE_ENABLED=true
```

### 1.3 Commit All Changes

```bash
# Check status
git status

# Add all changes
git add .

# Commit
git commit -m "feat: production-ready Langbase agents"

# Push
git push origin main
```

---

## Step 2: Configure Vercel

### 2.1 Connect Repository

1. Go to https://vercel.com/dashboard
2. Click "Add New Project"
3. Import your GitHub repository
4. Select the repository with your frontend code

### 2.2 Configure Build Settings

**Framework Preset:** Next.js

**Build Settings:**
- Build Command: `npm run build`
- Output Directory: `.next`
- Install Command: `npm install`

**Root Directory:** `frontend` (if your frontend is in a subdirectory)

### 2.3 Set Environment Variables

Navigate to: Project Settings > Environment Variables

Add the following:

| Key | Value | Environment |
|-----|-------|-------------|
| `LANGBASE_API_KEY` | `lb_sk_prod_xxxxx` | Production, Preview |
| `LANGBASE_PROJECT_ID` | `your_project_id` | Production, Preview |
| `NEXT_PUBLIC_LANGBASE_ENABLED` | `true` | Production, Preview |

**Security Note:** Keep API keys secure! Use Vercel's encrypted storage.

---

## Step 3: Deploy

### 3.1 Initial Deployment

Click "Deploy" in Vercel dashboard.

**Wait for:**
- ✓ Building
- ✓ Deployment
- ✓ Assigning domain

**Expected Time:** 2-5 minutes

### 3.2 Verify Deployment

Once deployed, you'll get a URL: `https://your-project.vercel.app`

**Test the deployment:**

```bash
# Test API endpoint
curl -X POST https://your-project.vercel.app/api/langbase-agent \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Hello, how do I get started?",
    "pageContext": "documentation"
  }'

# Expected: JSON response with agent answer
```

### 3.3 Test UI

Visit: `https://your-project.vercel.app/ai-assistant`

Test all 4 agent contexts:
- [ ] Documentation
- [ ] FAQ  
- [ ] Pricing
- [ ] Features

---

## Step 4: Custom Domain (Optional)

### 4.1 Add Custom Domain

1. Go to Project Settings > Domains
2. Add your domain: `app.yourdomain.com`
3. Configure DNS:
   - Type: CNAME
   - Name: app
   - Value: cname.vercel-dns.com

### 4.2 Enable HTTPS

Vercel automatically provisions SSL certificates via Let's Encrypt.

**Wait for:**
- ✓ DNS propagation (5-10 minutes)
- ✓ SSL certificate issued
- ✓ HTTPS enabled

### 4.3 Verify Custom Domain

```bash
curl https://app.yourdomain.com/api/langbase-agent \
  -X POST \
  -H "Content-Type: application/json" \
  -d '{"message":"Test","pageContext":"documentation"}'
```

---

## Step 5: Monitor Deployment

### 5.1 Vercel Analytics

Enable Vercel Analytics:
1. Go to Project Settings > Analytics
2. Enable "Vercel Analytics"
3. View real-time metrics

**Metrics to watch:**
- Response times
- Error rates
- Geographic distribution
- Device types

### 5.2 Langbase Dashboard

Monitor Langbase usage:
1. Visit https://langbase.com/dashboard
2. View:
   - API calls per hour
   - Token usage
   - Error rates
   - Response times

### 5.3 Set Up Alerts

**Vercel Alerts:**
- Navigate to: Project Settings > Notifications
- Enable alerts for:
  - Deployment failures
  - Build errors
  - Performance issues

**Langbase Alerts:**
- Navigate to: Langbase Dashboard > Settings > Alerts
- Configure:
  - Rate limit warnings
  - Error rate thresholds
  - Usage limits

---

## Step 6: Performance Optimization

### 6.1 Enable Edge Caching

Add caching headers to API routes:

```typescript
// In route.ts
return NextResponse.json(result, {
  status: 200,
  headers: {
    'Cache-Control': 'public, s-maxage=60, stale-while-revalidate=300',
  },
})
```

### 6.2 Enable Compression

Vercel automatically enables:
- Gzip compression
- Brotli compression
- Image optimization

No configuration needed!

### 6.3 Set Up CDN

Vercel's global edge network is automatically enabled.

**Edge Locations:**
- North America: 🇺🇸 🇨🇦 🇲🇽
- Europe: 🇬🇧 🇩🇪 🇫🇷 🇳🇱
- Asia: 🇯🇵 🇸🇬 🇮🇳 🇰🇷
- South America: 🇧🇷
- Australia: 🇦🇺

---

## Step 7: Security Hardening

### 7.1 Environment Variables

**Best Practices:**
- ✓ Use production API keys only in production
- ✓ Rotate keys every 90 days
- ✓ Never commit keys to git
- ✓ Use Vercel's encrypted storage

### 7.2 API Rate Limiting

Implement rate limiting in API routes:

```typescript
// Simple rate limiting example
const rateLimit = new Map()

export async function POST(req: NextRequest) {
  const ip = req.ip || 'unknown'
  const now = Date.now()
  
  // Allow 100 requests per minute per IP
  const requests = rateLimit.get(ip) || []
  const recentRequests = requests.filter(t => now - t < 60000)
  
  if (recentRequests.length >= 100) {
    return NextResponse.json(
      { error: 'Rate limit exceeded' },
      { status: 429 }
    )
  }
  
  rateLimit.set(ip, [...recentRequests, now])
  
  // Continue with request...
}
```

### 7.3 CORS Configuration

Configure CORS in API routes:

```typescript
export async function OPTIONS(req: NextRequest) {
  return new NextResponse(null, {
    status: 200,
    headers: {
      'Access-Control-Allow-Origin': 'https://your-domain.com',
      'Access-Control-Allow-Methods': 'GET, POST, DELETE, OPTIONS',
      'Access-Control-Allow-Headers': 'Content-Type, Authorization',
    },
  })
}
```

---

## Step 8: Rollback Plan

### 8.1 Instant Rollback

If issues arise after deployment:

**Via Vercel Dashboard:**
1. Go to Deployments
2. Find previous working deployment
3. Click "Promote to Production"
4. **Done in < 30 seconds**

**Via CLI:**
```bash
# Install Vercel CLI
npm install -g vercel

# Rollback to previous deployment
vercel rollback
```

### 8.2 Emergency Rollback

If critical issues:

```bash
# Revert git commit
git revert HEAD

# Push
git push origin main

# Vercel auto-deploys reverted version
```

---

## Step 9: Post-Deployment Checklist

### Day 1
- [ ] Monitor error rates (target: < 1%)
- [ ] Check response times (target: < 2s)
- [ ] Verify all agent contexts working
- [ ] Test from different locations
- [ ] Check mobile/desktop experience

### Week 1
- [ ] Review Langbase usage metrics
- [ ] Analyze user feedback
- [ ] Fine-tune system prompts
- [ ] Optimize retrieval settings
- [ ] Check costs vs budget

### Month 1
- [ ] Performance review
- [ ] Cost analysis
- [ ] Scale if needed
- [ ] Plan improvements
- [ ] Team training

---

## Troubleshooting

### Issue: Build Fails

**Solution:**
```bash
# Test build locally first
cd frontend
npm run build

# Fix any TypeScript errors
npm run type-check

# Fix any linting errors
npm run lint:fix
```

### Issue: Environment Variables Not Working

**Solution:**
1. Verify in Vercel dashboard: Settings > Environment Variables
2. Ensure they're set for correct environments (Production, Preview)
3. Redeploy after adding variables

### Issue: API Returns 500 Error

**Solution:**
1. Check Vercel Function Logs: Dashboard > Logs
2. Check Langbase Dashboard for API errors
3. Verify API keys are correct
4. Test locally with same environment variables

### Issue: Slow Response Times

**Solution:**
1. Check Langbase Dashboard for pipe performance
2. Optimize retrieval settings (topK, threshold)
3. Enable Vercel Analytics to identify bottlenecks
4. Consider Langbase Pro for higher performance

---

## Monitoring Commands

### Check Deployment Status

```bash
# Via Vercel CLI
vercel list

# Get deployment info
vercel inspect [deployment-url]
```

### View Logs

```bash
# Real-time logs
vercel logs --follow

# Recent logs
vercel logs
```

### Performance Testing

```bash
# Load test (using Apache Bench)
ab -n 100 -c 10 https://your-app.vercel.app/api/langbase-agent \
  -p test-data.json \
  -T application/json
```

---

## Success Metrics

**After Deployment:**
- ✅ Zero downtime
- ✅ Response time < 2s (95th percentile)
- ✅ Error rate < 1%
- ✅ 100% agent availability
- ✅ SSL/HTTPS enabled
- ✅ Global CDN active
- ✅ Monitoring enabled

---

## Support

**Vercel Support:**
- Dashboard: https://vercel.com/support
- Docs: https://vercel.com/docs
- Community: https://vercel.com/community

**Langbase Support:**
- Dashboard: https://langbase.com/dashboard
- Docs: https://langbase.com/docs
- Support: support@langbase.com

---

*Last Updated: December 2025*
*Version: 1.0.0*




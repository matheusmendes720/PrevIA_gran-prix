/**
 * Knowledge Base Extraction Script
 * Extracts data from current system (Prisma/Supabase or hardcoded data)
 * and prepares it for Langbase upload
 */

import fs from 'fs'
import path from 'path'

// ============================================================================
// Types
// ============================================================================

interface KnowledgeDocument {
  title: string
  content: string
  metadata: {
    pageSlug: string
    sectionId?: string
    createdAt: string
    source: string
  }
}

interface KnowledgeBase {
  name: string
  documents: KnowledgeDocument[]
}

// ============================================================================
// Extract from Prisma/Supabase (if available)
// ============================================================================

async function extractFromPrisma(pageSlug: string): Promise<KnowledgeDocument[]> {
  // NOTE: This requires Prisma client to be set up
  // For now, we'll skip if not available and use hardcoded data
  try {
    const { prisma } = await import('../../ai_agent/lib-prisma')
    
    const page = await prisma.page.findUnique({
      where: { slug: pageSlug },
      include: {
        sections: true,
        contextDocs: true,
      },
    })

    if (!page) {
      console.log(`⚠️  Page not found in Prisma: ${pageSlug}`)
      return []
    }

    const documents: KnowledgeDocument[] = []

    // Add page content
    documents.push({
      title: page.title,
      content: page.content,
      metadata: {
        pageSlug: page.slug,
        createdAt: page.createdAt.toISOString(),
        source: 'prisma',
      },
    })

    // Add sections
    for (const section of page.sections) {
      documents.push({
        title: `${page.title} - ${section.title}`,
        content: section.content,
        metadata: {
          pageSlug: page.slug,
          sectionId: section.id,
          createdAt: section.createdAt.toISOString(),
          source: 'prisma',
        },
      })
    }

    // Add context documents
    for (const doc of page.contextDocs) {
      documents.push({
        title: `Context: ${page.slug}`,
        content: doc.text,
        metadata: {
          pageSlug: page.slug,
          sectionId: doc.sectionId || undefined,
          createdAt: doc.createdAt.toISOString(),
          source: 'prisma',
        },
      })
    }

    return documents
  } catch (error) {
    console.log(`ℹ️  Prisma not available for ${pageSlug}, using hardcoded data`)
    return []
  }
}

// ============================================================================
// Hardcoded Knowledge Base Data (Fallback)
// ============================================================================

function getHardcodedKnowledgeBase(pageSlug: string): KnowledgeDocument[] {
  const knowledgeBases: Record<string, KnowledgeDocument[]> = {
    documentation: [
      {
        title: 'Getting Started Guide',
        content: `Welcome to our platform! This guide will help you get started quickly.

## Installation
1. Sign up for an account at https://platform.example.com
2. Generate your API keys from the dashboard
3. Install our SDK: npm install @platform/sdk

## Quick Start
\`\`\`typescript
import { Platform } from '@platform/sdk'

const client = new Platform({
  apiKey: process.env.PLATFORM_API_KEY
})

const result = await client.getData()
console.log(result)
\`\`\`

## Best Practices
- Always use environment variables for API keys
- Implement error handling for all API calls
- Cache responses when appropriate
- Follow rate limiting guidelines`,
        metadata: {
          pageSlug: 'documentation',
          createdAt: new Date().toISOString(),
          source: 'hardcoded',
        },
      },
      {
        title: 'API Reference',
        content: `Complete API reference for all available endpoints.

## Core Endpoints

### GET /api/data
Retrieve data from the platform.

**Parameters:**
- \`limit\` (optional): Number of items to return (default: 10)
- \`offset\` (optional): Pagination offset (default: 0)

**Response:**
\`\`\`json
{
  "data": [...],
  "total": 100,
  "hasMore": true
}
\`\`\`

### POST /api/data
Create new data entry.

**Body:**
\`\`\`json
{
  "title": "string",
  "content": "string",
  "tags": ["string"]
}
\`\`\`

## Authentication
All endpoints require authentication via API key in header:
\`Authorization: Bearer YOUR_API_KEY\``,
        metadata: {
          pageSlug: 'documentation',
          createdAt: new Date().toISOString(),
          source: 'hardcoded',
        },
      },
    ],
    
    faq: [
      {
        title: 'Common Questions',
        content: `Frequently asked questions about our platform.

## General Questions

**Q: How do I get started?**
A: Sign up for a free account, generate API keys, and follow our getting started guide in the documentation.

**Q: What programming languages do you support?**
A: We provide official SDKs for TypeScript/JavaScript, Python, Go, and Ruby. We also have a REST API that works with any language.

**Q: Is there a free tier?**
A: Yes! Our free tier includes 10,000 API calls per month, perfect for development and small projects.

**Q: How do I upgrade my plan?**
A: Visit your account dashboard and click on "Upgrade Plan" to see available options and pricing.

**Q: What kind of support do you offer?**
A: Free tier includes community support. Paid plans include email support and priority assistance. Enterprise plans include dedicated support and SLA guarantees.`,
        metadata: {
          pageSlug: 'faq',
          createdAt: new Date().toISOString(),
          source: 'hardcoded',
        },
      },
      {
        title: 'Technical FAQ',
        content: `Technical questions and troubleshooting.

**Q: How do I handle rate limits?**
A: Implement exponential backoff and respect the rate limit headers in API responses. Free tier: 100 req/min, Pro: 1000 req/min.

**Q: Can I use webhooks?**
A: Yes, webhooks are available on Pro and Enterprise plans. Configure them in your dashboard settings.

**Q: What's your uptime SLA?**
A: Free tier: best effort. Pro: 99.5%. Enterprise: 99.9% with custom SLA options.

**Q: How do I report a bug?**
A: Use our GitHub issues page or contact support@platform.example.com with detailed reproduction steps.`,
        metadata: {
          pageSlug: 'faq',
          createdAt: new Date().toISOString(),
          source: 'hardcoded',
        },
      },
    ],
    
    pricing: [
      {
        title: 'Pricing Plans',
        content: `Our flexible pricing plans to fit your needs.

## Free Tier
Perfect for developers and small projects
- **$0/month**
- 10,000 API calls/month
- Community support
- Basic features
- Rate limit: 100 req/min

## Pro Plan
For growing businesses and applications
- **$99/month**
- 100,000 API calls/month
- Email support with 24h response
- All features
- Rate limit: 1,000 req/min
- Custom webhooks
- Advanced analytics

## Enterprise Plan
For large-scale applications
- **Custom pricing**
- Unlimited API calls
- Dedicated support + SLA
- All features + custom integrations
- Custom rate limits
- On-premise deployment options
- White-label options
- SSO/SAML

## ROI Analysis
Pro plan customers typically see:
- 60% reduction in development time
- 90% less infrastructure management
- 3x faster time to market
- $50K+ annual cost savings vs building in-house`,
        metadata: {
          pageSlug: 'pricing',
          createdAt: new Date().toISOString(),
          source: 'hardcoded',
        },
      },
    ],
    
    features: [
      {
        title: 'Core Features',
        content: `Comprehensive feature overview.

## AI-Powered Features
- **Smart Recommendations**: ML-driven suggestions based on usage patterns
- **Natural Language Processing**: Understand and process human language
- **Semantic Search**: Find relevant content using meaning, not just keywords
- **Auto-completion**: Intelligent suggestions as you type

## Developer Experience
- **Multiple SDKs**: TypeScript, Python, Go, Ruby
- **GraphQL & REST**: Choose your preferred API style
- **Real-time Updates**: WebSocket support for live data
- **Comprehensive Docs**: Full API reference with examples

## Enterprise Features
- **SSO Integration**: SAML, OAuth, LDAP support
- **Role-Based Access**: Granular permissions control
- **Audit Logs**: Complete activity tracking
- **Custom Deployment**: On-premise or private cloud options
- **SLA Guarantees**: 99.9% uptime commitment
- **Dedicated Support**: 24/7 priority assistance

## Security
- SOC 2 Type II certified
- GDPR compliant
- End-to-end encryption
- Regular security audits
- DDoS protection`,
        metadata: {
          pageSlug: 'features',
          createdAt: new Date().toISOString(),
          source: 'hardcoded',
        },
      },
    ],
  }

  return knowledgeBases[pageSlug] || []
}

// ============================================================================
// Main Extraction Function
// ============================================================================

async function extractKnowledgeBase(pageSlug: string): Promise<KnowledgeDocument[]> {
  console.log(`📥 Extracting knowledge base: ${pageSlug}`)

  // Try Prisma first, fallback to hardcoded
  let documents = await extractFromPrisma(pageSlug)
  
  if (documents.length === 0) {
    documents = getHardcodedKnowledgeBase(pageSlug)
  }

  console.log(`✓ Extracted ${documents.length} documents for ${pageSlug}`)
  return documents
}

// ============================================================================
// Export All Knowledge Bases
// ============================================================================

async function exportAllKnowledgeBases() {
  const pageSlugs = ['documentation', 'faq', 'pricing', 'features']
  const outputDir = path.join(process.cwd(), 'data', 'langbase-kb')

  // Create output directory
  if (!fs.existsSync(outputDir)) {
    fs.mkdirSync(outputDir, { recursive: true })
  }

  console.log('🚀 Starting knowledge base extraction...\n')

  for (const slug of pageSlugs) {
    const docs = await extractKnowledgeBase(slug)
    
    const knowledgeBase: KnowledgeBase = {
      name: `${slug}-kb`,
      documents: docs,
    }

    const outputPath = path.join(outputDir, `${slug}.json`)
    fs.writeFileSync(outputPath, JSON.stringify(knowledgeBase, null, 2))
    
    console.log(`✓ Exported to: ${outputPath}`)
  }

  console.log('\n✅ All knowledge bases exported successfully!')
  console.log(`📁 Output directory: ${outputDir}`)
}

// ============================================================================
// Execute
// ============================================================================

exportAllKnowledgeBases()
  .then(() => {
    console.log('\n🎉 Extraction complete!')
    process.exit(0)
  })
  .catch((error) => {
    console.error('\n❌ Extraction failed:', error)
    process.exit(1)
  })




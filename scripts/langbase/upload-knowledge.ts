/**
 * Knowledge Base Upload Script
 * Uploads extracted knowledge bases to Langbase
 */

import fs from 'fs'
import path from 'path'
import { Langbase } from '../../frontend/src/lib/langbase/client'

// ============================================================================
// Configuration
// ============================================================================

const KNOWLEDGE_BASES = [
  { name: 'documentation-kb', file: 'documentation.json' },
  { name: 'faq-kb', file: 'faq.json' },
  { name: 'pricing-kb', file: 'pricing.json' },
  { name: 'features-kb', file: 'features.json' },
]

// ============================================================================
// Upload Function
// ============================================================================

async function uploadKnowledgeBase(name: string, filePath: string) {
  console.log(`\n📤 Uploading knowledge base: ${name}`)
  
  if (!fs.existsSync(filePath)) {
    throw new Error(`File not found: ${filePath}`)
  }

  const data = JSON.parse(fs.readFileSync(filePath, 'utf-8'))
  
  console.log(`   Documents: ${data.documents?.length || 0}`)
  
  try {
    // Initialize Langbase client
    const langbase = new Langbase({
      apiKey: process.env.LANGBASE_API_KEY!,
    })

    // Create or update knowledge base
    const kb = await langbase.knowledgeBases.createOrUpdate({
      name,
      documents: data.documents,
      settings: {
        chunkSize: 1000,
        chunkOverlap: 200,
        embeddingModel: 'text-embedding-3-small',
      },
    })
    
    console.log(`✓ Uploaded successfully`)
    console.log(`   KB ID: ${kb?.id || 'N/A'}`)
    
    return kb
  } catch (error: any) {
    console.error(`❌ Upload failed: ${error.message}`)
    
    if (error.message.includes('SDK not yet initialized')) {
      console.log(`\n⚠️  NOTE: Langbase SDK not installed yet.`)
      console.log(`   This script will work once you:`)
      console.log(`   1. Create your Langbase account at https://langbase.com`)
      console.log(`   2. Install the Langbase SDK`)
      console.log(`   3. Set LANGBASE_API_KEY in your environment`)
      console.log(`\n   For now, the knowledge base JSON files are ready in data/langbase-kb/`)
    }
    
    throw error
  }
}

// ============================================================================
// Upload All
// ============================================================================

async function uploadAllKnowledgeBases() {
  const dataDir = path.join(process.cwd(), 'data', 'langbase-kb')

  console.log('🚀 Starting knowledge base upload to Langbase...')
  console.log(`📁 Reading from: ${dataDir}\n`)

  // Check for API key
  if (!process.env.LANGBASE_API_KEY) {
    console.error('❌ LANGBASE_API_KEY not found in environment')
    console.log('\nPlease set your Langbase API key:')
    console.log('   export LANGBASE_API_KEY=lb_sk_your_key_here\n')
    process.exit(1)
  }

  let successCount = 0
  let failCount = 0

  for (const kb of KNOWLEDGE_BASES) {
    const filePath = path.join(dataDir, kb.file)
    
    try {
      await uploadKnowledgeBase(kb.name, filePath)
      successCount++
    } catch (error) {
      failCount++
    }
  }

  console.log('\n' + '='.repeat(60))
  console.log(`\n📊 Upload Summary:`)
  console.log(`   ✓ Successful: ${successCount}`)
  console.log(`   ✗ Failed: ${failCount}`)
  console.log(`   📦 Total: ${KNOWLEDGE_BASES.length}`)
  
  if (successCount === KNOWLEDGE_BASES.length) {
    console.log('\n🎉 All knowledge bases uploaded successfully!')
  } else if (failCount === KNOWLEDGE_BASES.length) {
    console.log('\n⚠️  No knowledge bases were uploaded.')
    console.log('   Please check your Langbase account and API key.')
  } else {
    console.log('\n⚠️  Some knowledge bases failed to upload.')
    console.log('   Check the errors above for details.')
  }
  
  console.log('\n' + '='.repeat(60))
}

// ============================================================================
// Execute
// ============================================================================

uploadAllKnowledgeBases()
  .then(() => {
    process.exit(0)
  })
  .catch((error) => {
    console.error('\n❌ Upload process failed:', error.message)
    process.exit(1)
  })




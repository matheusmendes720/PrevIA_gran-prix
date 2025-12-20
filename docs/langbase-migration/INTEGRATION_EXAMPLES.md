# ChatWidget Integration Examples

## Overview

This document shows how to integrate the ChatWidget component into your existing Next.js pages.

---

## Example 1: Documentation Page

### Full Page with Sidebar Assistant

```typescript
// frontend/src/app/features/documentation/page.tsx

import ChatWidget from '@/components/langbase/ChatWidget'

export default function DocumentationPage() {
  return (
    <div className="container mx-auto p-8">
      <h1 className="text-4xl font-bold mb-8">Documentation</h1>
      
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Main Content (2/3 width) */}
        <div className="lg:col-span-2">
          <section className="mb-8">
            <h2 className="text-2xl font-semibold mb-4">Getting Started</h2>
            <p className="text-gray-700 mb-4">
              Welcome to our platform! Follow these steps to get started...
            </p>
            
            {/* Your existing documentation content */}
          </section>

          <section className="mb-8">
            <h2 className="text-2xl font-semibold mb-4">API Reference</h2>
            <p className="text-gray-700 mb-4">
              Complete API reference for all endpoints...
            </p>
          </section>
        </div>
        
        {/* AI Assistant Sidebar (1/3 width) */}
        <div className="lg:col-span-1">
          <ChatWidget
            context="documentation"
            title="Documentation Assistant"
            subtitle="Ask me anything about our docs"
            className="sticky top-4"
            showSources={true}
            showTokenUsage={false}
          />
        </div>
      </div>
    </div>
  )
}
```

---

## Example 2: FAQ Page

### Inline Assistant with Collapsible FAQ

```typescript
// frontend/src/app/features/faq/page.tsx

'use client'

import { useState } from 'react'
import ChatWidget from '@/components/langbase/ChatWidget'

export default function FAQPage() {
  const [showAssistant, setShowAssistant] = useState(false)

  return (
    <div className="container mx-auto p-8">
      <div className="flex justify-between items-center mb-8">
        <h1 className="text-4xl font-bold">Frequently Asked Questions</h1>
        
        <button
          onClick={() => setShowAssistant(!showAssistant)}
          className="px-4 py-2 bg-green-500 text-white rounded-lg hover:bg-green-600"
        >
          {showAssistant ? 'Hide' : 'Show'} AI Assistant
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* FAQ List */}
        <div className="space-y-4">
          <details className="bg-white p-4 rounded-lg shadow">
            <summary className="font-semibold cursor-pointer">
              How do I get started?
            </summary>
            <p className="mt-2 text-gray-700">
              Sign up for a free account and follow our getting started guide...
            </p>
          </details>

          {/* More FAQ items */}
        </div>

        {/* AI Assistant (Conditionally Rendered) */}
        {showAssistant && (
          <div>
            <ChatWidget
              context="faq"
              title="FAQ Assistant"
              subtitle="Can't find your answer? Ask me!"
              showSources={false}
              showTokenUsage={false}
            />
          </div>
        )}
      </div>
    </div>
  )
}
```

---

## Example 3: Pricing Page

### Bottom-Right Floating Assistant

```typescript
// frontend/src/app/features/pricing/page.tsx

'use client'

import { useState } from 'react'
import ChatWidget from '@/components/langbase/ChatWidget'

export default function PricingPage() {
  const [showChat, setShowChat] = useState(false)

  return (
    <div className="container mx-auto p-8">
      <h1 className="text-4xl font-bold text-center mb-12">Pricing Plans</h1>
      
      {/* Pricing Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-8 mb-16">
        {/* Free Tier */}
        <div className="bg-white p-8 rounded-lg shadow-lg">
          <h3 className="text-2xl font-bold mb-4">Free</h3>
          <p className="text-3xl font-bold mb-6">$0<span className="text-lg text-gray-600">/mo</span></p>
          <ul className="space-y-2 mb-6">
            <li>✓ 10,000 API calls/mo</li>
            <li>✓ Community support</li>
            <li>✓ Basic features</li>
          </ul>
          <button className="w-full bg-blue-500 text-white py-2 rounded-lg">
            Get Started
          </button>
        </div>

        {/* More pricing tiers... */}
      </div>

      {/* Floating Chat Button */}
      {!showChat && (
        <button
          onClick={() => setShowChat(true)}
          className="fixed bottom-4 right-4 bg-purple-500 text-white px-6 py-3 rounded-full shadow-lg hover:bg-purple-600 transition-all"
        >
          💬 Pricing Questions?
        </button>
      )}

      {/* Floating Chat Widget */}
      {showChat && (
        <div className="fixed bottom-4 right-4 w-96">
          <div className="relative">
            <button
              onClick={() => setShowChat(false)}
              className="absolute -top-2 -right-2 bg-red-500 text-white w-8 h-8 rounded-full hover:bg-red-600 z-10"
            >
              ×
            </button>
            <ChatWidget
              context="pricing"
              title="Pricing Assistant"
              subtitle="Ask about pricing and ROI"
              showSources={true}
              placeholder="Ask about pricing..."
            />
          </div>
        </div>
      )}
    </div>
  )
}
```

---

## Example 4: Features Page

### Tab-Based Integration

```typescript
// frontend/src/app/features/features/page.tsx

'use client'

import { useState } from 'react'
import ChatWidget from '@/components/langbase/ChatWidget'

type Tab = 'features' | 'ask-ai'

export default function FeaturesPage() {
  const [activeTab, setActiveTab] = useState<Tab>('features')

  return (
    <div className="container mx-auto p-8">
      <h1 className="text-4xl font-bold mb-8">Product Features</h1>

      {/* Tab Navigation */}
      <div className="flex gap-2 mb-8 border-b">
        <button
          onClick={() => setActiveTab('features')}
          className={`px-6 py-3 font-medium ${
            activeTab === 'features'
              ? 'border-b-2 border-orange-500 text-orange-500'
              : 'text-gray-600 hover:text-gray-900'
          }`}
        >
          Features Overview
        </button>
        <button
          onClick={() => setActiveTab('ask-ai')}
          className={`px-6 py-3 font-medium ${
            activeTab === 'ask-ai'
              ? 'border-b-2 border-orange-500 text-orange-500'
              : 'text-gray-600 hover:text-gray-900'
          }`}
        >
          Ask AI ✨
        </button>
      </div>

      {/* Tab Content */}
      {activeTab === 'features' && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Feature cards */}
          <div className="bg-white p-6 rounded-lg shadow">
            <h3 className="text-xl font-semibold mb-2">AI-Powered Search</h3>
            <p className="text-gray-700">
              Advanced semantic search capabilities...
            </p>
          </div>

          {/* More feature cards */}
        </div>
      )}

      {activeTab === 'ask-ai' && (
        <div className="max-w-4xl mx-auto">
          <p className="text-gray-600 mb-6 text-center">
            Have questions about our features? Ask our AI specialist!
          </p>
          <ChatWidget
            context="features"
            title="Features Specialist"
            subtitle="Learn about our capabilities"
            showSources={true}
            showTokenUsage={true}
          />
        </div>
      )}
    </div>
  )
}
```

---

## Example 5: Modal/Popup Integration

### Chat as Modal Overlay

```typescript
// frontend/src/app/features/business/page.tsx

'use client'

import { useState } from 'react'
import ChatWidget from '@/components/langbase/ChatWidget'

export default function BusinessPage() {
  const [showChatModal, setShowChatModal] = useState(false)
  const [chatContext, setChatContext] = useState<'documentation' | 'faq' | 'pricing' | 'features'>('documentation')

  const openChat = (context: typeof chatContext) => {
    setChatContext(context)
    setShowChatModal(true)
  }

  return (
    <div className="container mx-auto p-8">
      {/* Your page content */}
      <h1 className="text-4xl font-bold mb-8">Business Solutions</h1>

      {/* Call-to-action buttons */}
      <div className="grid grid-cols-2 gap-4 my-8">
        <button
          onClick={() => openChat('documentation')}
          className="px-6 py-3 bg-blue-500 text-white rounded-lg hover:bg-blue-600"
        >
          📚 Technical Questions
        </button>
        <button
          onClick={() => openChat('pricing')}
          className="px-6 py-3 bg-purple-500 text-white rounded-lg hover:bg-purple-600"
        >
          💰 Pricing Questions
        </button>
      </div>

      {/* Modal Overlay */}
      {showChatModal && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
          <div className="relative w-full max-w-2xl">
            {/* Close Button */}
            <button
              onClick={() => setShowChatModal(false)}
              className="absolute -top-4 -right-4 bg-white w-10 h-10 rounded-full shadow-lg hover:bg-gray-100 z-10 flex items-center justify-center text-xl"
            >
              ×
            </button>

            {/* Chat Widget */}
            <ChatWidget
              context={chatContext}
              showSources={true}
              showTokenUsage={true}
            />
          </div>
        </div>
      )}
    </div>
  )
}
```

---

## Example 6: Multi-Agent Dashboard

### Side-by-Side Comparison

```typescript
// frontend/src/app/features/dashboard/page.tsx

import ChatWidget from '@/components/langbase/ChatWidget'

export default function DashboardPage() {
  return (
    <div className="container mx-auto p-8">
      <h1 className="text-4xl font-bold mb-8">AI Assistants Dashboard</h1>
      
      <div className="grid grid-cols-2 gap-6">
        {/* Documentation Assistant */}
        <ChatWidget
          context="documentation"
          title="Tech Support"
          className="h-[500px]"
          showSources={true}
        />

        {/* FAQ Assistant */}
        <ChatWidget
          context="faq"
          title="Quick Answers"
          className="h-[500px]"
          showSources={false}
        />

        {/* Pricing Assistant */}
        <ChatWidget
          context="pricing"
          title="Sales Support"
          className="h-[500px]"
          showSources={true}
        />

        {/* Features Assistant */}
        <ChatWidget
          context="features"
          title="Product Expert"
          className="h-[500px]"
          showSources={true}
        />
      </div>
    </div>
  )
}
```

---

## Customization Options

### Custom Styling

```typescript
<ChatWidget
  context="documentation"
  className="shadow-2xl rounded-xl border-2 border-blue-500"
/>
```

### Custom Placeholder

```typescript
<ChatWidget
  context="pricing"
  placeholder="Ask about pricing, ROI, or plans..."
/>
```

### Hide/Show Features

```typescript
<ChatWidget
  context="documentation"
  showSources={true}      // Show source citations
  showTokenUsage={true}   // Show token count
/>
```

### User Identification

```typescript
'use client'

import { useUser } from '@/hooks/use-user' // Your auth hook

export default function MyPage() {
  const { user } = useUser()
  
  return (
    <ChatWidget
      context="documentation"
      userId={user?.id}  // Associate conversations with user
    />
  )
}
```

---

## Integration Patterns

### Pattern 1: Persistent Sidebar
- **Use case:** Documentation, help pages
- **Benefit:** Always available, context-aware
- **Example:** Example 1 above

### Pattern 2: Floating Button + Popup
- **Use case:** Any page where space is limited
- **Benefit:** Non-intrusive, on-demand
- **Example:** Example 3 above

### Pattern 3: Modal Overlay
- **Use case:** E-commerce, landing pages
- **Benefit:** Full attention, immersive
- **Example:** Example 5 above

### Pattern 4: Dedicated Page
- **Use case:** Full AI assistant experience
- **Benefit:** Complete focus, multi-context
- **Example:** `/ai-assistant` page

---

## Best Practices

### 1. Context Selection

Choose the right agent context for each page:
- `/docs/*` → `documentation`
- `/help/*` → `faq`
- `/pricing/*` → `pricing`
- `/features/*` → `features`

### 2. User Experience

```typescript
// Good: Sticky sidebar for easy access
<ChatWidget className="sticky top-4" />

// Good: Auto-focus for engagement
<ChatWidget className="sticky top-4" />

// Good: Show sources for transparency
<ChatWidget showSources={true} />
```

### 3. Performance

```typescript
// Use key prop to reset widget on context change
<ChatWidget
  key={activeContext}
  context={activeContext}
/>

// This creates fresh conversation when switching contexts
```

### 4. Mobile Responsiveness

```typescript
<div className="hidden lg:block">
  {/* Desktop: Sidebar */}
  <ChatWidget context="documentation" />
</div>

<div className="lg:hidden">
  {/* Mobile: Full-width or modal */}
  <button onClick={() => setShowModal(true)}>
    Open AI Assistant
  </button>
</div>
```

---

## Testing Integration

### Test Checklist

For each integrated page:

- [ ] Widget renders correctly
- [ ] Context is appropriate
- [ ] Styling matches page design
- [ ] Mobile responsive
- [ ] Keyboard navigation works
- [ ] Error states handle gracefully
- [ ] Loading states clear
- [ ] Sources display (if enabled)

### Testing Script

```bash
# 1. Start dev server
npm run dev

# 2. Navigate to integrated page
# http://localhost:3003/features/[page]

# 3. Test widget:
# - Send message
# - Verify response
# - Check sources
# - Clear conversation
# - Test edge cases (empty input, long messages, etc.)
```

---

## Common Integration Issues

### Issue: Widget Not Rendering

**Solution:**
```typescript
// Check import path
import ChatWidget from '@/components/langbase/ChatWidget'

// Ensure component is client-side
'use client'  // Add this at top of file
```

### Issue: Context Not Working

**Solution:**
```typescript
// Verify context value is valid
const validContexts = ['documentation', 'faq', 'pricing', 'features', 'api']

// Use type-safe approach
import { PipeContext } from '@/lib/langbase/client'
const context: PipeContext = 'documentation'
```

### Issue: Styling Conflicts

**Solution:**
```typescript
// Use className for custom styling
<ChatWidget
  context="documentation"
  className="your-custom-classes"
/>

// Override styles in your page's CSS
```

---

## Next Steps

After integration:

1. **Test thoroughly** in all environments
2. **Gather user feedback** on placement and UX
3. **Monitor usage** in Langbase Dashboard
4. **Iterate on prompts** based on common questions
5. **Expand** to additional pages as needed

---

*Last Updated: December 2025*
*Version: 1.0.0*




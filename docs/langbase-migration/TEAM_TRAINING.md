# Langbase Team Training Materials

## Overview

This document provides comprehensive training materials for your team to understand and work with the Langbase serverless agent system.

**Training Duration:** 2 hours  
**Format:** Workshop + hands-on exercises  
**Audience:** Developers, Product Managers, C-Level

---

## Table of Contents

1. [Workshop Agenda](#workshop-agenda)
2. [Presentation Deck Outline](#presentation-deck-outline)
3. [Hands-On Exercises](#hands-on-exercises)
4. [FAQs](#team-faqs)
5. [Resources](#resources)

---

## Workshop Agenda

### Part 1: Introduction (30 minutes)

**1.1 Why Langbase? (10 minutes)**
- Problem: Complex custom agent system (600+ lines)
- Solution: Langbase serverless agents (50 lines)
- Benefits: 90% code reduction, zero infrastructure

**1.2 Architecture Overview (10 minutes)**
- Before: Next.js → Flask → Prisma → Supabase
- After: Next.js → Langbase (managed platform)
- Key concepts: Pipes, Knowledge Bases, Memory

**1.3 Business Impact (10 minutes)**
- Cost savings: $60-90/mo → $0-99/mo
- Deployment time: 7 days → 4-6 hours
- Maintenance: High → None

### Part 2: Technical Deep Dive (45 minutes)

**2.1 Langbase Components (15 minutes)**
- Pipes (agents)
- Knowledge Bases (RAG)
- Memory (conversation threading)
- Tools (integrations)

**2.2 Code Walkthrough (20 minutes)**
- Client configuration: `lib/langbase/client.ts`
- Agent service: `lib/langbase/agent-service.ts`
- API routes: `app/api/langbase-agent/route.ts`
- React components: `components/langbase/ChatWidget.tsx`

**2.3 Live Demo (10 minutes)**
- Show AI assistant page
- Demonstrate all 4 agent contexts
- Show source citations
- Explain conversation memory

### Part 3: Hands-On Exercises (30 minutes)

**Exercise 1: Test an Agent (10 minutes)**
```bash
# Everyone tests locally
npm run dev
# Visit: http://localhost:3003/ai-assistant
# Ask questions in each context
```

**Exercise 2: Review Code (10 minutes)**
```bash
# Open files and discuss:
- frontend/src/lib/langbase/client.ts
- frontend/src/app/api/langbase-agent/route.ts
- frontend/src/components/langbase/ChatWidget.tsx
```

**Exercise 3: Make a Simple Change (10 minutes)**
```typescript
// Update a system prompt in Langbase Dashboard
// See how it affects responses
```

### Part 4: Q&A and Next Steps (15 minutes)

- Answer team questions
- Discuss future enhancements
- Assign follow-up tasks

---

## Presentation Deck Outline

### Slide 1: Title
**Langbase Serverless Agent Migration**
*Transform 600+ lines of code into 50 lines*

### Slide 2: The Problem
**Current System is Complex**
- 600+ lines of backend code
- 3 services to manage (Vercel + Railway + Supabase)
- Manual vector search implementation
- Complex conversation management
- High maintenance overhead

### Slide 3: The Solution
**Langbase Serverless Agents**
- Managed platform for AI agents
- Auto vector search (RAG)
- Auto conversation memory
- Zero infrastructure management

### Slide 4: Architecture Comparison
```
Before:                     After:
Next.js                     Next.js
  ↓                          ↓
Flask Backend              Langbase
  ↓                         (managed)
Prisma ORM
  ↓
Supabase Vector DB
```

### Slide 5: Code Reduction
**Before/After Comparison**
- Agent Handler: 156 lines → 5 lines (97% ↓)
- Semantic Search: 82 lines → 0 lines (100% ↓)
- Database Schema: 126 lines → 0 lines (100% ↓)
- **Total: 600+ lines → 50 lines (92% ↓)**

### Slide 6: Business Impact
| Metric | Before | After | Improvement |
|--------|--------|-------|-------------|
| Code | 600+ lines | 50 lines | 92% ↓ |
| Services | 3 | 1 | 66% ↓ |
| Deploy Time | 7 days | 4-6 hours | 93% ↓ |
| Cost | $60-90/mo | $0-99/mo | Same/Lower |
| Maintenance | High | None | 100% ↓ |

### Slide 7: Implementation
**What We Built**
- 4 specialized agents (documentation, FAQ, pricing, features)
- Universal AI assistant interface
- Auto conversation memory
- Source citations
- Production-grade monitoring

### Slide 8: Demo
*[Live demo of AI assistant page]*

### Slide 9: Next Steps
**For the Team:**
- Review documentation: `docs/langbase-migration/`
- Test locally: `npm run dev`
- Provide feedback
- Plan future enhancements

### Slide 10: Q&A
*Open discussion*

---

## Hands-On Exercises

### Exercise 1: Test All Agent Contexts (15 minutes)

**Objective:** Familiarize with each agent's capabilities

**Instructions:**
1. Start dev server: `npm run dev`
2. Visit: `http://localhost:3003/ai-assistant`
3. Test each context:

**Documentation Agent:**
```
Ask: "How do I get started with the API?"
Expected: Technical answer with code examples
```

**FAQ Agent:**
```
Ask: "What pricing plans do you offer?"
Expected: Brief overview with links
```

**Pricing Agent:**
```
Ask: "How much does the Pro plan cost?"
Expected: Detailed pricing with ROI calculations
```

**Features Agent:**
```
Ask: "What security features do you have?"
Expected: Feature list with benefits
```

**Observations to note:**
- Response quality
- Source citations
- Response time
- Conversation continuity

### Exercise 2: Code Review Session (20 minutes)

**Objective:** Understand the implementation

**Files to Review:**
1. `frontend/src/lib/langbase/client.ts`
   - Pipe name mappings
   - Configuration per context
   - Validation helpers

2. `frontend/src/lib/langbase/agent-service.ts`
   - `runAgent` function
   - Error handling
   - Response formatting

3. `frontend/src/app/api/langbase-agent/route.ts`
   - POST endpoint (send message)
   - GET endpoint (get history)
   - DELETE endpoint (delete conversation)

4. `frontend/src/components/langbase/ChatWidget.tsx`
   - Message rendering
   - Source display
   - Loading states

**Discussion Points:**
- How does conversation memory work?
- Where are sources retrieved from?
- How is error handling implemented?
- What happens if Langbase is down?

### Exercise 3: Update a System Prompt (15 minutes)

**Objective:** Learn how to customize agents

**Instructions:**
1. Go to Langbase Dashboard: https://langbase.com/dashboard
2. Navigate to "Pipes"
3. Click on "faq-advisor"
4. Edit system prompt:
   ```
   Add: "Always end responses with a friendly emoji 😊"
   ```
5. Save changes
6. Test in local environment
7. Observe the difference

**Reflection:**
- How easy was it to make changes?
- Did changes take effect immediately?
- What other customizations are possible?

---

## Team FAQs

### For Developers

**Q: How do I add a new agent context?**
A: 
1. Add context to `PIPE_NAMES` in `client.ts`
2. Add config to `PIPE_CONFIGS`
3. Create pipe in Langbase Dashboard
4. Create knowledge base
5. Update ChatWidget contexts

**Q: How do I debug issues?**
A:
1. Check browser console for errors
2. Check Langbase Dashboard > Logs
3. Check Vercel Function Logs
4. Use monitoring.ts metrics

**Q: Can I customize the UI?**
A: Yes! `ChatWidget.tsx` is fully customizable. Edit colors, layout, messages, etc.

**Q: How do I test changes locally?**
A: 
```bash
npm run dev
# Changes hot-reload automatically
```

### For Product Managers

**Q: How do I improve agent responses?**
A:
1. Update system prompts in Langbase Dashboard
2. Add more content to knowledge bases
3. Adjust retrieval settings (topK, threshold)
4. Review user feedback and iterate

**Q: Can we A/B test different prompts?**
A: Yes! Langbase supports versioning. Create duplicate pipes with different prompts.

**Q: How do we track usage?**
A: Langbase Dashboard shows:
- API calls per hour/day
- Token usage
- Error rates
- Response times

**Q: What analytics do we get?**
A:
- Langbase built-in analytics
- Vercel Analytics (page views, performance)
- Custom monitoring.ts metrics

### For C-Level

**Q: What's the ROI?**
A: 
- 92% code reduction = less to maintain
- 93% faster deployment = faster iteration
- $0-99/mo cost = same or cheaper
- Zero infrastructure = no DevOps overhead

**Q: Is this production-ready?**
A: Yes! Langbase provides:
- 99.9% SLA
- Enterprise-grade security
- Auto-scaling
- SOC 2 compliance

**Q: What about vendor lock-in?**
A: 
- Langbase uses standard OpenAI models
- Knowledge bases are exportable
- System prompts are documented
- Migration path exists if needed

**Q: How does this scale?**
A: Langbase auto-scales:
- Handle 1M+ requests/month
- Global edge network
- No configuration needed

---

## Resources

### Documentation
- **Migration Guides:** `docs/langbase-migration/`
- **Code Examples:** `frontend/src/lib/langbase/`
- **API Reference:** `docs/langbase-migration/MIGRATION_GUIDE.md`

### External
- **Langbase Docs:** https://langbase.com/docs
- **Langbase Community:** https://langbase.com/community
- **Support:** support@langbase.com

### Internal
- **Code Repository:** GitHub repo
- **Vercel Dashboard:** https://vercel.com/dashboard
- **Langbase Dashboard:** https://langbase.com/dashboard

---

## Follow-Up Tasks

### For Developers
- [ ] Review all implementation files
- [ ] Test locally with all 4 contexts
- [ ] Review test suite
- [ ] Understand monitoring setup
- [ ] Plan first enhancement

### For Product
- [ ] Test user experience
- [ ] Gather feedback on responses
- [ ] Plan knowledge base expansions
- [ ] Identify prompt improvements
- [ ] Define success metrics

### For Leadership
- [ ] Review cost analysis
- [ ] Approve production deployment
- [ ] Plan team training schedule
- [ ] Define scaling strategy
- [ ] Set success KPIs

---

## Training Completion Checklist

After this training, team members should be able to:

**Developers:**
- [ ] Understand Langbase architecture
- [ ] Navigate codebase confidently
- [ ] Make simple changes (prompts, configs)
- [ ] Debug issues using logs and monitoring
- [ ] Deploy changes to production

**Product:**
- [ ] Update system prompts
- [ ] Add content to knowledge bases
- [ ] Interpret usage analytics
- [ ] Gather user feedback
- [ ] Plan improvements

**Leadership:**
- [ ] Understand ROI and business value
- [ ] Make informed decisions on scaling
- [ ] Communicate benefits to stakeholders
- [ ] Set strategic direction

---

## Next Training Session

**Topic:** Advanced Langbase Features  
**Duration:** 1 hour  
**Content:**
- Streaming responses
- Tool calling and integrations
- Multi-agent orchestration
- Advanced prompt engineering
- Performance optimization

---

*Last Updated: December 2025*
*Version: 1.0.0*




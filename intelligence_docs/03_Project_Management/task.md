# Task: Botpress & Langbase Integration (Phase 2)

Implement the extensible agentic system architecture in the codebase.

## [x] Phase 2.1: ADK Scaffolding & Langbase Action

- [x] Create `botpress-agent/` directory and basic ADK structure.
- [x] Implement `src/actions/callLangbasePipe.ts` (The Bridge).
- [x] Define `agent.config.ts` with the Langbase Action exposed as a tool.
- [x] Implement `src/tools/langbaseAdvisor.ts`.

## [x] Phase 2.2: Autonomous Node Configuration

- [x] Draft the `Instructions` for the Autonomous Node (Fine-grained describing).
- [x] Map Langbase Pipes to Botpress tools/actions.
- [x] Configure Variable Access (Conversation/User state).

## [x] Phase 2.3: 2nd Layer Client Integration

- [x] Setup `@botpress/webchat` in `frontend/`.
- [x] Implement `frontend/src/components/botpress/EnhancedChatWidget.tsx` using `useWebchat`.
- [x] Build event listener for bi-directional sync (Bot <-> Web).

## [x] Phase 5: MCP Server Research & Knowledge Expansion

- [x] Organize dedicated `knowledge_base/` directory (away from code).
- [x] Research Model Context Protocol (MCP) core concepts.
- [x] Investigate available MCP servers for vector, data, and tool extension.
- [x] Create interactive Mindmaps for MCP integration strategies.
- [x] Propose and design MCP-FastAPI-Botpress bridge.

## [x] Phase 4: Supabase & FastAPI Gateway

- [x] Research Supabase Python integration and `pgvector` support.
- [x] Create `supabase_synthesis.md` using Mindmap methodology.
- [x] Implement `api/supabase_gateway.py` (FastAPI).
- [x] Integrate Langbase expert agents with Supabase vector storage.
- [x] Verify connectivity and endpoint robustness.

## [x] Phase 3: Secure Langbase Connection

- [x] Add `langbaseApiKey` secret to `agent.config.ts`.
- [x] Update `callLangbasePipe.ts` to use `ctx.configuration.langbaseApiKey`.
- [x] Add `master-intelligence-advisor` to the pipe selection enum.
- [x] Implement a "health check" trigger/tool to verify connectivity.

## [x] Phase 2.4: Verification

- [x] Mock ADK execution.
- [x] Verify Langbase connectivity within the Botpress action.
- [x] Test custom event triggering from React.

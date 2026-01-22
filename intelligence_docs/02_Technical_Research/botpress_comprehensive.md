# Botpress Technical Synthesis - Comprehensive Documentation

**Version:** 1.0 (Final Phase 0/1)
**Last Updated:** 2026-01-19
**Status:** Complete (Phase 2)
**Documentation Type:** Deep Technical Reference & Agentic Framework Analysis

---

## 1. Executive Summary: The Agentic Core

Botpress is an "Agentic-first" orchestrator that bridges the gap between low-code visual design and high-code technical extensibility. The architecture is designed for **Autonomous decision-making** (Autonomous Nodes), **Truly extensible logic** (ADK), and **Modular UI control** (React Webchat).

### The "Application Layer" Architecture

Botpress functions as an application layer that sits between the LLM and the client, providing:

- **State Management**: Sandboxed persistence (Conversation/User/Bot/Workflow).
- **Tool Orchestration**: Seamless integration of internal/external APIs into LLM reasoning.
- **Event-Driven Sync**: Bi-directional communication between the chat runtime and the host website.

---

## 2. Agentic Systems: Visual Nodes & Tool Calling

The system utilizes a "Flow-Logic" hybrid where LLMs control transitions and tool usage.

### Autonomous Nodes (Agentic Units)

- **Mechanics**: Instead of fixed transition arrows, Autonomous Nodes evaluate the conversation history against `Instructions`.
- **Tool Selection**: The node can call "Tools" (Specialized Actions) from the ADK or built-in utilities.
  - `global.think`: LLM internal reasoning.
  - `global.search`: Knowledge Base retrieval (RAG).
  - `clock.setReminder`: Time-based scheduling.
- **Fine-Grained Describes**: Instructions can include markdown-defined "Identity", "Scope", and "Response Style" sections for precise steering.

### Specialized Agents (System-Level)

- **Knowledge Agent**: Prioritizes/filters RAG sources.
- **Translator Agent**: Automatic multi-lingual support via injection at the message layer.
- **Vision Agent**: Multimodal intelligence (OCR and Intent from images).

---

## 3. Truly Extensible Application Layer (ADK)

The **Agent Development Kit (ADK)** is where the "server-side" logic resides.

### Action Implementation

Actions are the primary unit of extensibility.

```typescript
import { Action, z } from "@botpress/runtime";

export default new Action({
  name: "customApiCall",
  input: z.object({ query: z.string().describe("User search query") }),
  output: z.object({ result: z.any() }),
  handler: async ({ input, client }) => {
    // External API Logic inside the Sandbox
    const response = await myApiService.call(input.query);
    return { result: response };
  },
});
```

### Trigger Implementation (Client-Server Sync)

Triggers listen for external events via Webhooks or the Botpress Runtime API.

- **Custom Triggers**: Use `{{event.payload}}` filters to process incoming data from the host application.

---

## 4. Client Integration: The "2nd Layer"

The React Webchat Library provides deep hooks for custom-built chat interfaces.

### Bi-directional Event Sync

| Direction | Mechanism | Implementation |
| :--- | :--- | :--- |
| **Bot -> Web** | Custom Event Card | `window.botpress.on('customEvent', (event) => { ... })` |
| **Web -> Bot** | React `client.sendEvent` | `client.sendEvent({ action: 'trigger_logic' })` -> Studio `Custom Trigger` |

### Dynamic UI (Input Trees)

Using **Zod Discriminated Unions**, developers can create conditional UI inputs that change based on previous selections (e.g., showing different settings if "Advanced" is toggled).

---

## 5. Metadata & Sandbox Constraints

- **State Types**:
  - `conversation`: Thread-local data.
  - `user`: Permanent user profile.
  - `bot`: Global singleton.
- **Quotas**:
  - **AI Spending**: Controlled via Workspace limits.
  - **Invocations**: Monthly caps on "Agent Steps".
  - **Storage**: Limits on Table rows and Knowledge Base file indexing.
- **Sandbox Environment**: Custom code executes in a NodeJS-like sandbox with limited local file access; all persistence must go through `client.setState`.

---

## 6. Langbase/Client Sandbox Integration Strategy

To integrate a "Langbase-style" bot:

1. **Pipes to Actions**: Each Langbase Pipe should be mapped to a Botpress **Action** in the ADK.
2. **Autonomous Nodes for Orchestration**: Use a single Autonomous Node as a "Router" to decide which Pipe (Action) to call.
3. **Event-Driven UI**: Use the `sendEvent` mechanism to sync the "visual state" of the host application with the LLM's current "thought" or output.

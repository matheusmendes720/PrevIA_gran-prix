# Botpress Phase 0: Comprehensive Knowledge Synthesis

**Version:** 0.1 (Phase 0)
**Last Updated:** 2026-01-19
**Status:** In-Progress (INIT PHASE ZERO!)

---

## Executive Summary: The Agentic Architecture

Botpress has evolved into a highly extensible agentic platform that balances a visual low-code environment (Studio) with a robust developer-first framework (ADK/SDK). The system is centered around **Agents** and **Autonomous Nodes** that can orchestrate logic, call tools, and manage state across an extensible application layer.

### Core Value Pillars

1. **Visual Agentic Logic**: Autonomous Nodes that use LLMs to decide conversation flow and tool usage.
2. **Developer Extensibility (ADK)**: A code-based framework for building custom integrations, actions, and workflows.
3. **Flexible Client Layer**: A React-based webchat library that allows for "2nd layer" fine-grained control over the user interface and client-side events.

---

## 1. Agentic Systems: Visual Nodes & Autonomous Agents

The "Agentic" nature of Botpress is primarily realized through **Autonomous Nodes**.

### Autonomous Nodes (The "Brain" on the Canvas)

- **Concept**: A node that operates without explicit transition lines for every turn. It uses an LLM to "think" and decide the next step.
- **Key Capabilities**:
  - **Tool Calling**: Can refer to tools directly in its `Instructions` using `global.<toolName>`.
    - *Utility Tools*: `global.think`, `global.search`, `clock.setReminder`.
    - *Workflow Transitions*: `global.<workflowName>` or `workflow.transition`.
    - *Integration Tools*: e.g., `hitl.startHitl`, `browser.webSearch`.
  - **Variable Access**: Granular read/write access to bot/user/conversation variables.
  - **Model Overriding**: Can override default LLMs for specific tasks (Response vs. RAG).

### Specialized Agents

Botpress provides pre-configured agents that handle specific concerns:

- **Knowledge Agent**: Handles RAG and source optimization.
- **Personality Agent**: Defines the tone and identity.
- **Vision Agent**: Extracts text/intent from images.
- **HITL Agent**: Manages human-in-the-loop handoffs.

---

## 2. Extensible Application Layer: ADK & Custom Integrations

The **Agent Development Kit (ADK)** is the gateway for building "truly extensible" applications.

### ADK Project Architecture

An ADK project is organized by functional source directories:

- `src/actions/`: Custom logic that can be called from nodes.
- `src/triggers/`: External events that start bot workflows.
- `src/tools/`: Capabilities exposed to Autonomous Nodes.
- `agent.config.ts`: The central configuration defining the agent's identity and capabilities.

### Client-Server Sandbox

Botpress integrations run in a sandboxed runtime environment.

- **State Management**: Data is persisted via a multi-level State system:
  - `bot`: Global to the bot.
  - `user`: Persists across conversations for a specific user.
  - `conversation`: Persists within a single thread.
  - `workflow`: Local to a specific execution flow.

---

## 3. 2nd Layer Client: Webchat React Library

For "extensible customs at the client side", the React library provides deep hooks and modular components.

### Custom Webchat Integration

Instead of the standard iframe, developers can use the `@botpress/webchat` library:

- **Hooks (`useWebchat`)**: Provides access to `client`, `messages`, `user`, and `clientState`.
- **Custom Events**: The client can send/receive custom events to/from the host application using `client.sendEvent()`.
- **Fine-Grained UI**: Modular components (`Container`, `Composer`, `MessageList`) can be re-arranged or styled with custom CSS/logic.

---

## 4. Phase 0 Gap Analysis & Next Steps

### Identified Gaps

- **Sandbox Mechanics**: Deep technical details on the resource limits and execution context of custom Integrations.
- **Langbase Integration**: Specific mapping of Langbase concepts to Botpress (e.g., Langbase Pipes to Botpress Workflows/Actions).
- **Fine-Grained Data Control**: Detailed schemas for `v1chat` payloads in production environments.

### Phase 1 Priorities

- [ ] Detail the **Action/Trigger** lifecycle in the ADK.
- [ ] Research **Webhook** and **Event** listeners for external "Client Server" sync.
- [ ] Explore **Fine-grained Descriptions** for Visual Nodes (Advanced Logic/JSON modes).
- [ ] Create the **Visual Mindmap** based on this comprehensive synthesis.

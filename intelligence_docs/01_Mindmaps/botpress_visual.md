# Botpress Component Mindmap

---

markmap:
  colorFreezeLevel: 2
  initialExpandLevel: 3
---

# [BOTPRESS AGENTIC ECOSYSTEM]

## [AGENTIC BRAIN]

### **Autonomous Nodes**

- **Concept**: LLM-driven flow control[ref]
- **Synthesis**:
  Nodes that decide transitions based on history and instructions.
  Uses "Tools" to execute logic instead of fixed arrows.
- **Briefs**:
  - *Tool Calling*: Directly invoke `global.<tool>`
  - *Steering*: Identify/Scope/Style prompts
  - *Overrides*: Custom LLMs for RAG vs Completion
- **Technical Foundations**:
  Instruction-based orchestration using tool schemas.
  Dynamic state read/write during execution.

### **Specialized Agents**

- **Knowledge Agent**: RAG sourcing & retrieval[ref]
- **Personality Agent**: Tone & Identity injection
- **Vision Agent**: Multimodal interpretation
- **HITL Agent**: User-to-human orchestration

## [EXTENSIBILITY LAYER]

### **ADK (Agent Development Kit)**

- **Concept**: Developer-first code base[ref]
- **Synthesis**:
  TypeScript framework for building custom server-side logic.
  Deploys logic to Botpress Cloud "Integrations".
- **Briefs**:
  - *Actions*: Reusable task functions (`src/actions`)
  - *Triggers*: External event listeners (`src/triggers`)
  - *Tools*: Capabilities exposed to Autonomous Nodes
- **Technical Foundations**:
  `export default new Action({...})` with Zod validation.
  Run in NodeJS sandbox with restricted `client` access.

### **Server-side Sandbox**

- **States**: Multi-tiered persistence[ref]
  - `bot`: Global singleton data
  - `user`: Cross-thread user profile
  - `conversation`: Thread-local storage
- **Quotas**: Resource & execution limits
  - *Invocations*: Monthly step budget
  - *Storage*: Table/Row limits
  - *AI Spend*: Aggregated credit usage

## [CLIENT INTEGRATION]

### **React Webchat Library**

- **Concept**: "2nd Layer" UI control[ref]
- **Synthesis**:
  NPM library (`@botpress/webchat`) for modular chat embedding.
  Provides hooks for deep application integration.
- **Briefs**:
  - *Hooks*: `useWebchat` for messages/client
  - *Components*: `Container`, `MessageList`, `Composer`
  - *Custom Styling*: Fine-grained CSS control
- **Technical Foundations**:
  Provider-based architecture for decoupled chat logic.
  Event emitters for React state synchronization.

### **Event-Driven Sync**

- **Bot-to-Web**: `Send Custom Event` cards
  - Mechanism: `window.botpress.on('customEvent', ...)`
- **Web-to-Bot**: `client.sendEvent(payload)`
  - Mechanism: Studio `Custom Trigger` + `{{event.payload}}` filters

## [REFERENCE LINKS]

[ref]: https://botpress.com/docs/key-concepts

# MCP Integration Mindmap

## Model Context Protocol (MCP)

- [Mindmap Presentation](https://markmap.js.org/)

### Core Architecture

- **Host**
  - Botpress
  - VS Code
  - Claude Desktop
- **Client**
  - Protocol Proxy
  - Transport (stdio/SSE)
- **Server**
  - Resources (Data)
  - Tools (Action)
  - Prompts (Templates)

### Server Ecosystem

- **Database**
  - Postgres
  - Supabase
  - Redis
- **Infra/Cloud**
  - Render
  - AWS/Azure
- **Business**
  - Stripe
  - Google Drive
  - Slack
- **Web**
  - Puppeteer
  - Firecrawl

### PrevIA Integration Layers

- **Layer 1: Agent (Botpress)**
  - ADK Actions
  - Autonomous Routing
- **Layer 2: Gateway (FastAPI)**
  - MCP Client Implementation
  - Cross-Server Orchestration
- **Layer 3: Infrastructure**
  - Supabase Vector Store
  - Specialized MCP Servers

// src/lib/agent.ts
import { prisma } from "./prisma";
import { chatWithContext } from "./openai";
import { semanticSearch } from "./embeddings";

interface AgentRequest {
  conversationId?: string;
  userId?: string;
  pageSlug: string;
  message: string;
  topic?: string;
}

interface AgentResponse {
  conversationId: string;
  messageId: string;
  content: string;
  contextUsed: Array<{
    documentId: string;
    text: string;
    score: number;
  }>;
  tokenUsage: {
    promptTokens: number;
    completionTokens: number;
    totalTokens: number;
  };
}

/**
 * Main agent handler with context engineering
 */
export async function handleAgentRequest(
  req: AgentRequest
): Promise<AgentResponse> {
  // Get page and agent config
  const page = await prisma.page.findUnique({
    where: { slug: req.pageSlug },
    include: {
      contextDocs: true,
    },
  });

  if (!page) {
    throw new Error(`Page not found: ${req.pageSlug}`);
  }

  // Get agent configuration
  const agentConfig = await prisma.agentConfig.findUnique({
    where: { pageSlug: req.pageSlug },
  });

  // Retrieve relevant context via semantic search
  const contextDocs = await semanticSearch({
    query: req.message,
    pageId: page.id,
    topK: agentConfig?.topK || 5,
    threshold: 0.7,
  });

  // Build context string from retrieved documents
  const contextText = contextDocs
    .map(
      (doc: any, idx: number) =>
        `[Context ${idx + 1}] ${doc.text}`
    )
    .join("\n\n");

  // Create or get conversation
  let conversationId = req.conversationId;

  if (!conversationId) {
    const conversation = await prisma.agentConversation.create({
      data: {
        userId: req.userId,
        topic: req.topic || "general",
      },
    });
    conversationId = conversation.id;
  }

  // Store user message
  const userMessage = await prisma.agentMessage.create({
    data: {
      conversationId,
      role: "user",
      content: req.message,
    },
  });

  // Build system prompt with context engineering
  const systemPrompt = buildSystemPrompt(
    agentConfig?.systemPrompt || getDefaultSystemPrompt(req.pageSlug),
    contextText,
    req.pageSlug
  );

  // Get conversation history for context
  const previousMessages = await prisma.agentMessage.findMany({
    where: { conversationId },
    orderBy: { createdAt: "asc" },
    take: 10,
  });

  // Format messages for OpenAI
  const messages = previousMessages.map((msg) => ({
    role: msg.role as "user" | "assistant",
    content: msg.content,
  }));

  // Add current message
  messages.push({
    role: "user" as const,
    content: req.message,
  });

  // Call OpenAI with context
  const response = await chatWithContext(messages, systemPrompt, {
    temperature: agentConfig?.temperature,
    maxTokens: agentConfig?.maxTokens,
    model: agentConfig?.completionModel,
  });

  // Store assistant response
  const assistantMessage = await prisma.agentMessage.create({
    data: {
      conversationId,
      role: "assistant",
      content: response.content || "",
      tokens: response.tokenUsage.totalTokens,
    },
  });

  // Record which context documents were used
  if (contextDocs.length > 0) {
    await prisma.agentHit.createMany({
      data: contextDocs.map((doc: any) => ({
        conversationId,
        documentId: doc.id,
        relevanceScore: doc.similarity || 0.85,
      })),
    });
  }

  return {
    conversationId,
    messageId: assistantMessage.id,
    content: response.content || "",
    contextUsed: contextDocs.map((doc: any) => ({
      documentId: doc.id,
      text: doc.text,
      score: doc.similarity || 0.85,
    })),
    tokenUsage: response.tokenUsage,
  };
}

/**
 * Build system prompt with context injection
 */
function buildSystemPrompt(
  basePrompt: string,
  context: string,
  pageSlug: string
): string {
  return `${basePrompt}

## Context Information
You have access to the following context from the ${pageSlug} section:

${context}

## Instructions
- Use the provided context to answer questions accurately
- If context is not sufficient, acknowledge limitations
- Always cite which context you're referencing
- Be precise and professional`;
}

/**
 * Default system prompts by page
 */
function getDefaultSystemPrompt(pageSlug: string): string {
  const prompts: Record<string, string> = {
    documentation:
      "You are a technical documentation expert. Provide accurate, detailed answers with code examples when relevant.",
    faq: "You are a helpful FAQ assistant. Provide clear, concise answers to common questions.",
    pricing:
      "You are a pricing and sales specialist. Help customers understand value and ROI.",
    features:
      "You are a product features specialist. Explain features clearly and highlight benefits.",
    api: "You are an API documentation specialist. Provide technical guidance and examples.",
  };

  return (
    prompts[pageSlug] ||
    "You are a helpful assistant. Provide accurate and useful information based on available context."
  );
}

/**
 * Get conversation history
 */
export async function getConversationHistory(conversationId: string) {
  const messages = await prisma.agentMessage.findMany({
    where: { conversationId },
    orderBy: { createdAt: "asc" },
  });

  const hitDocs = await prisma.agentHit.findMany({
    where: { conversationId },
    include: { document: true },
  });

  return { messages, contextDocuments: hitDocs };
}

/**
 * Delete conversation
 */
export async function deleteConversation(conversationId: string) {
  return await prisma.agentConversation.delete({
    where: { id: conversationId },
  });
}

export default {
  handleAgentRequest,
  getConversationHistory,
  deleteConversation,
};

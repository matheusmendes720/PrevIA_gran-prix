// src/lib/openai.ts
import OpenAI from "openai";

export const openai = new OpenAI({
  apiKey: process.env.OPENAI_API_KEY,
});

/**
 * Generate embeddings for text using OpenAI
 */
export async function generateEmbedding(text: string): Promise<number[]> {
  const response = await openai.embeddings.create({
    model: "text-embedding-3-small",
    input: text,
  });

  return response.data[0].embedding;
}

/**
 * Chat completion with context
 */
export async function chatWithContext(
  messages: Array<{ role: "user" | "assistant"; content: string }>,
  systemPrompt: string,
  config?: {
    temperature?: number;
    maxTokens?: number;
    model?: string;
  }
) {
  const response = await openai.chat.completions.create({
    model: config?.model || "gpt-4o",
    temperature: config?.temperature ?? 0.7,
    max_tokens: config?.maxTokens || 2000,
    system: systemPrompt,
    messages,
  });

  const content = response.choices[0].message.content;
  const tokenUsage = {
    promptTokens: response.usage?.prompt_tokens || 0,
    completionTokens: response.usage?.completion_tokens || 0,
    totalTokens: response.usage?.total_tokens || 0,
  };

  return {
    content,
    tokenUsage,
    finishReason: response.choices[0].finish_reason,
  };
}

export default openai;

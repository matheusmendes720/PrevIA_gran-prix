// src/lib/embeddings.ts
import { prisma } from "./prisma";
import { generateEmbedding } from "./openai";
import { supabase } from "./supabase";

/**
 * Store embedding with vector for semantic search
 */
export async function storeEmbedding(params: {
  pageId: string;
  sectionId?: string;
  text: string;
  metadata?: Record<string, any>;
}) {
  try {
    // Generate embedding vector
    const embedding = await generateEmbedding(params.text);

    // Store in Prisma with Supabase RPC for vector storage
    const doc = await prisma.contextDocument.create({
      data: {
        pageId: params.pageId,
        sectionId: params.sectionId,
        text: params.text,
        metadata: params.metadata,
      },
    });

    // Store vector in Supabase vector table
    const { error } = await supabase.from("context_documents_vectors").insert({
      id: doc.id,
      embedding: embedding,
      metadata: {
        pageId: params.pageId,
        sectionId: params.sectionId,
        docId: doc.id,
      },
    });

    if (error) {
      console.error("Vector storage error:", error);
      throw error;
    }

    return doc;
  } catch (error) {
    console.error("Embedding storage failed:", error);
    throw error;
  }
}

/**
 * Semantic search using vector similarity
 */
export async function semanticSearch(params: {
  query: string;
  pageId?: string;
  topK?: number;
  threshold?: number;
}) {
  try {
    const queryEmbedding = await generateEmbedding(params.query);

    // Use Supabase RPC for vector similarity search
    const { data, error } = await supabase.rpc("match_documents", {
      query_embedding: queryEmbedding,
      match_threshold: params.threshold || 0.7,
      match_count: params.topK || 5,
      p_page_id: params.pageId || null,
    });

    if (error) {
      console.error("Search error:", error);
      throw error;
    }

    return data || [];
  } catch (error) {
    console.error("Semantic search failed:", error);
    throw error;
  }
}

/**
 * Batch embed and store documents
 */
export async function batchEmbedDocuments(
  documents: Array<{
    pageId: string;
    sectionId?: string;
    text: string;
    metadata?: Record<string, any>;
  }>
) {
  const results = [];

  for (const doc of documents) {
    try {
      const result = await storeEmbedding(doc);
      results.push({ success: true, doc: result });
    } catch (error) {
      results.push({ success: false, error, doc });
    }
  }

  return results;
}

export default {
  storeEmbedding,
  semanticSearch,
  batchEmbedDocuments,
};

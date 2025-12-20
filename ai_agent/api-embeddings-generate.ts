// src/app/api/embeddings/generate/route.ts
import { NextRequest, NextResponse } from "next/server";
import { storeEmbedding, batchEmbedDocuments } from "@/lib/embeddings";

export async function POST(request: NextRequest) {
  try {
    const body = await request.json();
    const { pageId, sectionId, text, documents, metadata } = body;

    // Single embedding
    if (text) {
      const result = await storeEmbedding({
        pageId,
        sectionId,
        text,
        metadata,
      });

      return NextResponse.json(
        { success: true, documentId: result.id },
        { status: 201 }
      );
    }

    // Batch embeddings
    if (documents && Array.isArray(documents)) {
      const results = await batchEmbedDocuments(documents);
      const successful = results.filter((r) => r.success);
      const failed = results.filter((r) => !r.success);

      return NextResponse.json(
        {
          success: failed.length === 0,
          total: documents.length,
          successful: successful.length,
          failed: failed.length,
          results,
        },
        { status: 201 }
      );
    }

    return NextResponse.json(
      { error: "Provide either 'text' or 'documents' parameter" },
      { status: 400 }
    );
  } catch (error: any) {
    console.error("Embedding generation error:", error);
    return NextResponse.json(
      { error: error.message || "Internal server error" },
      { status: 500 }
    );
  }
}

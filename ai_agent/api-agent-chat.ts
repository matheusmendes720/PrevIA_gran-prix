// src/app/api/agent/chat/route.ts
import { NextRequest, NextResponse } from "next/server";
import { handleAgentRequest } from "@/lib/agent";

export async function POST(request: NextRequest) {
  try {
    const body = await request.json();
    const { conversationId, userId, pageSlug, message, topic } = body;

    if (!pageSlug || !message) {
      return NextResponse.json(
        { error: "Missing required fields: pageSlug, message" },
        { status: 400 }
      );
    }

    const response = await handleAgentRequest({
      conversationId,
      userId,
      pageSlug,
      message,
      topic,
    });

    return NextResponse.json(response, { status: 200 });
  } catch (error: any) {
    console.error("Agent chat error:", error);
    return NextResponse.json(
      { error: error.message || "Internal server error" },
      { status: 500 }
    );
  }
}

export async function GET(request: NextRequest) {
  return NextResponse.json(
    { message: "Use POST to send a message to the agent" },
    { status: 405 }
  );
}

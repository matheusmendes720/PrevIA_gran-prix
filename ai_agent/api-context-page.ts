// src/app/api/context/page/[pageId]/route.ts
import { NextRequest, NextResponse } from "next/server";
import { prisma } from "@/lib/prisma";

export async function GET(
  request: NextRequest,
  { params }: { params: { pageId: string } }
) {
  try {
    const page = await prisma.page.findUnique({
      where: { id: params.pageId },
      include: {
        sections: {
          orderBy: { order: "asc" },
        },
        contextDocs: {
          select: {
            id: true,
            text: true,
            metadata: true,
            createdAt: true,
          },
        },
      },
    });

    if (!page) {
      return NextResponse.json({ error: "Page not found" }, { status: 404 });
    }

    return NextResponse.json(page, { status: 200 });
  } catch (error: any) {
    return NextResponse.json(
      { error: error.message || "Internal server error" },
      { status: 500 }
    );
  }
}

// src/app/api/context/create/route.ts
import { NextRequest, NextResponse } from "next/server";
import { prisma } from "@/lib/prisma";
import { storeEmbedding } from "@/lib/embeddings";

export async function POST(request: NextRequest) {
  try {
    const body = await request.json();
    const {
      pageSlug,
      pageTitle,
      sections,
      agentConfig,
    } = body;

    if (!pageSlug) {
      return NextResponse.json(
        { error: "Missing pageSlug" },
        { status: 400 }
      );
    }

    // Create or update page
    const page = await prisma.page.upsert({
      where: { slug: pageSlug },
      update: { title: pageTitle },
      create: {
        slug: pageSlug,
        title: pageTitle || pageSlug,
        content: "",
      },
    });

    // Create sections and embeddings
    const createdSections = [];
    for (const section of sections || []) {
      const sectionRecord = await prisma.section.create({
        data: {
          pageId: page.id,
          title: section.title,
          content: section.content,
          order: section.order || 0,
        },
      });

      // Generate embeddings for section content
      if (section.content) {
        await storeEmbedding({
          pageId: page.id,
          sectionId: sectionRecord.id,
          text: section.content,
          metadata: { title: section.title, type: "section" },
        });
      }

      createdSections.push(sectionRecord);
    }

    // Create or update agent configuration
    if (agentConfig) {
      await prisma.agentConfig.upsert({
        where: { pageSlug },
        update: agentConfig,
        create: {
          pageSlug,
          ...agentConfig,
        },
      });
    }

    return NextResponse.json(
      {
        success: true,
        page,
        sections: createdSections,
        message: "Context created successfully",
      },
      { status: 201 }
    );
  } catch (error: any) {
    console.error("Context creation error:", error);
    return NextResponse.json(
      { error: error.message || "Internal server error" },
      { status: 500 }
    );
  }
}

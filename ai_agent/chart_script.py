
# Create a mermaid flowchart for the system architecture
diagram_code = """
flowchart TD
    A[User Interface<br/>Next.js Pages/Tabs] -->|User requests| B[API Routes<br/>Next.js API Handlers]
    B -->|Query/Mutation| C[Prisma Client<br/>ORM Layer]
    C -->|Database operations| D[(Supabase Database<br/>Vector Embeddings Table)]
    D -->|Data response| C
    C -->|Data response| B
    B -->|Text for processing| E[OpenAI API<br/>Embeddings/Completions]
    E -->|AI-generated results| B
    B -->|Rendered results| A
    A -.->|User feedback| B
    E -.->|Store embeddings| C
"""

# Create the diagram using the helper function
create_mermaid_diagram(diagram_code, 'architecture_flowchart.png', 'architecture_flowchart.svg')

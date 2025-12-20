
# Create a side-by-side architecture comparison diagram using Mermaid

diagram_code = """
flowchart TB
    subgraph current["Current System (Complex) - 600 Lines Code"]
        direction TB
        C1["Next.js Frontend"]
        C2["lib-agent.ts<br/>150 lines"]
        C3["lib-embeddings.ts<br/>80 lines"]
        C4["Prisma ORM"]
        C5["PostgreSQL + Supabase Vector DB"]
        
        C1 --> C2
        C2 --> C3
        C3 --> C4
        C4 --> C5
        
        P1["❌ Multiple services"]
        P2["❌ Manual vector search"]
        P3["❌ Database migrations"]
        P4["❌ Infrastructure mgmt"]
        P5["❌ Vector DB complexity"]
    end
    
    subgraph langbase["Langbase System (Simple) - 50 Lines Code"]
        direction TB
        L1["Next.js Frontend"]
        L2["API Route<br/>30 lines"]
        L3["Langbase Pipes<br/>4 agents"]
        L4["Knowledge Bases<br/>Auto Vector Search"]
        
        L1 --> L2
        L2 --> L3
        L3 --> L4
        
        B1["✓ Single platform"]
        B2["✓ Auto vector search"]
        B3["✓ Zero DB mgmt"]
        B4["✓ Serverless scaling"]
        B5["✓ Auto memory"]
    end
    
    subgraph metrics["Comparison Metrics"]
        direction LR
        M1["Deployment: 7 days → 0.5 days"]
        M2["Cost: $60-90/mo → $0-99/mo"]
        M3["Maintenance: High → None"]
        M4["Services: 3 → 1"]
    end
    
    current ~~~ langbase
    langbase ~~~ metrics
    
    style current fill:#FFCDD2
    style langbase fill:#A5D6A7
    style metrics fill:#B3E5EC
"""

# Use the helper function to create the diagram with theme applied
create_mermaid_diagram(diagram_code, 'architecture_comparison.png', 'architecture_comparison.svg', width=1400, height=1000)

print("Architecture comparison diagram created successfully!")

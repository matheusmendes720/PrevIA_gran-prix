
diagram_code = """
flowchart TB
    subgraph Current["CURRENT STATE: Custom Backend"]
        A1["Next.js Frontend"]
        A2["lib-agent.ts<br/>(150 lines)"]
        A3["lib-embeddings.ts<br/>(80 lines)"]
        A4["lib-openai.ts<br/>(40 lines)"]
        A5["Prisma ORM"]
        A6["Supabase Vector DB"]
        A7["PostgreSQL Database"]
        A8["App/api routes"]
    end
    
    subgraph Pain["PAIN POINTS"]
        P1["600+ lines of<br/>backend code"]
        P2["Complex vector<br/>search"]
        P3["Manual conversation<br/>management"]
        P4["Database schema<br/>maintenance"]
        P5["Infrastructure<br/>to manage"]
        P6["Multiple services<br/>to monitor"]
    end
    
    subgraph Solution["LANGBASE SOLUTION"]
        subgraph Removed["❌ REMOVED"]
            R1["lib-agent.ts"]
            R2["lib-embeddings.ts"]
            R3["Prisma models"]
            R4["Vector DB mgmt"]
            R5["Conversation<br/>storage logic"]
        end
        
        subgraph Simplified["✓ SIMPLIFIED"]
            S1["App/api/agent<br/>(150 → 30 lines)"]
            S2["Database queries"]
            S3["Embedding generation"]
        end
        
        subgraph Added["+ ADDED"]
            N1["Langbase Pipes"]
            N2["Knowledge Bases"]
            N3["Auto conversation<br/>management"]
        end
    end
    
    subgraph Final["FINAL STATE: Langbase Serverless"]
        F1["Next.js Frontend<br/>(Vercel)"]
        F2["Langbase Pipes<br/>(4 agents)"]
        F3["Langbase<br/>Knowledge Bases"]
        F4["Single API endpoint<br/>(30 lines)"]
    end
    
    subgraph Outcome["OUTCOME"]
        O1["60% less code"]
        O2["Zero backend<br/>infrastructure"]
        O3["Same functionality"]
        O4["Production-grade<br/>agents"]
    end
    
    Current --> Pain
    Pain --> Solution
    Solution --> Final
    Final --> Outcome
    
    style Current fill:#ffcdd2
    style Pain fill:#ffcdd2
    style Removed fill:#ffcdd2
    style Simplified fill:#a5d6a7
    style Added fill:#ffeb8a
    style Final fill:#a5d6a7
    style Outcome fill:#a5d6a7
    
    style R1 fill:#ffcdd2,color:#000
    style R2 fill:#ffcdd2,color:#000
    style R3 fill:#ffcdd2,color:#000
    style R4 fill:#ffcdd2,color:#000
    style R5 fill:#ffcdd2,color:#000
    
    style S1 fill:#a5d6a7,color:#000
    style S2 fill:#a5d6a7,color:#000
    style S3 fill:#a5d6a7,color:#000
    
    style N1 fill:#ffeb8a,color:#000
    style N2 fill:#ffeb8a,color:#000
    style N3 fill:#ffeb8a,color:#000
    
    style A1 fill:#b3e5ec,color:#000
    style F1 fill:#b3e5ec,color:#000
"""

# Create the mermaid diagram with theme applied
create_mermaid_diagram(diagram_code, 'migration_flowchart.png', 'migration_flowchart.svg', width=1600, height=1200)

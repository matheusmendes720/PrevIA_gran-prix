"""
Upload Knowledge Base to Langbase Memory
Uploads all documents from MASTER_KNOWLEDGE_INDEX.md to the RAG memory
"""

import os
import sys
from pathlib import Path
from config import get_langbase_client, CONFIG


def get_content_type(file_path: str) -> str:
    """Get MIME content type based on file extension."""
    ext = Path(file_path).suffix.lower()
    # Note: Langbase accepts limited MIME types, using text/plain for most
    content_types = {
        ".md": "text/plain",
        ".json": "text/plain",  # Langbase doesn't accept application/json
        ".txt": "text/plain",
        ".pdf": "application/pdf",
        ".csv": "text/plain",
    }
    return content_types.get(ext, "text/plain")


def upload_knowledge():
    """Upload all knowledge files to Langbase Memory."""
    print("📚 Uploading Knowledge Base to Langbase Memory...\n")
    
    langbase = get_langbase_client()
    memory_name = CONFIG["memory"]["name"]
    knowledge_files = CONFIG["knowledge_files"]
    
    # Get project root (2 levels up from scripts/langbase/)
    project_root = Path(__file__).parent.parent.parent
    
    # Collect all files from all tiers
    all_files = []
    for tier, files in knowledge_files.items():
        for file_path in files:
            all_files.append((tier.upper(), file_path))
    
    print(f"📁 Found {len(all_files)} files to upload\n")
    
    success_count = 0
    error_count = 0
    
    for tier, relative_path in all_files:
        full_path = project_root / relative_path
        
        if not full_path.exists():
            print(f"⚠️  [{tier}] File not found: {relative_path}")
            error_count += 1
            continue
        
        try:
            # Read file content
            with open(full_path, "rb") as f:
                content = f.read()
            
            # Get content type
            content_type = get_content_type(relative_path)
            document_name = Path(relative_path).name
            
            # Upload to memory
            langbase.memories.documents.upload(
                memory_name=memory_name,
                document_name=document_name,
                document=content,
                content_type=content_type,
            )
            
            print(f"✅ [{tier}] Uploaded: {document_name}")
            success_count += 1
            
        except Exception as e:
            error_str = str(e).lower()
            if "already exists" in error_str or "duplicate" in error_str:
                print(f"ℹ️  [{tier}] Already exists: {document_name}")
                success_count += 1
            else:
                print(f"❌ [{tier}] Error uploading {document_name}: {e}")
                error_count += 1
    
    print(f"\n{'='*50}")
    print(f"📊 Upload Summary:")
    print(f"   ✅ Success: {success_count}")
    print(f"   ❌ Errors:  {error_count}")
    print(f"   📁 Total:   {len(all_files)}")
    
    return success_count, error_count


if __name__ == "__main__":
    success, errors = upload_knowledge()
    
    if errors > 0:
        print(f"\n⚠️  Completed with {errors} errors. Check the output above.")
        sys.exit(1)
    else:
        print("\n🎉 Knowledge base uploaded successfully!")
        sys.exit(0)

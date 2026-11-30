from rag.embedding import generate_embedding
from sqlalchemy.orm import Session
from pathlib import Path
from sqlalchemy import text
import re

from backend.database import SessionLocal,IncidentChunk


KNOWLEDGE_BASE=Path("data/knowledge_base")

import re


def split_into_chunks(text, chunk_size=180, overlap=30):

    sections = re.split(r"(?m)^## ", text)

    chunks = []

    for section in sections:

        lines = section.strip().splitlines()

        if not lines:
            continue

        section_title = lines[0].strip()

        if section_title.lower() == "metadata":
            continue

        section_content = "\n".join(lines[1:]).strip()

        if not section_content:
            continue

        content = f"{section_title}\n{section_content}"

        chunks.append({
            "content": content,
            "section": section_title
        })

    return chunks

def extract_document_data(content:str):

    category_pattern=r"(?m)^Category:\s*(.*?)\s*\|\s*Subcategory:\s*(.*?)\s*$"
    keywords_pattern=r"(?m)^Keywords:\s*(.*?)\s*$"

    category_match=re.search(category_pattern,content)
    keywords_match=re.search(keywords_pattern,content)

    if not category_match or not keywords_match:
        raise ValueError("Document metadata is mmissing or invalid")

    category=category_match.group(1).strip()
    subcategory=category_match.group(2).strip()

    keywords=[
        keyword.strip()
        for keyword in keywords_match.group(1).split(",")
    ]

    return {
        "category":category,
        "subcategory":subcategory,
        "keywords":keywords
    }


    
def ingest_documents():
    db=SessionLocal()
    try:
        for file_path in KNOWLEDGE_BASE.glob("*.md"):
            print(f"Processing: {file_path.name}")

            # Remove previously stored chunks from this document

            db.execute(
                        text("""
                            DELETE FROM incident_chunks
                            WHERE metadata ->> 'source' = :source
                        """),
                        {"source": file_path.name}
                    )

            content=file_path.read_text(encoding="utf-8")
            document_metadata = extract_document_data(content)
            chunks=split_into_chunks(content)

            for index,chunk_data in enumerate(chunks):

                chunk_text=chunk_data["content"]
                embedding = generate_embedding(chunk_text)

                chunk=IncidentChunk(
                    content=chunk_text,
                    embedding=embedding,
                    chunk_metadata={
                        "source":file_path.name,
                        "section":chunk_data["section"],
                        "chunk_index":index,
                        **document_metadata
                    }
                )

                db.add(chunk)
        db.commit()
        print("All documents ingested successfully!")

    except Exception:
        db.rollback()
        raise
    finally:
        db.close()  


def store_chunk(content:str,metadata:dict):
    embedding = generate_embedding(content)

    db=SessionLocal()

    try:
        chunk=IncidentChunk(
            content=content,
            embedding=embedding,
            chunk_metadata=metadata
        )
        db.add(chunk)
        db.commit()

        print("Chunk created successfully!")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()





if __name__ == "__main__":
    ingest_documents()

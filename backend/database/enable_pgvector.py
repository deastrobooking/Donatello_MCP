"""
Enable pgvector extension in PostgreSQL
Run this once after database creation
"""
import sys
import os

if __name__ == "__main__":
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    sys.path.insert(0, project_root)

from sqlalchemy import text
from backend.database.connection import engine, Base
from backend.models import User, Dataset, Job, Annotation, Comment
from backend.models.vector_store import DatasetEmbedding, ComplianceCheck


def enable_pgvector():
    """Enable pgvector extension and create all tables"""
    print("Enabling pgvector extension...")
    
    try:
        with engine.connect() as conn:
            # Enable pgvector extension
            conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))
            conn.commit()
            print("✅ pgvector extension enabled")
    except Exception as e:
        print(f"Note: {e}")
        print("Extension may already be enabled or database may not support it")
    
    # Create all tables including vector store
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("✅ All tables created successfully")
    
    # Create indexes for vector similarity search
    print("Creating vector indexes...")
    try:
        with engine.connect() as conn:
            # HNSW index for fast similarity search
            conn.execute(text("""
                CREATE INDEX IF NOT EXISTS dataset_embeddings_embedding_idx 
                ON dataset_embeddings 
                USING hnsw (embedding vector_cosine_ops)
                WITH (m = 16, ef_construction = 64);
            """))
            conn.commit()
            print("✅ Vector indexes created")
    except Exception as e:
        print(f"Note: {e}")
        print("Indexes may already exist")


if __name__ == "__main__":
    enable_pgvector()

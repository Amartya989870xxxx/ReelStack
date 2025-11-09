import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

def init_database():
    conn = psycopg2.connect(os.getenv("DATABASE_URL"))
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reels (
            reel_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            url TEXT NOT NULL,
            user_id TEXT NOT NULL,
            video_path TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status TEXT DEFAULT 'added',
            transcript TEXT,
            summary TEXT,
            keywords TEXT[]
        )
    """)
    
    # Add new metadata columns if they don't exist
    metadata_columns = [
        ("creator_name", "TEXT"),
        ("title", "TEXT"),
        ("thumbnail_url", "TEXT"),
        ("upload_date", "TEXT"),
        ("platform", "TEXT"),
        ("view_count", "INTEGER")
    ]
    
    for column_name, column_type in metadata_columns:
        try:
            cursor.execute(f"""
                ALTER TABLE reels 
                ADD COLUMN IF NOT EXISTS {column_name} {column_type}
            """)
        except Exception as e:
            print(f"Column {column_name} might already exist: {e}")
    
    conn.commit()
    cursor.close()
    conn.close()
    print("Database initialized successfully with metadata columns")

if __name__ == "__main__":
    init_database()

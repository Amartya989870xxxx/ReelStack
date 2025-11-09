#!/usr/bin/env python3
"""
Replit Backend Startup Script
Initializes database, verifies environment, and starts the FastAPI server
"""

import os
import sys
import subprocess
import psycopg2
from psycopg2 import sql

def print_header(text):
    """Print a formatted header"""
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60)

def check_environment():
    """Verify all required environment variables exist"""
    print_header("Checking Environment Variables")
    
    required_secrets = {
        'DATABASE_URL': 'PostgreSQL database connection',
        'GROQ_API_KEY': 'Groq API for transcription & summarization',
        'API_KEY': 'API authentication key'
    }
    
    missing = []
    for secret, description in required_secrets.items():
        if os.getenv(secret):
            print(f"✅ {secret:20} - {description}")
        else:
            print(f"❌ {secret:20} - MISSING!")
            missing.append(secret)
    
    if missing:
        print("\n⚠️  Missing required secrets!")
        print("Please add them in Replit Secrets panel")
        return False
    
    return True

def get_public_url():
    """Get the Replit public URL"""
    domain = os.getenv('REPLIT_DEV_DOMAIN') or os.getenv('REPLIT_DOMAINS')
    if domain:
        return f"https://{domain}"
    return None

def initialize_database():
    """Initialize database schema if not already done"""
    print_header("Initializing Database")
    
    try:
        # Run db_init.py to create tables
        result = subprocess.run(
            [sys.executable, 'db_init.py'],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode == 0:
            print("✅ Database initialized successfully")
            if result.stdout:
                print(f"   {result.stdout.strip()}")
            return True
        else:
            print("❌ Database initialization failed")
            if result.stderr:
                print(f"   Error: {result.stderr}")
            return False
            
    except subprocess.TimeoutExpired:
        print("❌ Database initialization timed out")
        return False
    except Exception as e:
        print(f"❌ Error initializing database: {str(e)}")
        return False

def verify_database():
    """Verify database connection and table existence"""
    print_header("Verifying Database")
    
    try:
        conn = psycopg2.connect(os.getenv('DATABASE_URL'))
        cursor = conn.cursor()
        
        # Check if reels table exists
        cursor.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_name = 'reels'
            );
        """)
        
        result = cursor.fetchone()
        table_exists = result[0] if result else False
        
        if table_exists:
            # Get table info
            cursor.execute("""
                SELECT column_name, data_type 
                FROM information_schema.columns 
                WHERE table_name = 'reels'
                ORDER BY ordinal_position;
            """)
            columns = cursor.fetchall()
            
            print(f"✅ Database connected")
            print(f"✅ 'reels' table exists with {len(columns)} columns:")
            for col_name, col_type in columns:
                print(f"   - {col_name:20} ({col_type})")
            
            cursor.close()
            conn.close()
            return True
        else:
            print("❌ 'reels' table does not exist")
            cursor.close()
            conn.close()
            return False
            
    except Exception as e:
        print(f"❌ Database verification failed: {str(e)}")
        return False

def display_api_info():
    """Display API usage information"""
    print_header("API Information")
    
    public_url = get_public_url()
    api_key = os.getenv('API_KEY')
    
    if public_url:
        print(f"\n🌐 Public URL:")
        print(f"   {public_url}")
        print(f"\n📚 API Documentation:")
        print(f"   {public_url}/docs")
        print(f"\n🔑 API Key (use in x-api-key header):")
        print(f"   {api_key}")
        
        print(f"\n📋 Available Endpoints:")
        print(f"   POST {public_url}/api/v1/reel/add")
        print(f"   POST {public_url}/api/v1/reel/process")
        print(f"   GET  {public_url}/api/v1/reel/{{reel_id}}")
        
        print(f"\n💡 Example Usage:")
        print(f"""
   # Add a reel with auto-download
   curl -X POST "{public_url}/api/v1/reel/add" \\
     -H "Content-Type: application/json" \\
     -H "x-api-key: {api_key}" \\
     -d '{{
       "url": "https://www.youtube.com/shorts/VIDEO_ID",
       "user_id": "user123"
     }}'
""")
    else:
        print("⚠️  Could not determine public URL")
        print("   Check REPLIT_DEV_DOMAIN or REPLIT_DOMAINS environment variable")

def start_server():
    """Start the FastAPI server"""
    print_header("Starting FastAPI Server")
    
    print("🚀 Starting uvicorn on 0.0.0.0:5000...")
    print("   (Press CTRL+C to stop)\n")
    
    try:
        # Start uvicorn server
        subprocess.run([
            sys.executable, '-m', 'uvicorn',
            'main:app',
            '--host', '0.0.0.0',
            '--port', '5000',
            '--reload'
        ])
    except KeyboardInterrupt:
        print("\n\n👋 Server stopped")
        sys.exit(0)

def main():
    """Main startup routine"""
    print("\n🎬 Reel Processing API - Backend Startup")
    print("   Automated startup script for Replit environment\n")
    
    # Step 1: Check environment
    if not check_environment():
        print("\n❌ Startup aborted - missing required secrets")
        sys.exit(1)
    
    # Step 2: Initialize database
    if not initialize_database():
        print("\n⚠️  Database initialization had issues, but continuing...")
    
    # Step 3: Verify database
    if not verify_database():
        print("\n⚠️  Database verification failed")
        response = input("Continue anyway? (y/N): ")
        if response.lower() != 'y':
            print("❌ Startup aborted")
            sys.exit(1)
    
    # Step 4: Display API info
    display_api_info()
    
    # Step 5: Start server
    print("\n" + "="*60)
    input("Press ENTER to start the server...")
    start_server()

if __name__ == '__main__':
    main()

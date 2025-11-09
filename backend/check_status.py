#!/usr/bin/env python3
"""
Backend Status Checker
Quick diagnostic tool to check if everything is configured correctly
"""

import os
import psycopg2
import requests
from datetime import datetime

def print_status(check, passed, message=""):
    """Print colored status"""
    status = "✅" if passed else "❌"
    print(f"{status} {check:40} {message}")

def main():
    print("\n" + "="*70)
    print("  REEL PROCESSING API - STATUS CHECK")
    print("="*70)
    print(f"  Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Check 1: Environment Variables
    print("Environment Variables:")
    print("-" * 70)
    api_key = os.getenv('API_KEY')
    groq_key = os.getenv('GROQ_API_KEY')
    db_url = os.getenv('DATABASE_URL')
    replit_domain = os.getenv('REPLIT_DEV_DOMAIN') or os.getenv('REPLIT_DOMAINS')
    
    print_status("API_KEY", bool(api_key), f"({api_key[:10]}...)" if api_key else "")
    print_status("GROQ_API_KEY", bool(groq_key), f"({groq_key[:10]}...)" if groq_key else "")
    print_status("DATABASE_URL", bool(db_url))
    print_status("REPLIT_DOMAIN", bool(replit_domain), replit_domain if replit_domain else "")
    
    # Check 2: Database Connection
    print("\nDatabase:")
    print("-" * 70)
    try:
        conn = psycopg2.connect(db_url)
        cursor = conn.cursor()
        print_status("PostgreSQL Connection", True)
        
        # Check tables
        cursor.execute("""
            SELECT table_name FROM information_schema.tables 
            WHERE table_schema = 'public'
        """)
        tables = [row[0] for row in cursor.fetchall()]
        print_status("'reels' table exists", 'reels' in tables)
        
        if 'reels' in tables:
            # Check columns
            cursor.execute("""
                SELECT column_name FROM information_schema.columns 
                WHERE table_name = 'reels'
            """)
            columns = [row[0] for row in cursor.fetchall()]
            required_columns = ['reel_id', 'url', 'user_id', 'transcript', 'summary', 
                              'creator_name', 'title', 'thumbnail_url', 'platform']
            missing = [col for col in required_columns if col not in columns]
            print_status("All required columns", len(missing) == 0, 
                        f"Missing: {', '.join(missing)}" if missing else f"{len(columns)} columns")
            
            # Count reels
            cursor.execute("SELECT COUNT(*) FROM reels")
            result = cursor.fetchone()
            count = result[0] if result else 0
            print_status("Reels in database", True, f"{count} reels")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print_status("Database Connection", False, str(e))
    
    # Check 3: API Endpoints
    if replit_domain:
        print("\nAPI Endpoints:")
        print("-" * 70)
        base_url = f"https://{replit_domain}"
        
        try:
            # Check root endpoint
            response = requests.get(base_url, timeout=5)
            print_status("Root endpoint (/)", response.status_code == 200, 
                        f"Status: {response.status_code}")
            
            # Check docs
            response = requests.get(f"{base_url}/docs", timeout=5)
            print_status("API Documentation (/docs)", response.status_code == 200,
                        f"Status: {response.status_code}")
            
            # Test auth with dummy key
            response = requests.post(
                f"{base_url}/api/v1/reel/add",
                json={"url": "test", "user_id": "test"},
                headers={"x-api-key": "invalid-key"},
                timeout=5
            )
            print_status("API Authentication", response.status_code == 401,
                        "Correctly rejecting invalid keys" if response.status_code == 401 else "Warning: Auth might not be working")
            
        except requests.exceptions.RequestException as e:
            print_status("API Accessible", False, str(e))
    
    # Summary
    print("\n" + "="*70)
    print("  QUICK LINKS")
    print("="*70)
    if replit_domain:
        print(f"\n  🌐 API Base URL:     https://{replit_domain}")
        print(f"  📚 Documentation:    https://{replit_domain}/docs")
        print(f"  🔑 API Key:          {api_key}")
    
    print("\n  💡 To start the backend:")
    print("     python start_backend.py   (interactive)")
    print("     ./start_backend.sh        (quick start)")
    print("     Use Replit 'Run' button   (automatic)\n")
    
    print("="*70 + "\n")

if __name__ == '__main__':
    main()

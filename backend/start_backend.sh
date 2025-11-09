#!/bin/bash
#
# Quick Start Script for Replit Backend
# One-command startup for the Reel Processing API
#

echo "🎬 Reel Processing API - Quick Start"
echo "======================================"
echo ""

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check required secrets
echo "Checking environment..."
missing_secrets=0

if [ -z "$DATABASE_URL" ]; then
    echo -e "${RED}❌ DATABASE_URL not set${NC}"
    missing_secrets=1
else
    echo -e "${GREEN}✅ DATABASE_URL${NC}"
fi

if [ -z "$GROQ_API_KEY" ]; then
    echo -e "${RED}❌ GROQ_API_KEY not set${NC}"
    missing_secrets=1
else
    echo -e "${GREEN}✅ GROQ_API_KEY${NC}"
fi

if [ -z "$API_KEY" ]; then
    echo -e "${RED}❌ API_KEY not set${NC}"
    missing_secrets=1
else
    echo -e "${GREEN}✅ API_KEY${NC}"
fi

if [ $missing_secrets -eq 1 ]; then
    echo ""
    echo -e "${RED}Missing required secrets! Please add them in Replit Secrets.${NC}"
    exit 1
fi

# Initialize database
echo ""
echo "Initializing database..."
if python db_init.py; then
    echo -e "${GREEN}✅ Database ready${NC}"
else
    echo -e "${YELLOW}⚠️  Database initialization had issues${NC}"
fi

# Display public URL
echo ""
echo "======================================"
echo "🌐 Your API is accessible at:"
if [ -n "$REPLIT_DEV_DOMAIN" ]; then
    echo -e "${GREEN}https://$REPLIT_DEV_DOMAIN${NC}"
    echo ""
    echo "📚 API Documentation:"
    echo "https://$REPLIT_DEV_DOMAIN/docs"
    echo ""
    echo "🔑 API Key (use in x-api-key header):"
    echo -e "${YELLOW}$API_KEY${NC}"
elif [ -n "$REPLIT_DOMAINS" ]; then
    echo -e "${GREEN}https://$REPLIT_DOMAINS${NC}"
    echo ""
    echo "📚 API Documentation:"
    echo "https://$REPLIT_DOMAINS/docs"
    echo ""
    echo "🔑 API Key (use in x-api-key header):"
    echo -e "${YELLOW}$API_KEY${NC}"
else
    echo -e "${YELLOW}(Public URL not available yet)${NC}"
fi

echo ""
echo "======================================"
echo "🚀 Starting FastAPI server..."
echo ""

# Start the server
exec uvicorn main:app --host 0.0.0.0 --port 5000 --reload

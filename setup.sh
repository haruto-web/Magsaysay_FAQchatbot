#!/bin/bash
# Setup script for Magsaysay Academy FAQ Chatbot
# This script automates the initial setup

echo "🚀 Setting up Magsaysay Academy FAQ Chatbot..."
echo ""

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Create directories
echo -e "${BLUE}Creating directories...${NC}"
mkdir -p documents/pdfs
mkdir -p chroma_data
echo -e "${GREEN}✓ Directories created${NC}"
echo ""

# Setup backend
echo -e "${BLUE}Setting up backend...${NC}"
cd backend

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
else
    echo -e "${YELLOW}Virtual environment already exists${NC}"
fi

# Activate virtual environment
source venv/bin/activate || . venv/Scripts/activate

# Install requirements
echo "Installing Python dependencies..."
pip install -r requirements.txt > /dev/null 2>&1
echo -e "${GREEN}✓ Dependencies installed${NC}"
echo ""

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo -e "${YELLOW}⚠ Please edit .env and add your OpenAI API key${NC}"
else
    echo -e "${YELLOW}Note: .env file already exists${NC}"
fi
echo ""

# Initialize database
echo "Initializing database..."
python -c "from database import init_db; init_db()" 2>/dev/null
echo -e "${GREEN}✓ Database initialized${NC}"
echo ""

cd ..

echo -e "${GREEN}✅ Setup complete!${NC}"
echo ""
echo -e "${BLUE}Next steps:${NC}"
echo "1. Edit backend/.env and add your OpenAI API key"
echo "2. Start backend: cd backend && python main.py"
echo "3. In another terminal, start frontend: cd frontend && python -m http.server 3000"
echo "4. Open http://localhost:3000 in your browser"
echo ""
echo "For more info, see QUICKSTART.md"

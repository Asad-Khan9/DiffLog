#!/bin/bash
# Setup script for AI Documentation Agent

echo "=================================="
echo "🤖 AI Documentation Agent Setup"
echo "=================================="
echo ""

# Check Python version
echo "📋 Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "   Found: Python $python_version"
echo ""

# Install dependencies
echo "📦 Installing dependencies..."
pip install -r requirements.txt
echo ""

# Setup .env file
if [ -f .env ]; then
    echo "⚠️  .env file already exists, skipping..."
else
    echo "🔧 Creating .env file..."
    cp .env.example .env
    echo "   ✅ .env created"
    echo ""
    echo "⚠️  IMPORTANT: Edit .env and add your API key!"
    echo "   nano .env"
    echo ""
fi

# Create .gitignore if not exists
if [ ! -f .gitignore ]; then
    echo "📝 Creating .gitignore..."
    cat > .gitignore << 'EOF'
.env
__pycache__/
*.pyc
snapshots/
diffs/
html_diffs/
logs/
EOF
    echo "   ✅ .gitignore created"
    echo ""
fi

# Create directories
echo "📁 Creating output directories..."
mkdir -p snapshots diffs html_diffs logs
echo "   ✅ Directories ready"
echo ""

echo "=================================="
echo "✅ Setup Complete!"
echo "=================================="
echo ""
echo "Next steps:"
echo "1. Edit .env and add your API key:"
echo "   nano .env"
echo ""
echo "2. Run the test:"
echo "   python smart_devlog.py test_calculator.py --interval 30"
echo ""
echo "3. Edit test_calculator.py in another terminal and see the magic!"
echo ""
echo "Need help? Check QUICKSTART.md or README.md"
echo ""

#!/bin/bash
# Universal Python Cross-Compiler - Linux/macOS

set -e

echo "🚀 Universal Python Cross-Compiler"
echo ""

# Cores
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Mudar para o diretório do script
cd "$(dirname "$0")"

# Verificar Python
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3 não encontrado!${NC}"
    exit 1
fi

echo -e "${GREEN}✓${NC} Python: $(python3 --version)"

# Criar venv se não existir
if [ ! -d "venv" ]; then
    echo "📦 Criando ambiente virtual..."
    python3 -m venv venv
fi

# Ativar venv
source venv/bin/activate

# Instalar pip se necessário
python3 -m pip install --upgrade pip -q

# Executar build
echo ""
python3 build.py "$@"

echo ""
echo -e "${GREEN}✅ Build concluído!${NC}"
echo ""
echo "📁 Arquivos em: $(pwd)/release"


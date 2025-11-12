#!/bin/bash

# Script de Setup com Ambiente Virtual
# ===================================

echo "🏥 Conversor DICOM - Setup com Ambiente Virtual"
echo "=============================================="

VENV_DIR="venv_dicom"
PROJECT_DIR=$(pwd)

# Verifica se Python está instalado
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 não encontrado. Por favor, instale Python 3.8 ou superior."
    exit 1
fi

echo "✅ Python encontrado: $(python3 --version)"

# Cria ambiente virtual se não existir
if [ ! -d "$VENV_DIR" ]; then
    echo "📦 Criando ambiente virtual Python..."
    python3 -m venv $VENV_DIR
    
    if [ $? -ne 0 ]; then
        echo "❌ Falha ao criar ambiente virtual"
        exit 1
    fi
    
    echo "✅ Ambiente virtual criado: $VENV_DIR"
else
    echo "✅ Ambiente virtual já existe: $VENV_DIR"
fi

# Ativa ambiente virtual
echo "🔄 Ativando ambiente virtual..."
source $VENV_DIR/bin/activate

if [ $? -ne 0 ]; then
    echo "❌ Falha ao ativar ambiente virtual"
    exit 1
fi

echo "✅ Ambiente virtual ativado"

# Atualiza pip
echo "🔧 Atualizando pip..."
pip install --upgrade pip

# Instala dependências principais
echo "📦 Instalando dependências Python..."

echo "   📚 Instalando pydicom (leitura de arquivos DICOM)..."
pip install pydicom

echo "   🖼️ Instalando OpenCV (processamento de imagem)..."
pip install opencv-python

echo "   🎨 Instalando Pillow (manipulação de imagem)..."
pip install Pillow

echo "   🔢 Instalando NumPy (computação numérica)..."
pip install numpy

echo "   🧪 Instalando scikit-image (algoritmos de imagem)..."
pip install scikit-image

echo "   📊 Instalando matplotlib (visualização)..."
pip install matplotlib

# Verifica Tesseract
echo "🔍 Verificando Tesseract OCR..."
if command -v tesseract &> /dev/null; then
    echo "✅ Tesseract já instalado"
    pip install pytesseract
else
    echo "⚠️  Tesseract não encontrado. Instalando..."
    
    if [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        if command -v brew &> /dev/null; then
            echo "   🍺 Instalando via Homebrew..."
            brew install tesseract
            pip install pytesseract
        else
            echo "   ⚠️  Homebrew não encontrado."
            echo "   Para melhor detecção de texto, instale Tesseract:"
            echo "   1. Instale Homebrew: /bin/bash -c \"\$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\""
            echo "   2. Execute: brew install tesseract"
        fi
    fi
fi

echo ""
echo "🧪 Testando instalação..."

# Testa importações
python3 -c "
import sys
import importlib

modules = ['pydicom', 'cv2', 'PIL', 'numpy', 'skimage']
failed = []

for module in modules:
    try:
        importlib.import_module(module)
        print(f'✅ {module}')
    except ImportError:
        print(f'❌ {module}')
        failed.append(module)

if failed:
    print(f'\\n⚠️  Módulos com falha: {failed}')
    sys.exit(1)
else:
    print('\\n🎉 Todas as dependências instaladas com sucesso!')
"

if [ $? -eq 0 ]; then
    echo ""
    echo "🎯 Criando estrutura de diretórios..."
    
    # Cria diretórios de exemplo
    mkdir -p exemplos/dicom_entrada
    mkdir -p exemplos/imagens_saida
    mkdir -p exemplos/datasets
    mkdir -p exemplos/metadata
    mkdir -p exemplos/masks
    
    echo "✅ Diretórios criados:"
    echo "   📂 exemplos/dicom_entrada (coloque seus arquivos .dcm aqui)"
    echo "   📂 exemplos/imagens_saida (imagens convertidas)"
    echo "   📂 exemplos/datasets (datasets de teste)"
    echo "   📂 exemplos/metadata (metadados salvos)"
    echo "   📂 exemplos/masks (máscaras de detecção)"
    
    # Cria scripts de ativação
    echo "📜 Criando scripts de conveniência..."
    
    # Script para ativar ambiente
    cat > activate_env.sh << 'EOF'
#!/bin/bash
# Script para ativar o ambiente virtual do conversor DICOM

echo "🔄 Ativando ambiente virtual Python..."
source venv_dicom/bin/activate

if [ $? -eq 0 ]; then
    echo "✅ Ambiente ativado! Agora você pode usar:"
    echo "  python dicom_converter.py arquivo.dcm saida.png"
    echo "  python dicom_converter_advanced.py arquivo.dcm saida.png --save-metadata"
    echo ""
    echo "Para desativar: deactivate"
else
    echo "❌ Falha ao ativar ambiente virtual"
fi
EOF

    chmod +x activate_env.sh
    
    # Script wrapper para conversão
    cat > convert_dicom.sh << 'EOF'
#!/bin/bash
# Script wrapper que ativa o ambiente e executa a conversão

source venv_dicom/bin/activate

if [ $# -eq 0 ]; then
    echo "Uso: $0 arquivo.dcm saida.png [opções]"
    echo ""
    echo "Exemplos:"
    echo "  $0 exame.dcm imagem.png"
    echo "  $0 exame.dcm imagem.jpg --format JPEG"
    echo "  $0 pasta_dicom/ pasta_saida/ --batch"
    exit 1
fi

python dicom_converter.py "$@"
EOF

    chmod +x convert_dicom.sh
    
    # Script wrapper para conversão avançada
    cat > convert_dicom_advanced.sh << 'EOF'
#!/bin/bash
# Script wrapper para conversão avançada

source venv_dicom/bin/activate

if [ $# -eq 0 ]; then
    echo "Uso: $0 arquivo.dcm saida.png [opções]"
    echo ""
    echo "Exemplos:"
    echo "  $0 exame.dcm imagem.png --save-metadata"
    echo "  $0 pasta_dicom/ pasta_saida/ --batch --modality CT"
    exit 1
fi

python dicom_converter_advanced.py "$@"
EOF

    chmod +x convert_dicom_advanced.sh
    
    echo ""
    echo "🎉 Setup concluído com sucesso!"
    echo ""
    echo "📚 Como usar:"
    echo "1. Ative o ambiente virtual:"
    echo "   ./activate_env.sh"
    echo ""
    echo "2. Ou use os scripts wrapper:"
    echo "   ./convert_dicom.sh arquivo.dcm imagem.png"
    echo "   ./convert_dicom_advanced.sh arquivo.dcm imagem.png --save-metadata"
    echo ""
    echo "3. Conversão em lote:"
    echo "   ./convert_dicom.sh exemplos/dicom_entrada exemplos/imagens_saida --batch"
    echo ""
    echo "4. Para sair do ambiente virtual (quando ativado manualmente):"
    echo "   deactivate"
    echo ""
    echo "📁 Coloque seus arquivos DICOM em: exemplos/dicom_entrada/"
    echo "🖼️ Imagens convertidas aparecerão em: exemplos/imagens_saida/"
    echo ""
    echo "🏥 Pronto para converter imagens médicas DICOM!"
    
else
    echo ""
    echo "❌ Falha na instalação. Verifique os erros acima."
    exit 1
fi
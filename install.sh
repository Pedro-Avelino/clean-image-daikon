#!/bin/bash

# Script de Instalação do Conversor DICOM
# ======================================

echo "🏥 Instalando Conversor de DICOM para Imagens Limpas"
echo "=================================================="

# Verifica se Python está instalado
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 não encontrado. Por favor, instale Python 3.8 ou superior."
    exit 1
fi

echo "✅ Python encontrado: $(python3 --version)"

# Verifica se pip está disponível
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 não encontrado. Instalando..."
    python3 -m ensurepip --upgrade
fi

echo "📦 Instalando dependências Python..."

# Atualiza pip
python3 -m pip install --upgrade pip

# Instala bibliotecas principais
echo "   Instalando pydicom (leitura de arquivos DICOM)..."
python3 -m pip install pydicom

echo "   Instalando OpenCV (processamento de imagem)..."
python3 -m pip install opencv-python

echo "   Instalando Pillow (manipulação de imagem)..."
python3 -m pip install Pillow

echo "   Instalando NumPy (computação numérica)..."
python3 -m pip install numpy

echo "   Instalando scikit-image (algoritmos de imagem)..."
python3 -m pip install scikit-image

echo "   Instalando matplotlib (visualização)..."
python3 -m pip install matplotlib

# Instala Tesseract para OCR (opcional, para detecção avançada de texto)
echo "🔍 Verificando Tesseract OCR..."

if command -v tesseract &> /dev/null; then
    echo "✅ Tesseract já instalado"
    python3 -m pip install pytesseract
else
    echo "⚠️  Tesseract não encontrado. Instalando..."
    
    # Detecta o sistema operacional
    if [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        if command -v brew &> /dev/null; then
            echo "   Instalando via Homebrew..."
            brew install tesseract
            python3 -m pip install pytesseract
        else
            echo "   ⚠️  Homebrew não encontrado. Para melhor detecção de texto:"
            echo "   1. Instale Homebrew: /bin/bash -c \"\$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\""
            echo "   2. Execute: brew install tesseract"
            echo "   3. Execute: pip3 install pytesseract"
        fi
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        # Linux
        if command -v apt-get &> /dev/null; then
            sudo apt-get update
            sudo apt-get install -y tesseract-ocr tesseract-ocr-por
            python3 -m pip install pytesseract
        elif command -v yum &> /dev/null; then
            sudo yum install -y tesseract tesseract-langpack-por
            python3 -m pip install pytesseract
        else
            echo "   ⚠️  Sistema de pacotes não reconhecido. Instale tesseract manualmente."
        fi
    fi
fi

echo ""
echo "🧪 Testando instalação..."

# Testa importações principais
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
    print('Execute: pip3 install ' + ' '.join(failed))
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
    
    echo "✅ Diretórios criados:"
    echo "   - exemplos/dicom_entrada (coloque seus arquivos .dcm aqui)"
    echo "   - exemplos/imagens_saida (imagens convertidas aparecerão aqui)"
    echo "   - exemplos/datasets (para datasets de teste)"
    
    echo ""
    echo "📚 Instalação concluída! Como usar:"
    echo ""
    echo "1. Conversão de arquivo único:"
    echo "   python3 dicom_converter.py exemplo.dcm saida.png"
    echo ""
    echo "2. Conversão em lote:"
    echo "   python3 dicom_converter.py exemplos/dicom_entrada exemplos/imagens_saida --batch"
    echo ""
    echo "3. Diferentes formatos:"
    echo "   python3 dicom_converter.py arquivo.dcm saida.jpg --format JPEG"
    echo "   python3 dicom_converter.py arquivo.dcm saida.tiff --format TIFF"
    echo ""
    echo "4. Sem remoção de texto:"
    echo "   python3 dicom_converter.py arquivo.dcm saida.png --no-text-removal"
    echo ""
    echo "5. Executar exemplos:"
    echo "   python3 exemplos.py"
    echo ""
    echo "🏥 Pronto para converter imagens médicas DICOM!"
    
else
    echo ""
    echo "❌ Falha na instalação. Verifique os erros acima."
    exit 1
fi
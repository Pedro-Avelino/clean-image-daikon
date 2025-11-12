#!/bin/bash

# Script de Inicialização Rápida
# ==============================

echo "🏥 Conversor DICOM - Inicialização Rápida"
echo "========================================"

# Verifica se está no diretório correto
if [ ! -f "main.py" ]; then
    echo "❌ Erro: Execute este script no diretório do conversor DICOM"
    exit 1
fi

# Verifica se o ambiente virtual existe
if [ ! -d "venv_dicom" ]; then
    echo "📦 Ambiente virtual não encontrado. Criando..."
    ./setup_venv.sh
    
    if [ $? -ne 0 ]; then
        echo "❌ Falha na criação do ambiente virtual"
        exit 1
    fi
fi

# Ativa o ambiente virtual
echo "🔄 Ativando ambiente virtual..."
source venv_dicom/bin/activate

if [ $? -ne 0 ]; then
    echo "❌ Falha ao ativar ambiente virtual"
    exit 1
fi

echo "✅ Ambiente virtual ativo"

# Cria diretórios se não existirem
mkdir -p exemplos/dicom_entrada
mkdir -p exemplos/imagens_saida
mkdir -p exemplos/metadata
mkdir -p exemplos/masks

echo "📁 Diretórios verificados"

# Inicia o programa principal
echo ""
echo "🚀 Iniciando Conversor DICOM..."
echo "   (Use Ctrl+C para sair a qualquer momento)"
echo ""

python3 main.py

echo ""
echo "👋 Obrigado por usar o Conversor DICOM!"
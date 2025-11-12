# Makefile para o Conversor DICOM
# ===============================

# Variáveis de configuração
PYTHON := python3
PIP := pip3
PROJECT_DIR := $(shell pwd)
EXAMPLES_DIR := exemplos
INPUT_DIR := $(EXAMPLES_DIR)/dicom_entrada
OUTPUT_DIR := $(EXAMPLES_DIR)/imagens_saida

# Cores para saída
RED := \033[0;31m
GREEN := \033[0;32m
YELLOW := \033[0;33m
BLUE := \033[0;34m
NC := \033[0m # No Color

.PHONY: help install test clean convert convert-batch convert-advanced setup-dirs

# Objetivo padrão
help:
	@echo "$(BLUE)🏥 Conversor DICOM para Imagens Limpas$(NC)"
	@echo "====================================="
	@echo ""
	@echo "$(GREEN)Comandos disponíveis:$(NC)"
	@echo "  $(YELLOW)make install$(NC)        - Instala todas as dependências"
	@echo "  $(YELLOW)make test$(NC)           - Executa testes do sistema"
	@echo "  $(YELLOW)make setup-dirs$(NC)     - Cria estrutura de diretórios"
	@echo "  $(YELLOW)make convert$(NC)        - Converte arquivo único (requer INPUT e OUTPUT)"
	@echo "  $(YELLOW)make convert-batch$(NC)  - Converte arquivos em lote"
	@echo "  $(YELLOW)make convert-advanced$(NC) - Conversão avançada com metadados"
	@echo "  $(YELLOW)make clean$(NC)          - Remove arquivos temporários"
	@echo "  $(YELLOW)make help$(NC)           - Mostra esta ajuda"
	@echo ""
	@echo "$(GREEN)Exemplos de uso:$(NC)"
	@echo "  make convert INPUT=arquivo.dcm OUTPUT=imagem.png"
	@echo "  make convert-batch FORMAT=JPEG"
	@echo "  make convert-advanced INPUT=exame.dcm OUTPUT=saida.png"
	@echo ""

# Instalação das dependências
install:
	@echo "$(BLUE)📦 Instalando dependências...$(NC)"
	@$(PYTHON) -m pip install --upgrade pip
	@$(PIP) install -r requirements.txt
	@echo "$(GREEN)✅ Instalação concluída!$(NC)"

# Verificação adicional para macOS
install-macos: install
	@echo "$(BLUE)🍎 Configuração adicional para macOS...$(NC)"
	@if command -v brew >/dev/null 2>&1; then \
		echo "$(YELLOW)Instalando Tesseract via Homebrew...$(NC)"; \
		brew install tesseract; \
		$(PIP) install pytesseract; \
	else \
		echo "$(YELLOW)⚠️  Homebrew não encontrado. Para melhor detecção de texto:$(NC)"; \
		echo "   1. Instale Homebrew: /bin/bash -c \"\$$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\""; \
		echo "   2. Execute: brew install tesseract"; \
	fi
	@echo "$(GREEN)✅ Configuração macOS concluída!$(NC)"

# Configuração de diretórios
setup-dirs:
	@echo "$(BLUE)📁 Criando estrutura de diretórios...$(NC)"
	@mkdir -p $(INPUT_DIR)
	@mkdir -p $(OUTPUT_DIR)
	@mkdir -p $(EXAMPLES_DIR)/datasets
	@mkdir -p $(EXAMPLES_DIR)/metadata
	@mkdir -p $(EXAMPLES_DIR)/masks
	@echo "$(GREEN)✅ Diretórios criados:$(NC)"
	@echo "  📂 $(INPUT_DIR) (coloque seus arquivos .dcm aqui)"
	@echo "  📂 $(OUTPUT_DIR) (imagens convertidas)"
	@echo "  📂 $(EXAMPLES_DIR)/datasets (datasets de teste)"
	@echo "  📂 $(EXAMPLES_DIR)/metadata (metadados salvos)"
	@echo "  📂 $(EXAMPLES_DIR)/masks (máscaras de detecção)"

# Teste do sistema
test: setup-dirs
	@echo "$(BLUE)🧪 Executando testes do sistema...$(NC)"
	@$(PYTHON) test_system.py

# Conversão de arquivo único
convert:
ifndef INPUT
	@echo "$(RED)❌ Erro: Especifique INPUT=arquivo.dcm$(NC)"
	@exit 1
endif
ifndef OUTPUT
	@echo "$(RED)❌ Erro: Especifique OUTPUT=arquivo.png$(NC)"
	@exit 1
endif
	@echo "$(BLUE)🔄 Convertendo arquivo único...$(NC)"
	@echo "  📂 Entrada: $(INPUT)"
	@echo "  📂 Saída: $(OUTPUT)"
	@$(PYTHON) dicom_converter.py $(INPUT) $(OUTPUT) $(if $(FORMAT),--format $(FORMAT))
	@echo "$(GREEN)✅ Conversão concluída!$(NC)"

# Conversão em lote
convert-batch: setup-dirs
	@echo "$(BLUE)🔄 Conversão em lote...$(NC)"
	@echo "  📂 Diretório entrada: $(INPUT_DIR)"
	@echo "  📂 Diretório saída: $(OUTPUT_DIR)"
	@if [ ! "$(shell ls -A $(INPUT_DIR) 2>/dev/null)" ]; then \
		echo "$(YELLOW)⚠️  Diretório de entrada vazio: $(INPUT_DIR)$(NC)"; \
		echo "   Coloque arquivos .dcm em $(INPUT_DIR) e execute novamente"; \
	else \
		$(PYTHON) dicom_converter.py $(INPUT_DIR) $(OUTPUT_DIR) --batch $(if $(FORMAT),--format $(FORMAT)); \
		echo "$(GREEN)✅ Conversão em lote concluída!$(NC)"; \
	fi

# Conversão avançada
convert-advanced: setup-dirs
ifdef INPUT
ifdef OUTPUT
	@echo "$(BLUE)🚀 Conversão avançada - arquivo único...$(NC)"
	@$(PYTHON) dicom_converter_advanced.py $(INPUT) $(OUTPUT) \
		$(if $(FORMAT),--format $(FORMAT)) \
		--save-metadata --save-masks $(if $(MODALITY),--modality $(MODALITY))
else
	@echo "$(RED)❌ Erro: Para arquivo único, especifique INPUT e OUTPUT$(NC)"
	@exit 1
endif
else
	@echo "$(BLUE)🚀 Conversão avançada - lote...$(NC)"
	@if [ ! "$(shell ls -A $(INPUT_DIR) 2>/dev/null)" ]; then \
		echo "$(YELLOW)⚠️  Diretório de entrada vazio: $(INPUT_DIR)$(NC)"; \
	else \
		$(PYTHON) dicom_converter_advanced.py $(INPUT_DIR) $(OUTPUT_DIR) --batch \
			$(if $(FORMAT),--format $(FORMAT)) \
			--save-metadata --save-masks $(if $(MODALITY),--modality $(MODALITY)); \
	fi
endif
	@echo "$(GREEN)✅ Conversão avançada concluída!$(NC)"

# Conversões específicas por modalidade
convert-xray:
	@$(MAKE) convert-advanced MODALITY=CR FORMAT=PNG

convert-ct:
	@$(MAKE) convert-advanced MODALITY=CT FORMAT=TIFF

convert-mri:
	@$(MAKE) convert-advanced MODALITY=MR FORMAT=PNG

convert-ultrasound:
	@$(MAKE) convert-advanced MODALITY=US FORMAT=JPEG

# Exemplos específicos
demo-single:
	@echo "$(BLUE)🎬 Demo: Conversão de arquivo único$(NC)"
	@if [ -f "$(INPUT_DIR)/exemplo.dcm" ]; then \
		$(MAKE) convert INPUT=$(INPUT_DIR)/exemplo.dcm OUTPUT=$(OUTPUT_DIR)/demo_single.png FORMAT=PNG; \
	else \
		echo "$(YELLOW)⚠️  Coloque um arquivo 'exemplo.dcm' em $(INPUT_DIR)$(NC)"; \
	fi

demo-batch:
	@echo "$(BLUE)🎬 Demo: Conversão em lote$(NC)"
	@$(MAKE) convert-batch FORMAT=PNG

demo-advanced:
	@echo "$(BLUE)🎬 Demo: Conversão avançada$(NC)"
	@$(MAKE) convert-advanced FORMAT=PNG

# Limpeza de arquivos
clean:
	@echo "$(BLUE)🧹 Limpando arquivos temporários...$(NC)"
	@find . -type f -name "*.pyc" -delete
	@find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@find . -type f -name "*.log" -delete 2>/dev/null || true
	@rm -f $(EXAMPLES_DIR)/test_*.png 2>/dev/null || true
	@rm -f $(EXAMPLES_DIR)/perf_*.png 2>/dev/null || true
	@rm -f $(EXAMPLES_DIR)/*_mask.png 2>/dev/null || true
	@rm -f $(EXAMPLES_DIR)/*_metadata.txt 2>/dev/null || true
	@echo "$(GREEN)✅ Limpeza concluída!$(NC)"

# Limpeza completa (incluindo saídas)
clean-all: clean
	@echo "$(BLUE)🧹 Limpeza completa...$(NC)"
	@rm -rf $(OUTPUT_DIR)/* 2>/dev/null || true
	@rm -rf $(EXAMPLES_DIR)/metadata/* 2>/dev/null || true
	@rm -rf $(EXAMPLES_DIR)/masks/* 2>/dev/null || true
	@echo "$(GREEN)✅ Limpeza completa concluída!$(NC)"

# Informações do sistema
info:
	@echo "$(BLUE)ℹ️  Informações do Sistema$(NC)"
	@echo "=========================="
	@echo "Python: $(shell $(PYTHON) --version 2>/dev/null || echo 'Não encontrado')"
	@echo "Pip: $(shell $(PIP) --version 2>/dev/null | head -1 || echo 'Não encontrado')"
	@echo "Diretório projeto: $(PROJECT_DIR)"
	@echo "Diretório entrada: $(INPUT_DIR)"
	@echo "Diretório saída: $(OUTPUT_DIR)"
	@echo ""
	@echo "$(GREEN)Dependências instaladas:$(NC)"
	@$(PIP) list | grep -E "(pydicom|opencv|Pillow|numpy|scikit)" 2>/dev/null || echo "Nenhuma dependência encontrada"

# Verificação de saúde do sistema
health-check:
	@echo "$(BLUE)🔍 Verificação de saúde do sistema$(NC)"
	@echo "================================="
	@$(PYTHON) -c "import sys; print(f'Python: {sys.version}')"
	@$(PYTHON) -c "
import importlib
modules = ['pydicom', 'cv2', 'PIL', 'numpy', 'skimage']
for mod in modules:
    try:
        importlib.import_module(mod)
        print(f'✅ {mod}')
    except ImportError:
        print(f'❌ {mod}')
"
	@echo ""
	@if [ -d "$(INPUT_DIR)" ]; then \
		echo "📂 Diretório entrada: ✅ $(shell ls $(INPUT_DIR) | wc -l | tr -d ' ') arquivos"; \
	else \
		echo "📂 Diretório entrada: ❌ não existe"; \
	fi
	@if [ -d "$(OUTPUT_DIR)" ]; then \
		echo "📂 Diretório saída: ✅ $(shell ls $(OUTPUT_DIR) 2>/dev/null | wc -l | tr -d ' ') arquivos"; \
	else \
		echo "📂 Diretório saída: ❌ não existe"; \
	fi

# Instalação rápida (tudo em um comando)
quick-start: install setup-dirs test
	@echo "$(GREEN)🎉 Sistema pronto para uso!$(NC)"
	@echo ""
	@echo "$(BLUE)Próximos passos:$(NC)"
	@echo "1. Coloque arquivos .dcm em: $(INPUT_DIR)"
	@echo "2. Execute: make convert-batch"
	@echo "3. Verifique resultados em: $(OUTPUT_DIR)"
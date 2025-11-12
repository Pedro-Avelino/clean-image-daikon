# 📖 Guia Completo de Uso - Conversor DICOM

## 📋 Índice

1. [Visão Geral](#visão-geral)
2. [Requisitos do Sistema](#requisitos-do-sistema)
3. [Instalação](#instalação)
4. [Como Usar](#como-usar)
   - [Interface Interativa](#interface-interativa)
   - [Linha de Comando (CLI)](#linha-de-comando-cli)
5. [Modalidades Médicas Suportadas](#modalidades-médicas-suportadas)
6. [Formatos de Saída](#formatos-de-saída)
7. [Opções e Parâmetros](#opções-e-parâmetros)
8. [Exemplos Práticos](#exemplos-práticos)
9. [Solução de Problemas](#solução-de-problemas)
10. [Estrutura do Projeto](#estrutura-do-projeto)
11. [Avisos Importantes](#avisos-importantes)

---

## 🎯 Visão Geral

O **Conversor DICOM** é uma ferramenta completa para converter arquivos de imagens médicas no formato DICOM (.dcm) para formatos de imagem padrão (PNG, TIFF, JPEG), com capacidade de remover automaticamente textos, anotações e informações de paciente sobrepostas, preservando apenas o conteúdo clínico da imagem.

### ✨ Principais Funcionalidades

- ✅ **Remoção Automática de Texto**: Remove textos, anotações e informações de paciente usando técnicas avançadas de processamento de imagem
- ✅ **Preservação de Qualidade**: Mantém a qualidade clínica da imagem com modos de normalização configuráveis
- ✅ **Interface Interativa**: Menu intuitivo para facilitar o uso
- ✅ **Linha de Comando**: CLI completa para automação e scripts
- ✅ **Processamento em Lote**: Converte múltiplos arquivos de uma vez
- ✅ **Processamento Especializado**: Algoritmos otimizados para diferentes modalidades médicas (CT, MR, Raio-X, Ultrassom, etc.)
- ✅ **Múltiplos Formatos**: Suporte para PNG, TIFF e JPEG
- ✅ **Metadados**: Extração e salvamento de informações DICOM

---

## 💻 Requisitos do Sistema

### Sistema Operacional
- ✅ macOS (testado)
- ✅ Linux
- ✅ Windows

### Software Necessário
- **Python 3.10 ou superior**
- **pip** (gerenciador de pacotes Python)

### Dependências Python
O projeto utiliza as seguintes bibliotecas (instaladas automaticamente):
- `pydicom` - Leitura de arquivos DICOM
- `opencv-python` - Processamento de imagem
- `Pillow` - Manipulação de imagem
- `numpy` - Computação numérica
- `scikit-image` - Algoritmos avançados de imagem
- `matplotlib` - Visualização
- `pytesseract` - OCR (opcional, para detecção avançada de texto)

---

## 🚀 Instalação

### Método 1: Instalação Automática (Recomendado)

Para macOS e Linux, use o script de instalação automática:

```bash
# Dar permissão de execução
chmod +x install.sh

# Executar instalação
./install.sh
```

O script irá:
1. Verificar se Python está instalado
2. Criar ambiente virtual (opcional)
3. Instalar todas as dependências
4. Verificar a instalação
5. Criar diretórios de exemplo

### Método 2: Instalação Manual

#### Passo 1: Criar Ambiente Virtual (Recomendado)

```bash
# Criar ambiente virtual
python3 -m venv venv_dicom

# Ativar ambiente virtual
# macOS/Linux:
source venv_dicom/bin/activate

# Windows:
venv_dicom\Scripts\activate
```

#### Passo 2: Instalar Dependências

```bash
# Atualizar pip
pip install --upgrade pip

# Instalar dependências
pip install -r requirements.txt
```

#### Passo 3: Verificar Instalação

```bash
# Testar importações
python3 -c "import pydicom, cv2, PIL, numpy, skimage; print('✅ Todas as dependências instaladas!')"
```

### Método 3: Usando setup_venv.sh

```bash
chmod +x setup_venv.sh
./setup_venv.sh
```

---

## 📱 Como Usar

O Conversor DICOM oferece duas formas de uso: **Interface Interativa** (mais fácil) e **Linha de Comando** (mais flexível).

### 🖥️ Interface Interativa

A interface interativa é a forma mais simples de usar o conversor, ideal para usuários que preferem um menu guiado.

#### Iniciar a Interface

```bash
# Com ambiente virtual ativo
python3 main.py

# Ou sem ambiente virtual (se dependências estiverem instaladas globalmente)
python3 main.py
```

#### Menu Principal

Ao executar, você verá o seguinte menu:

```
╔══════════════════════════════════════════════════════════════╗
║                  🏥 CONVERSOR DICOM 🏥                       ║
║          Conversão de Imagens Médicas com IA Limpa          ║
╚══════════════════════════════════════════════════════════════╝

═══════════════ MENU PRINCIPAL ═══════════════

  1. 🔄 Converter Arquivo DICOM
  2. 📁 Conversão em Lote (Pasta)
  3. 🚀 Conversão Avançada (com metadados)
  4. 📊 Informações do Arquivo DICOM
  5. 🧪 Testar Sistema
  6. ⚙️  Configurações
  7. ❓ Ajuda
  0. 🚪 Sair
```

#### Opções do Menu

**1. Converter Arquivo DICOM**
- Converte um único arquivo DICOM
- Permite escolher formato de saída (PNG, TIFF, JPEG)
- Opções de remoção de texto e melhoria de contraste
- Permite personalizar nome do arquivo de saída

**2. Conversão em Lote (Pasta)**
- Converte todos os arquivos DICOM de uma pasta
- Cria pasta de saída automaticamente
- Processa múltiplos arquivos em sequência
- Mostra progresso e estatísticas

**3. Conversão Avançada (com metadados)**
- Conversão com processamento especializado por modalidade
- Opção de salvar metadados DICOM em arquivo JSON
- Opção de salvar máscaras de detecção de texto
- Filtro por modalidade médica (para lote)
- Melhor qualidade para imagens complexas

**4. Informações do Arquivo DICOM**
- Exibe informações detalhadas do arquivo DICOM
- Mostra metadados (modalidade, dimensões, equipamento, etc.)
- Informações de paciente são censuradas por privacidade

**5. Testar Sistema**
- Verifica se todas as dependências estão instaladas
- Testa funcionalidades básicas
- Útil para diagnosticar problemas

**6. Configurações**
- Mostra informações do ambiente
- Lista dependências instaladas
- Permite criar diretórios faltantes
- Opções de manutenção

**7. Ajuda**
- Exibe informações sobre o sistema
- Dicas de uso
- Solução de problemas comuns

#### Como Usar a Interface

1. **Selecionar Arquivo/Pasta**:
   - Digite o caminho completo do arquivo/pasta
   - **OU** arraste o arquivo/pasta para o terminal (macOS/Linux)
   - O sistema remove aspas automaticamente se você arrastar

2. **Escolher Formato**:
   - PNG: Melhor qualidade, sem perda (recomendado)
   - TIFF: Formato médico padrão, compressão LZW
   - JPEG: Menor tamanho, boa qualidade

3. **Opções de Processamento**:
   - **Remover textos**: Remove informações de paciente, datas, anotações
   - **Melhorar contraste**: Ajustes automáticos baseados na modalidade

4. **Aguardar Conversão**: O sistema processa e salva o arquivo

---

### ⌨️ Linha de Comando (CLI)

A linha de comando oferece mais controle e é ideal para automação e scripts.

#### Conversor Básico

```bash
python3 dicom_converter.py <arquivo_entrada> <arquivo_saida> [opções]
```

**Exemplo Básico:**
```bash
# Converter arquivo DICOM para PNG
python3 dicom_converter.py IMAGES/brain.dcm brain.png --format PNG
```

#### Conversor Avançado

```bash
python3 dicom_converter_advanced.py <entrada> <saida> [opções]
```

**Exemplo Avançado:**
```bash
# Conversão avançada com metadados
python3 dicom_converter_advanced.py ct.dcm ct_avancado.png --save-metadata
```

#### Opções da CLI

##### Opções Gerais

| Opção | Descrição | Padrão |
|-------|-----------|--------|
| `--format {PNG,TIFF,JPEG}` | Formato de saída | PNG |
| `--no-text-removal` | Não remover texto | Remover texto |
| `--no-enhancement` | Não melhorar contraste | Melhorar |
| `--norm {auto,keep,percentiles,window,window-expanded}` | Estratégia de normalização | auto |
| `--batch` | Modo lote (pasta) | Arquivo único |

##### Estratégias de Normalização

- **`auto`** (padrão): Detecta automaticamente a melhor estratégia
- **`keep`**: Mantém valores originais (recomendado para DICOM RGB/8-bit)
- **`percentiles`**: Normalização robusta por percentis (remove outliers)
- **`window`**: Respeita WindowCenter/Width do DICOM (ideal para CT)
- **`window-expanded`**: Dobra a janela para destacar mais detalhes (CT)

##### Opções Avançadas

| Opção | Descrição |
|-------|-----------|
| `--save-metadata` | Salva metadados DICOM em JSON |
| `--save-masks` | Salva máscaras de detecção de texto |
| `--filter-modality {CR,CT,MR,US,XA}` | Filtra por modalidade (apenas lote) |
| `--use-specialized` | Usa processamento especializado por modalidade |

#### Exemplos de Uso CLI

**1. Conversão Simples:**
```bash
python3 dicom_converter.py arquivo.dcm saida.png
```

**2. Preservar Visual Original:**
```bash
python3 dicom_converter.py IMAGES/brain.dcm brain.png \
  --format PNG \
  --norm keep \
  --no-enhancement
```

**3. Conversão em Lote:**
```bash
python3 dicom_converter.py pasta_dicoms pasta_saida \
  --format PNG \
  --batch
```

**4. CT com Mais Detalhes:**
```bash
python3 dicom_converter.py ct.dcm ct.png \
  --format PNG \
  --norm window-expanded
```

**5. Conversão Avançada com Metadados:**
```bash
python3 dicom_converter_advanced.py entrada.dcm saida.png \
  --save-metadata \
  --save-masks \
  --use-specialized
```

**6. Lote Avançado com Filtro:**
```bash
python3 dicom_converter_advanced.py pasta_entrada pasta_saida \
  --batch \
  --filter-modality CT \
  --save-metadata
```

---

## 🏥 Modalidades Médicas Suportadas

O conversor possui processamento especializado para diferentes modalidades:

### CR/DX - Radiografia Computadorizada/Digital
- **Características**: Texto geralmente em bordas claras
- **Processamento**: Detecção agressiva de texto, realce de estruturas ósseas
- **Uso**: Raio-X de tórax, ossos, etc.

### CT - Tomografia Computadorizada
- **Características**: Valores Hounsfield, texto menor e uniforme
- **Processamento**: Preserva valores Hounsfield, normalização por janela
- **Uso**: Tomografias de crânio, tórax, abdome, etc.

### MR - Ressonância Magnética
- **Características**: Diferentes sequências, texto em valores específicos
- **Processamento**: Normalização de intensidade, melhoria de contraste suave
- **Uso**: Ressonâncias de crânio, coluna, articulações, etc.

### US - Ultrassom
- **Características**: Muito texto overlay, informações técnicas
- **Processamento**: Detecção agressiva, redução de ruído, preservação de ecogenicidade
- **Uso**: Ultrassons obstétricos, abdominais, etc.

### XA - Angiografia
- **Características**: Contraste de vasos, texto menos agressivo
- **Processamento**: Preservação de vasos, melhoria de contraste
- **Uso**: Angiografias coronárias, cerebrais, etc.

---

## 🖼️ Formatos de Saída

### PNG (Portable Network Graphics)
- ✅ **Melhor qualidade**: Sem perda de dados
- ✅ **Recomendado para**: Análise médica, arquivamento
- ✅ **Tamanho**: Maior que JPEG
- ✅ **Transparência**: Suportada

### TIFF (Tagged Image File Format)
- ✅ **Formato médico padrão**: Amplamente usado em medicina
- ✅ **Compressão LZW**: Boa compressão sem perda
- ✅ **Metadados**: Suporta tags extensas
- ✅ **Recomendado para**: Arquivos médicos formais

### JPEG (Joint Photographic Experts Group)
- ✅ **Menor tamanho**: Boa compressão
- ✅ **Qualidade ajustável**: Pode ter perda
- ✅ **Recomendado para**: Apresentações, visualização rápida
- ⚠️ **Atenção**: Perda de qualidade em compressão alta

---

## ⚙️ Opções e Parâmetros

### Opções de Processamento

#### Remoção de Texto
- **Ativado (padrão)**: Remove automaticamente textos, anotações e informações de paciente
- **Desativado**: Mantém todos os textos originais
- **Técnica**: Usa detecção de bordas, morfologia matemática e inpainting

#### Melhoria de Contraste
- **Ativado (padrão)**: Aplica ajustes automáticos baseados na modalidade
- **Desativado**: Mantém contraste original
- **Técnicas**: Equalização adaptativa, ajuste de janela, normalização

#### Normalização
- **auto**: Detecta automaticamente a melhor estratégia
- **keep**: Mantém valores originais (ideal para DICOM já renderizado)
- **percentiles**: Remove outliers usando percentis
- **window**: Usa WindowCenter/Width do DICOM (CT)
- **window-expanded**: Expande janela para mais detalhes (CT)

### Opções Avançadas

#### Metadados
- Salva informações DICOM em arquivo JSON
- Inclui: modalidade, dimensões, equipamento, parâmetros de aquisição
- Útil para rastreabilidade e análise

#### Máscaras de Detecção
- Salva imagens das máscaras usadas para detectar texto
- Útil para debug e validação
- Formato: PNG em escala de cinza

#### Filtro por Modalidade
- Processa apenas arquivos de uma modalidade específica
- Útil para processar grandes lotes de diferentes tipos
- Modalidades: CR, DX, CT, MR, US, XA

---

## 📚 Exemplos Práticos

### Exemplo 1: Converter Raio-X de Tórax

**Interface Interativa:**
1. Execute `python3 main.py`
2. Escolha opção `1` (Converter Arquivo DICOM)
3. Selecione o arquivo DICOM
4. Escolha formato PNG
5. Ative remoção de texto e melhoria de contraste
6. Aguarde conversão

**CLI:**
```bash
python3 dicom_converter.py torax.dcm torax_limpo.png \
  --format PNG \
  --norm keep
```

### Exemplo 2: Processar Lote de Tomografias

**Interface Interativa:**
1. Execute `python3 main.py`
2. Escolha opção `3` (Conversão Avançada)
3. Selecione pasta com arquivos CT
4. Escolha formato TIFF
5. Ative salvamento de metadados
6. Filtre por modalidade CT
7. Aguarde processamento

**CLI:**
```bash
python3 dicom_converter_advanced.py pasta_ct pasta_saida \
  --batch \
  --format TIFF \
  --filter-modality CT \
  --save-metadata \
  --norm window-expanded
```

### Exemplo 3: Converter Ultrassom Preservando Texto

**Interface Interativa:**
1. Execute `python3 main.py`
2. Escolha opção `1`
3. Selecione arquivo de ultrassom
4. Escolha formato PNG
5. **Desative** remoção de texto (digite 'n')
6. Ative melhoria de contraste
7. Converta

**CLI:**
```bash
python3 dicom_converter.py ultrassom.dcm ultrassom_com_texto.png \
  --format PNG \
  --no-text-removal
```

### Exemplo 4: Análise de Metadados

**Interface Interativa:**
1. Execute `python3 main.py`
2. Escolha opção `4` (Informações do Arquivo DICOM)
3. Selecione arquivo DICOM
4. Visualize informações detalhadas

**CLI (usando pydicom diretamente):**
```bash
python3 -c "import pydicom; ds = pydicom.dcmread('arquivo.dcm'); print(ds)"
```

---

## 🔧 Solução de Problemas

### Problema: "Module not found"

**Solução:**
```bash
# Ative o ambiente virtual
source venv_dicom/bin/activate  # macOS/Linux
# ou
venv_dicom\Scripts\activate  # Windows

# Reinstale dependências
pip install -r requirements.txt
```

### Problema: Imagem muito escura/clara em CT

**Solução:**
```bash
# Use normalização por janela
python3 dicom_converter.py ct.dcm ct.png --norm window

# Ou janela expandida para mais detalhes
python3 dicom_converter.py ct.dcm ct.png --norm window-expanded
```

### Problema: Imagem diferente do visualizador DICOM

**Solução:**
```bash
# Use normalização 'keep' e desative melhorias
python3 dicom_converter.py arquivo.dcm saida.png \
  --norm keep \
  --no-enhancement
```

### Problema: Arquivo não encontrado

**Solução:**
- Verifique o caminho completo
- Use caminhos absolutos: `/caminho/completo/arquivo.dcm`
- No macOS/Linux, arraste o arquivo para o terminal
- Verifique permissões de leitura

### Problema: Erro ao ler DICOM

**Solução:**
- Verifique se o arquivo é um DICOM válido
- Alguns DICOMs podem estar corrompidos
- Tente abrir em outro visualizador DICOM primeiro
- Verifique se o arquivo não está protegido

### Problema: Tesseract não encontrado (opcional)

**Solução:**
```bash
# macOS
brew install tesseract
pip install pytesseract

# Linux (Ubuntu/Debian)
sudo apt-get install tesseract-ocr tesseract-ocr-por

# Linux (CentOS/RHEL)
sudo yum install tesseract tesseract-langpack-por
```

**Nota:** Tesseract é opcional. O sistema funciona sem ele, mas a detecção de texto pode ser menos precisa.

### Problema: Permissão negada

**Solução:**
```bash
# Dar permissão de execução aos scripts
chmod +x install.sh
chmod +x setup_venv.sh
chmod +x main.py
chmod +x dicom_converter.py
```

### Problema: Ambiente virtual não ativo

**Solução:**
```bash
# Verificar se está ativo
which python  # Deve mostrar caminho com 'venv_dicom'

# Ativar manualmente
source venv_dicom/bin/activate  # macOS/Linux
```

---

## 📁 Estrutura do Projeto

```
dicom-converter/
│
├── main.py                      # Interface interativa principal
├── dicom_converter.py           # Conversor básico (CLI)
├── dicom_converter_advanced.py  # Conversor avançado (CLI)
├── medical_processor.py         # Processamento especializado por modalidade
│
├── requirements.txt             # Dependências Python
├── install.sh                   # Script de instalação automática
├── setup_venv.sh                # Script de setup do ambiente virtual
│
├── README.md                    # Documentação geral
├── COMO_USAR.md                 # Este arquivo (guia completo)
│
├── exemplos/                     # Diretórios de exemplo
│   ├── dicom_entrada/           # Coloque arquivos .dcm aqui
│   ├── imagens_saida/           # Imagens convertidas aparecerão aqui
│   ├── metadata/                # Metadados salvos (JSON)
│   └── masks/                   # Máscaras de detecção
│
└── venv_dicom/                  # Ambiente virtual (criado na instalação)
```

### Arquivos Principais

- **`main.py`**: Interface interativa com menu
- **`dicom_converter.py`**: Conversor básico com CLI
- **`dicom_converter_advanced.py`**: Conversor avançado com processamento especializado
- **`medical_processor.py`**: Algoritmos específicos por modalidade médica

---

## ⚠️ Avisos Importantes

### 🏥 Uso Médico

- ⚠️ **Este software é para fins educacionais e de demonstração**
- ⚠️ **Sempre valide os resultados antes de uso clínico**
- ⚠️ **Não use imagens convertidas como substituto do DICOM original para diagnóstico**
- ⚠️ **Mantenha sempre os arquivos DICOM originais**

### 🔒 Privacidade e Segurança

- ✅ O sistema remove automaticamente informações de paciente (PHI)
- ✅ Nomes e IDs são censurados na visualização de metadados
- ⚠️ **Sempre verifique se informações sensíveis foram removidas**
- ⚠️ **Cumpra regulamentações de privacidade (LGPD, HIPAA, etc.)**
- ⚠️ **Não compartilhe imagens médicas sem autorização**

### 📊 Qualidade da Imagem

- ✅ O sistema preserva qualidade clínica
- ⚠️ **Sempre compare com o original antes de usar**
- ⚠️ **Algumas informações podem ser perdidas na conversão**
- ⚠️ **Use PNG ou TIFF para máxima qualidade**

### 🔄 Backup

- ✅ **Sempre mantenha backup dos arquivos DICOM originais**
- ✅ **Não delete os arquivos originais após conversão**
- ✅ **Armazene conversões em local seguro**

### 📝 Licenciamento

- Verifique a licença do projeto antes de uso comercial
- Respeite licenças das bibliotecas utilizadas
- Alguns DICOMs podem ter restrições de uso

---

## 📞 Suporte e Contribuições

### Dúvidas Comuns

**P: Posso usar para fins comerciais?**
R: Verifique a licença do projeto. Para uso comercial, consulte os desenvolvedores.

**P: O sistema funciona com todos os tipos de DICOM?**
R: Funciona com a maioria dos DICOMs padrão. Alguns formatos proprietários podem ter limitações.

**P: Posso processar milhares de arquivos?**
R: Sim, use o modo lote. Para grandes volumes, considere processar em lotes menores.

**P: Como melhorar a detecção de texto?**
R: Use o conversor avançado (`dicom_converter_advanced.py`) que tem algoritmos mais sofisticados.

**P: Posso personalizar os algoritmos?**
R: Sim, edite `medical_processor.py` para ajustar parâmetros por modalidade.

---

## 🎓 Recursos Adicionais

### Documentação DICOM
- [DICOM Standard](https://www.dicomstandard.org/)
- [pydicom Documentation](https://pydicom.github.io/)

### Processamento de Imagem
- [OpenCV Documentation](https://docs.opencv.org/)
- [scikit-image Documentation](https://scikit-image.org/)

### Boas Práticas
- Sempre valide conversões visualmente
- Mantenha logs de processamento
- Documente parâmetros usados
- Faça backup regularmente

---

## 📝 Changelog e Versão

**Versão Atual**: 1.0
**Data**: Outubro 2025

### Funcionalidades Principais
- ✅ Conversão DICOM para PNG/TIFF/JPEG
- ✅ Remoção automática de texto
- ✅ Interface interativa
- ✅ CLI completa
- ✅ Processamento em lote
- ✅ Processamento especializado por modalidade
- ✅ Extração de metadados
- ✅ Suporte multiplataforma

---

## 🎉 Conclusão

Este guia cobre todas as funcionalidades principais do Conversor DICOM. Para mais informações, consulte o `README.md` ou execute `python3 main.py` e escolha a opção "Ajuda" no menu.

**Boa conversão! 🏥✨**


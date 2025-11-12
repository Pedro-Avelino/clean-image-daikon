# Conversor DICOM (CLI + Interface Interativa)

Ferramenta para converter arquivos DICOM (.dcm) em PNG/TIFF/JPEG e remover textos/anotações sobrepostas preservando o conteúdo clínico.

- Remoção automática de texto (inpainting)
- Preservação de qualidade (modos de normalização configuráveis)
- Interface interativa (menu) e CLI direta
- Suporte a lote e formatos PNG/TIFF/JPEG

## Requisitos

- macOS/Linux/Windows
- Python 3.10+

## Instalação (com ambiente virtual)

```bash
# Clonar o projeto (se aplicável)
# git clone <repo>
# cd dicom-converter

# (opcional) Criar e ativar ambiente virtual
python3 -m venv venv_dicom
source venv_dicom/bin/activate  # Windows: venv_dicom\\Scripts\\activate

# Instalar dependências
pip install -r requirements.txt
```

Se preferir script automático (macOS/Linux):
```bash
chmod +x setup_venv.sh
./setup_venv.sh
```

## Executar (Interface Interativa)

```bash
# Dentro da pasta do projeto (e, se possível, com venv ativo)
python3 main.py
```

No menu, escolha:
- 1: Converter arquivo DICOM
- 2: Conversão em lote (pasta)
- 3: Conversão avançada (com metadados)

Dicas:
- Para DICOM RGB/8-bit (geralmente exames já renderizados): desative "Melhorar contraste" para manter a aparência idêntica ao visualizador.
- Para CT em escala de cinza (HU), use a conversão avançada e ajuste a normalização (window / window-expanded) se necessário.

## Executar (CLI direta)

Converter um arquivo:
```bash
python3 dicom_converter.py path/arquivo.dcm saida.png --format PNG
```

Opções importantes:
- `--no-text-removal`: não remover texto
- `--no-enhancement`: não aplicar ajustes de contraste/nitidez
- `--norm {auto,keep,percentiles,window,window-expanded}`: estratégia de normalização
  - `auto` (padrão): detecta e decide
  - `keep`: mantém os valores originais (recomendado para DICOM RGB/8-bit)
  - `percentiles`: normalização robusta por percentis
  - `window`: respeita WindowCenter/Width do DICOM (CT)
  - `window-expanded`: dobra a janela para destacar mais detalhes (CT)

Exemplos:
```bash
# Preservar visual original e apenas remover texto
python3 dicom_converter.py IMAGES/brain.dcm brain.png --format PNG --norm keep --no-enhancement

# Converter em lote uma pasta inteira para PNG
python3 dicom_converter.py pasta_dicoms pasta_saida --format PNG --batch

# CT com mais detalhes
python3 dicom_converter.py ct.dcm ct.png --format PNG --norm window-expanded
```

## Estrutura mínima de arquivos

- `main.py` — interface interativa (menu)
- `dicom_converter.py` — conversor básico (CLI)
- `dicom_converter_advanced.py` — conversor avançado com metadados
- `medical_processor.py` — algoritmos específicos por modalidade
- `requirements.txt` — dependências
- `setup_venv.sh` — instalação automatizada (opcional)

## Solução de Problemas

- "Module not found": ative o venv e rode `pip install -r requirements.txt`
- Saída muito escura/clara em CT: use `--norm window` ou `--norm window-expanded`
- Imagem diferente do visualizador: tente `--norm keep` e `--no-enhancement`

## Aviso

Use as imagens convertidas apenas para fins educacionais/demonstração. Para uso clínico, valide os resultados e respeite a privacidade do paciente (PHI).
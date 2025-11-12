#!/usr/bin/env python3
"""
Conversor DICOM - Interface Interativa
====================================

Interface principal do conversor DICOM com menu interativo
e funcionalidades completas para conversão de imagens médicas.

Autor: Sistema de Processamento de Imagens Médicas
Data: Outubro 2025
"""

import os
import sys
import time
import glob
import shutil
from pathlib import Path
from typing import List, Optional, Tuple

# Adiciona o diretório atual ao path para importar módulos locais
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Cores para interface
class Colors:
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    END = '\033[0m'

def print_header():
    """Exibe cabeçalho do programa."""
    os.system('clear' if os.name == 'posix' else 'cls')
    
    print(f"{Colors.CYAN}{Colors.BOLD}")
    print("╔══════════════════════════════════════════════════════════════╗")
    print("║                  🏥 CONVERSOR DICOM 🏥                       ║")
    print("║          Conversão de Imagens Médicas com IA Limpa          ║")
    print("╚══════════════════════════════════════════════════════════════╝")
    print(f"{Colors.END}")
    
    print(f"{Colors.YELLOW}📋 Remove textos e anotações preservando qualidade clínica{Colors.END}")
    print(f"{Colors.YELLOW}🎯 Suporte: PNG, TIFF, JPEG | Modalidades: CT, MR, CR, US, XA{Colors.END}")
    print()

def print_menu():
    """Exibe menu principal."""
    print(f"{Colors.BLUE}{Colors.BOLD}═══════════════ MENU PRINCIPAL ═══════════════{Colors.END}")
    print()
    print(f"  {Colors.GREEN}1.{Colors.END} 🔄 Converter Arquivo DICOM")
    print(f"  {Colors.GREEN}2.{Colors.END} 📁 Conversão em Lote (Pasta)")
    print(f"  {Colors.GREEN}3.{Colors.END} 🚀 Conversão Avançada (com metadados)")
    print(f"  {Colors.GREEN}4.{Colors.END} 📊 Informações do Arquivo DICOM")
    print(f"  {Colors.GREEN}5.{Colors.END} 🧪 Testar Sistema")
    print(f"  {Colors.GREEN}6.{Colors.END} ⚙️  Configurações")
    print(f"  {Colors.GREEN}7.{Colors.END} ❓ Ajuda")
    print(f"  {Colors.GREEN}0.{Colors.END} 🚪 Sair")
    print()
    print(f"{Colors.BLUE}═══════════════════════════════════════════════{Colors.END}")

def get_user_choice() -> str:
    """Obtém escolha do usuário."""
    try:
        choice = input(f"{Colors.CYAN}➤ Digite sua opção: {Colors.END}").strip()
        return choice
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}⚠️  Programa interrompido pelo usuário.{Colors.END}")
        sys.exit(0)

def get_file_path(prompt: str = "Digite o caminho do arquivo DICOM") -> Optional[str]:
    """
    Obtém caminho do arquivo do usuário com suporte a drag & drop.
    
    Args:
        prompt: Mensagem para o usuário
        
    Returns:
        Caminho do arquivo ou None se cancelado
    """
    print(f"\n{Colors.YELLOW}📂 {prompt}:{Colors.END}")
    print(f"  {Colors.CYAN}• Digite o caminho completo{Colors.END}")
    print(f"  {Colors.CYAN}• Ou arraste o arquivo para o terminal{Colors.END}")
    print(f"  {Colors.CYAN}• Digite 'cancelar' para voltar ao menu{Colors.END}")
    
    while True:
        try:
            file_path = input(f"{Colors.GREEN}➤ Arquivo: {Colors.END}").strip()
            
            if file_path.lower() in ['cancelar', 'cancel', 'c', '']:
                return None
            
            # Remove aspas se o usuário arrastar o arquivo (macOS/Linux adiciona aspas)
            file_path = file_path.strip('"').strip("'")
            
            # Expande ~ para home directory
            file_path = os.path.expanduser(file_path)
            
            # Verifica se arquivo existe
            if not os.path.exists(file_path):
                print(f"{Colors.RED}❌ Arquivo não encontrado: {file_path}{Colors.END}")
                print(f"{Colors.YELLOW}💡 Dica: Arraste o arquivo para o terminal ou digite o caminho completo{Colors.END}")
                continue
            
            # Verifica se é arquivo (não pasta)
            if not os.path.isfile(file_path):
                print(f"{Colors.RED}❌ O caminho é uma pasta, não um arquivo{Colors.END}")
                continue
            
            # Verifica extensão DICOM
            valid_extensions = ['.dcm', '.dicom', '.dic']
            file_ext = os.path.splitext(file_path)[1].lower()
            
            if file_ext not in valid_extensions:
                print(f"{Colors.YELLOW}⚠️  Arquivo não tem extensão DICOM típica (.dcm, .dicom, .dic){Colors.END}")
                proceed = input(f"{Colors.CYAN}Continuar mesmo assim? (s/N): {Colors.END}").lower()
                if proceed not in ['s', 'sim', 'y', 'yes']:
                    continue
            
            return file_path
            
        except KeyboardInterrupt:
            print(f"\n{Colors.YELLOW}⚠️  Operação cancelada{Colors.END}")
            return None

def get_directory_path(prompt: str = "Digite o caminho da pasta") -> Optional[str]:
    """Obtém caminho da pasta do usuário."""
    print(f"\n{Colors.YELLOW}📁 {prompt}:{Colors.END}")
    print(f"  {Colors.CYAN}• Digite o caminho completo da pasta{Colors.END}")
    print(f"  {Colors.CYAN}• Ou arraste a pasta para o terminal{Colors.END}")
    print(f"  {Colors.CYAN}• Digite 'cancelar' para voltar ao menu{Colors.END}")
    
    while True:
        try:
            dir_path = input(f"{Colors.GREEN}➤ Pasta: {Colors.END}").strip()
            
            if dir_path.lower() in ['cancelar', 'cancel', 'c', '']:
                return None
            
            # Remove aspas
            dir_path = dir_path.strip('"').strip("'")
            dir_path = os.path.expanduser(dir_path)
            
            if not os.path.exists(dir_path):
                print(f"{Colors.RED}❌ Pasta não encontrada: {dir_path}{Colors.END}")
                continue
            
            if not os.path.isdir(dir_path):
                print(f"{Colors.RED}❌ O caminho é um arquivo, não uma pasta{Colors.END}")
                continue
            
            # Verifica se há arquivos DICOM na pasta
            dicom_files = []
            for ext in ['*.dcm', '*.dicom', '*.dic']:
                dicom_files.extend(glob.glob(os.path.join(dir_path, ext)))
                dicom_files.extend(glob.glob(os.path.join(dir_path, ext.upper())))
            
            if not dicom_files:
                print(f"{Colors.YELLOW}⚠️  Nenhum arquivo DICOM encontrado na pasta{Colors.END}")
                proceed = input(f"{Colors.CYAN}Continuar mesmo assim? (s/N): {Colors.END}").lower()
                if proceed not in ['s', 'sim', 'y', 'yes']:
                    continue
            else:
                print(f"{Colors.GREEN}✅ Encontrados {len(dicom_files)} arquivos DICOM{Colors.END}")
            
            return dir_path
            
        except KeyboardInterrupt:
            print(f"\n{Colors.YELLOW}⚠️  Operação cancelada{Colors.END}")
            return None

def choose_output_format() -> str:
    """Permite escolha do formato de saída."""
    print(f"\n{Colors.YELLOW}🎨 Escolha o formato de saída:{Colors.END}")
    print(f"  {Colors.GREEN}1.{Colors.END} PNG (Sem perda, melhor qualidade)")
    print(f"  {Colors.GREEN}2.{Colors.END} TIFF (Arquivo médico, compressão LZW)")
    print(f"  {Colors.GREEN}3.{Colors.END} JPEG (Menor tamanho, boa qualidade)")
    
    while True:
        choice = input(f"{Colors.CYAN}➤ Formato (1-3) [padrão: PNG]: {Colors.END}").strip()
        
        if choice == '' or choice == '1':
            return 'PNG'
        elif choice == '2':
            return 'TIFF'
        elif choice == '3':
            return 'JPEG'
        else:
            print(f"{Colors.RED}❌ Opção inválida. Digite 1, 2 ou 3{Colors.END}")

def choose_processing_options() -> Tuple[bool, bool]:
    """Permite escolha das opções de processamento."""
    print(f"\n{Colors.YELLOW}⚙️  Opções de processamento:{Colors.END}")
    
    # Remoção de texto
    print(f"\n{Colors.CYAN}🧹 Remover textos e anotações?{Colors.END}")
    print("  (Remove informações de paciente, datas, anotações)")
    remove_text = input(f"  (S/n): {Colors.END}").lower() not in ['n', 'no', 'não']
    
    # Melhoria de contraste
    print(f"\n{Colors.CYAN}🎨 Melhorar contraste e qualidade?{Colors.END}")
    print("  (Ajustes automáticos baseados na modalidade)")
    enhance = input(f"  (S/n): {Colors.END}").lower() not in ['n', 'no', 'não']
    
    return remove_text, enhance

def check_dependencies() -> bool:
    """Verifica se as dependências estão instaladas."""
    print(f"{Colors.YELLOW}🔍 Verificando dependências...{Colors.END}")
    
    required_modules = ['pydicom', 'cv2', 'PIL', 'numpy', 'skimage']
    missing_modules = []
    
    for module in required_modules:
        try:
            __import__(module)
            print(f"  ✅ {module}")
        except ImportError:
            print(f"  ❌ {module}")
            missing_modules.append(module)
    
    if missing_modules:
        print(f"\n{Colors.RED}❌ Dependências faltando: {missing_modules}{Colors.END}")
        print(f"{Colors.YELLOW}💡 Execute o setup: ./setup_venv.sh{Colors.END}")
        return False
    
    print(f"\n{Colors.GREEN}✅ Todas as dependências estão instaladas!{Colors.END}")
    return True

def convert_single_file():
    """Converte um único arquivo DICOM."""
    print_header()
    print(f"{Colors.BLUE}{Colors.BOLD}🔄 CONVERSÃO DE ARQUIVO ÚNICO{Colors.END}")
    
    # Verifica dependências
    if not check_dependencies():
        input(f"\n{Colors.CYAN}Pressione Enter para voltar ao menu...{Colors.END}")
        return
    
    # Obtém arquivo de entrada
    input_file = get_file_path("Selecione o arquivo DICOM para converter")
    if not input_file:
        return
    
    # Escolhe formato e opções
    output_format = choose_output_format()
    remove_text, enhance = choose_processing_options()
    
    # Gera nome do arquivo de saída
    base_name = os.path.splitext(os.path.basename(input_file))[0]
    output_file = f"{base_name}_convertido.{output_format.lower()}"
    
    # Permite personalizar nome de saída
    print(f"\n{Colors.YELLOW}📝 Nome do arquivo de saída:{Colors.END}")
    custom_name = input(f"{Colors.GREEN}➤ [{output_file}]: {Colors.END}").strip()
    if custom_name:
        output_file = custom_name
        if not output_file.endswith(f'.{output_format.lower()}'):
            output_file += f'.{output_format.lower()}'
    
    # Realiza conversão
    print(f"\n{Colors.BLUE}🔄 Iniciando conversão...{Colors.END}")
    print(f"  📂 Entrada: {input_file}")
    print(f"  📁 Saída: {output_file}")
    print(f"  🎨 Formato: {output_format}")
    print(f"  🧹 Remover texto: {'Sim' if remove_text else 'Não'}")
    print(f"  ✨ Melhorar qualidade: {'Sim' if enhance else 'Não'}")
    
    try:
        # Importa conversor
        from dicom_converter import DicomConverter
        
        # Cria conversor
        converter = DicomConverter(
            enhance_contrast=enhance,
            remove_text=remove_text
        )
        
        # Converte
        success = converter.convert_dicom_to_image(
            input_file, output_file, output_format
        )
        
        if success:
            print(f"\n{Colors.GREEN}🎉 Conversão concluída com sucesso!{Colors.END}")
            print(f"  📁 Arquivo salvo: {output_file}")
            
            # Mostra informações do arquivo
            if os.path.exists(output_file):
                size = os.path.getsize(output_file)
                print(f"  📊 Tamanho: {size:,} bytes ({size/1024/1024:.2f} MB)")
        else:
            print(f"\n{Colors.RED}❌ Falha na conversão{Colors.END}")
            
    except ImportError as e:
        print(f"\n{Colors.RED}❌ Erro: Módulos não encontrados - {e}{Colors.END}")
        print(f"{Colors.YELLOW}💡 Execute: ./setup_venv.sh{Colors.END}")
    except Exception as e:
        print(f"\n{Colors.RED}❌ Erro na conversão: {e}{Colors.END}")
    
    input(f"\n{Colors.CYAN}Pressione Enter para continuar...{Colors.END}")

def convert_batch():
    """Converte múltiplos arquivos em lote."""
    print_header()
    print(f"{Colors.BLUE}{Colors.BOLD}📁 CONVERSÃO EM LOTE{Colors.END}")
    
    # Verifica dependências
    if not check_dependencies():
        input(f"\n{Colors.CYAN}Pressione Enter para voltar ao menu...{Colors.END}")
        return
    
    # Obtém pasta de entrada
    input_dir = get_directory_path("Selecione a pasta com arquivos DICOM")
    if not input_dir:
        return
    
    # Pasta de saída
    default_output = os.path.join(os.path.dirname(input_dir), f"{os.path.basename(input_dir)}_convertido")
    print(f"\n{Colors.YELLOW}📁 Pasta de saída:{Colors.END}")
    output_dir = input(f"{Colors.GREEN}➤ [{default_output}]: {Colors.END}").strip()
    if not output_dir:
        output_dir = default_output
    
    # Escolhe formato e opções
    output_format = choose_output_format()
    remove_text, enhance = choose_processing_options()
    
    # Cria pasta de saída
    os.makedirs(output_dir, exist_ok=True)
    
    # Realiza conversão
    print(f"\n{Colors.BLUE}🔄 Iniciando conversão em lote...{Colors.END}")
    print(f"  📂 Pasta entrada: {input_dir}")
    print(f"  📁 Pasta saída: {output_dir}")
    
    try:
        from dicom_converter import DicomConverter
        
        converter = DicomConverter(
            enhance_contrast=enhance,
            remove_text=remove_text
        )
        
        converted_files = converter.batch_convert(
            input_dir, output_dir, output_format
        )
        
        print(f"\n{Colors.GREEN}🎉 Conversão em lote concluída!{Colors.END}")
        print(f"  📊 {len(converted_files)} arquivos processados")
        print(f"  📁 Arquivos salvos em: {output_dir}")
        
    except ImportError as e:
        print(f"\n{Colors.RED}❌ Erro: Módulos não encontrados - {e}{Colors.END}")
        print(f"{Colors.YELLOW}💡 Execute: ./setup_venv.sh{Colors.END}")
    except Exception as e:
        print(f"\n{Colors.RED}❌ Erro na conversão: {e}{Colors.END}")
    
    input(f"\n{Colors.CYAN}Pressione Enter para continuar...{Colors.END}")

def convert_advanced():
    """Conversão avançada com metadados e máscaras."""
    print_header()
    print(f"{Colors.BLUE}{Colors.BOLD}🚀 CONVERSÃO AVANÇADA{Colors.END}")
    
    # Verifica dependências
    if not check_dependencies():
        input(f"\n{Colors.CYAN}Pressione Enter para voltar ao menu...{Colors.END}")
        return
    
    # Obtém arquivo ou pasta
    print(f"{Colors.YELLOW}📂 Tipo de entrada:{Colors.END}")
    print(f"  {Colors.GREEN}1.{Colors.END} Arquivo único")
    print(f"  {Colors.GREEN}2.{Colors.END} Pasta (lote)")
    
    while True:
        choice = input(f"{Colors.CYAN}➤ Escolha (1-2): {Colors.END}").strip()
        if choice in ['1', '2']:
            break
        print(f"{Colors.RED}❌ Opção inválida{Colors.END}")
    
    is_batch = choice == '2'
    
    if is_batch:
        input_path = get_directory_path("Selecione a pasta com arquivos DICOM")
        if not input_path:
            return
        
        default_output = os.path.join(os.path.dirname(input_path), f"{os.path.basename(input_path)}_avancado")
        print(f"\n{Colors.YELLOW}📁 Pasta de saída:{Colors.END}")
        output_path = input(f"{Colors.GREEN}➤ [{default_output}]: {Colors.END}").strip()
        if not output_path:
            output_path = default_output
    else:
        input_path = get_file_path("Selecione o arquivo DICOM para converter")
        if not input_path:
            return
        
        base_name = os.path.splitext(os.path.basename(input_path))[0]
        output_path = f"{base_name}_avancado.png"
        
        print(f"\n{Colors.YELLOW}📝 Nome do arquivo de saída:{Colors.END}")
        custom_name = input(f"{Colors.GREEN}➤ [{output_path}]: {Colors.END}").strip()
        if custom_name:
            output_path = custom_name
    
    # Escolhe formato e opções avançadas
    output_format = choose_output_format()
    remove_text, enhance = choose_processing_options()
    
    # Opções avançadas
    print(f"\n{Colors.YELLOW}🔬 Opções avançadas:{Colors.END}")
    save_metadata = input(f"{Colors.CYAN}Salvar metadados DICOM? (S/n): {Colors.END}").lower() not in ['n', 'no', 'não']
    save_masks = input(f"{Colors.CYAN}Salvar máscaras de detecção? (S/n): {Colors.END}").lower() not in ['n', 'no', 'não']
    
    # Filtro por modalidade (apenas para lote)
    modality_filter = None
    if is_batch:
        print(f"\n{Colors.YELLOW}🏥 Filtrar por modalidade (opcional):{Colors.END}")
        print(f"  {Colors.GREEN}1.{Colors.END} Todas")
        print(f"  {Colors.GREEN}2.{Colors.END} CR/DX (Raio-X)")
        print(f"  {Colors.GREEN}3.{Colors.END} CT (Tomografia)")
        print(f"  {Colors.GREEN}4.{Colors.END} MR (Ressonância)")
        print(f"  {Colors.GREEN}5.{Colors.END} US (Ultrassom)")
        
        mod_choice = input(f"{Colors.CYAN}➤ Modalidade (1-5) [1]: {Colors.END}").strip()
        modalities = {'2': 'CR', '3': 'CT', '4': 'MR', '5': 'US'}
        modality_filter = modalities.get(mod_choice)
    
    # Realiza conversão
    print(f"\n{Colors.BLUE}🔄 Iniciando conversão avançada...{Colors.END}")
    print(f"  📂 Entrada: {input_path}")
    print(f"  📁 Saída: {output_path}")
    if modality_filter:
        print(f"  🏥 Modalidade: {modality_filter}")
    
    try:
        from dicom_converter_advanced import AdvancedDicomConverter
        
        converter = AdvancedDicomConverter(
            enhance_contrast=enhance,
            remove_text=remove_text,
            use_specialized_processing=True
        )
        
        if is_batch:
            converted_files = converter.batch_convert_advanced(
                input_dir=input_path,
                output_dir=output_path,
                output_format=output_format,
                save_metadata=save_metadata,
                save_masks=save_masks,
                filter_modality=modality_filter
            )
            
            print(f"\n{Colors.GREEN}🎉 Conversão avançada concluída!{Colors.END}")
            print(f"  📊 {len(converted_files)} arquivos processados")
        else:
            success = converter.convert_dicom_advanced(
                dicom_path=input_path,
                output_path=output_path,
                output_format=output_format,
                save_metadata=save_metadata,
                save_masks=save_masks
            )
            
            if success:
                print(f"\n{Colors.GREEN}🎉 Conversão avançada concluída!{Colors.END}")
            else:
                print(f"\n{Colors.RED}❌ Falha na conversão avançada{Colors.END}")
        
    except ImportError as e:
        print(f"\n{Colors.RED}❌ Erro: Módulo avançado não encontrado - {e}{Colors.END}")
        print(f"{Colors.YELLOW}💡 Usando conversor básico como fallback...{Colors.END}")
        
        try:
            from dicom_converter import DicomConverter
            converter = DicomConverter(enhance_contrast=enhance, remove_text=remove_text)
            
            if is_batch:
                converted_files = converter.batch_convert(input_path, output_path, output_format)
                print(f"\n{Colors.GREEN}🎉 Conversão básica concluída!{Colors.END}")
                print(f"  📊 {len(converted_files)} arquivos processados")
            else:
                success = converter.convert_dicom_to_image(input_path, output_path, output_format)
                if success:
                    print(f"\n{Colors.GREEN}🎉 Conversão básica concluída!{Colors.END}")
                
        except Exception as e2:
            print(f"\n{Colors.RED}❌ Erro na conversão: {e2}{Colors.END}")
    except Exception as e:
        print(f"\n{Colors.RED}❌ Erro na conversão: {e}{Colors.END}")
    
    input(f"\n{Colors.CYAN}Pressione Enter para continuar...{Colors.END}")

def show_dicom_info():
    """Mostra informações de um arquivo DICOM."""
    print_header()
    print(f"{Colors.BLUE}{Colors.BOLD}📊 INFORMAÇÕES DO ARQUIVO DICOM{Colors.END}")
    
    # Obtém arquivo
    dicom_file = get_file_path("Selecione o arquivo DICOM para analisar")
    if not dicom_file:
        return
    
    try:
        import pydicom
        
        print(f"\n{Colors.BLUE}🔍 Analisando arquivo...{Colors.END}")
        
        # Carrega DICOM
        ds = pydicom.dcmread(dicom_file)
        
        print(f"\n{Colors.GREEN}✅ Arquivo DICOM válido{Colors.END}")
        print(f"{Colors.CYAN}{'='*50}{Colors.END}")
        
        # Informações básicas
        print(f"{Colors.YELLOW}📋 INFORMAÇÕES BÁSICAS{Colors.END}")
        print(f"  Arquivo: {os.path.basename(dicom_file)}")
        print(f"  Tamanho: {os.path.getsize(dicom_file):,} bytes")
        
        # Informações do paciente (censuradas)
        print(f"\n{Colors.YELLOW}👤 PACIENTE (Censurado por privacidade){Colors.END}")
        patient_name = getattr(ds, 'PatientName', 'N/A')
        patient_id = getattr(ds, 'PatientID', 'N/A')
        if patient_name != 'N/A':
            patient_name = f"***{str(patient_name)[-2:]}" if len(str(patient_name)) > 2 else "***"
        if patient_id != 'N/A':
            patient_id = f"***{str(patient_id)[-2:]}" if len(str(patient_id)) > 2 else "***"
        
        print(f"  Nome: {patient_name}")
        print(f"  ID: {patient_id}")
        
        # Informações do estudo
        print(f"\n{Colors.YELLOW}🏥 ESTUDO{Colors.END}")
        print(f"  Data: {getattr(ds, 'StudyDate', 'N/A')}")
        print(f"  Hora: {getattr(ds, 'StudyTime', 'N/A')}")
        print(f"  Descrição: {getattr(ds, 'StudyDescription', 'N/A')}")
        print(f"  Modalidade: {getattr(ds, 'Modality', 'N/A')}")
        
        # Informações da imagem
        print(f"\n{Colors.YELLOW}🖼️  IMAGEM{Colors.END}")
        print(f"  Dimensões: {getattr(ds, 'Rows', 'N/A')} x {getattr(ds, 'Columns', 'N/A')}")
        print(f"  Bits por pixel: {getattr(ds, 'BitsAllocated', 'N/A')}")
        print(f"  Interpretação: {getattr(ds, 'PhotometricInterpretation', 'N/A')}")
        
        # Window/Level
        window_center = getattr(ds, 'WindowCenter', 'N/A')
        window_width = getattr(ds, 'WindowWidth', 'N/A')
        print(f"  Window Center: {window_center}")
        print(f"  Window Width: {window_width}")
        
        # Informações do equipamento
        print(f"\n{Colors.YELLOW}⚙️  EQUIPAMENTO{Colors.END}")
        print(f"  Fabricante: {getattr(ds, 'Manufacturer', 'N/A')}")
        print(f"  Modelo: {getattr(ds, 'ManufacturerModelName', 'N/A')}")
        print(f"  Estação: {getattr(ds, 'StationName', 'N/A')}")
        
        # Verifica se há pixel data
        if hasattr(ds, 'pixel_array'):
            pixel_array = ds.pixel_array
            print(f"\n{Colors.YELLOW}📊 DADOS DE PIXEL{Colors.END}")
            print(f"  Shape: {pixel_array.shape}")
            print(f"  Tipo: {pixel_array.dtype}")
            print(f"  Min/Max: {pixel_array.min()} / {pixel_array.max()}")
        
    except ImportError:
        print(f"\n{Colors.RED}❌ Erro: pydicom não instalado{Colors.END}")
        print(f"{Colors.YELLOW}💡 Execute: ./setup_venv.sh{Colors.END}")
    except Exception as e:
        print(f"\n{Colors.RED}❌ Erro ao ler arquivo DICOM: {e}{Colors.END}")
    
    input(f"\n{Colors.CYAN}Pressione Enter para continuar...{Colors.END}")

def test_system():
    """Testa o sistema."""
    print_header()
    print(f"{Colors.BLUE}{Colors.BOLD}🧪 TESTE DO SISTEMA{Colors.END}")
    
    try:
        from test_system import main as test_main
        test_main()
    except ImportError:
        print(f"{Colors.RED}❌ Módulo de teste não encontrado{Colors.END}")
    except Exception as e:
        print(f"{Colors.RED}❌ Erro nos testes: {e}{Colors.END}")
    
    input(f"\n{Colors.CYAN}Pressione Enter para continuar...{Colors.END}")

def show_settings():
    """Mostra configurações do sistema."""
    print_header()
    print(f"{Colors.BLUE}{Colors.BOLD}⚙️  CONFIGURAÇÕES DO SISTEMA{Colors.END}")
    
    print(f"\n{Colors.YELLOW}📋 INFORMAÇÕES DO AMBIENTE{Colors.END}")
    print(f"  Python: {sys.version.split()[0]}")
    print(f"  Sistema: {os.name}")
    print(f"  Diretório: {os.getcwd()}")
    
    # Verifica ambiente virtual
    if hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print(f"  {Colors.GREEN}✅ Ambiente virtual ativo{Colors.END}")
    else:
        print(f"  {Colors.YELLOW}⚠️  Ambiente virtual não detectado{Colors.END}")
    
    # Testa dependências
    print(f"\n{Colors.YELLOW}📦 DEPENDÊNCIAS{Colors.END}")
    modules = {
        'pydicom': 'Leitura de DICOM',
        'cv2': 'Processamento de imagem',
        'PIL': 'Manipulação de imagem',
        'numpy': 'Computação numérica',
        'skimage': 'Algoritmos de imagem',
        'matplotlib': 'Visualização'
    }
    
    for module, desc in modules.items():
        try:
            __import__(module)
            print(f"  ✅ {module:<12} - {desc}")
        except ImportError:
            print(f"  ❌ {module:<12} - {desc}")
    
    # Estrutura de diretórios
    print(f"\n{Colors.YELLOW}📁 ESTRUTURA DE DIRETÓRIOS{Colors.END}")
    dirs_to_check = [
        'exemplos/dicom_entrada',
        'exemplos/imagens_saida', 
        'exemplos/metadata',
        'exemplos/masks'
    ]
    
    for dir_path in dirs_to_check:
        if os.path.exists(dir_path):
            count = len(os.listdir(dir_path))
            print(f"  ✅ {dir_path:<25} ({count} arquivos)")
        else:
            print(f"  ❌ {dir_path:<25} (não existe)")
    
    # Opções de configuração
    print(f"\n{Colors.YELLOW}🔧 AÇÕES DISPONÍVEIS{Colors.END}")
    print(f"  {Colors.GREEN}1.{Colors.END} Criar diretórios faltantes")
    print(f"  {Colors.GREEN}2.{Colors.END} Reinstalar dependências")
    print(f"  {Colors.GREEN}3.{Colors.END} Limpar arquivos temporários")
    print(f"  {Colors.GREEN}0.{Colors.END} Voltar ao menu")
    
    while True:
        choice = input(f"\n{Colors.CYAN}➤ Ação (0-3): {Colors.END}").strip()
        
        if choice == '0' or choice == '':
            break
        elif choice == '1':
            # Criar diretórios
            for dir_path in dirs_to_check:
                os.makedirs(dir_path, exist_ok=True)
            print(f"{Colors.GREEN}✅ Diretórios criados{Colors.END}")
        elif choice == '2':
            print(f"{Colors.YELLOW}💡 Execute: ./setup_venv.sh{Colors.END}")
        elif choice == '3':
            # Limpar arquivos temporários
            import glob
            temp_files = glob.glob('*.pyc') + glob.glob('**/__pycache__', recursive=True)
            for f in temp_files:
                try:
                    if os.path.isfile(f):
                        os.remove(f)
                    elif os.path.isdir(f):
                        shutil.rmtree(f)
                except:
                    pass
            print(f"{Colors.GREEN}✅ Arquivos temporários limpos{Colors.END}")
        else:
            print(f"{Colors.RED}❌ Opção inválida{Colors.END}")

def show_help():
    """Mostra ajuda do sistema."""
    print_header()
    print(f"{Colors.BLUE}{Colors.BOLD}❓ AJUDA DO SISTEMA{Colors.END}")
    
    print(f"\n{Colors.YELLOW}🎯 SOBRE O CONVERSOR DICOM{Colors.END}")
    print("Este programa converte imagens médicas DICOM para formatos padrão")
    print("(PNG, TIFF, JPEG) removendo automaticamente textos e anotações,")
    print("preservando apenas o conteúdo clínico da imagem.")
    
    print(f"\n{Colors.YELLOW}🔧 COMO USAR{Colors.END}")
    print("1. Execute o programa: python3 main.py")
    print("2. Escolha uma opção do menu principal")
    print("3. Siga as instruções na tela")
    print("4. Para arquivos, você pode:")
    print("   • Digitar o caminho completo")
    print("   • Arrastar o arquivo para o terminal")
    
    print(f"\n{Colors.YELLOW}📋 FORMATOS SUPORTADOS{Colors.END}")
    print("• Entrada: .dcm, .dicom, .dic")
    print("• Saída: PNG (melhor qualidade), TIFF (arquivo médico), JPEG (menor tamanho)")
    
    print(f"\n{Colors.YELLOW}🏥 MODALIDADES SUPORTADAS{Colors.END}")
    print("• CR/DX - Radiografia Computadorizada/Digital")
    print("• CT - Tomografia Computadorizada")  
    print("• MR - Ressonância Magnética")
    print("• US - Ultrassom")
    print("• XA - Angiografia")
    
    print(f"\n{Colors.YELLOW}🛠️ SOLUÇÃO DE PROBLEMAS{Colors.END}")
    print("• Dependências faltando → Execute: ./setup_venv.sh")
    print("• Arquivo não encontrado → Verifique o caminho ou arraste o arquivo")
    print("• Erro de conversão → Verifique se o arquivo é um DICOM válido")
    print("• Problemas de permissão → Execute: chmod +x *.sh")
    
    print(f"\n{Colors.YELLOW}📞 ESTRUTURA DE ARQUIVOS{Colors.END}")
    print("• main.py - Este programa principal")
    print("• dicom_converter.py - Conversor básico")
    print("• dicom_converter_advanced.py - Conversor avançado")
    print("• setup_venv.sh - Instalação automática")
    print("• exemplos/ - Diretórios de entrada e saída")
    
    print(f"\n{Colors.YELLOW}⚠️ IMPORTANTE{Colors.END}")
    print("• Sempre verifique as imagens convertidas para uso médico")
    print("• O sistema remove informações pessoais para privacidade")
    print("• Mantenha backups dos arquivos DICOM originais")
    
    input(f"\n{Colors.CYAN}Pressione Enter para continuar...{Colors.END}")

def main():
    """Função principal do programa interativo."""
    
    # Verifica se está no ambiente virtual (aviso amigável)
    if not (hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix)):
        print(f"{Colors.YELLOW}💡 Dica: Para melhor experiência, use o ambiente virtual:{Colors.END}")
        print(f"   ./setup_venv.sh  # Para instalar")
        print(f"   source venv_dicom/bin/activate  # Para ativar")
        print()
        
        proceed = input(f"{Colors.CYAN}Continuar mesmo assim? (S/n): {Colors.END}").lower()
        if proceed in ['n', 'no', 'não']:
            return
    
    while True:
        try:
            print_header()
            print_menu()
            
            choice = get_user_choice()
            
            if choice == '1':
                convert_single_file()
            elif choice == '2':
                convert_batch()
            elif choice == '3':
                convert_advanced()
            elif choice == '4':
                show_dicom_info()
            elif choice == '5':
                test_system()
            elif choice == '6':
                show_settings()
            elif choice == '7':
                show_help()
            elif choice == '0':
                print(f"\n{Colors.GREEN}👋 Obrigado por usar o Conversor DICOM!{Colors.END}")
                print(f"{Colors.CYAN}🏥 Cuidando da sua saúde digital! 💙{Colors.END}")
                break
            else:
                print(f"\n{Colors.RED}❌ Opção inválida. Digite um número de 0 a 7.{Colors.END}")
                time.sleep(1)
                
        except KeyboardInterrupt:
            print(f"\n\n{Colors.YELLOW}⚠️  Programa interrompido pelo usuário.{Colors.END}")
            print(f"{Colors.CYAN}👋 Até logo!{Colors.END}")
            break
        except Exception as e:
            print(f"\n{Colors.RED}❌ Erro inesperado: {e}{Colors.END}")
            print(f"{Colors.YELLOW}💡 Reiniciando menu...{Colors.END}")
            time.sleep(2)

if __name__ == "__main__":
    main()
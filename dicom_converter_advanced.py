#!/usr/bin/env python3
"""
Conversor DICOM Avançado - Versão Melhorada
==========================================

Versão melhorada do conversor que integra processamento especializado
para diferentes modalidades médicas.
"""

import os
import sys
import argparse
import logging
from typing import Optional, Tuple, List, Dict
import numpy as np
import pydicom
import cv2
from PIL import Image, ImageEnhance

# Importa o processador especializado
try:
    from medical_processor import MedicalImageProcessor, get_dicom_modality_info
except ImportError:
    print("⚠️  Processador especializado não disponível. Usando modo básico.")
    MedicalImageProcessor = None
    get_dicom_modality_info = None


class AdvancedDicomConverter:
    """Conversor DICOM avançado com processamento especializado."""
    
    def __init__(self, enhance_contrast: bool = True, remove_text: bool = True,
                 use_specialized_processing: bool = True):
        """
        Inicializa o conversor avançado.
        
        Args:
            enhance_contrast: Se deve melhorar o contraste
            remove_text: Se deve remover textos
            use_specialized_processing: Se deve usar processamento por modalidade
        """
        self.enhance_contrast = enhance_contrast
        self.remove_text = remove_text
        self.use_specialized = use_specialized_processing and MedicalImageProcessor
        
        # Inicializa processador especializado se disponível
        if self.use_specialized:
            self.medical_processor = MedicalImageProcessor()
        else:
            self.medical_processor = None
            
        # Configuração de logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(__name__)
        
        # Estatísticas de processamento
        self.processing_stats = {
            'total_files': 0,
            'successful_conversions': 0,
            'text_removed_count': 0,
            'modalities_processed': {}
        }
    
    def load_dicom_advanced(self, dicom_path: str) -> Tuple[np.ndarray, dict]:
        """
        Carrega DICOM com processamento avançado baseado na modalidade.
        
        Args:
            dicom_path: Caminho para o arquivo DICOM
            
        Returns:
            Tuple com imagem processada e metadados completos
        """
        try:
            # Carrega arquivo DICOM
            dicom_data = pydicom.dcmread(dicom_path)
            pixel_array = dicom_data.pixel_array.astype(float)
            
            # Extrai informações da modalidade
            if self.use_specialized and get_dicom_modality_info:
                modality_info = get_dicom_modality_info(dicom_data)
            else:
                modality_info = {
                    'modality': getattr(dicom_data, 'Modality', 'Unknown')
                }
            
            # Normaliza pixels baseado na modalidade
            pixel_array = self._normalize_pixels_advanced(pixel_array, dicom_data, 
                                                        modality_info)
            
            # Extrai metadados completos
            metadata = self._extract_comprehensive_metadata(dicom_data, modality_info)
            
            # Atualiza estatísticas
            modality = modality_info.get('modality', 'Unknown')
            self.processing_stats['modalities_processed'][modality] = \
                self.processing_stats['modalities_processed'].get(modality, 0) + 1
            
            self.logger.info(f"DICOM carregado: {dicom_path}")
            self.logger.info(f"Modalidade: {modality} | Tamanho: {pixel_array.shape}")
            
            return pixel_array, metadata
            
        except Exception as e:
            self.logger.error(f"Erro ao carregar DICOM {dicom_path}: {e}")
            raise
    
    def _normalize_pixels_advanced(self, pixel_array: np.ndarray, dicom_data, 
                                 modality_info: dict) -> np.ndarray:
        """Normalização avançada baseada na modalidade."""
        
        # Aplica rescale se disponível
        if hasattr(dicom_data, 'RescaleSlope') and hasattr(dicom_data, 'RescaleIntercept'):
            slope = float(dicom_data.RescaleSlope)
            intercept = float(dicom_data.RescaleIntercept)
            pixel_array = pixel_array * slope + intercept
        
        modality = modality_info.get('modality', 'Unknown')
        
        # Processamento específico por modalidade
        if modality in ['CT']:
            # Para CT, preserva valores Hounsfield quando possível
            if hasattr(dicom_data, 'WindowCenter') and hasattr(dicom_data, 'WindowWidth'):
                try:
                    window_center = float(dicom_data.WindowCenter)
                    window_width = float(dicom_data.WindowWidth)
                    
                    window_min = window_center - window_width / 2
                    window_max = window_center + window_width / 2
                    
                    pixel_array = np.clip(pixel_array, window_min, window_max)
                    pixel_array = (pixel_array - window_min) / (window_max - window_min) * 255
                except (ValueError, TypeError):
                    # Fallback para normalização padrão
                    pixel_array = self._normalize_standard(pixel_array)
            else:
                pixel_array = self._normalize_standard(pixel_array)
                
        elif modality in ['CR', 'DX']:
            # Para Raio-X, usa windowing otimizado para ossos/tecidos moles
            if hasattr(dicom_data, 'WindowCenter') and hasattr(dicom_data, 'WindowWidth'):
                try:
                    window_center = float(dicom_data.WindowCenter)
                    window_width = float(dicom_data.WindowWidth)
                    
                    # Ajusta janela para melhor contraste em raio-X
                    if window_width > 3000:  # Janela muito ampla, ajusta
                        window_width = 2000
                        window_center = 1000
                    
                    window_min = window_center - window_width / 2
                    window_max = window_center + window_width / 2
                    
                    pixel_array = np.clip(pixel_array, window_min, window_max)
                    pixel_array = (pixel_array - window_min) / (window_max - window_min) * 255
                except (ValueError, TypeError):
                    pixel_array = self._normalize_standard(pixel_array)
            else:
                pixel_array = self._normalize_standard(pixel_array)
                
        elif modality in ['MR']:
            # Para RM, normalização baseada em percentis
            p2, p98 = np.percentile(pixel_array, (2, 98))
            pixel_array = np.clip(pixel_array, p2, p98)
            pixel_array = (pixel_array - p2) / (p98 - p2) * 255
            
        elif modality in ['US']:
            # Para ultrassom, normalização suave
            pixel_array = self._normalize_standard(pixel_array)
            
        else:
            # Normalização padrão para outras modalidades
            pixel_array = self._normalize_standard(pixel_array)
        
        return pixel_array.astype(np.uint8)
    
    def _normalize_standard(self, pixel_array: np.ndarray) -> np.ndarray:
        """Normalização padrão 0-255."""
        if pixel_array.max() > pixel_array.min():
            return ((pixel_array - pixel_array.min()) / 
                   (pixel_array.max() - pixel_array.min()) * 255)
        else:
            return pixel_array
    
    def _extract_comprehensive_metadata(self, dicom_data, modality_info: dict) -> dict:
        """Extrai metadados completos do DICOM."""
        metadata = {
            # Informações básicas
            'PatientID': getattr(dicom_data, 'PatientID', 'Unknown'),
            'PatientName': str(getattr(dicom_data, 'PatientName', 'Unknown')),
            'StudyDate': getattr(dicom_data, 'StudyDate', 'Unknown'),
            'StudyTime': getattr(dicom_data, 'StudyTime', 'Unknown'),
            'StudyDescription': getattr(dicom_data, 'StudyDescription', 'Unknown'),
            
            # Informações da modalidade
            'Modality': modality_info.get('modality', 'Unknown'),
            'Manufacturer': modality_info.get('manufacturer', 'Unknown'),
            'ManufacturerModel': modality_info.get('model', 'Unknown'),
            'BodyPartExamined': modality_info.get('body_part', 'Unknown'),
            'ViewPosition': modality_info.get('view_position', 'Unknown'),
            
            # Parâmetros de imagem
            'WindowCenter': getattr(dicom_data, 'WindowCenter', None),
            'WindowWidth': getattr(dicom_data, 'WindowWidth', None),
            'RescaleIntercept': getattr(dicom_data, 'RescaleIntercept', 0),
            'RescaleSlope': getattr(dicom_data, 'RescaleSlope', 1),
            
            # Informações técnicas
            'PixelSpacing': getattr(dicom_data, 'PixelSpacing', None),
            'SliceThickness': getattr(dicom_data, 'SliceThickness', None),
            'KVP': getattr(dicom_data, 'KVP', None),
            'ExposureTime': getattr(dicom_data, 'ExposureTime', None),
            
            # Metadados do processamento
            'ProcessingApplied': {
                'enhance_contrast': self.enhance_contrast,
                'remove_text': self.remove_text,
                'specialized_processing': self.use_specialized
            }
        }
        
        return metadata
    
    def detect_and_remove_text_advanced(self, image: np.ndarray, 
                                       modality: str) -> Tuple[np.ndarray, np.ndarray]:
        """
        Detecta e remove texto usando processamento especializado.
        
        Args:
            image: Imagem de entrada
            modality: Modalidade médica
            
        Returns:
            Tuple com (imagem_limpa, máscara_texto)
        """
        if not self.remove_text:
            return image, np.zeros_like(image)
        
        # Usa processamento especializado se disponível
        if self.use_specialized and self.medical_processor:
            try:
                text_mask = self.medical_processor.detect_modality_specific_text(
                    image, modality
                )
                
                # Remove regiões típicas de informações do paciente
                patient_info_mask = self.medical_processor.remove_patient_info_regions(
                    image, modality
                )
                
                # Combina máscaras
                combined_mask = cv2.bitwise_or(text_mask, patient_info_mask)
                
            except Exception as e:
                self.logger.warning(f"Processamento especializado falhou: {e}")
                combined_mask = self._detect_text_basic(image)
        else:
            combined_mask = self._detect_text_basic(image)
        
        # Remove texto usando inpainting
        if np.any(combined_mask):
            cleaned_image = self._remove_text_inpainting(image, combined_mask)
            self.processing_stats['text_removed_count'] += 1
            
            self.logger.info(f"Texto removido - Modalidade: {modality}")
        else:
            cleaned_image = image
            self.logger.info("Nenhum texto detectado")
        
        return cleaned_image, combined_mask
    
    def _detect_text_basic(self, image: np.ndarray) -> np.ndarray:
        """Detecção básica de texto (fallback)."""
        edges = cv2.Canny(image, 50, 150)
        
        kernel_h = cv2.getStructuringElement(cv2.MORPH_RECT, (15, 2))
        kernel_v = cv2.getStructuringElement(cv2.MORPH_RECT, (2, 15))
        
        text_h = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel_h)
        text_v = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel_v)
        
        return cv2.bitwise_or(text_h, text_v)
    
    def _remove_text_inpainting(self, image: np.ndarray, text_mask: np.ndarray) -> np.ndarray:
        """Remove texto usando inpainting."""
        if len(image.shape) == 3:
            image_bgr = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        else:
            image_bgr = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
        
        # Usa TELEA para melhor qualidade em imagens médicas
        inpainted = cv2.inpaint(image_bgr, text_mask, 3, cv2.INPAINT_TELEA)
        
        if len(image.shape) == 2:
            inpainted = cv2.cvtColor(inpainted, cv2.COLOR_BGR2GRAY)
        else:
            inpainted = cv2.cvtColor(inpainted, cv2.COLOR_BGR2RGB)
        
        return inpainted
    
    def enhance_image_advanced(self, image: np.ndarray, modality: str) -> np.ndarray:
        """Melhoria de imagem baseada na modalidade."""
        if not self.enhance_contrast:
            return image
        
        # Usa processamento especializado se disponível
        if self.use_specialized and self.medical_processor:
            try:
                enhanced = self.medical_processor.enhance_image_by_modality(image, modality)
                self.logger.info(f"Melhoria especializada aplicada - Modalidade: {modality}")
                return enhanced
            except Exception as e:
                self.logger.warning(f"Melhoria especializada falhou: {e}")
        
        # Fallback para melhoria básica
        return self._enhance_basic(image)
    
    def _enhance_basic(self, image: np.ndarray) -> np.ndarray:
        """Melhoria básica de imagem."""
        pil_image = Image.fromarray(image)
        
        # Ajustes básicos
        enhancer = ImageEnhance.Contrast(pil_image)
        pil_image = enhancer.enhance(1.2)
        
        enhancer = ImageEnhance.Sharpness(pil_image)
        pil_image = enhancer.enhance(1.1)
        
        enhanced = np.array(pil_image)
        
        # Redução de ruído
        if len(enhanced.shape) == 2:
            denoised = cv2.medianBlur(enhanced, 3)
        else:
            denoised = cv2.medianBlur(enhanced, 3)
        
        return denoised
    
    def convert_dicom_advanced(self, dicom_path: str, output_path: str, 
                             output_format: str = 'PNG', 
                             save_metadata: bool = False,
                             save_masks: bool = False) -> bool:
        """
        Conversão avançada de DICOM com opções extras.
        
        Args:
            dicom_path: Caminho do DICOM
            output_path: Caminho de saída
            output_format: Formato ('PNG', 'TIFF', 'JPEG')
            save_metadata: Se deve salvar metadados em arquivo separado
            save_masks: Se deve salvar máscaras de detecção
            
        Returns:
            True se conversão foi bem-sucedida
        """
        try:
            self.processing_stats['total_files'] += 1
            
            # Carrega DICOM
            image, metadata = self.load_dicom_advanced(dicom_path)
            modality = metadata['Modality']
            
            self.logger.info(f"Processando {dicom_path} - {modality} {image.shape}")
            
            # Detecta e remove texto
            image_cleaned, text_mask = self.detect_and_remove_text_advanced(image, modality)
            
            # Melhora qualidade
            image_final = self.enhance_image_advanced(image_cleaned, modality)
            
            # Salva máscaras se solicitado
            if save_masks and np.any(text_mask):
                mask_path = output_path.replace(f'.{output_format.lower()}', '_text_mask.png')
                cv2.imwrite(mask_path, text_mask)
                self.logger.info(f"Máscara salva: {mask_path}")
            
            # Salva metadados se solicitado
            if save_metadata:
                metadata_path = output_path.replace(f'.{output_format.lower()}', '_metadata.txt')
                self._save_metadata_file(metadata, metadata_path)
                self.logger.info(f"Metadados salvos: {metadata_path}")
            
            # Salva imagem final
            pil_image = Image.fromarray(image_final)
            
            # Configura salvamento por formato
            save_kwargs = {}
            if output_format.upper() == 'JPEG':
                pil_image = pil_image.convert('RGB')
                save_kwargs['quality'] = 95
                save_kwargs['optimize'] = True
            elif output_format.upper() == 'PNG':
                save_kwargs['optimize'] = True
            elif output_format.upper() == 'TIFF':
                save_kwargs['compression'] = 'lzw'
            
            pil_image.save(output_path, format=output_format.upper(), **save_kwargs)
            
            self.processing_stats['successful_conversions'] += 1
            self.logger.info(f"✅ Conversão concluída: {output_path}")
            
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Erro na conversão {dicom_path}: {e}")
            return False
    
    def _save_metadata_file(self, metadata: dict, filepath: str):
        """Salva metadados em arquivo texto."""
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write("Metadados da Imagem DICOM\n")
            f.write("=" * 30 + "\n\n")
            
            for key, value in metadata.items():
                if isinstance(value, dict):
                    f.write(f"{key}:\n")
                    for subkey, subvalue in value.items():
                        f.write(f"  {subkey}: {subvalue}\n")
                else:
                    f.write(f"{key}: {value}\n")
    
    def batch_convert_advanced(self, input_dir: str, output_dir: str, 
                             output_format: str = 'PNG',
                             save_metadata: bool = False,
                             save_masks: bool = False,
                             filter_modality: Optional[str] = None) -> List[str]:
        """
        Conversão em lote avançada com filtros e opções extras.
        
        Args:
            input_dir: Diretório de entrada
            output_dir: Diretório de saída  
            output_format: Formato de saída
            save_metadata: Salvar metadados
            save_masks: Salvar máscaras
            filter_modality: Processar apenas esta modalidade
            
        Returns:
            Lista de arquivos convertidos
        """
        os.makedirs(output_dir, exist_ok=True)
        
        # Encontra arquivos DICOM
        dicom_files = []
        for root, dirs, files in os.walk(input_dir):
            for file in files:
                if file.lower().endswith(('.dcm', '.dicom')):
                    dicom_files.append(os.path.join(root, file))
        
        self.logger.info(f"Encontrados {len(dicom_files)} arquivos DICOM")
        
        converted_files = []
        
        for dicom_file in dicom_files:
            try:
                # Verifica filtro de modalidade se especificado
                if filter_modality:
                    try:
                        dicom_data = pydicom.dcmread(dicom_file)
                        file_modality = getattr(dicom_data, 'Modality', 'Unknown')
                        if file_modality != filter_modality:
                            continue
                    except:
                        continue
                
                # Gera nome do arquivo de saída
                base_name = os.path.splitext(os.path.basename(dicom_file))[0]
                output_file = os.path.join(output_dir, f"{base_name}.{output_format.lower()}")
                
                # Converte arquivo
                if self.convert_dicom_advanced(
                    dicom_file, output_file, output_format,
                    save_metadata, save_masks
                ):
                    converted_files.append(output_file)
                    
            except Exception as e:
                self.logger.error(f"Erro ao converter {dicom_file}: {e}")
                continue
        
        self._log_processing_summary()
        return converted_files
    
    def _log_processing_summary(self):
        """Registra resumo do processamento."""
        stats = self.processing_stats
        
        self.logger.info("\n" + "=" * 50)
        self.logger.info("RESUMO DO PROCESSAMENTO")
        self.logger.info("=" * 50)
        self.logger.info(f"Total de arquivos processados: {stats['total_files']}")
        self.logger.info(f"Conversões bem-sucedidas: {stats['successful_conversions']}")
        self.logger.info(f"Arquivos com texto removido: {stats['text_removed_count']}")
        
        if stats['modalities_processed']:
            self.logger.info("\nModalidades processadas:")
            for modality, count in stats['modalities_processed'].items():
                self.logger.info(f"  {modality}: {count} arquivo(s)")
        
        success_rate = (stats['successful_conversions'] / stats['total_files'] * 100 
                       if stats['total_files'] > 0 else 0)
        self.logger.info(f"\nTaxa de sucesso: {success_rate:.1f}%")
        self.logger.info("=" * 50)


def main():
    """Função principal do programa avançado."""
    parser = argparse.ArgumentParser(
        description="Conversor DICOM Avançado com processamento especializado por modalidade",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos de uso:
  %(prog)s exame.dcm imagem.png
  %(prog)s pasta_dicom/ pasta_saida/ --batch
  %(prog)s entrada/ saida/ --batch --format TIFF --modality CT
  %(prog)s arquivo.dcm saida.jpg --format JPEG --save-metadata --save-masks
        """
    )
    
    parser.add_argument('input', help='Arquivo DICOM ou diretório')
    parser.add_argument('output', help='Arquivo de saída ou diretório')
    
    parser.add_argument('--format', '-f', choices=['PNG', 'TIFF', 'JPEG'],
                       default='PNG', help='Formato de saída (padrão: PNG)')
    
    parser.add_argument('--no-text-removal', action='store_true',
                       help='Desabilita remoção de texto')
    
    parser.add_argument('--no-enhancement', action='store_true',
                       help='Desabilita melhoria de contraste')
    
    parser.add_argument('--no-specialized', action='store_true',
                       help='Desabilita processamento especializado por modalidade')
    
    parser.add_argument('--batch', action='store_true',
                       help='Modo lote para diretórios')
    
    parser.add_argument('--save-metadata', action='store_true',
                       help='Salva metadados em arquivo separado')
    
    parser.add_argument('--save-masks', action='store_true',
                       help='Salva máscaras de detecção de texto')
    
    parser.add_argument('--modality', choices=['CR', 'DX', 'CT', 'MR', 'US', 'XA'],
                       help='Filtra apenas esta modalidade (modo lote)')
    
    parser.add_argument('--verbose', '-v', action='store_true',
                       help='Saída detalhada')
    
    args = parser.parse_args()
    
    # Configura nível de logging
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Inicializa conversor avançado
    converter = AdvancedDicomConverter(
        enhance_contrast=not args.no_enhancement,
        remove_text=not args.no_text_removal,
        use_specialized_processing=not args.no_specialized
    )
    
    try:
        if args.batch or os.path.isdir(args.input):
            # Conversão em lote
            converted_files = converter.batch_convert_advanced(
                input_dir=args.input,
                output_dir=args.output,
                output_format=args.format,
                save_metadata=args.save_metadata,
                save_masks=args.save_masks,
                filter_modality=args.modality
            )
            
            print(f"\n🎉 Conversão em lote concluída!")
            print(f"📊 {len(converted_files)} arquivos processados")
            
            if args.modality:
                print(f"🔍 Filtro aplicado: modalidade {args.modality}")
                
        else:
            # Conversão de arquivo único
            success = converter.convert_dicom_advanced(
                dicom_path=args.input,
                output_path=args.output,
                output_format=args.format,
                save_metadata=args.save_metadata,
                save_masks=args.save_masks
            )
            
            if success:
                print(f"\n✅ Conversão bem-sucedida!")
                print(f"📁 Arquivo salvo: {args.output}")
                
                if args.save_metadata:
                    metadata_file = args.output.replace(f'.{args.format.lower()}', '_metadata.txt')
                    print(f"📋 Metadados salvos: {metadata_file}")
                    
                if args.save_masks:
                    mask_file = args.output.replace(f'.{args.format.lower()}', '_text_mask.png')
                    if os.path.exists(mask_file):
                        print(f"🎭 Máscara salva: {mask_file}")
            else:
                print("\n❌ Falha na conversão")
                return 1
                
    except KeyboardInterrupt:
        print("\n\n⚠️ Processamento interrompido pelo usuário")
        return 1
    except Exception as e:
        print(f"\n❌ Erro: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
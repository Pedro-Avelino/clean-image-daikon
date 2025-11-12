#!/usr/bin/env python3
"""
Conversor de Imagens DICOM com Remoção de Texto
==============================================

Este programa converte arquivos DICOM (.dcm) para formatos de imagem padrão
(PNG, TIFF, JPEG) e remove automaticamente textos e anotações sobrepostas,
preservando apenas o conteúdo clínico da imagem.

Autor: Sistema de Processamento de Imagens Médicas
Data: Outubro 2025
"""

import os
import argparse
import logging
from typing import Optional, Tuple, List
import numpy as np
import pydicom
import cv2
from PIL import Image, ImageEnhance
from skimage import filters, morphology, measure
import matplotlib.pyplot as plt


class DicomConverter:
    """Classe principal para conversão e processamento de imagens DICOM."""
    
    def __init__(self, enhance_contrast: bool = True, remove_text: bool = True, normalization: str = 'auto'):
        """
        Inicializa o conversor DICOM.
        
        Args:
            enhance_contrast: Se deve melhorar o contraste da imagem
            remove_text: Se deve remover textos e anotações
            normalization: Estratégia de normalização ('auto', 'keep', 'percentiles', 'window', 'window-expanded')
        """
        self.enhance_contrast = enhance_contrast
        self.remove_text = remove_text
        self.normalization = normalization
        
        # Configuração de logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(__name__)
    
    def load_dicom(self, dicom_path: str) -> Tuple[np.ndarray, dict]:
        """
        Carrega arquivo DICOM e extrai a imagem e metadados.
        
        Args:
            dicom_path: Caminho para o arquivo DICOM
            
        Returns:
            Tuple contendo a imagem como array numpy e metadados
        """
        try:
            # Carrega o arquivo DICOM
            dicom_data = pydicom.dcmread(dicom_path)
            
            # Extrai a imagem
            pixel_array = dicom_data.pixel_array
            # Mantém dtype original para decidir estratégia; converte a float apenas quando necessário
            pixel_array = pixel_array.astype(float)
            
            # Normaliza para 0-255
            pixel_array = self._normalize_pixel_array(pixel_array, dicom_data)
            
            # Extrai metadados importantes
            metadata = {
                'PatientID': getattr(dicom_data, 'PatientID', 'Unknown'),
                'StudyDate': getattr(dicom_data, 'StudyDate', 'Unknown'),
                'Modality': getattr(dicom_data, 'Modality', 'Unknown'),
                'WindowCenter': getattr(dicom_data, 'WindowCenter', None),
                'WindowWidth': getattr(dicom_data, 'WindowWidth', None),
                'RescaleIntercept': getattr(dicom_data, 'RescaleIntercept', 0),
                'RescaleSlope': getattr(dicom_data, 'RescaleSlope', 1)
            }
            
            self.logger.info(f"DICOM carregado: {dicom_path} - {metadata['Modality']}")
            return pixel_array, metadata
            
        except Exception as e:
            self.logger.error(f"Erro ao carregar DICOM {dicom_path}: {e}")
            raise
    
    def _normalize_pixel_array(self, pixel_array: np.ndarray, dicom_data) -> np.ndarray:
        """
        Normaliza o array de pixels para o range 0-255 preservando detalhes clínicos.
        
        Args:
            pixel_array: Array de pixels original
            dicom_data: Dados do DICOM para extração de parâmetros
            
        Returns:
            Array normalizado
        """
        # Cria cópia para não modificar original
        normalized_array = pixel_array.astype(float)

        # Se o usuário solicitar manter (keep), apenas garante uint8 quando aplicável
        if self.normalization == 'keep':
            self.logger.info("Normalização: keep (mantendo intensidade original)")
            # Se range couber em 0-255, retorna uint8 diretamente
            minv, maxv = float(np.min(normalized_array)), float(np.max(normalized_array))
            if maxv <= 255 and minv >= 0:
                return normalized_array.astype(np.uint8)
            # Caso contrário, aplica min-max simples apenas para caber em 8 bits
            eps = 1e-8
            out = (normalized_array - minv) / (maxv - minv + eps) * 255.0
            return np.clip(out, 0, 255).astype(np.uint8)
        
        # Aplica rescale se disponível
        if hasattr(dicom_data, 'RescaleSlope') and hasattr(dicom_data, 'RescaleIntercept'):
            slope = float(dicom_data.RescaleSlope)
            intercept = float(dicom_data.RescaleIntercept)
            normalized_array = normalized_array * slope + intercept
            self.logger.info(f"Rescale aplicado - Slope: {slope}, Intercept: {intercept}")
        
        # Obtém modalidade para processamento específico
        modality = getattr(dicom_data, 'Modality', 'Unknown')
        photometric = getattr(dicom_data, 'PhotometricInterpretation', None)
        bits_stored = getattr(dicom_data, 'BitsStored', None)
        samples_per_pixel = getattr(dicom_data, 'SamplesPerPixel', 1)
        self.logger.info(f"Photometric: {photometric}, BitsStored: {bits_stored}, SamplesPerPixel: {samples_per_pixel}")

        # Heurística: se a imagem já estiver em 8-bit (0-255) e/ou RGB, não re-normalizar (display-ready)
        minv, maxv = float(np.min(normalized_array)), float(np.max(normalized_array))
        if self.normalization == 'auto':
            if normalized_array.ndim == 3 and samples_per_pixel == 3:
                if 0.0 <= minv and maxv <= 255.0:
                    self.logger.info("Imagem RGB 8-bit detectada; preservando intensidades (sem re-window)")
                    return normalized_array.astype(np.uint8)
            if normalized_array.ndim == 2 and (bits_stored is not None and bits_stored <= 8) and 0.0 <= minv and maxv <= 255.0:
                self.logger.info("Imagem 8-bit MONO detectada; preservando intensidades")
                return normalized_array.astype(np.uint8)
        self.logger.info(f"Processando modalidade: {modality}")
        
        # Processamento específico por modalidade
        if modality == 'CT' or (samples_per_pixel == 1 and (bits_stored is None or bits_stored > 8)):
            # Para CT, usa windowing específico ou valores Hounsfield típicos
            if hasattr(dicom_data, 'WindowCenter') and hasattr(dicom_data, 'WindowWidth'):
                try:
                    window_center = float(dicom_data.WindowCenter)
                    window_width = float(dicom_data.WindowWidth)
                    # Modo de normalização específico
                    if self.normalization == 'window-expanded':
                        window_width = window_width * 2.0
                        self.logger.info(f"Window expandido: Width={window_width}")
                    elif self.normalization == 'window':
                        self.logger.info("Window padrão do DICOM")
                    elif self.normalization == 'percentiles':
                        window_center = None  # força percentis abaixo
                    
                    if window_center is not None:
                        window_min = window_center - window_width / 2
                        window_max = window_center + window_width / 2
                        self.logger.info(f"Window: Center={window_center}, Width={window_width}")
                        self.logger.info(f"Range: {window_min} to {window_max}")
                    
                except (ValueError, TypeError) as e:
                    self.logger.warning(f"Erro no windowing: {e}, usando valores padrão")
                    # Valores padrão para brain CT
                    window_center = 40
                    window_width = 80
                    window_min = window_center - window_width / 2
                    window_max = window_center + window_width / 2
            else:
                # Valores padrão para brain CT se não há windowing
                window_center = 40
                window_width = 80
                window_min = window_center - window_width / 2
                window_max = window_center + window_width / 2
                self.logger.info("Usando windowing padrão para brain CT")
            
            if self.normalization in ('window', 'window-expanded', 'auto') and 'window_min' in locals():
                # Aplica windowing
                denom = (window_max - window_min) if (window_max - window_min) != 0 else 1.0
                normalized_array = np.clip(normalized_array, window_min, window_max)
                normalized_array = (normalized_array - window_min) / denom * 255
            else:
                # Fallback: percentis
                p2 = np.percentile(normalized_array, 2)
                p98 = np.percentile(normalized_array, 98)
                self.logger.info(f"(CT) Normalização por percentis: P2={p2:.1f}, P98={p98:.1f}")
                if (p98 - p2) < 10:
                    p2 = normalized_array.min()
                    p98 = normalized_array.max()
                    self.logger.info("(CT) Usando min/max devido a baixa variação")
                normalized_array = np.clip(normalized_array, p2, p98)
                denom = (p98 - p2) if (p98 - p2) != 0 else 1.0
                normalized_array = (normalized_array - p2) / denom * 255
            
        else:
            # Para outras modalidades, usa normalização baseada em percentis
            # Remove valores extremos que podem distorcer a imagem
            if self.normalization == 'percentiles':
                p_low, p_high = 2, 98
            else:
                p_low, p_high = 2, 98
            p2 = np.percentile(normalized_array, p_low)
            p98 = np.percentile(normalized_array, p_high)
            
            self.logger.info(f"Normalização por percentis: P2={p2:.1f}, P98={p98:.1f}")
            
            # Se a diferença é muito pequena, usa min/max
            if (p98 - p2) < 10:
                p2 = normalized_array.min()
                p98 = normalized_array.max()
                self.logger.info("Usando min/max devido a baixa variação")
            
            # Aplica normalização
            normalized_array = np.clip(normalized_array, p2, p98)
            if p98 > p2:
                normalized_array = (normalized_array - p2) / (p98 - p2) * 255
            else:
                # Se todos os valores são iguais, define como 128 (cinza médio)
                normalized_array = np.full_like(normalized_array, 128)
        
        # Log final
        final_min = normalized_array.min()
        final_max = normalized_array.max()
        self.logger.info(f"Normalização final: {final_min:.1f} to {final_max:.1f}")
        
        return normalized_array.astype(np.uint8)
    
    def detect_text_regions(self, image: np.ndarray, modality: str = 'Unknown') -> np.ndarray:
        """
        Detecta regiões de texto na imagem usando técnicas adaptativas por modalidade.
        
        Args:
            image: Imagem de entrada
            modality: Modalidade médica para ajuste dos parâmetros
            
        Returns:
            Máscara binária das regiões de texto
        """
        # Converte para grayscale se necessário
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        else:
            gray = image.copy()
        
        self.logger.info(f"Detectando texto para modalidade: {modality}")
        
        # Parâmetros adaptativos por modalidade
        if modality == 'CT':
            # Para CT, usa detecção mais conservadora
            canny_low = 30
            canny_high = 100
            # Foca nas bordas da imagem onde geralmente está o texto
            border_focus = True
        else:
            # Para outras modalidades, usa parâmetros padrão
            canny_low = 50
            canny_high = 150
            border_focus = False
        
        # 1. Detecção de bordas adaptativa
        edges = cv2.Canny(gray, canny_low, canny_high, apertureSize=3)
        
        # 2. Operações morfológicas para conectar caracteres
        kernel_horizontal = cv2.getStructuringElement(cv2.MORPH_RECT, (20, 1))
        kernel_vertical = cv2.getStructuringElement(cv2.MORPH_RECT, (1, 20))
        
        # Conecta componentes horizontalmente (palavras)
        horizontal = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel_horizontal)
        
        # Conecta componentes verticalmente (linhas)
        vertical = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel_vertical)
        
        # Combina detecções horizontal e vertical
        text_mask = cv2.bitwise_or(horizontal, vertical)
        
        # 3. Remove componentes muito pequenos ou muito grandes
        # (provavelmente não são texto)
        contours, _ = cv2.findContours(text_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        filtered_mask = np.zeros_like(text_mask)
        image_area = gray.shape[0] * gray.shape[1]
        h, w = gray.shape
        
        for contour in contours:
            area = cv2.contourArea(contour)
            x, y, cw, ch = cv2.boundingRect(contour)
            aspect_ratio = cw / ch if ch > 0 else 0
            
            # Para CT, filtragem mais rigorosa focando nas bordas
            if modality == 'CT':
                # Verifica se está nas bordas da imagem (onde geralmente está o texto em CT)
                is_on_border = (x < w * 0.15 or (x + cw) > w * 0.85 or 
                               y < h * 0.15 or (y + ch) > h * 0.85)
                
                # Critérios mais rigorosos para CT
                valid_text = (area > 30 and area < image_area * 0.05 and 
                             aspect_ratio > 0.5 and aspect_ratio < 15 and
                             is_on_border)
            else:
                # Critérios padrão para outras modalidades
                valid_text = (area > 50 and area < image_area * 0.1 and 
                             aspect_ratio > 0.1 and aspect_ratio < 20 and
                             (x < w * 0.9 and y < h * 0.9))
            
            if valid_text:
                cv2.fillPoly(filtered_mask, [contour], 255)
        
        # 4. Para CT, foca mais nas bordas da imagem
        if modality == 'CT' and border_focus:
            # Cria máscara das bordas
            border_mask = np.zeros_like(gray)
            border_size = min(h, w) // 15  # Borda de ~6.7% da imagem
            
            # Bordas da imagem
            border_mask[:border_size, :] = 255  # Topo
            border_mask[-border_size:, :] = 255  # Base
            border_mask[:, :border_size] = 255  # Esquerda
            border_mask[:, -border_size:] = 255  # Direita
            
            # Aplica máscara de borda à detecção
            filtered_mask = cv2.bitwise_and(filtered_mask, border_mask)
        
        # 5. Detecta regiões com alta densidade de bordas (apenas se não for CT conservativo)
        if modality != 'CT':
            kernel_density = cv2.getStructuringElement(cv2.MORPH_RECT, (10, 10))
            edge_density = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel_density)
            # Combina detecções
            final_mask = cv2.bitwise_or(filtered_mask, edge_density)
        else:
            final_mask = filtered_mask
        
        # Dilata para capturar toda a região do texto
        kernel_dilation = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
        final_mask = cv2.dilate(final_mask, kernel_dilation, iterations=2)
        
        return final_mask
    
    def remove_text_inpainting(self, image: np.ndarray, text_mask: np.ndarray) -> np.ndarray:
        """
        Remove texto usando inpainting (preenchimento inteligente).
        
        Args:
            image: Imagem original
            text_mask: Máscara das regiões de texto
            
        Returns:
            Imagem com texto removido
        """
        # Converte para formato adequado para inpainting
        if len(image.shape) == 3:
            image_bgr = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        else:
            image_bgr = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
        
        # Aplica inpainting para remover texto
        # Usa algoritmo TELEA que é mais adequado para imagens médicas
        inpainted = cv2.inpaint(image_bgr, text_mask, 3, cv2.INPAINT_TELEA)
        
        # Converte de volta para grayscale se a original era grayscale
        if len(image.shape) == 2:
            inpainted = cv2.cvtColor(inpainted, cv2.COLOR_BGR2GRAY)
        else:
            inpainted = cv2.cvtColor(inpainted, cv2.COLOR_BGR2RGB)
        
        return inpainted
    
    def enhance_image_quality(self, image: np.ndarray) -> np.ndarray:
        """
        Melhora a qualidade da imagem aplicando filtros e ajustes.
        
        Args:
            image: Imagem de entrada
            
        Returns:
            Imagem com qualidade melhorada
        """
        # Converte para PIL para usar ImageEnhance
        pil_image = Image.fromarray(image)
        
        # Aumenta ligeiramente o contraste
        enhancer = ImageEnhance.Contrast(pil_image)
        pil_image = enhancer.enhance(1.2)
        
        # Aumenta ligeiramente a nitidez
        enhancer = ImageEnhance.Sharpness(pil_image)
        pil_image = enhancer.enhance(1.1)
        
        # Converte de volta para numpy
        enhanced_image = np.array(pil_image)
        
        # Aplica filtro de redução de ruído
        if len(enhanced_image.shape) == 2:
            denoised = cv2.medianBlur(enhanced_image, 3)
        else:
            denoised = cv2.medianBlur(enhanced_image, 3)
        
        return denoised
    
    def convert_dicom_to_image(self, dicom_path: str, output_path: str, 
                              output_format: str = 'PNG') -> bool:
        """
        Converte arquivo DICOM para formato de imagem padrão.
        
        Args:
            dicom_path: Caminho do arquivo DICOM
            output_path: Caminho de saída
            output_format: Formato de saída ('PNG', 'TIFF', 'JPEG')
            
        Returns:
            True se conversão foi bem-sucedida
        """
        try:
            # Carrega DICOM
            image, metadata = self.load_dicom(dicom_path)
            
            self.logger.info(f"Processando imagem {image.shape} - Modalidade: {metadata['Modality']}")
            
            # Remove texto se solicitado
            if self.remove_text:
                self.logger.info("Detectando e removendo texto...")
                text_mask = self.detect_text_regions(image, metadata['Modality'])
                
                # Salva máscara para debug (opcional)
                if np.any(text_mask):
                    mask_path = output_path.replace(f'.{output_format.lower()}', '_mask.png')
                    cv2.imwrite(mask_path, text_mask)
                    self.logger.info(f"Máscara de texto salva: {mask_path}")
                    
                    image = self.remove_text_inpainting(image, text_mask)
                else:
                    self.logger.info("Nenhum texto detectado na imagem")
            
            # Melhora qualidade se solicitado
            if self.enhance_contrast:
                self.logger.info("Melhorando qualidade da imagem...")
                image = self.enhance_image_quality(image)
            
            # Salva imagem no formato solicitado
            pil_image = Image.fromarray(image)
            
            # Configura parâmetros de salvamento baseado no formato
            save_kwargs = {}
            if output_format.upper() == 'JPEG':
                pil_image = pil_image.convert('RGB')  # JPEG não suporta transparência
                save_kwargs['quality'] = 95
                save_kwargs['optimize'] = True
            elif output_format.upper() == 'PNG':
                save_kwargs['optimize'] = True
            elif output_format.upper() == 'TIFF':
                save_kwargs['compression'] = 'lzw'
            
            pil_image.save(output_path, format=output_format.upper(), **save_kwargs)
            
            self.logger.info(f"Conversão concluída: {output_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Erro na conversão: {e}")
            return False
    
    def batch_convert(self, input_dir: str, output_dir: str, 
                     output_format: str = 'PNG') -> List[str]:
        """
        Converte múltiplos arquivos DICOM em lote.
        
        Args:
            input_dir: Diretório com arquivos DICOM
            output_dir: Diretório de saída
            output_format: Formato de saída
            
        Returns:
            Lista de arquivos convertidos com sucesso
        """
        # Cria diretório de saída se não existir
        os.makedirs(output_dir, exist_ok=True)
        
        # Encontra todos os arquivos DICOM
        dicom_files = []
        for root, dirs, files in os.walk(input_dir):
            for file in files:
                if file.lower().endswith(('.dcm', '.dicom')):
                    dicom_files.append(os.path.join(root, file))
        
        self.logger.info(f"Encontrados {len(dicom_files)} arquivos DICOM")
        
        converted_files = []
        
        for dicom_file in dicom_files:
            try:
                # Gera nome do arquivo de saída
                base_name = os.path.splitext(os.path.basename(dicom_file))[0]
                output_file = os.path.join(output_dir, f"{base_name}.{output_format.lower()}")
                
                # Converte arquivo
                if self.convert_dicom_to_image(dicom_file, output_file, output_format):
                    converted_files.append(output_file)
                    
            except Exception as e:
                self.logger.error(f"Erro ao converter {dicom_file}: {e}")
                continue
        
        self.logger.info(f"Conversão em lote concluída: {len(converted_files)}/{len(dicom_files)} arquivos")
        return converted_files


def main():
    """Função principal do programa."""
    parser = argparse.ArgumentParser(
        description="Conversor de DICOM para imagens com remoção de texto"
    )
    
    parser.add_argument(
        'input', 
        help='Arquivo DICOM ou diretório com arquivos DICOM'
    )
    
    parser.add_argument(
        'output',
        help='Arquivo de saída ou diretório de saída'
    )
    
    parser.add_argument(
        '--format', '-f',
        choices=['PNG', 'TIFF', 'JPEG'],
        default='PNG',
        help='Formato de saída (padrão: PNG)'
    )
    
    parser.add_argument(
        '--no-text-removal',
        action='store_true',
        help='Desabilita remoção de texto'
    )
    
    parser.add_argument(
        '--no-enhancement',
        action='store_true',
        help='Desabilita melhoria de contraste'
    )
    
    parser.add_argument(
        '--batch',
        action='store_true',
        help='Modo lote - processa todos os DICOMs em um diretório'
    )
    
    parser.add_argument(
        '--norm',
        choices=['auto', 'keep', 'percentiles', 'window', 'window-expanded'],
        default='auto',
        help='Estratégia de normalização (padrão: auto)'
    )
    
    args = parser.parse_args()
    
    # Inicializa conversor
    converter = DicomConverter(
        enhance_contrast=not args.no_enhancement,
        remove_text=not args.no_text_removal,
        normalization=args.norm
    )
    
    try:
        if args.batch or os.path.isdir(args.input):
            # Conversão em lote
            converted_files = converter.batch_convert(
                args.input, 
                args.output, 
                args.format
            )
            print(f"\n✅ Conversão concluída: {len(converted_files)} arquivos processados")
            
        else:
            # Conversão de arquivo único
            success = converter.convert_dicom_to_image(
                args.input,
                args.output,
                args.format
            )
            
            if success:
                print(f"\n✅ Conversão bem-sucedida: {args.output}")
            else:
                print("\n❌ Falha na conversão")
                return 1
                
    except Exception as e:
        print(f"\n❌ Erro: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
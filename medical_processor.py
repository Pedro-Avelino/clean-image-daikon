#!/usr/bin/env python3
"""
Módulo de Processamento Especializado para Imagens Médicas
========================================================

Este módulo contém funções especializadas para diferentes modalidades
de imagens médicas (Raio-X, TC, RM, etc.) com técnicas otimizadas
para cada tipo de exame.
"""

import numpy as np
import cv2
from typing import Tuple, Dict, Optional
from skimage import filters, morphology, exposure
import logging


class MedicalImageProcessor:
    """Processador especializado para diferentes modalidades médicas."""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Configurações específicas por modalidade
        self.modality_configs = {
            'CR': {  # Radiografia Computadorizada
                'window_level': 2000,
                'window_center': 1000,
                'text_removal_aggressive': True,
                'enhance_bones': True
            },
            'DX': {  # Radiografia Digital
                'window_level': 2000,
                'window_center': 1000,
                'text_removal_aggressive': True,
                'enhance_bones': True
            },
            'CT': {  # Tomografia Computadorizada
                'window_level': 400,
                'window_center': 40,
                'text_removal_aggressive': False,
                'preserve_hounsfield': True
            },
            'MR': {  # Ressonância Magnética
                'normalize_intensity': True,
                'text_removal_aggressive': False,
                'enhance_contrast': True
            },
            'US': {  # Ultrassom
                'denoise_aggressive': True,
                'text_removal_aggressive': True,
                'preserve_echogenicity': True
            },
            'XA': {  # Angiografia
                'contrast_enhancement': True,
                'vessel_preservation': True,
                'text_removal_aggressive': False
            }
        }
    
    def detect_modality_specific_text(self, image: np.ndarray, 
                                    modality: str) -> np.ndarray:
        """
        Detecta texto específico para cada modalidade médica.
        
        Args:
            image: Imagem de entrada
            modality: Modalidade médica (CR, DX, CT, MR, US, XA)
            
        Returns:
            Máscara de regiões de texto
        """
        config = self.modality_configs.get(modality, {})
        
        if modality in ['CR', 'DX']:  # Raio-X
            return self._detect_xray_text(image, config)
        elif modality == 'CT':  # Tomografia
            return self._detect_ct_text(image, config)
        elif modality == 'MR':  # Ressonância
            return self._detect_mr_text(image, config)
        elif modality == 'US':  # Ultrassom
            return self._detect_ultrasound_text(image, config)
        else:  # Genérico
            return self._detect_generic_text(image)
    
    def _detect_xray_text(self, image: np.ndarray, config: dict) -> np.ndarray:
        """Detecção de texto otimizada para raios-X."""
        # Raios-X geralmente têm texto em bordas claras
        # e informações do paciente em cantos
        
        # Detecta regiões muito claras (possível texto)
        threshold_high = np.percentile(image, 98)
        bright_regions = image > threshold_high
        
        # Detecta bordas fortes (texto típico em raio-X)
        edges = cv2.Canny(image, 30, 100)
        
        # Operações morfológicas para conectar texto
        kernel_h = cv2.getStructuringElement(cv2.MORPH_RECT, (15, 3))
        kernel_v = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 15))
        
        text_horizontal = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel_h)
        text_vertical = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel_v)
        
        # Combina detecções
        text_mask = cv2.bitwise_or(text_horizontal, text_vertical)
        text_mask = cv2.bitwise_or(text_mask, bright_regions.astype(np.uint8) * 255)
        
        # Foca em regiões periféricas (onde geralmente está o texto)
        h, w = image.shape[:2]
        mask_peripheral = np.zeros_like(text_mask)
        
        # Bordas da imagem (onde geralmente está texto identificador)
        border_size = min(h, w) // 20
        mask_peripheral[:border_size, :] = 255  # Topo
        mask_peripheral[-border_size:, :] = 255  # Base
        mask_peripheral[:, :border_size] = 255  # Esquerda
        mask_peripheral[:, -border_size:] = 255  # Direita
        
        # Aplica máscara periférica
        text_mask = cv2.bitwise_and(text_mask, mask_peripheral)
        
        return text_mask
    
    def _detect_ct_text(self, image: np.ndarray, config: dict) -> np.ndarray:
        """Detecção de texto otimizada para tomografias."""
        # TCs têm texto geralmente em valores específicos de Hounsfield
        # e padrões geométricos regulares
        
        # Detecta regiões com valores extremos (ar = -1000, texto = variável)
        edges = cv2.Canny(image, 20, 60)
        
        # Kernel menor para TC (texto geralmente menor)
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (10, 2))
        text_regions = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel)
        
        # Filtra por tamanho (texto em TC é geralmente pequeno e uniforme)
        contours, _ = cv2.findContours(text_regions, cv2.RETR_EXTERNAL, 
                                     cv2.CHAIN_APPROX_SIMPLE)
        
        filtered_mask = np.zeros_like(text_regions)
        for contour in contours:
            area = cv2.contourArea(contour)
            x, y, w, h = cv2.boundingRect(contour)
            aspect_ratio = w / h if h > 0 else 0
            
            # Critérios específicos para texto em TC
            if (20 < area < 1000 and 
                0.2 < aspect_ratio < 10 and
                y > image.shape[0] * 0.1):  # Evita região superior (onde pode haver anatomia)
                cv2.fillPoly(filtered_mask, [contour], 255)
        
        return filtered_mask
    
    def _detect_mr_text(self, image: np.ndarray, config: dict) -> np.ndarray:
        """Detecção de texto otimizada para ressonância magnética."""
        # RMs têm características diferentes dependendo da sequência
        # Texto geralmente aparece em valores de sinal específicos
        
        # Normaliza intensidade primeiro
        image_norm = exposure.equalize_adapthist(image / image.max())
        image_norm = (image_norm * 255).astype(np.uint8)
        
        # Detecção de bordas adaptativa
        sigma = 1.0
        edges = filters.sobel(image_norm)
        edges = (edges > filters.threshold_otsu(edges)).astype(np.uint8) * 255
        
        # Conecta componentes de texto
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (8, 2))
        text_mask = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel)
        
        # Remove componentes muito pequenos ou grandes
        text_mask = morphology.remove_small_objects(
            text_mask.astype(bool), min_size=30, connectivity=2
        ).astype(np.uint8) * 255
        
        return text_mask
    
    def _detect_ultrasound_text(self, image: np.ndarray, config: dict) -> np.ndarray:
        """Detecção de texto otimizada para ultrassom."""
        # Ultrassom tem muito texto overlay e informações técnicas
        # Geralmente em regiões específicas da imagem
        
        # Detecta regiões escuras (fundo) e claras (texto)
        threshold = filters.threshold_otsu(image)
        
        # Texto em ultrassom geralmente aparece em regiões escuras
        dark_bg = image < threshold * 0.5
        bright_text = image > threshold * 1.5
        
        # Combina detecções
        potential_text = np.logical_or(dark_bg, bright_text).astype(np.uint8) * 255
        
        # Detecta bordas para texto
        edges = cv2.Canny(image, 10, 50)
        
        # Operações morfológicas agressivas para ultrassom
        kernel_h = cv2.getStructuringElement(cv2.MORPH_RECT, (20, 3))
        kernel_v = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 10))
        
        text_h = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel_h)
        text_v = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel_v)
        
        text_mask = cv2.bitwise_or(text_h, text_v)
        text_mask = cv2.bitwise_or(text_mask, potential_text)
        
        # Foca em regiões típicas de texto em ultrassom
        h, w = image.shape[:2]
        
        # Máscara para regiões comuns de texto
        info_regions = np.zeros_like(text_mask)
        info_regions[:h//4, :] = 255  # Região superior
        info_regions[h*3//4:, :] = 255  # Região inferior
        info_regions[:, :w//6] = 255  # Lateral esquerda
        info_regions[:, w*5//6:] = 255  # Lateral direita
        
        # Aplica máscara de regiões
        text_mask = cv2.bitwise_and(text_mask, info_regions)
        
        return text_mask
    
    def _detect_generic_text(self, image: np.ndarray) -> np.ndarray:
        """Detecção genérica de texto para modalidades não específicas."""
        # Implementação padrão
        edges = cv2.Canny(image, 50, 150)
        
        kernel_h = cv2.getStructuringElement(cv2.MORPH_RECT, (15, 2))
        kernel_v = cv2.getStructuringElement(cv2.MORPH_RECT, (2, 15))
        
        text_h = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel_h)
        text_v = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel_v)
        
        return cv2.bitwise_or(text_h, text_v)
    
    def enhance_image_by_modality(self, image: np.ndarray, 
                                modality: str) -> np.ndarray:
        """
        Melhora imagem baseada na modalidade específica.
        
        Args:
            image: Imagem de entrada
            modality: Modalidade médica
            
        Returns:
            Imagem melhorada
        """
        config = self.modality_configs.get(modality, {})
        
        if modality in ['CR', 'DX']:  # Raio-X
            return self._enhance_xray(image, config)
        elif modality == 'CT':  # Tomografia
            return self._enhance_ct(image, config)
        elif modality == 'MR':  # Ressonância
            return self._enhance_mr(image, config)
        elif modality == 'US':  # Ultrassom
            return self._enhance_ultrasound(image, config)
        else:  # Genérico
            return self._enhance_generic(image)
    
    def _enhance_xray(self, image: np.ndarray, config: dict) -> np.ndarray:
        """Melhoria específica para raios-X."""
        # Equalização histográfica adaptativa para raios-X
        enhanced = exposure.equalize_adapthist(image, clip_limit=0.02)
        enhanced = (enhanced * 255).astype(np.uint8)
        
        if config.get('enhance_bones', False):
            # Realça estruturas ósseas
            enhanced = cv2.addWeighted(image, 0.7, enhanced, 0.3, 0)
        
        return enhanced
    
    def _enhance_ct(self, image: np.ndarray, config: dict) -> np.ndarray:
        """Melhoria específica para tomografias."""
        if config.get('preserve_hounsfield', True):
            # Preserva valores Hounsfield, apenas ajusta contraste
            enhanced = exposure.rescale_intensity(image, out_range=(0, 255))
        else:
            enhanced = exposure.equalize_adapthist(image)
            enhanced = (enhanced * 255).astype(np.uint8)
        
        return enhanced
    
    def _enhance_mr(self, image: np.ndarray, config: dict) -> np.ndarray:
        """Melhoria específica para ressonância magnética."""
        if config.get('normalize_intensity', True):
            # Normalização de intensidade para RM
            enhanced = exposure.equalize_adapthist(image, clip_limit=0.01)
            enhanced = (enhanced * 255).astype(np.uint8)
        
        if config.get('enhance_contrast', True):
            # Melhoria de contraste suave
            enhanced = cv2.addWeighted(enhanced, 1.2, enhanced, -0.2, 0)
            enhanced = np.clip(enhanced, 0, 255).astype(np.uint8)
        
        return enhanced
    
    def _enhance_ultrasound(self, image: np.ndarray, config: dict) -> np.ndarray:
        """Melhoria específica para ultrassom."""
        if config.get('denoise_aggressive', True):
            # Redução agressiva de ruído para ultrassom
            enhanced = cv2.bilateralFilter(image, 9, 75, 75)
        else:
            enhanced = image.copy()
        
        # Melhoria de contraste
        enhanced = exposure.equalize_adapthist(enhanced, clip_limit=0.03)
        enhanced = (enhanced * 255).astype(np.uint8)
        
        return enhanced
    
    def _enhance_generic(self, image: np.ndarray) -> np.ndarray:
        """Melhoria genérica."""
        enhanced = exposure.equalize_adapthist(image, clip_limit=0.02)
        return (enhanced * 255).astype(np.uint8)
    
    def remove_patient_info_regions(self, image: np.ndarray, 
                                  modality: str) -> np.ndarray:
        """
        Remove regiões típicas onde aparecem informações do paciente.
        
        Args:
            image: Imagem de entrada
            modality: Modalidade médica
            
        Returns:
            Máscara das regiões a serem removidas
        """
        h, w = image.shape[:2]
        mask = np.zeros((h, w), dtype=np.uint8)
        
        if modality in ['CR', 'DX']:  # Raio-X
            # Cantos e bordas onde geralmente aparecem dados
            border = min(h, w) // 25
            
            # Canto superior esquerdo
            mask[:h//4, :w//4] = 255
            # Canto superior direito
            mask[:h//4, w*3//4:] = 255
            # Bordas
            mask[:border, :] = 255
            mask[-border:, :] = 255
            mask[:, :border] = 255
            mask[:, -border:] = 255
            
        elif modality == 'US':  # Ultrassom
            # Regiões típicas de informações em ultrassom
            mask[:h//6, :] = 255  # Topo
            mask[h*5//6:, :] = 255  # Base
            mask[:, :w//8] = 255  # Esquerda
            mask[:, w*7//8:] = 255  # Direita
            
        elif modality in ['CT', 'MR']:
            # Regiões menos agressivas para CT e RM
            border = min(h, w) // 40
            mask[:border, :] = 255
            mask[-border:, :] = 255
            mask[:, :border] = 255
            mask[:, -border:] = 255
        
        return mask


def get_dicom_modality_info(dicom_data) -> Dict[str, str]:
    """
    Extrai informações de modalidade do DICOM.
    
    Args:
        dicom_data: Dados do arquivo DICOM
        
    Returns:
        Dicionário com informações da modalidade
    """
    info = {
        'modality': getattr(dicom_data, 'Modality', 'Unknown'),
        'manufacturer': getattr(dicom_data, 'Manufacturer', 'Unknown'),
        'model': getattr(dicom_data, 'ManufacturerModelName', 'Unknown'),
        'body_part': getattr(dicom_data, 'BodyPartExamined', 'Unknown'),
        'view_position': getattr(dicom_data, 'ViewPosition', 'Unknown')
    }
    
    return info
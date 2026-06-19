import os
import logging
import cv2
import numpy as np
from pdf2image import convert_from_path

logger = logging.getLogger(__name__)

class CVService:
    """
    Servicio de Visión por Computadora para preprocesamiento de facturas y conversión de PDF a imagen.
    """

    def preprocess_document(self, file_path: str, output_dir: str) -> str:
        """
        Recibe la ruta de un PDF o imagen.
        - Si es PDF, lo convierte a imagen (primera página).
        - Aplica filtros de OpenCV (escala de grises, binarización/thresholding) para limpiar el documento.
        - Guarda el resultado en `output_dir` y retorna la ruta de la imagen procesada limpia.
        """
        logger.info(f"[CV] Iniciando preprocesamiento de: {file_path}")
        _, ext = os.path.splitext(file_path.lower())

        # Asegurar directorio de salida
        os.makedirs(output_dir, exist_ok=True)
        filename = os.path.basename(file_path)
        base_name, _ = os.path.splitext(filename)
        processed_filename = f"processed_{base_name}.png"
        processed_path = os.path.join(output_dir, processed_filename)

        # 1. Cargar la imagen o convertir de PDF
        if ext == ".pdf":
            logger.info(f"[CV] Convirtiendo PDF a imagen: {file_path}")
            try:
                pages = convert_from_path(file_path, first_page=1, last_page=1)
                if not pages:
                    raise Exception("El PDF no tiene páginas o no se pudo leer.")
                # Convertir objeto PIL a array de numpy (RGB a BGR para OpenCV)
                img_pil = pages[0]
                img = cv2.cvtColor(np.array(img_pil), cv2.COLOR_RGB2BGR)
            except Exception as e:
                logger.error(f"[CV] Error al convertir PDF: {str(e)}")
                raise Exception(f"Error al procesar PDF con pdf2image: {str(e)}")
        else:
            logger.info(f"[CV] Cargando imagen directa: {file_path}")
            img = cv2.imread(file_path)
            if img is None:
                raise Exception(f"No se pudo leer la imagen con OpenCV en la ruta: {file_path}")

        # 2. Aplicar filtros OpenCV
        logger.info("[CV] Aplicando escala de grises y binarización...")
        
        # Escala de grises
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Desenfoque Gaussiano leve para suavizar ruido y mejorar legibilidad de caracteres
        blurred = cv2.GaussianBlur(gray, (3, 3), 0)
        
        # Binarización / Thresholding tipo Otsu
        _, thresh = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

        # 3. Guardar la imagen limpia procesada
        cv2.imwrite(processed_path, thresh)
        logger.info(f"[CV] Documento preprocesado y guardado en: {processed_path}")

        return processed_path

    def preprocess_image(self, file_bytes: bytes) -> bytes:
        logger.info("[CV] Aplicando preprocesamiento básico a bytes de imagen...")
        try:
            nparr = np.frombuffer(file_bytes, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            if img is None:
                return file_bytes
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            blurred = cv2.GaussianBlur(gray, (3, 3), 0)
            _, thresholded = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            _, encoded_img = cv2.imencode('.png', thresholded)
            return encoded_img.tobytes()
        except Exception as e:
            logger.error(f"[CV] Error en preprocess_image: {e}")
            return file_bytes

cv_service = CVService()

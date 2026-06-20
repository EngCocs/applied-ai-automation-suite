import re
import logging
import easyocr
from datetime import datetime, date

logger = logging.getLogger(__name__)

class OCRService:
    """
    Servicio encargado de extraer texto y datos estructurados de documentos de facturas usando EasyOCR y Regex.
    """
    
    def __init__(self):
        # Inicializar el lector de EasyOCR para español e inglés sin GPU para compatibilidad
        logger.info("[OCR] Inicializando lector EasyOCR (es/en)...")
        self.reader = easyocr.Reader(['es', 'en'], gpu=False)

    def extract_text(self, image_path: str) -> str:
        """
        Extrae el texto de una imagen limpia procesada.
        """
        logger.info(f"[OCR] Extrayendo texto de la imagen: {image_path}")
        try:
            results = self.reader.readtext(image_path, detail=0)
            text = "\n".join(results)
            logger.info(f"[OCR] Extracción exitosa. {len(results)} bloques de texto encontrados.")
            return text
        except Exception as e:
            logger.error(f"[OCR] Error al extraer texto con EasyOCR: {str(e)}")
            raise Exception(f"Error en extracción OCR: {str(e)}")

    def parse_invoice_data(self, text: str) -> dict:
        """
        Analiza el texto mediante expresiones regulares para extraer los campos clave de la factura.
        """
        logger.info("[OCR] Parseando campos mediante Regex del texto extraído...")

        # Limpiar texto por líneas
        lines = [line.strip() for line in text.split('\n') if line.strip()]

        invoice_number = None
        issue_date = None
        provider_name = None
        nit = None
        subtotal = 0.0
        taxes = 0.0
        total = 0.0

        # Helper para limpiar y convertir montos decimales
        def clean_amount(val_str: str) -> float:
            # Eliminar todos los caracteres excepto dígitos, comas y puntos
            cleaned = re.sub(r'[^\d.,]', '', val_str)
            if not cleaned:
                return 0.0
            
            # Identificar el último separador (coma o punto) como decimal y los anteriores como miles
            separators = [i for i, char in enumerate(cleaned) if char in '.,']
            if separators:
                decimal_idx = separators[-1]
                decimal_char = cleaned[decimal_idx]
                
                # Remover separadores de miles del entero
                thousand_chars = '.,'.replace(decimal_char, '')
                integer_part = cleaned[:decimal_idx]
                for char in thousand_chars:
                    integer_part = integer_part.replace(char, '')
                # Quitar duplicados del mismo carácter decimal si por error de OCR aparecieran en la parte entera
                integer_part = integer_part.replace(decimal_char, '')
                
                decimal_part = cleaned[decimal_idx + 1:]
                cleaned = f"{integer_part}.{decimal_part}"
            
            try:
                return float(cleaned)
            except ValueError:
                return 0.0

        # Helper robusto para buscar montos después de una palabra clave
        def extract_amount_after_keyword(keyword_pattern: str) -> float:
            # Busca la palabra clave e intenta encontrar el primer número (que empiece con dígito) en los 40 caracteres siguientes
            match = re.search(keyword_pattern + r'[\s\S]{0,40}?(\d[\d.,]*)', text, re.IGNORECASE)
            if match:
                return clean_amount(match.group(1))
            return 0.0

        # 1. NIT (búsqueda posicional y formato estricto con tolerancia de OCR como NT, N1T, etc.)
        nit_match = re.search(r'(?i)(?:nit|rut|nt|n1t|ni7|n\.i\.t\.)[\s\.:-]*(\d{6,8})[\s-]?([0-9Kk])\b', text)
        if nit_match:
            nit = f"{nit_match.group(1)}-{nit_match.group(2)}"
        else:
            # Fallback a búsqueda flexible o general
            nit_match_fallback = re.search(r'(?i)\b(?:nit|rut|nt|n1t|ni7|n\.i\.t\.)[\s\.:-]*([0-9Kk-]+)', text)
            if nit_match_fallback:
                nit = nit_match_fallback.group(1).strip()
            else:
                # Búsqueda libre del formato de NIT guatemalteco (ej. 1234567-8 o 1234567 8)
                nit_free = re.search(r'\b(\d{5,10})[\s-]?([0-9Kk])\b', text)
                if nit_free:
                    nit = f"{nit_free.group(1)}-{nit_free.group(2)}"

        # 2. Número de Factura (usa límites de palabra \b, tolera espacios internos ej: FAC 00001, pero evita saltos de línea)
        inv_match = re.search(r'(?i)\b(?:factura|invoice|no\.?|num\.?|número|numero)\b\s*(?:serie\s+[a-zA-Z0-9]+)?\s*[:#\.-]?\s*([a-zA-Z0-9-]+(?:[ \t]+[a-zA-Z0-9-]+)*)', text)
        if inv_match:
            # Reemplazar múltiples espacios con un guion para normalizar (ej. "FAC 00001" -> "FAC-00001")
            invoice_number = re.sub(r'\s+', '-', inv_match.group(1).strip())
        else:
            # Buscar cualquier identificador con guión que parezca serie-número
            inv_free = re.search(r'\b([A-Z0-9]{2,5}-\d{3,8})\b', text)
            if inv_free:
                invoice_number = inv_free.group(1).strip()

        # 3. Fecha (DD/MM/AAAA, AAAA-MM-DD, etc.)
        date_match = re.search(r'(?i)\b(?:fecha|date|emisión|emision|fadha)\b[\s\S]{0,20}?(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{4}[/-]\d{1,2}[/-]\d{1,2})', text)
        if not date_match:
            # Búsqueda general de cualquier formato de fecha en el documento
            date_match = re.search(r'\b(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{4}[/-]\d{1,2}[/-]\d{1,2})\b', text)
        
        if date_match:
            date_str = date_match.group(1).replace('-', '/')
            # Si el OCR leyó mal la fecha (ej. 17208/2028 en vez de 17/06/2028), intentamos corregir el separador extra
            if len(date_str) > 10:
                # Caso especial de dígitos de más pegados por mala segmentación
                date_str = re.sub(r'(\d{2})\d(\d{2})', r'\1/\2', date_str)
            
            for fmt in ('%d/%m/%Y', '%Y/%m/%d', '%d/%m/%y'):
                try:
                    issue_date = datetime.strptime(date_str, fmt).date()
                    break
                except ValueError:
                    pass
        if not issue_date:
            # Defecto hoy si no es legible
            issue_date = date.today()

        # 4. Proveedor
        prov_match = re.search(r'(?i)(?:proveedor|emisor|vendedor|supplier|razon\s*social|razón\s*social|provedor)\s*[:\-]?\s*([^\n]+)', text)
        if prov_match:
            provider_name = prov_match.group(1).strip()
        elif len(lines) > 0:
            # Si no hay etiqueta de proveedor, tomamos la primera línea del documento (suele ser el encabezado/nombre del emisor)
            provider_name = lines[0]

        subtotal = extract_amount_after_keyword(r'\b(?:subtotal|sub-total|sub\s*total|suoe|suototal|subt|sbtotal)\b')
        # Impuestos (IVA): búsqueda posicional robusta ignorando porcentaje opcional (ej: IVA 12% o IVA (12%))
        taxes_match = re.search(r'(?i)\b(?:iva|impuesto|impuestos|taxes|tax)\b(?:\s*\(?\d+\s*%\)?|\s*\(\d+\)?|\s+12\b)?[:;\s\-]*Q?\s*((?:\d{1,3}(?:[.,]\d{3})+|\d+)[.,]\d{2})', text)
        if taxes_match:
            taxes = clean_amount(taxes_match.group(1))
        else:
            taxes = extract_amount_after_keyword(r'\b(?:iva|impuesto|taxes|tax|impuestos)\b')
        
        # Total: búsqueda posicional e ignora símbolo Q (tolerando errores de OCR como TOIAL, TOTAI, T0TAL) y separadores ";"
        total_match = re.search(r'(?i)\b(?:total|toial|totai|t0tal)\b[:;\s]*Q?\s*((?:\d{1,3}(?:[.,]\d{3})+|\d+)[.,]\d{2})', text)
        if total_match:
            total = clean_amount(total_match.group(1))
        else:
            total = extract_amount_after_keyword(r'\b(?:total|toial|totai|t0tal|neto|monto\s*total)\b')

        # Si el total dio cero pero el subtotal es válido, recalcular total
        if total == 0.0 and subtotal > 0.0:
            total = subtotal + taxes

        return {
            "invoice_number": invoice_number,
            "issue_date": issue_date,
            "provider_name": provider_name,
            "nit": nit,
            "subtotal": subtotal,
            "taxes": taxes,
            "total": total,
            "ocr_text": text
        }

ocr_service = OCRService()

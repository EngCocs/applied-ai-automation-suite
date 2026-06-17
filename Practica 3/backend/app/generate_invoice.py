from PIL import Image, ImageDraw

# Crear una imagen en blanco de 800x600 con fondo blanco
img = Image.new('RGB', (800, 600), color=(255, 255, 255))
d = ImageDraw.Draw(img)

# Escribir el texto estructurado de la factura para que EasyOCR y el Parser de Regex lo procesen
text = """
DISTRIBUIDORA LA BENDICION
NIT: 9012345-6
Direccion: Avenida de la Reforma, Guatemala

DOCUMENTO DE FACTURA COMERCIAL
Serie: FEL
Numero de Factura: FAC-2026-001
Fecha de Emision: 17/06/2026

DESCRIPCION DE LOS SERVICIOS:
- 1x Desarrollo de Software Backend    Q 1,000.00

-----------------------------------------------------
SUBTOTAL: Q 1,000.00
Impuesto IVA (12%): Q 120.00
TOTAL FACTURA: Q 1,120.00
-----------------------------------------------------
¡Gracias por su preferencia!
"""

# Dibujar el texto en color negro
d.text((50, 50), text, fill=(0, 0, 0))

# Guardar la imagen en el directorio de la aplicación
img.save("/app/app/invoice_sample.png")
print("Imagen de factura de prueba autogenerada en: /app/app/invoice_sample.png")

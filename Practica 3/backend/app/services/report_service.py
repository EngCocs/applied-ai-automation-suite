import io
import csv
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from fpdf import FPDF

from app.models.schema import Invoice

class ReportService:
    """
    Servicio encargado de la generación de reportes administrativos en formatos PDF, Excel y CSV.
    """

    def generate_pdf(self, invoices: list[Invoice]) -> bytes:
        """
        Genera un reporte administrativo en formato PDF en memoria.
        """
        pdf = FPDF(orientation='L', unit='mm', format='A4')
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()
        
        # Título del Reporte
        pdf.set_font('helvetica', 'B', 18)
        pdf.set_text_color(26, 54, 93) # Color azul premium
        pdf.cell(0, 10, 'Reporte Administrativo de Facturas', border=False, ln=True, align='C')
        pdf.set_font('helvetica', 'I', 10)
        pdf.set_text_color(100, 116, 139)
        pdf.cell(0, 6, f'Generado el: {datetime.now().strftime("%d/%m/%Y %H:%M:%S")}', border=False, ln=True, align='C')
        pdf.ln(8)

        # Encabezados de Tabla
        pdf.set_font('helvetica', 'B', 10)
        pdf.set_fill_color(26, 54, 93) # Fondo azul para encabezados
        pdf.set_text_color(255, 255, 255) # Texto blanco
        
        headers = [
            ("No. Factura", 35),
            ("NIT Proveedor", 30),
            ("Nombre Proveedor", 75),
            ("Fecha Emisión", 30),
            ("Subtotal", 25),
            ("Impuestos (IVA)", 32),
            ("Total", 25),
            ("Estado", 25)
        ]
        
        for name, width in headers:
            pdf.cell(width, 8, name, border=1, align='C', fill=True)
        pdf.ln()

        # Filas de la Tabla
        pdf.set_font('helvetica', '', 9)
        pdf.set_text_color(30, 41, 59)
        
        fill = False
        total_subtotal = 0.0
        total_taxes = 0.0
        total_amount = 0.0
        
        for inv in invoices:
            # Alternar color de fondo
            if fill:
                pdf.set_fill_color(241, 245, 249) # Gris muy claro
            else:
                pdf.set_fill_color(255, 255, 255)
                
            pdf.cell(35, 7, str(inv.invoice_number), border=1, align='L', fill=True)
            pdf.cell(30, 7, str(inv.extracted_nit or "N/A"), border=1, align='C', fill=True)
            
            # Recortar nombre del proveedor si es muy largo
            prov_name = str(inv.extracted_provider_name or "N/A")
            if len(prov_name) > 35:
                prov_name = prov_name[:32] + "..."
            pdf.cell(75, 7, prov_name, border=1, align='L', fill=True)
            
            pdf.cell(30, 7, str(inv.issue_date), border=1, align='C', fill=True)
            pdf.cell(25, 7, f'Q {inv.subtotal:.2f}', border=1, align='R', fill=True)
            pdf.cell(32, 7, f'Q {inv.taxes:.2f}', border=1, align='R', fill=True)
            pdf.cell(25, 7, f'Q {inv.total:.2f}', border=1, align='R', fill=True)
            
            status_str = inv.status.value if hasattr(inv.status, 'value') else str(inv.status)
            pdf.cell(25, 7, status_str, border=1, align='C', fill=True)
            
            total_subtotal += inv.subtotal
            total_taxes += inv.taxes
            total_amount += inv.total
            
            pdf.ln()
            fill = not fill

        # Resumen / Totales
        pdf.ln(4)
        pdf.set_fill_color(226, 232, 240) # Gris de énfasis
        pdf.set_font('helvetica', 'B', 10)
        pdf.cell(170, 8, 'TOTAL GENERAL', border=1, align='R', fill=True)
        pdf.cell(25, 8, f'Q {total_subtotal:.2f}', border=1, align='R', fill=True)
        pdf.cell(32, 8, f'Q {total_taxes:.2f}', border=1, align='R', fill=True)
        pdf.cell(25, 8, f'Q {total_amount:.2f}', border=1, align='R', fill=True)
        pdf.cell(25, 8, '', border=1, fill=True) # Celda de relleno para estado
        pdf.ln(12)

        # Sección de Resumen Estadístico
        pdf.set_font('helvetica', 'B', 12)
        pdf.set_text_color(26, 54, 93)
        pdf.cell(0, 6, 'Resumen Estadístico', border=False, ln=True, align='L')
        pdf.line(10, pdf.get_y(), 287, pdf.get_y()) # Línea horizontal decorativa
        pdf.ln(3)

        pdf.set_font('helvetica', '', 10)
        pdf.set_text_color(51, 65, 85)
        pdf.cell(60, 6, f'Total de facturas procesadas: {len(invoices)}', border=False, ln=True)
        pdf.cell(60, 6, f'Monto neto facturado: Q {total_subtotal:.2f}', border=False, ln=True)
        pdf.cell(60, 6, f'Total de impuestos acumulados (IVA): Q {total_taxes:.2f}', border=False, ln=True)
        pdf.set_font('helvetica', 'B', 10)
        pdf.cell(60, 6, f'Monto final acumulado: Q {total_amount:.2f}', border=False, ln=True)

        return bytes(pdf.output())

    def generate_excel(self, invoices: list[Invoice]) -> bytes:
        """
        Genera un archivo Excel con las facturas en memoria.
        """
        wb = Workbook()
        ws = wb.active
        ws.title = "Reporte de Facturas"

        # Mostrar líneas de cuadrícula
        ws.views.sheetView[0].showGridLines = True

        # Estilo del encabezado
        header_fill = PatternFill(start_color="1A365D", end_color="1A365D", fill_type="solid")
        header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        center_align = Alignment(horizontal="center", vertical="center", wrap_text=True)

        headers = [
            "ID Factura", "Número Factura", "Fecha de Emisión", 
            "NIT Proveedor", "Nombre Proveedor", "Subtotal (Q)", 
            "Impuestos (Q)", "Total (Q)", "Estado", "Fecha de Creación"
        ]
        
        ws.append(headers)

        # Aplicar estilos a cabeceras
        for col_idx in range(1, len(headers) + 1):
            cell = ws.cell(row=1, column=col_idx)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = center_align

        # Agregar datos
        for inv in invoices:
            status_str = inv.status.value if hasattr(inv.status, 'value') else str(inv.status)
            created_at_naive = inv.created_at.replace(tzinfo=None) if inv.created_at else None
            
            row = [
                inv.id,
                inv.invoice_number,
                inv.issue_date,
                inv.extracted_nit or "N/A",
                inv.extracted_provider_name or "N/A",
                inv.subtotal,
                inv.taxes,
                inv.total,
                status_str,
                created_at_naive
            ]
            ws.append(row)

        # Autoajustar columnas
        for col in ws.columns:
            max_len = 0
            col_letter = col[0].column_letter
            for cell in col:
                # Si el valor tiene saltos de línea o es fecha, estimar tamaño
                val_str = str(cell.value or '')
                if cell.number_format and ('yy' in cell.number_format or 'mm' in cell.number_format):
                    val_str = "2026-06-17 00:00:00"
                if len(val_str) > max_len:
                    max_len = len(val_str)
            ws.column_dimensions[col_letter].width = max(max_len + 3, 12)

        # Escribir a buffer de memoria
        out = io.BytesIO()
        wb.save(out)
        out.seek(0)
        return out.getvalue()

    def generate_csv(self, invoices: list[Invoice]) -> bytes:
        """
        Genera un archivo CSV con las facturas en memoria.
        """
        out = io.StringIO()
        writer = csv.writer(out, delimiter=',', quotechar='"', quoting=csv.QUOTE_MINIMAL)

        # Cabeceras
        writer.writerow([
            "ID Factura", "Numero Factura", "Fecha Emision", 
            "NIT Proveedor", "Nombre Proveedor", "Subtotal", 
            "Impuestos", "Total", "Estado", "Fecha Creacion"
        ])

        # Datos
        for inv in invoices:
            status_str = inv.status.value if hasattr(inv.status, 'value') else str(inv.status)
            writer.writerow([
                inv.id,
                inv.invoice_number,
                inv.issue_date,
                inv.extracted_nit or "N/A",
                inv.extracted_provider_name or "N/A",
                inv.subtotal,
                inv.taxes,
                inv.total,
                status_str,
                inv.created_at
            ])

        # Obtener los bytes codificados en UTF-8
        return out.getvalue().encode('utf-8')

report_service = ReportService()

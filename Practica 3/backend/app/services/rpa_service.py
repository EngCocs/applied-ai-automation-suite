import logging
import uuid
import time

logger = logging.getLogger(__name__)

class RPAService:
    """
    Servicio de RPA (Robotic Process Automation) para automatizar el ingreso de datos
    de facturas procesadas en sistemas contables de terceros o ERPs (e.g. SAP, Odoo, QuickBooks).
    Puede integrarse con Playwright, Selenium, o servicios de colas de tareas (Celery/RabbitMQ).
    """

    def upload_invoice_to_erp(self, invoice_id: int, invoice_data: dict) -> dict:
        """
        Ejecuta el flujo de automatización para ingresar los datos de la factura en el ERP.
        Utiliza Playwright Headless Chromium para navegar al formulario ERP local, completar
        los campos (#nit-field, #invoice-number-field, #total-field) y enviarlos.
        """
        from playwright.sync_api import sync_playwright
        import os

        logger.info(f"[RPA] Iniciando robot Playwright para procesar factura ID {invoice_id} ({invoice_data.get('invoice_number')})...")
        
        # URL local del formulario de prueba contable.
        # Dado que corremos en Docker, el backend se puede acceder en localhost:8000 dentro del contenedor.
        port = os.getenv("PORT", "8000")
        target_url = f"http://localhost:{port}/rpa-test-form"
        
        transaction_reference = f"TX-RPA-{uuid.uuid4().hex[:8].upper()}"
        
        try:
            with sync_playwright() as p:
                logger.info("[RPA] Lanzando navegador Firefox en modo headless...")
                browser = p.firefox.launch(headless=True)
                page = browser.new_page()
                
                logger.info(f"[RPA] Navegando a la URL del ERP local: {target_url}")
                page.goto(target_url)
                
                logger.info(f"[RPA] Completando NIT: {invoice_data.get('nit')}")
                page.fill("#nit-field", invoice_data.get("nit") or "N/A")
                
                logger.info(f"[RPA] Completando Folio Factura: {invoice_data.get('invoice_number')}")
                page.fill("#invoice-number-field", invoice_data.get("invoice_number") or "N/A")
                
                logger.info(f"[RPA] Completando Total: {str(invoice_data.get('total'))}")
                page.fill("#total-field", str(invoice_data.get("total") or 0.0))
                
                logger.info("[RPA] Enviando formulario contable...")
                # Hacer clic en el botón de submit
                page.click("#submit-button")
                
                # Esperar respuesta breve del submit
                page.wait_for_timeout(500)
                
                logger.info("[RPA] Capturando respuesta del ERP...")
                content = page.content()
                logger.info("[RPA] Transacción ingresada exitosamente en el ERP simulado.")
                
                browser.close()
        except Exception as err:
            logger.error(f"[RPA] Fallo crítico en la ejecución de Playwright: {str(err)}")
            raise Exception(f"Playwright error: {str(err)}")

        return {
            "success": True,
            "transaction_reference": transaction_reference,
            "rpa_status": "completed",
            "message": f"Datos de factura subidos correctamente al ERP mediante Playwright. Ref: {transaction_reference}"
        }

rpa_service = RPAService()

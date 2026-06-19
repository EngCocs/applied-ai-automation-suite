import React, { useState } from 'react';
import { reportService } from '../services/api';
import { FileDown, Mail, AlertCircle, CheckCircle2, RefreshCw, X } from 'lucide-react';

export default function ReportButtons({ statusFilter }) {
  const [showMailModal, setShowMailModal] = useState(false);
  const [mailFormat, setMailFormat] = useState('pdf');
  const [recipientEmail, setRecipientEmail] = useState('emiliocort50@gmail.com');
  const [mailLoading, setMailLoading] = useState(false);
  const [mailError, setMailError] = useState('');
  const [mailSuccess, setMailSuccess] = useState('');

  const triggerDownload = (blob, filename) => {
    const url = window.URL.createObjectURL(new Blob([blob]));
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', filename);
    document.body.appendChild(link);
    link.click();
    link.parentNode.removeChild(link);
  };

  const handleDownload = async (format) => {
    try {
      let data;
      const timestamp = new Date().toISOString().slice(0, 19).replace(/[-T:]/g, "_");
      if (format === 'pdf') {
        data = await reportService.downloadPdf(statusFilter);
        triggerDownload(data, `reporte_facturas_${timestamp}.pdf`);
      } else if (format === 'excel') {
        data = await reportService.downloadExcel(statusFilter);
        triggerDownload(data, `reporte_facturas_${timestamp}.xlsx`);
      } else if (format === 'csv') {
        data = await reportService.downloadCsv(statusFilter);
        triggerDownload(data, `reporte_facturas_${timestamp}.csv`);
      }
    } catch (err) {
      console.error(err);
      alert('Error al descargar el reporte administrativo.');
    }
  };

  const handleSendMail = async (e) => {
    e.preventDefault();
    setMailError('');
    setMailSuccess('');
    setMailLoading(true);

    try {
      await reportService.emailReport(mailFormat, recipientEmail, statusFilter);
      setMailSuccess(`Reporte (${mailFormat.toUpperCase()}) enviado con éxito a ${recipientEmail}.`);
    } catch (err) {
      console.error(err);
      setMailError(
        err.response?.data?.detail || 
        'No se pudo enviar el reporte por correo. Verifique la contraseña de aplicación SMTP en el backend.'
      );
    } finally {
      setMailLoading(false);
    }
  };

  return (
    <div className="glass rounded-3xl p-6 border border-slate-800 shadow-xl flex flex-col md:flex-row md:items-center justify-between gap-6">
      
      <div>
        <h3 className="text-lg font-semibold text-slate-100 flex items-center gap-2">
          <FileDown className="w-5 h-5 text-emerald-400" />
          Exportar y Distribución de Reportes
        </h3>
        <p className="text-xs text-slate-400 mt-0.5">
          {statusFilter ? `Filtrando por estado: ${statusFilter}` : 'Exportando todas las facturas en base de datos'}
        </p>
      </div>

      <div className="flex flex-wrap items-center gap-3">
        {/* PDF Button */}
        <button
          onClick={() => handleDownload('pdf')}
          className="flex items-center gap-1.5 px-4 py-2.5 bg-red-500/10 hover:bg-red-500 hover:text-white border border-red-500/20 text-red-400 rounded-xl font-semibold text-xs active:scale-95 transition-all"
        >
          <FileDown className="w-4 h-4" /> PDF
        </button>

        {/* Excel Button */}
        <button
          onClick={() => handleDownload('excel')}
          className="flex items-center gap-1.5 px-4 py-2.5 bg-emerald-500/10 hover:bg-emerald-500 hover:text-white border border-emerald-500/20 text-emerald-400 rounded-xl font-semibold text-xs active:scale-95 transition-all"
        >
          <FileDown className="w-4 h-4" /> Excel
        </button>

        {/* CSV Button */}
        <button
          onClick={() => handleDownload('csv')}
          className="flex items-center gap-1.5 px-4 py-2.5 bg-sky-500/10 hover:bg-sky-500 hover:text-white border border-sky-500/20 text-sky-400 rounded-xl font-semibold text-xs active:scale-95 transition-all"
        >
          <FileDown className="w-4 h-4" /> CSV
        </button>

        {/* Email Distribution Button */}
        <button
          onClick={() => setShowMailModal(true)}
          className="flex items-center gap-1.5 px-4 py-2.5 bg-indigo-600 hover:bg-indigo-500 text-white rounded-xl font-semibold text-xs shadow-md shadow-indigo-600/10 active:scale-95 transition-all"
        >
          <Mail className="w-4 h-4" /> Enviar por Correo
        </button>
      </div>

      {/* Mail Modal Dialog */}
      {showMailModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/80 backdrop-blur-sm p-4">
          <div className="w-full max-w-md bg-slate-900 border border-slate-800 rounded-3xl p-6 shadow-2xl relative">
            <button
              onClick={() => {
                setShowMailModal(false);
                setMailError('');
                setMailSuccess('');
              }}
              className="absolute top-4 right-4 text-slate-400 hover:text-slate-200 transition-colors"
            >
              <X className="w-5 h-5" />
            </button>

            <h3 className="text-lg font-bold text-slate-100 mb-2 flex items-center gap-2">
              <Mail className="w-5 h-5 text-indigo-400" />
              Enviar Reporte Administrativo
            </h3>
            <p className="text-xs text-slate-400 mb-5">
              Genera el reporte en tiempo real y lo envía usando SMTP/TLS.
            </p>

            <form onSubmit={handleSendMail} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1">
                  Formato de Salida
                </label>
                <select
                  value={mailFormat}
                  onChange={(e) => setMailFormat(e.target.value)}
                  className="w-full bg-slate-950 border border-slate-800 rounded-xl py-2.5 px-3.5 text-sm text-slate-200 focus:outline-none focus:ring-2 focus:ring-primary-500/50"
                >
                  <option value="pdf">Documento PDF (.pdf)</option>
                  <option value="excel">Hoja de Cálculo Excel (.xlsx)</option>
                  <option value="csv">Valores Separados por Comas (.csv)</option>
                </select>
              </div>

              <div>
                <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1">
                  Correo del Destinatario
                </label>
                <input
                  type="email"
                  required
                  value={recipientEmail}
                  onChange={(e) => setRecipientEmail(e.target.value)}
                  placeholder="ejemplo@correo.com"
                  className="w-full bg-slate-950 border border-slate-800 rounded-xl py-2.5 px-3.5 text-sm text-slate-200 placeholder-slate-600 focus:outline-none focus:ring-2 focus:ring-primary-500/50"
                />
              </div>

              {mailError && (
                <div className="bg-red-500/10 border border-red-500/20 text-red-200 px-3.5 py-2.5 rounded-xl text-xs flex items-start gap-2">
                  <AlertCircle className="w-4 h-4 text-red-400 shrink-0 mt-0.5" />
                  <span>{mailError}</span>
                </div>
              )}

              {mailSuccess && (
                <div className="bg-emerald-500/10 border border-emerald-500/20 text-emerald-200 px-3.5 py-2.5 rounded-xl text-xs flex items-start gap-2">
                  <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0 mt-0.5" />
                  <span>{mailSuccess}</span>
                </div>
              )}

              <div className="flex gap-3 pt-2">
                <button
                  type="button"
                  onClick={() => {
                    setShowMailModal(false);
                    setMailError('');
                    setMailSuccess('');
                  }}
                  className="w-1/2 border border-slate-800 hover:bg-slate-800/40 text-slate-400 hover:text-slate-200 font-semibold py-2.5 rounded-xl text-xs transition-all"
                >
                  Cancelar
                </button>
                <button
                  type="submit"
                  disabled={mailLoading}
                  className="w-1/2 bg-gradient-to-r from-primary-600 to-indigo-600 hover:from-primary-500 hover:to-indigo-500 text-white font-semibold py-2.5 rounded-xl text-xs transition-all flex items-center justify-center gap-1.5 shadow-md shadow-primary-600/10"
                >
                  {mailLoading ? (
                    <>
                      <RefreshCw className="w-4.5 h-4.5 animate-spin" />
                      <span>Enviando...</span>
                    </>
                  ) : (
                    <span>Enviar Correo</span>
                  )}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

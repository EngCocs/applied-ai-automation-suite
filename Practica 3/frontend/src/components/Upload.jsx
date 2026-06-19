import React, { useState, useRef } from 'react';
import { invoiceService } from '../services/api';
import { UploadCloud, FileText, AlertCircle, CheckCircle2, RefreshCw } from 'lucide-react';

export default function Upload({ onUploadSuccess }) {
  const [dragActive, setDragActive] = useState(false);
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  
  const inputRef = useRef(null);

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      validateAndSetFile(e.dataTransfer.files[0]);
    }
  };

  const handleChange = (e) => {
    e.preventDefault();
    if (e.target.files && e.target.files[0]) {
      validateAndSetFile(e.target.files[0]);
    }
  };

  const validateAndSetFile = (selectedFile) => {
    setError('');
    setSuccess('');
    
    const allowedExtensions = ['.pdf', '.png', '.jpg', '.jpeg'];
    const filename = selectedFile.name.toLowerCase();
    const isAllowed = allowedExtensions.some(ext => filename.endsWith(ext));

    if (!isAllowed) {
      setError('Formato no soportado. Por favor, sube un archivo PDF o una imagen (PNG, JPG).');
      setFile(null);
      return;
    }

    if (selectedFile.size > 10 * 1024 * 1024) { // 10MB limit
      setError('El archivo supera el límite permitido de 10MB.');
      setFile(null);
      return;
    }

    setFile(selectedFile);
  };

  const handleUpload = async () => {
    if (!file) return;
    setError('');
    setSuccess('');
    setLoading(true);

    try {
      const data = await invoiceService.uploadInvoice(file);
      setSuccess(`Factura "${data.invoice_number}" procesada e ingresada correctamente.`);
      setFile(null);
      if (onUploadSuccess) {
        onUploadSuccess(data);
      }
    } catch (err) {
      console.error(err);
      setError(
        err.response?.data?.detail || 
        'Error al procesar la factura. Asegúrate de que el documento sea legible.'
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="glass rounded-3xl p-6 border border-slate-800 shadow-xl">
      <h3 className="text-lg font-semibold text-slate-100 mb-4 flex items-center gap-2">
        <UploadCloud className="w-5 h-5 text-primary-400" />
        Subir Nueva Factura (PDF o Imagen)
      </h3>

      <div
        onDragEnter={handleDrag}
        onDragOver={handleDrag}
        onDragLeave={handleDrag}
        onDrop={handleDrop}
        onClick={() => inputRef.current.click()}
        className={`relative border-2 border-dashed rounded-2xl p-8 flex flex-col items-center justify-center cursor-pointer transition-all ${
          dragActive 
            ? 'border-primary-500 bg-primary-950/15' 
            : 'border-slate-800 hover:border-slate-700 bg-slate-900/40 hover:bg-slate-900/60'
        }`}
      >
        <input
          ref={inputRef}
          type="file"
          className="hidden"
          accept=".pdf,.png,.jpg,.jpeg"
          onChange={handleChange}
          disabled={loading}
        />

        <div className="w-14 h-14 rounded-full bg-slate-950 flex items-center justify-center border border-slate-800 mb-4 text-slate-400">
          <UploadCloud className="w-7 h-7 text-primary-400" />
        </div>

        {file ? (
          <div className="text-center">
            <p className="text-sm font-semibold text-slate-200 flex items-center justify-center gap-1.5 mb-1">
              <FileText className="w-4 h-4 text-primary-400" />
              {file.name}
            </p>
            <p className="text-xs text-slate-500">
              {(file.size / (1024 * 1024)).toFixed(2)} MB
            </p>
          </div>
        ) : (
          <div className="text-center">
            <p className="text-sm font-medium text-slate-200">
              Arrastra tu archivo aquí o haz clic para buscar
            </p>
            <p className="text-xs text-slate-500 mt-1">
              PDF, PNG, JPG o JPEG (Máximo 10MB)
            </p>
          </div>
        )}

        {dragActive && (
          <div className="absolute inset-0 bg-primary-600/10 rounded-2xl pointer-events-none border border-primary-500"></div>
        )}
      </div>

      {error && (
        <div className="mt-4 bg-red-500/10 border border-red-500/20 text-red-200 px-4 py-3 rounded-xl text-sm flex items-start gap-2">
          <AlertCircle className="w-4 h-4 text-red-400 shrink-0 mt-0.5" />
          <span>{error}</span>
        </div>
      )}

      {success && (
        <div className="mt-4 bg-emerald-500/10 border border-emerald-500/20 text-emerald-200 px-4 py-3 rounded-xl text-sm flex items-start gap-2">
          <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0 mt-0.5" />
          <span>{success}</span>
        </div>
      )}

      {file && (
        <button
          onClick={(e) => {
            e.stopPropagation();
            handleUpload();
          }}
          disabled={loading}
          className="w-full mt-4 bg-gradient-to-r from-primary-600 to-indigo-600 hover:from-primary-500 hover:to-indigo-500 text-white font-semibold py-2.5 px-4 rounded-xl active:scale-[0.98] transition-all flex items-center justify-center gap-2 shadow-lg disabled:opacity-50 disabled:pointer-events-none"
        >
          {loading ? (
            <>
              <RefreshCw className="w-4 h-4 animate-spin" />
              <span>Ejecutando CV + OCR...</span>
            </>
          ) : (
            <span>Procesar Factura</span>
          )}
        </button>
      )}
    </div>
  );
}

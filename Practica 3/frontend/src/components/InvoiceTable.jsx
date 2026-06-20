import React, { useState } from 'react';
import { invoiceService } from '../services/api';
import { Play, FileDown, CheckCircle2, AlertCircle, Clock, Ban, Cpu, FileText, Check, X } from 'lucide-react';

export default function InvoiceTable({ invoices, loading, onRpaSuccess, onFilterChange }) {
  const [rpaLoading, setRpaLoading] = useState({});
  const [statusLoading, setStatusLoading] = useState({});
  const [selectedStatus, setSelectedStatus] = useState('');

  const handleRunRpa = async (invoiceId) => {
    setRpaLoading(prev => ({ ...prev, [invoiceId]: true }));
    try {
      const updatedInvoice = await invoiceService.runRpa(invoiceId);
      alert(`RPA ejecutado exitosamente para la factura ${updatedInvoice.invoice_number}.`);
      if (onRpaSuccess) {
        onRpaSuccess(updatedInvoice);
      }
    } catch (err) {
      console.error(err);
      alert(
        err.response?.data?.detail || 
        'Error al ejecutar RPA. Verifique la conexión con el servidor.'
      );
    } finally {
      setRpaLoading(prev => ({ ...prev, [invoiceId]: false }));
    }
  };

  const handleUpdateStatus = async (invoiceId, newStatus) => {
    setStatusLoading(prev => ({ ...prev, [invoiceId]: true }));
    try {
      const updatedInvoice = await invoiceService.updateInvoiceStatus(invoiceId, newStatus);
      alert(`Estado de la factura actualizado a "${newStatus}" exitosamente.`);
      if (onRpaSuccess) {
        onRpaSuccess(updatedInvoice);
      }
    } catch (err) {
      console.error(err);
      alert(
        err.response?.data?.detail || 
        'Error al actualizar el estado de la factura.'
      );
    } finally {
      setStatusLoading(prev => ({ ...prev, [invoiceId]: false }));
    }
  };

  const getStatusBadge = (status) => {
    const defaultClasses = "px-2.5 py-1 rounded-full text-xs font-semibold flex items-center gap-1.5 w-fit";
    switch (status) {
      case 'Procesado':
        return (
          <span className={`${defaultClasses} bg-emerald-500/10 text-emerald-400 border border-emerald-500/25`}>
            <CheckCircle2 className="w-3.5 h-3.5" /> Procesado
          </span>
        );
      case 'Pendiente':
        return (
          <span className={`${defaultClasses} bg-amber-500/10 text-amber-400 border border-amber-500/25`}>
            <Clock className="w-3.5 h-3.5" /> Pendiente
          </span>
        );
      case 'Error':
        return (
          <span className={`${defaultClasses} bg-red-500/10 text-red-400 border border-red-500/25`}>
            <AlertCircle className="w-3.5 h-3.5" /> Error
          </span>
        );
      case 'Rechazado':
        return (
          <span className={`${defaultClasses} bg-slate-500/10 text-slate-400 border border-slate-500/25`}>
            <Ban className="w-3.5 h-3.5" /> Rechazado
          </span>
        );
      default:
        return (
          <span className={`${defaultClasses} bg-slate-500/10 text-slate-300`}>
            {status}
          </span>
        );
    }
  };

  const handleStatusFilter = (status) => {
    setSelectedStatus(status);
    if (onFilterChange) {
      onFilterChange(status);
    }
  };

  return (
    <div className="glass rounded-3xl p-6 border border-slate-800 shadow-xl overflow-hidden">
      
      {/* Filtering Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 mb-6">
        <div>
          <h3 className="text-lg font-semibold text-slate-100 flex items-center gap-2">
            <FileText className="w-5 h-5 text-indigo-400" />
            Facturas Registradas
          </h3>
          <p className="text-xs text-slate-400 mt-0.5">Listado y operaciones en tiempo real</p>
        </div>

        <div className="flex items-center gap-2 overflow-x-auto pb-1 sm:pb-0">
          {[
            { label: 'Todas', value: '' },
            { label: 'Procesadas', value: 'Procesado' },
            { label: 'Pendientes', value: 'Pendiente' },
            { label: 'Con Error', value: 'Error' },
            { label: 'Rechazadas', value: 'Rechazado' },
          ].map((tab) => (
            <button
              key={tab.value}
              onClick={() => handleStatusFilter(tab.value)}
              className={`px-3 py-1.5 rounded-xl text-xs font-semibold whitespace-nowrap border transition-all ${
                selectedStatus === tab.value
                  ? 'bg-primary-600 border-primary-500 text-white shadow-md shadow-primary-600/10'
                  : 'bg-slate-900 border-slate-800 text-slate-400 hover:text-slate-200 hover:border-slate-700'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>
      </div>

      {/* Table Container */}
      <div className="overflow-x-auto -mx-6">
        <table className="w-full text-left border-collapse min-w-[700px]">
          <thead>
            <tr className="border-b border-slate-800/80 bg-slate-900/20 text-xs font-bold text-slate-400 uppercase tracking-wider">
              <th className="px-6 py-4">No. Factura</th>
              <th className="px-6 py-4">Proveedor</th>
              <th className="px-6 py-4">NIT</th>
              <th className="px-6 py-4">Emisión</th>
              <th className="px-6 py-4 text-right">Subtotal</th>
              <th className="px-6 py-4 text-right">Impuestos</th>
              <th className="px-6 py-4 text-right">Total</th>
              <th className="px-6 py-4">Estado</th>
              <th className="px-6 py-4 text-center">Operaciones</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/40 text-sm text-slate-300">
            {loading ? (
              <tr>
                <td colSpan="9" className="px-6 py-12 text-center text-slate-400">
                  <div className="flex flex-col items-center justify-center gap-3">
                    <span className="w-8 h-8 border-2 border-primary-500 border-t-transparent rounded-full animate-spin"></span>
                    <span>Cargando facturas...</span>
                  </div>
                </td>
              </tr>
            ) : invoices.length === 0 ? (
              <tr>
                <td colSpan="9" className="px-6 py-12 text-center text-slate-500">
                  No se encontraron facturas en este estado.
                </td>
              </tr>
            ) : (
              invoices.map((inv) => (
                <tr key={inv.id} className="hover:bg-slate-900/10 transition-colors">
                  <td className="px-6 py-4 font-semibold text-slate-200">
                    {inv.invoice_number}
                  </td>
                  <td className="px-6 py-4">
                    {inv.extracted_provider_name || 'Desconocido'}
                  </td>
                  <td className="px-6 py-4 font-mono text-slate-400 text-xs">
                    {inv.extracted_nit || 'N/A'}
                  </td>
                  <td className="px-6 py-4 text-xs">
                    {inv.issue_date}
                  </td>
                  <td className="px-6 py-4 text-right font-semibold text-slate-300">
                    Q {(inv.subtotal || 0.0).toFixed(2)}
                  </td>
                  <td className="px-6 py-4 text-right text-slate-400">
                    Q {(inv.taxes || 0.0).toFixed(2)}
                  </td>
                  <td className="px-6 py-4 text-right font-semibold text-slate-100">
                    Q {inv.total.toFixed(2)}
                  </td>
                  <td className="px-6 py-4">
                    {getStatusBadge(inv.status)}
                  </td>
                  <td className="px-6 py-4 text-center">
                    <div className="flex items-center justify-center gap-2">
                      {inv.status === 'Pendiente' ? (
                        <>
                          <button
                            onClick={() => handleUpdateStatus(inv.id, 'Procesado')}
                            disabled={statusLoading[inv.id]}
                            title="Aprobar factura (Marcar como Procesada)"
                            className="p-2 bg-emerald-500/10 text-emerald-400 hover:bg-emerald-500 hover:text-white rounded-xl border border-emerald-500/20 active:scale-95 transition-all disabled:opacity-30 disabled:pointer-events-none"
                          >
                            {statusLoading[inv.id] ? (
                              <span className="w-4 h-4 border-2 border-current border-t-transparent rounded-full animate-spin block"></span>
                            ) : (
                              <Check className="w-4 h-4" />
                            )}
                          </button>
                          <button
                            onClick={() => handleUpdateStatus(inv.id, 'Rechazado')}
                            disabled={statusLoading[inv.id]}
                            title="Rechazar factura"
                            className="p-2 bg-red-500/10 text-red-400 hover:bg-red-500 hover:text-white rounded-xl border border-red-500/20 active:scale-95 transition-all disabled:opacity-30 disabled:pointer-events-none"
                          >
                            {statusLoading[inv.id] ? (
                              <span className="w-4 h-4 border-2 border-current border-t-transparent rounded-full animate-spin block"></span>
                            ) : (
                              <X className="w-4 h-4" />
                            )}
                          </button>
                        </>
                      ) : (
                        <button
                          onClick={() => handleRunRpa(inv.id)}
                          disabled={inv.status !== 'Procesado' || rpaLoading[inv.id]}
                          title="Enviar datos al ERP mediante RPA"
                          className="p-2 bg-indigo-500/10 text-indigo-400 hover:bg-indigo-500 hover:text-white rounded-xl border border-indigo-500/20 active:scale-95 transition-all disabled:opacity-30 disabled:pointer-events-none"
                        >
                          {rpaLoading[inv.id] ? (
                            <span className="w-4 h-4 border-2 border-current border-t-transparent rounded-full animate-spin block"></span>
                          ) : (
                            <Cpu className="w-4 h-4" />
                          )}
                        </button>
                      )}
                    </div>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}

import React, { useState, useEffect } from 'react';
import { providerService } from '../services/api';
import { Plus, Edit2, Trash2, Mail, Users, FileText, CheckCircle2, AlertCircle, RefreshCw } from 'lucide-react';

export default function ProviderManager() {
  const [providers, setProviders] = useState([]);
  const [loading, setLoading] = useState(false);
  const [formName, setFormName] = useState('');
  const [formNit, setFormNit] = useState('');
  const [formEmail, setFormEmail] = useState('');
  const [editingId, setEditingId] = useState(null);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  const fetchProviders = async () => {
    setLoading(true);
    setError('');
    try {
      const data = await providerService.getProviders();
      setProviders(data);
    } catch (err) {
      console.error(err);
      setError('No se pudieron cargar los proveedores.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchProviders();
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSuccess('');

    try {
      if (editingId) {
        const updated = await providerService.updateProvider(editingId, {
          name: formName,
          nit: formNit,
          contact_email: formEmail,
        });
        setSuccess(`Proveedor "${updated.name}" actualizado con éxito.`);
      } else {
        const created = await providerService.createProvider(formName, formNit, formEmail);
        setSuccess(`Proveedor "${created.name}" registrado con éxito.`);
      }
      clearForm();
      fetchProviders();
    } catch (err) {
      console.error(err);
      setError(
        err.response?.data?.detail || 
        'Error al guardar el proveedor. Verifique que el NIT no esté duplicado.'
      );
    }
  };

  const handleEdit = (prov) => {
    setEditingId(prov.id);
    setFormName(prov.name);
    setFormNit(prov.nit);
    setFormEmail(prov.contact_email);
    setError('');
    setSuccess('');
  };

  const handleDelete = async (id, name) => {
    if (!confirm(`¿Está seguro de eliminar al proveedor "${name}"?`)) return;
    setError('');
    setSuccess('');

    try {
      await providerService.deleteProvider(id);
      setSuccess(`Proveedor "${name}" eliminado con éxito.`);
      fetchProviders();
    } catch (err) {
      console.error(err);
      setError(err.response?.data?.detail || 'Error al eliminar el proveedor.');
    }
  };

  const clearForm = () => {
    setEditingId(null);
    setFormName('');
    setFormNit('');
    setFormEmail('');
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
      
      {/* Form Section */}
      <div className="glass rounded-3xl p-6 border border-slate-800 shadow-xl h-fit">
        <h3 className="text-lg font-semibold text-slate-100 mb-4 flex items-center gap-2">
          <Users className="w-5 h-5 text-primary-400" />
          {editingId ? 'Editar Proveedor' : 'Registrar Proveedor'}
        </h3>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1 ml-0.5">
              Nombre de la Empresa
            </label>
            <input
              type="text"
              required
              value={formName}
              onChange={(e) => setFormName(e.target.value)}
              placeholder="ej. Distribuidora El Sol"
              className="w-full bg-slate-950 border border-slate-800 rounded-xl py-2.5 px-3.5 text-sm text-slate-200 placeholder-slate-600 focus:outline-none focus:ring-2 focus:ring-primary-500/50"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1 ml-0.5">
              NIT de Proveedor
            </label>
            <input
              type="text"
              required
              value={formNit}
              onChange={(e) => setFormNit(e.target.value)}
              placeholder="ej. 8921822-1"
              className="w-full bg-slate-950 border border-slate-800 rounded-xl py-2.5 px-3.5 text-sm text-slate-200 placeholder-slate-600 focus:outline-none focus:ring-2 focus:ring-primary-500/50"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1 ml-0.5">
              Correo de Contacto
            </label>
            <input
              type="email"
              required
              value={formEmail}
              onChange={(e) => setFormEmail(e.target.value)}
              placeholder="ej. contacto@empresa.com"
              className="w-full bg-slate-950 border border-slate-800 rounded-xl py-2.5 px-3.5 text-sm text-slate-200 placeholder-slate-600 focus:outline-none focus:ring-2 focus:ring-primary-500/50"
            />
          </div>

          {error && (
            <div className="bg-red-500/10 border border-red-500/20 text-red-200 px-3.5 py-2.5 rounded-xl text-xs flex items-start gap-2">
              <AlertCircle className="w-4.5 h-4.5 text-red-400 shrink-0 mt-0.5" />
              <span>{error}</span>
            </div>
          )}

          {success && (
            <div className="bg-emerald-500/10 border border-emerald-500/20 text-emerald-200 px-3.5 py-2.5 rounded-xl text-xs flex items-start gap-2">
              <CheckCircle2 className="w-4.5 h-4.5 text-emerald-400 shrink-0 mt-0.5" />
              <span>{success}</span>
            </div>
          )}

          <div className="flex gap-2.5 pt-2">
            {editingId && (
              <button
                type="button"
                onClick={clearForm}
                className="w-1/2 border border-slate-800 hover:bg-slate-800/40 text-slate-400 hover:text-slate-200 font-semibold py-2.5 rounded-xl text-xs transition-all"
              >
                Cancelar
              </button>
            )}
            <button
              type="submit"
              className={`font-semibold py-2.5 rounded-xl text-xs transition-all flex items-center justify-center gap-1.5 shadow-md shadow-primary-600/10 ${
                editingId ? 'w-1/2 bg-indigo-600 hover:bg-indigo-500 text-white' : 'w-full bg-gradient-to-r from-primary-600 to-indigo-600 hover:from-primary-500 hover:to-indigo-500 text-white'
              }`}
            >
              {editingId ? 'Actualizar' : 'Registrar'}
            </button>
          </div>
        </form>
      </div>

      {/* Grid List Section */}
      <div className="glass rounded-3xl p-6 border border-slate-800 shadow-xl lg:col-span-2 overflow-hidden">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-semibold text-slate-100 flex items-center gap-2">
            <FileText className="w-5 h-5 text-indigo-400" />
            Proveedores Activos
          </h3>
          <button
            onClick={fetchProviders}
            disabled={loading}
            className="p-2 bg-slate-900 border border-slate-800 text-slate-400 hover:text-slate-200 rounded-xl transition-all"
          >
            <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
          </button>
        </div>

        <div className="overflow-x-auto -mx-6">
          <table className="w-full text-left border-collapse min-w-[450px]">
            <thead>
              <tr className="border-b border-slate-800/80 bg-slate-900/20 text-xs font-bold text-slate-400 uppercase tracking-wider">
                <th className="px-6 py-4">Nombre</th>
                <th className="px-6 py-4">NIT</th>
                <th className="px-6 py-4">Email de Contacto</th>
                <th className="px-6 py-4 text-center">Acciones</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/40 text-sm text-slate-300">
              {loading && providers.length === 0 ? (
                <tr>
                  <td colSpan="4" className="px-6 py-8 text-center text-slate-400">
                    Cargando proveedores...
                  </td>
                </tr>
              ) : providers.length === 0 ? (
                <tr>
                  <td colSpan="4" className="px-6 py-8 text-center text-slate-500">
                    No hay proveedores registrados.
                  </td>
                </tr>
              ) : (
                providers.map((prov) => (
                  <tr key={prov.id} className="hover:bg-slate-900/10 transition-colors">
                    <td className="px-6 py-4 font-semibold text-slate-200">{prov.name}</td>
                    <td className="px-6 py-4 font-mono text-slate-400 text-xs">{prov.nit}</td>
                    <td className="px-6 py-4 text-xs flex items-center gap-1.5 mt-0.5">
                      <Mail className="w-3.5 h-3.5 text-slate-500" />
                      {prov.contact_email}
                    </td>
                    <td className="px-6 py-4 text-center">
                      <div className="flex items-center justify-center gap-2">
                        <button
                          onClick={() => handleEdit(prov)}
                          className="p-1.5 bg-indigo-500/10 text-indigo-400 hover:bg-indigo-500 hover:text-white rounded-lg border border-indigo-500/20 transition-all"
                        >
                          <Edit2 className="w-3.5 h-3.5" />
                        </button>
                        <button
                          onClick={() => handleDelete(prov.id, prov.name)}
                          className="p-1.5 bg-red-500/10 text-red-400 hover:bg-red-500 hover:text-white rounded-lg border border-red-500/20 transition-all"
                        >
                          <Trash2 className="w-3.5 h-3.5" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

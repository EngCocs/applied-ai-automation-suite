import React, { useState, useEffect } from 'react';
import Login from './components/Login';
import Upload from './components/Upload';
import InvoiceTable from './components/InvoiceTable';
import ReportButtons from './components/ReportButtons';
import ProviderManager from './components/ProviderManager';
import { invoiceService } from './services/api';
import { FileText, Users, LogOut, LayoutDashboard, Sparkles, User } from 'lucide-react';

export default function App() {
  const [user, setUser] = useState(null);
  const [activeTab, setActiveTab] = useState('invoices');
  const [invoices, setInvoices] = useState([]);
  const [loadingInvoices, setLoadingInvoices] = useState(false);
  const [statusFilter, setStatusFilter] = useState('');

  // Cargar usuario del localStorage al iniciar
  useEffect(() => {
    const savedUser = localStorage.getItem('user');
    const token = localStorage.getItem('token');
    if (savedUser && token) {
      setUser(savedUser);
    }

    // Escuchar expiración de token de Axios
    const handleAuthExpired = () => {
      setUser(null);
    };
    window.addEventListener('auth-expired', handleAuthExpired);
    return () => window.removeEventListener('auth-expired', handleAuthExpired);
  }, []);

  // Cargar facturas
  const fetchInvoices = async (status = statusFilter) => {
    setLoadingInvoices(true);
    try {
      const data = await invoiceService.getInvoices();
      // Filtrar localmente según el estado seleccionado
      if (status) {
        setInvoices(data.filter(inv => inv.status === status));
      } else {
        setInvoices(data);
      }
    } catch (err) {
      console.error('Error al cargar facturas:', err);
    } finally {
      setLoadingInvoices(false);
    }
  };

  useEffect(() => {
    if (user) {
      fetchInvoices();
    }
  }, [user, statusFilter]);

  const handleLoginSuccess = (username) => {
    setUser(username);
  };

  const handleLogout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    setUser(null);
  };

  const handleRpaSuccess = (updatedInvoice) => {
    // Reemplazar la factura actualizada en la tabla
    setInvoices(prev => prev.map(inv => inv.id === updatedInvoice.id ? updatedInvoice : inv));
  };

  const handleUploadSuccess = () => {
    fetchInvoices();
  };

  const handleFilterChange = (status) => {
    setStatusFilter(status);
  };

  if (!user) {
    return <Login onLoginSuccess={handleLoginSuccess} />;
  }

  return (
    <div className="min-h-screen flex flex-col">
      {/* Premium Navbar */}
      <header className="glass border-b border-slate-900 sticky top-0 z-40 px-6 py-4">
        <div className="max-w-7xl mx-auto flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-gradient-to-tr from-primary-500 to-indigo-600 rounded-xl flex items-center justify-center shadow-lg shadow-primary-500/15">
              <FileText className="w-5.5 h-5.5 text-white" />
            </div>
            <div>
              <h1 className="text-xl font-bold bg-gradient-to-r from-white to-slate-200 bg-clip-text text-transparent flex items-center gap-1.5">
                SmartInvoice
                <span className="text-[10px] uppercase bg-primary-500/10 text-primary-400 px-2 py-0.5 rounded-full border border-primary-500/20 font-semibold tracking-wider">
                  Admin
                </span>
              </h1>
              <p className="text-[10px] text-slate-500 font-medium tracking-wide">Plataforma Inteligente de Procesamiento</p>
            </div>
          </div>

          <div className="flex items-center gap-4">
            {/* User display */}
            <div className="flex items-center gap-2 bg-slate-950/65 px-3 py-1.5 rounded-xl border border-slate-900">
              <div className="w-6 h-6 rounded-lg bg-indigo-500/15 flex items-center justify-center text-indigo-400">
                <User className="w-3.5 h-3.5" />
              </div>
              <span className="text-xs font-semibold text-slate-300">{user}</span>
            </div>

            {/* Logout Button */}
            <button
              onClick={handleLogout}
              className="p-2 text-slate-400 hover:text-red-400 bg-slate-950/40 hover:bg-red-500/10 border border-slate-900 hover:border-red-500/20 rounded-xl transition-all active:scale-95 flex items-center gap-1.5"
              title="Cerrar Sesión"
            >
              <LogOut className="w-4 h-4" />
              <span className="text-xs font-semibold hidden sm:inline">Salir</span>
            </button>
          </div>
        </div>
      </header>

      {/* Main Dashboard Layout */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 py-8 flex flex-col gap-6">
        
        {/* Navigation Tabs */}
        <div className="flex border-b border-slate-800/60 pb-px">
          <button
            onClick={() => setActiveTab('invoices')}
            className={`flex items-center gap-2 px-5 py-3 border-b-2 font-semibold text-sm transition-all -mb-px ${
              activeTab === 'invoices'
                ? 'border-primary-500 text-primary-400 bg-primary-950/5'
                : 'border-transparent text-slate-500 hover:text-slate-300'
            }`}
          >
            <LayoutDashboard className="w-4.5 h-4.5" />
            Control de Facturas
          </button>
          
          <button
            onClick={() => setActiveTab('providers')}
            className={`flex items-center gap-2 px-5 py-3 border-b-2 font-semibold text-sm transition-all -mb-px ${
              activeTab === 'providers'
                ? 'border-primary-500 text-primary-400 bg-primary-950/5'
                : 'border-transparent text-slate-500 hover:text-slate-300'
            }`}
          >
            <Users className="w-4.5 h-4.5" />
            Administración de Proveedores
          </button>
        </div>

        {/* Tab Contents */}
        <div className="flex-1">
          {activeTab === 'invoices' ? (
            <div className="flex flex-col gap-6">
              <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 items-start">
                <div className="lg:col-span-1">
                  <Upload onUploadSuccess={handleUploadSuccess} />
                </div>
                <div className="lg:col-span-2">
                  <ReportButtons statusFilter={statusFilter} />
                </div>
              </div>

              <InvoiceTable 
                invoices={invoices} 
                loading={loadingInvoices} 
                onRpaSuccess={handleRpaSuccess}
                onFilterChange={handleFilterChange}
              />
            </div>
          ) : (
            <ProviderManager />
          )}
        </div>
      </main>

      {/* Footer */}
      <footer className="py-6 border-t border-slate-900/60 text-center text-xs text-slate-600 font-medium">
        &copy; {new Date().getFullYear()} SmartInvoice Enterprise. Todos los derechos reservados.
      </footer>
    </div>
  );
}

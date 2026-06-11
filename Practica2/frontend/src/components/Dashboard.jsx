// src/components/Dashboard.jsx
import React, { useState, useEffect } from 'react';
import { api } from '../api';

export default function Dashboard({ onLogout }) {
  const [activeTab, setActiveTab] = useState('faqs'); // faqs | categories | settings | stats

  // Estados para datos
  const [faqs, setFaqs] = useState([]);
  const [categories, setCategories] = useState([]);
  const [stats, setStats] = useState({ total_queries: 0, recent_logs: [] });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [successMsg, setSuccessMsg] = useState('');

  // Formularios
  const [faqForm, setFaqForm] = useState({ id: null, category_id: '', question: '', answer: '' });
  const [catForm, setCatForm] = useState({ id: null, name: '' });
  const [groupId, setGroupId] = useState('');

  const fetchData = async () => {
    setLoading(true);
    setSuccessMsg('');
    try {
      if (activeTab === 'faqs') {
        const res = await api('/api/faqs');
        setFaqs(res.data || []);
        const catRes = await api('/api/categories');
        setCategories(catRes.data || []);
      } else if (activeTab === 'categories') {
        const res = await api('/api/categories');
        setCategories(res.data || []);
      } else if (activeTab === 'settings') {
        const res = await api('/api/settings/telegram_group');
        setGroupId(res.data || '');
      } else if (activeTab === 'stats') {
        const res = await api('/api/stats');
        setStats(res.data || { total_queries: 0, recent_logs: [] });
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    setError('');
    fetchData();
  }, [activeTab]);

  // CRUD FAQs 
  const handleSaveFaq = async (e) => {
    e.preventDefault();
    try {
      if (faqForm.id) {
        await api(`/api/faqs/${faqForm.id}`, { method: 'PUT', body: JSON.stringify(faqForm) });
      } else {
        await api('/api/faqs', { method: 'POST', body: JSON.stringify(faqForm) });
      }
      setFaqForm({ id: null, category_id: '', question: '', answer: '' });
      fetchData();
    } catch (err) { setError(err.message); }
  };

  const handleDeleteFaq = async (id) => {
    if (!window.confirm('¿Seguro que deseas eliminar esta FAQ?')) return;
    try {
      await api(`/api/faqs/${id}`, { method: 'DELETE' });
      fetchData();
    } catch (err) { setError(err.message); }
  };

  // CRUD CATEGORÍAS
  const handleSaveCat = async (e) => {
    e.preventDefault();
    try {
      if (catForm.id) {
        await api(`/api/categories/${catForm.id}`, { method: 'PUT', body: JSON.stringify(catForm) });
      } else {
        await api('/api/categories', { method: 'POST', body: JSON.stringify(catForm) });
      }
      setCatForm({ id: null, name: '' });
      fetchData();
    } catch (err) { setError(err.message); }
  };

  const handleDeleteCat = async (id) => {
    if (!window.confirm('¿Eliminar categoría? Las FAQs asociadas podrían dar error.')) return;
    try {
      await api(`/api/categories/${id}`, { method: 'DELETE' });
      fetchData();
    } catch (err) { setError(err.message); }
  };

  //  GUARDAR AJUSTES 
  const handleSaveSettings = async (e) => {
    e.preventDefault();
    setError('');
    setSuccessMsg('');
    try {
      await api('/api/settings/telegram_group', {
        method: 'PUT',
        body: JSON.stringify({ group_id: groupId })
      });
      setSuccessMsg('¡ID del grupo guardado correctamente!');
    } catch (err) {
      setError(err.message);
    }
  };

  // ESTILOS 
  const styles = {
    container: { minHeight: '100vh', backgroundColor: '#0f172a', color: '#f8fafc', padding: '2rem', fontFamily: 'sans-serif' },
    header: { display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px solid #334155', paddingBottom: '1rem', marginBottom: '1.5rem' },
    nav: { display: 'flex', gap: '1rem', marginBottom: '2rem' },
    tabBtn: (active) => ({ padding: '0.5rem 1rem', borderRadius: '6px', cursor: 'pointer', border: 'none', fontWeight: 'bold', backgroundColor: active ? '#38bdf8' : '#1e293b', color: active ? '#0f172a' : '#94a3b8' }),
    formContainer: { backgroundColor: '#1e293b', padding: '1.5rem', borderRadius: '8px', marginBottom: '2rem' },
    inputGroup: { display: 'flex', gap: '1rem', marginBottom: '1rem', flexWrap: 'wrap' },
    input: { flex: 1, padding: '0.5rem', borderRadius: '4px', border: '1px solid #334155', backgroundColor: '#0f172a', color: '#fff' },
    btnPrimary: { padding: '0.5rem 1rem', backgroundColor: '#10b981', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer' },
    btnDanger: { padding: '0.3rem 0.6rem', backgroundColor: '#ef4444', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer' },
    btnEdit: { padding: '0.3rem 0.6rem', backgroundColor: '#eab308', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer', marginRight: '0.5rem' },
    table: { width: '100%', borderCollapse: 'collapse', backgroundColor: '#1e293b', borderRadius: '8px', overflow: 'hidden' },
    th: { backgroundColor: '#334155', padding: '1rem', textAlign: 'left' },
    td: { padding: '1rem', borderTop: '1px solid #334155' }
  };

  return (
    <div style={styles.container}>
      <header style={styles.header}>
        <h1 style={{ margin: 0, color: '#38bdf8' }}>Panel SmartBot</h1>
        <button onClick={onLogout} style={styles.btnDanger}>Cerrar Sesión</button>
      </header>

      {error && <div style={{ backgroundColor: '#fecaca', color: '#991b1b', padding: '1rem', marginBottom: '1rem', borderRadius: '4px' }}>{error}</div>}
      {successMsg && <div style={{ backgroundColor: '#bbf7d0', color: '#166534', padding: '1rem', marginBottom: '1rem', borderRadius: '4px' }}>{successMsg}</div>}

      {/* MENÚ DE NAVEGACIÓN  */}
      <nav style={styles.nav}>
        <button style={styles.tabBtn(activeTab === 'faqs')} onClick={() => setActiveTab('faqs')}>Preguntas (FAQs)</button>
        <button style={styles.tabBtn(activeTab === 'categories')} onClick={() => setActiveTab('categories')}>Categorías</button>
        <button style={styles.tabBtn(activeTab === 'settings')} onClick={() => setActiveTab('settings')}>Ajustes del Bot</button>
        <button style={styles.tabBtn(activeTab === 'stats')} onClick={() => setActiveTab('stats')}>Estadísticas</button>
      </nav>

      {loading && <p>Cargando datos...</p>}

      {/*  VISTA FAQS  */}
      {!loading && activeTab === 'faqs' && (
        <>
          <div style={styles.formContainer}>
            <h3>{faqForm.id ? 'Editar FAQ' : 'Nueva FAQ'}</h3>
            <form onSubmit={handleSaveFaq}>
              <div style={styles.inputGroup}>
                <select style={styles.input} value={faqForm.category_id} onChange={e => setFaqForm({ ...faqForm, category_id: e.target.value })} required>
                  <option value="">Selecciona una Categoría...</option>
                  {categories.map(c => <option key={c.id} value={c.id}>{c.name}</option>)}
                </select>
                <input style={styles.input} type="text" placeholder="Pregunta" value={faqForm.question} onChange={e => setFaqForm({ ...faqForm, question: e.target.value })} required />
              </div>
              <div style={styles.inputGroup}>
                <textarea style={{ ...styles.input, minHeight: '60px' }} placeholder="Respuesta" value={faqForm.answer} onChange={e => setFaqForm({ ...faqForm, answer: e.target.value })} required />
              </div>
              <button type="submit" style={styles.btnPrimary}>{faqForm.id ? 'Actualizar FAQ' : 'Guardar FAQ'}</button>
              {faqForm.id && <button type="button" onClick={() => setFaqForm({ id: null, category_id: '', question: '', answer: '' })} style={{ ...styles.btnDanger, marginLeft: '1rem' }}>Cancelar</button>}
            </form>
          </div>

          <table style={styles.table}>
            <thead><tr><th style={styles.th}>Cat ID</th><th style={styles.th}>Pregunta</th><th style={styles.th}>Respuesta</th><th style={styles.th}>Acciones</th></tr></thead>
            <tbody>
              {faqs.map(faq => (
                <tr key={faq.id}>
                  <td style={styles.td}>{faq.category_id}</td>
                  <td style={styles.td}>{faq.question}</td>
                  <td style={styles.td}>{faq.answer}</td>
                  <td style={styles.td}>
                    <button style={styles.btnEdit} onClick={() => setFaqForm(faq)}>Editar</button>
                    <button style={styles.btnDanger} onClick={() => handleDeleteFaq(faq.id)}>X</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </>
      )}

      {/*  VISTA CATEGORÍAS  */}
      {!loading && activeTab === 'categories' && (
        <>
          <div style={styles.formContainer}>
            <h3>{catForm.id ? 'Editar Categoría' : 'Nueva Categoría'}</h3>
            <form onSubmit={handleSaveCat} style={styles.inputGroup}>
              <input style={styles.input} type="text" placeholder="Nombre de la categoría" value={catForm.name} onChange={e => setCatForm({ ...catForm, name: e.target.value })} required />
              <button type="submit" style={styles.btnPrimary}>{catForm.id ? 'Actualizar' : 'Guardar'}</button>
              {catForm.id && <button type="button" onClick={() => setCatForm({ id: null, name: '' })} style={styles.btnDanger}>Cancelar</button>}
            </form>
          </div>

          <table style={styles.table}>
            <thead><tr><th style={styles.th}>ID</th><th style={styles.th}>Nombre</th><th style={styles.th}>Acciones</th></tr></thead>
            <tbody>
              {categories.map(cat => (
                <tr key={cat.id}>
                  <td style={styles.td}>{cat.id}</td>
                  <td style={styles.td}>{cat.name}</td>
                  <td style={styles.td}>
                    <button style={styles.btnEdit} onClick={() => setCatForm(cat)}>Editar</button>
                    <button style={styles.btnDanger} onClick={() => handleDeleteCat(cat.id)}>Eliminar</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </>
      )}

      {/*  VISTA AJUSTES  */}
      {!loading && activeTab === 'settings' && (
        <div style={styles.formContainer}>
          <h3>Configuración del Sistema</h3>
          <p style={{ color: '#94a3b8', marginBottom: '1rem' }}>
            Aquí puedes configurar parámetros adicionales del bot, como el grupo de notificaciones.
          </p>
          <form onSubmit={handleSaveSettings}>
            <div style={styles.inputGroup}>
              <label style={{ display: 'flex', flexDirection: 'column', width: '100%', gap: '0.5rem' }}>
                <span>ID del Grupo de Telegram (Notificaciones):</span>
                <input
                  style={styles.input}
                  type="text"
                  placeholder="Ej: -100123456789"
                  value={groupId}
                  onChange={e => setGroupId(e.target.value)}
                />
              </label>
            </div>
            <button type="submit" style={styles.btnPrimary}>Guardar Ajustes</button>
          </form>
        </div>
      )}

      {/*  ESTADÍSTICAS  */}
      {!loading && activeTab === 'stats' && (
        <>
          <div style={{ ...styles.formContainer, display: 'flex', alignItems: 'center', gap: '2rem' }}>
            <div>
              <h3 style={{ margin: 0, color: '#38bdf8', fontSize: '2rem' }}>{stats.total_queries}</h3>
              <p style={{ color: '#94a3b8', margin: 0 }}>Consultas Totales Atendidas</p>
            </div>
          </div>

          <h3 style={{ color: '#f8fafc', marginBottom: '1rem' }}>Últimas 10 Consultas al Bot</h3>
          <table style={styles.table}>
            <thead>
              <tr>
                <th style={styles.th}>Usuario Telegram</th>
                <th style={styles.th}>Pregunta Recibida</th>
                <th style={styles.th}>Respuesta del Bot</th>
              </tr>
            </thead>
            <tbody>
              {stats.recent_logs.map((log, index) => (
                <tr key={index}>
                  <td style={styles.td}>{log.user}</td>
                  <td style={styles.td}>{log.query}</td>
                  <td style={{ ...styles.td, fontSize: '0.9rem', color: '#cbd5e1' }}>{log.response}</td>
                </tr>
              ))}
              {stats.recent_logs.length === 0 && (
                <tr><td colSpan="3" style={{ ...styles.td, textAlign: 'center' }}>No hay consultas registradas aún.</td></tr>
              )}
            </tbody>
          </table>
        </>
      )}
    </div>
  );
}
import React, { useState, useEffect } from 'react';
import { api } from '../api';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts';

const SINTOMAS_BASE = [
  'pantalla_azul', 'se_apaga_solo', 'no_enciende', 'lentitud_extrema',
  'ruido_ventilador', 'sobrecalentamiento', 'pantalla_sin_imagen',
  'reinicios_inesperados', 'errores_disco', 'archivos_corrompidos',
  'internet_lento', 'wifi_no_conecta', 'sonido_no_funciona',
  'teclado_no_responde', 'sistema_congela'
];

const FALLAS_BASE = [
  'fallo_ram', 'fallo_disco_duro', 'sobrecalentamiento_cpu',
  'fuente_poder_defectuosa', 'fallo_tarjeta_video', 'infeccion_malware',
  'fallo_adaptador_red', 'driver_audio_corrupto', 'fallo_teclado',
  'fallo_placa_madre'
];

function Dashboard() {
  const [activeTab, setActiveTab] = useState('diagnostico');
  const [loading, setLoading] = useState(false);

  // Datos cargados del backend
  const [sintomasDisponibles, setSintomasDisponibles] = useState([]);
  const [fallasDisponibles, setFallasDisponibles] = useState([]);
  const [historialData, setHistorialData] = useState([]);
  const [reglasDisponibles, setReglasDisponibles] = useState([]);

  // Toast Notification
  const [mensaje, setMensaje] = useState({ texto: '', tipo: '' });

  // 1. Tab Diagnóstico (Cliente)
  const [sintomasSeleccionados, setSintomasSeleccionados] = useState([]);
  const [diagnosticoActual, setDiagnosticoActual] = useState(null);

  // 2. Tab KB (Base de Conocimiento) - Formularios
  const [nuevoSintoma, setNuevoSintoma] = useState('');
  const [nombreFalla, setNombreFalla] = useState('');
  const [recomendacionFalla, setRecomendacionFalla] = useState('');
  const [sintomasFalla, setSintomasFalla] = useState([]);
  const [isEditingFalla, setIsEditingFalla] = useState(false);

  // 3. Tab Reglas - Formularios
  const [nombreRegla, setNombreRegla] = useState('');
  const [recomendacionRegla, setRecomendacionRegla] = useState('');
  const [sintomasRegla, setSintomasRegla] = useState([]);
  const [isEditingRegla, setIsEditingRegla] = useState(false);

  // 4. Tab Configuración del Bot
  const [botActivo, setBotActivo] = useState(true);
  const [botToken, setBotToken] = useState('');
  const [botChatId, setBotChatId] = useState('');
  const [botBienvenida, setBotBienvenida] = useState('');
  const [botFallo, setBotFallo] = useState('');

  const showMensaje = (texto, tipo = 'success') => {
    setMensaje({ texto, tipo });
    setTimeout(() => setMensaje({ texto: '', tipo: '' }), 4000);
  };

  const fetchData = async () => {
    setLoading(true);
    try {
      if (activeTab === 'diagnostico') {
        const sintomasData = await api('/sintomas');
        setSintomasDisponibles(sintomasData.sintomas || []);
      } else if (activeTab === 'estadisticas') {
        const data = await api('/historial');
        setHistorialData(data || []);
      } else if (activeTab === 'kb') {
        const sintomasData = await api('/sintomas');
        setSintomasDisponibles(sintomasData.sintomas || []);

        const fallasData = await api('/kb/falla');
        setFallasDisponibles(fallasData.fallas || []);
      } else if (activeTab === 'reglas') {
        const sintomasData = await api('/sintomas');
        setSintomasDisponibles(sintomasData.sintomas || []);

        const reglasData = await api('/kb/regla');
        setReglasDisponibles(reglasData.reglas || []);
      } else if (activeTab === 'bot') {
        const configData = await api('/config');
        setBotActivo(configData.bot_activo);
        setBotToken(configData.token || '');
        setBotChatId(configData.chat_id || '');
        setBotBienvenida(configData.mensaje_bienvenida || '');
        setBotFallo(configData.mensaje_fallo || '');
      }
    } catch (error) {
      console.error("Error al cargar datos:", error);
      showMensaje("Error de conexión con el servidor", "error");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, [activeTab]);

  // -- LOGICA DIAGNÓSTICO CLIENTE ---------------------------------------
  const handleToggleSintomaDiagnostico = (sintoma) => {
    if (sintomasSeleccionados.includes(sintoma)) {
      setSintomasSeleccionados(sintomasSeleccionados.filter(s => s !== sintoma));
    } else {
      setSintomasSeleccionados([...sintomasSeleccionados, sintoma]);
    }
  };

  const handleDiagnosticar = async () => {
    if (sintomasSeleccionados.length === 0) {
      showMensaje("Por favor, seleccione al menos un síntoma para el diagnóstico", "error");
      return;
    }
    setLoading(true);
    try {
      const res = await api('/diagnosticar', {
        method: 'POST',
        body: { sintomas: sintomasSeleccionados }
      });
      if (res.error) {
        showMensaje(res.error, "error");
        setDiagnosticoActual(null);
      } else {
        setDiagnosticoActual(res);
        showMensaje("Diagnóstico generado");

        // Guardar automáticamente en el historial si es exitoso
        try {
          await api('/historial', {
            method: 'POST',
            body: {
              sintomas: res.sintomas_evaluados,
              falla: res.falla,
              recomendacion: res.recomendacion,
              usuario_telegram: "Web_Admin"
            }
          });
        } catch (e) {
          console.error("No se pudo persistir en el historial:", e);
        }
      }
    } catch (error) {
      showMensaje("Error al procesar el diagnóstico", "error");
    } finally {
      setLoading(false);
    }
  };

  const handleReiniciarConsulta = () => {
    setSintomasSeleccionados([]);
    setDiagnosticoActual(null);
    showMensaje("Consulta reiniciada");
  };

  // -- LOGICA ESTADÍSTICAS Y HISTORIAL -----------------------------------
  const handleResolverHistorial = async (id) => {
    try {
      const res = await api(`/historial/${id}`, {
        method: 'PUT',
        body: { estado: 'Resuelto' }
      });
      if (res.error) {
        showMensaje(res.error, "error");
      } else {
        showMensaje("Registro marcado como Resuelto");
        setHistorialData(historialData.map(item => item.id === id ? { ...item, estado: 'Resuelto' } : item));
      }
    } catch (error) {
      showMensaje("Error al actualizar estado", "error");
    }
  };

  const handleEliminarHistorial = async (id) => {
    if (!window.confirm("¿Seguro que deseas eliminar este registro?")) return;
    try {
      const res = await api(`/historial/${id}`, { method: 'DELETE' });
      if (res.error) {
        showMensaje(res.error, "error");
      } else {
        showMensaje("Registro eliminado");
        setHistorialData(historialData.filter(item => item.id !== id));
      }
    } catch (error) {
      showMensaje("Error al eliminar registro", "error");
    }
  };

  const getChartData = () => {
    const counts = {};
    historialData.forEach(item => {
      const f = item.falla || 'Desconocida';
      counts[f] = (counts[f] || 0) + 1;
    });
    return Object.keys(counts).map(key => ({
      name: key.replace(/_/g, ' '),
      cantidad: counts[key]
    }));
  };

  const chartData = getChartData();

  // -- LOGICA BASE DE CONOCIMIENTO (CRUD) --------------------------------
  const handleCrearSintoma = async (e) => {
    e.preventDefault();
    if (!nuevoSintoma.trim()) return;
    try {
      const res = await api('/kb/sintoma', {
        method: 'POST',
        body: { sintoma: nuevoSintoma }
      });
      if (res.success) {
        showMensaje(res.message);
        setNuevoSintoma('');
        fetchData();
      } else {
        showMensaje(res.error || "Error al crear síntoma", "error");
      }
    } catch (error) {
      showMensaje("Error en el servidor", "error");
    }
  };

  const handleEliminarSintoma = async (sintoma) => {
    if (!window.confirm(`¿Seguro que deseas eliminar el síntoma "${sintoma.replace(/_/g, ' ')}"?`)) return;
    try {
      const res = await api(`/kb/sintoma/${sintoma}`, { method: 'DELETE' });
      if (res.error) {
        showMensaje(res.error, 'error');
      } else {
        showMensaje(res.message || "Síntoma eliminado");
        fetchData();
      }
    } catch (error) {
      showMensaje("Error al eliminar síntoma", "error");
    }
  };

  const handleEditarSintoma = async (sintomaViejo) => {
    const respuesta = window.prompt(`Ingrese el nuevo nombre para el síntoma "${sintomaViejo.replace(/_/g, ' ')}":`, sintomaViejo);
    if (!respuesta || !respuesta.trim()) return;
    try {
      const res = await api(`/kb/sintoma/${sintomaViejo}`, {
        method: 'PUT',
        body: { nuevo_nombre: respuesta.trim() }
      });
      if (res.success) {
        showMensaje(res.message);
        fetchData();
      } else {
        showMensaje(res.error || "Error al editar síntoma", "error");
      }
    } catch (error) {
      showMensaje("Error en el servidor", "error");
    }
  };

  const handleGuardarFalla = async (e) => {
    e.preventDefault();
    if (!nombreFalla.trim() || !recomendacionFalla.trim() || sintomasFalla.length === 0) {
      showMensaje("Complete todos los campos y seleccione al menos un síntoma", "error");
      return;
    }

    const fallaKey = nombreFalla.trim().toLowerCase().replace(/ /g, '_');
    const isEdit = isEditingFalla || fallasDisponibles.some(item => item.falla === fallaKey);

    try {
      let res;
      if (isEdit) {
        res = await api(`/kb/falla/${fallaKey}`, {
          method: 'PUT',
          body: {
            sintomas: sintomasFalla,
            recomendacion: recomendacionFalla
          }
        });
      } else {
        res = await api('/kb/falla', {
          method: 'POST',
          body: {
            falla: fallaKey,
            sintomas: sintomasFalla,
            recomendacion: recomendacionFalla
          }
        });
      }

      if (res.success) {
        showMensaje(res.message || "Falla guardada correctamente");
        setNombreFalla('');
        setRecomendacionFalla('');
        setSintomasFalla([]);
        setIsEditingFalla(false);
        fetchData();
      } else {
        showMensaje(res.error || "Error al guardar la falla", "error");
      }
    } catch (error) {
      showMensaje("Error en el servidor", "error");
    }
  };

  const handlePrepararEdicionFalla = (fallaObj) => {
    setNombreFalla(fallaObj.falla);
    setRecomendacionFalla(fallaObj.recomendacion);
    setSintomasFalla(fallaObj.sintomas || []);
    setIsEditingFalla(true);
    showMensaje(`Preparado para editar la falla: ${fallaObj.falla.replace(/_/g, ' ')}`);
  };

  const handleEliminarFalla = async (falla) => {
    if (!window.confirm(`¿Seguro que deseas eliminar la falla "${falla.replace(/_/g, ' ')}"?`)) return;
    try {
      const res = await api(`/kb/falla/${falla}`, { method: 'DELETE' });
      if (res.error) {
        showMensaje(res.error, 'error');
      } else {
        showMensaje(res.message || "Falla eliminada");
        fetchData();
      }
    } catch (error) {
      showMensaje("Error al eliminar falla", "error");
    }
  };

  const handleToggleSintomaFalla = (sintoma) => {
    if (sintomasFalla.includes(sintoma)) {
      setSintomasFalla(sintomasFalla.filter(s => s !== sintoma));
    } else {
      setSintomasFalla([...sintomasFalla, sintoma]);
    }
  };

  // -- LOGICA REGLAS DE USUARIO (CRUD) -----------------------------------
  const handleGuardarRegla = async (e) => {
    e.preventDefault();
    if (!nombreRegla.trim() || !recomendacionRegla.trim() || sintomasRegla.length === 0) {
      showMensaje("Complete todos los campos y seleccione al menos un síntoma", "error");
      return;
    }

    const reglaKey = nombreRegla.trim().toLowerCase().replace(/ /g, '_');
    const isEdit = isEditingRegla || reglasDisponibles.some(item => item.nombre === reglaKey);

    try {
      let res;
      if (isEdit) {
        res = await api(`/kb/regla/${reglaKey}`, {
          method: 'PUT',
          body: {
            sintomas: sintomasRegla,
            recomendacion: recomendacionRegla
          }
        });
      } else {
        res = await api('/kb/regla', {
          method: 'POST',
          body: {
            nombre: reglaKey,
            sintomas: sintomasRegla,
            recomendacion: recomendacionRegla
          }
        });
      }

      if (res.success) {
        showMensaje(res.message || "Regla guardada correctamente");
        setNombreRegla('');
        setRecomendacionRegla('');
        setSintomasRegla([]);
        setIsEditingRegla(false);
        fetchData();
      } else {
        showMensaje(res.error || "Error al guardar regla", "error");
      }
    } catch (error) {
      showMensaje("Error en el servidor", "error");
    }
  };

  const handlePrepararEdicionRegla = (reglaObj) => {
    setNombreRegla(reglaObj.nombre);
    setRecomendacionRegla(reglaObj.recomendacion);
    setSintomasRegla(reglaObj.sintomas || []);
    setIsEditingRegla(true);
    showMensaje(`Preparado para editar la regla: ${reglaObj.nombre.replace(/_/g, ' ')}`);
  };

  const handleEliminarRegla = async (reglaNombre) => {
    if (!window.confirm(`¿Seguro que deseas eliminar la regla "${reglaNombre.replace(/_/g, ' ')}"?`)) return;
    try {
      const res = await api(`/kb/regla/${reglaNombre}`, { method: 'DELETE' });
      if (res.error) {
        showMensaje(res.error, 'error');
      } else {
        showMensaje(res.message || "Regla eliminada");
        fetchData();
      }
    } catch (error) {
      showMensaje("Error al eliminar la regla", "error");
    }
  };

  const handleToggleSintomaRegla = (sintoma) => {
    if (sintomasRegla.includes(sintoma)) {
      setSintomasRegla(sintomasRegla.filter(s => s !== sintoma));
    } else {
      setSintomasRegla([...sintomasRegla, sintoma]);
    }
  };

  // -- LOGICA CONFIGURACIÓN DEL BOT ------------------------------------
  const handleGuardarConfig = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const res = await api('/config', {
        method: 'POST',
        body: {
          bot_activo: botActivo,
          token: botToken,
          chat_id: botChatId,
          mensaje_bienvenida: botBienvenida,
          mensaje_fallo: botFallo
        }
      });
      if (res.success) {
        showMensaje(res.message || "Configuración guardada correctamente");
      } else {
        showMensaje(res.error || "Error al guardar", "error");
      }
    } catch (error) {
      showMensaje("Error de red al guardar", "error");
    } finally {
      setLoading(false);
    }
  };

  const styles = {
    dashboard: {
      maxWidth: '1200px',
      margin: '0 auto',
      padding: '2rem 1rem',
    },
    header: {
      textAlign: 'center',
      marginBottom: '2rem',
    },
    title: {
      fontSize: '2.5rem',
      fontWeight: 'bold',
      color: '#38bdf8',
      textShadow: '0 0 10px rgba(56, 189, 248, 0.3)',
      margin: '0 0 0.5rem 0',
    },
    subtitle: {
      color: '#94a3b8',
      margin: 0,
    },
    tabs: {
      display: 'flex',
      gap: '0.5rem',
      borderBottom: '1px solid #334155',
      marginBottom: '2rem',
      overflowX: 'auto',
      whiteSpace: 'nowrap',
    },
    tabButton: (isActive) => ({
      backgroundColor: 'transparent',
      border: 'none',
      borderBottom: isActive ? '3px solid #38bdf8' : '3px solid transparent',
      color: isActive ? '#38bdf8' : '#94a3b8',
      padding: '0.75rem 1.25rem',
      cursor: 'pointer',
      fontSize: '0.95rem',
      fontWeight: '600',
      transition: 'all 0.2s',
    }),
    container: {
      backgroundColor: '#1e293b',
      borderRadius: '12px',
      padding: '2rem',
      boxShadow: '0 10px 15px -3px rgba(0, 0, 0, 0.3)',
      border: '1px solid #334155',
    },
    sectionTitle: {
      color: '#fff',
      fontSize: '1.4rem',
      marginBottom: '1.5rem',
      borderBottom: '1px solid #334155',
      paddingBottom: '0.5rem',
      marginTop: '1.5rem',
    },
    grid: {
      display: 'grid',
      gridTemplateColumns: 'repeat(auto-fill, minmax(250px, 1fr))',
      gap: '1rem',
      marginBottom: '2rem',
    },
    kbItem: {
      display: 'flex',
      justifyContent: 'space-between',
      alignItems: 'center',
      padding: '0.75rem 1rem',
      backgroundColor: '#0f172a',
      borderRadius: '8px',
      border: '1px solid #334155',
    },
    badge: (isBase) => ({
      padding: '0.25rem 0.5rem',
      borderRadius: '4px',
      fontSize: '0.75rem',
      fontWeight: 'bold',
      backgroundColor: isBase ? '#475569' : '#0284c7',
      color: '#fff',
    }),
    button: {
      backgroundColor: '#38bdf8',
      color: '#0f172a',
      border: 'none',
      borderRadius: '6px',
      padding: '0.75rem 1.5rem',
      fontWeight: 'bold',
      fontSize: '1rem',
      cursor: 'pointer',
      transition: 'opacity 0.2s',
    },
    deleteBtn: {
      backgroundColor: '#ef4444',
      color: '#fff',
      border: 'none',
      borderRadius: '4px',
      padding: '0.3rem 0.6rem',
      fontSize: '0.8rem',
      cursor: 'pointer',
      fontWeight: 'bold',
    },
    editBtn: {
      backgroundColor: '#eab308',
      color: '#000',
      border: 'none',
      borderRadius: '4px',
      padding: '0.3rem 0.6rem',
      fontSize: '0.8rem',
      cursor: 'pointer',
      fontWeight: 'bold',
    },
    table: {
      width: '100%',
      borderCollapse: 'collapse',
      marginTop: '1.5rem',
      textAlign: 'left',
    },
    th: {
      borderBottom: '2px solid #334155',
      padding: '1rem',
      color: '#94a3b8',
    },
    td: {
      borderBottom: '1px solid #334155',
      padding: '1rem',
      color: '#e2e8f0',
      fontSize: '0.95rem',
    },
    formGroup: {
      marginBottom: '1.25rem',
      display: 'flex',
      flexDirection: 'column',
      gap: '0.5rem',
    },
    input: {
      backgroundColor: '#0f172a',
      border: '1px solid #334155',
      borderRadius: '6px',
      color: '#f8fafc',
      padding: '0.75rem',
      fontSize: '1rem',
      outline: 'none',
    },
    textarea: {
      backgroundColor: '#0f172a',
      border: '1px solid #334155',
      borderRadius: '6px',
      color: '#f8fafc',
      padding: '0.75rem',
      fontSize: '1rem',
      outline: 'none',
      minHeight: '80px',
      resize: 'vertical',
    },
    toast: {
      position: 'fixed',
      bottom: '2rem',
      right: '2rem',
      padding: '1rem 1.5rem',
      borderRadius: '8px',
      color: '#fff',
      zIndex: 1000,
      boxShadow: '0 4px 12px rgba(0,0,0,0.5)',
      backgroundColor: mensaje.tipo === 'error' ? '#ef4444' : '#10b981',
      display: mensaje.texto ? 'block' : 'none',
    }
  };

  return (
    <div style={styles.dashboard}>
      <header style={styles.header}>
        <h1 style={styles.title}> Doctor Byte</h1>
        <p style={styles.subtitle}>Sistema Experto & Panel de Administración</p>
      </header>

      {/* Navegación por Pestañas */}
      <div style={styles.tabs}>
        <button
          style={styles.tabButton(activeTab === 'diagnostico')}
          onClick={() => setActiveTab('diagnostico')}
        >
          Diagnóstico
        </button>
        <button
          style={styles.tabButton(activeTab === 'estadisticas')}
          onClick={() => setActiveTab('estadisticas')}
        >
          Estadísticas & Historial
        </button>
        <button
          style={styles.tabButton(activeTab === 'kb')}
          onClick={() => setActiveTab('kb')}
        >
          Base de Conocimiento
        </button>
        <button
          style={styles.tabButton(activeTab === 'reglas')}
          onClick={() => setActiveTab('reglas')}
        >
          Gestión de Reglas
        </button>
        <button
          style={styles.tabButton(activeTab === 'bot')}
          onClick={() => setActiveTab('bot')}
        >
          Configuración Bot
        </button>
      </div>

      {/* Toast de estado */}
      <div style={styles.toast}>
        {mensaje.texto}
      </div>

      <div style={styles.container}>
        {loading && <div style={{ color: '#38bdf8', marginBottom: '1rem', fontWeight: 'bold' }}>Procesando...</div>}

        {/* 1. TABS DIAGNÓSTICO (CLIENTE) */}
        {activeTab === 'diagnostico' && (
          <div>
            <h2 style={styles.sectionTitle}>Diagnosticar Problema</h2>
            <p style={{ color: '#94a3b8', marginBottom: '1rem' }}>Seleccione los síntomas observados en su equipo:</p>

            <div style={styles.grid}>
              {sintomasDisponibles.map((sintoma) => (
                <label key={sintoma} style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '0.75rem',
                  padding: '0.75rem 1rem',
                  backgroundColor: '#0f172a',
                  borderRadius: '8px',
                  cursor: 'pointer',
                  border: sintomasSeleccionados.includes(sintoma) ? '1px solid #38bdf8' : '1px solid #334155',
                  transition: 'all 0.15s'
                }}>
                  <input
                    type="checkbox"
                    checked={sintomasSeleccionados.includes(sintoma)}
                    onChange={() => handleToggleSintomaDiagnostico(sintoma)}
                    style={{ cursor: 'pointer', transform: 'scale(1.2)' }}
                  />
                  <span style={{ color: '#e2e8f0', textTransform: 'capitalize' }}>
                    {sintoma.replace(/_/g, ' ')}
                  </span>
                </label>
              ))}
            </div>

            {/* Síntomas Seleccionados Badges */}
            <div style={{ marginBottom: '1.5rem' }}>
              <span style={{ color: '#94a3b8', marginRight: '0.5rem', fontWeight: '600' }}>Seleccionados:</span>
              {sintomasSeleccionados.length === 0 ? (
                <span style={{ color: '#64748b', fontStyle: 'italic' }}>Ninguno</span>
              ) : (
                <div style={{ display: 'inline-flex', flexWrap: 'wrap', gap: '0.5rem', marginTop: '0.5rem' }}>
                  {sintomasSeleccionados.map(s => (
                    <span key={`badge-sel-${s}`} style={{
                      backgroundColor: '#1e293b',
                      color: '#38bdf8',
                      border: '1px solid #38bdf8',
                      padding: '0.2rem 0.5rem',
                      borderRadius: '4px',
                      fontSize: '0.8rem',
                      textTransform: 'capitalize'
                    }}>
                      {s.replace(/_/g, ' ')}
                    </span>
                  ))}
                </div>
              )}
            </div>

            <div style={{ display: 'flex', gap: '1rem' }}>
              <button style={styles.button} onClick={handleDiagnosticar}>
                🔎 Obtener Diagnóstico
              </button>
              <button style={{ ...styles.button, backgroundColor: '#475569', color: '#fff' }} onClick={handleReiniciarConsulta}>
                🔄 Reiniciar Consulta
              </button>
            </div>

            {diagnosticoActual && (
              <div style={{
                marginTop: '2rem',
                padding: '1.5rem',
                backgroundColor: '#0f172a',
                borderRadius: '8px',
                borderLeft: '4px solid #38bdf8',
                boxShadow: '0 4px 6px -1px rgba(0,0,0,0.2)'
              }}>
                <h3 style={{ color: '#38bdf8', marginTop: 0, marginBottom: '0.75rem', fontSize: '1.25rem' }}>
                  Falla Detectada: <span style={{ textTransform: 'capitalize', color: '#fff' }}>{diagnosticoActual.falla.replace(/_/g, ' ')}</span>
                </h3>
                <p style={{ color: '#94a3b8', margin: '0 0 0.5rem 0' }}>
                  <strong>Recomendación:</strong>
                </p>
                <p style={{ color: '#f8fafc', margin: 0, lineHeight: '1.6' }}>
                  {diagnosticoActual.recomendacion}
                </p>
              </div>
            )}
          </div>
        )}

        {/* 2. TAB ESTADÍSTICAS & HISTORIAL */}
        {activeTab === 'estadisticas' && (
          <div>
            <h2 style={styles.sectionTitle}>Frecuencia de Fallas Diagnosticadas</h2>
            {historialData.length === 0 ? (
              <p style={{ color: '#94a3b8' }}>No hay registros de diagnósticos para mostrar estadísticas.</p>
            ) : (
              <>
                <div style={{ backgroundColor: '#0f172a', padding: '1.5rem', borderRadius: '8px', marginBottom: '2rem' }}>
                  <ResponsiveContainer width="100%" height={300}>
                    <BarChart data={chartData}>
                      <XAxis dataKey="name" stroke="#94a3b8" fontSize={12} tickLine={false} />
                      <YAxis stroke="#94a3b8" fontSize={12} tickLine={false} />
                      <Tooltip cursor={{ fill: '#1e293b' }} />
                      <Bar dataKey="cantidad" fill="#38bdf8" radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>

                <h2 style={styles.sectionTitle}>Historial de Diagnósticos</h2>
                <div style={{ overflowX: 'auto' }}>
                  <table style={styles.table}>
                    <thead>
                      <tr>
                        <th style={styles.th}>Usuario Telegram</th>
                        <th style={styles.th}>Fecha</th>
                        <th style={styles.th}>Síntomas</th>
                        <th style={styles.th}>Falla</th>
                        <th style={styles.th}>Estado</th>
                        <th style={styles.th}>Acciones</th>
                      </tr>
                    </thead>
                    <tbody>
                      {historialData.map((item) => (
                        <tr key={item.id}>
                          <td style={styles.td}>{item.usuario_telegram || 'Web_Admin'}</td>
                          <td style={styles.td}>{new Date(item.fecha).toLocaleString()}</td>
                          <td style={styles.td}>
                            {item.sintomas.map(s => s.replace(/_/g, ' ')).join(', ')}
                          </td>
                          <td style={{ ...styles.td, textTransform: 'capitalize' }}>
                            {item.falla.replace(/_/g, ' ')}
                          </td>
                          <td style={styles.td}>
                            <span style={{
                              padding: '0.25rem 0.5rem',
                              borderRadius: '4px',
                              fontSize: '0.8rem',
                              fontWeight: 'bold',
                              backgroundColor: item.estado === 'Resuelto' ? '#10b981' : '#f59e0b',
                              color: '#fff'
                            }}>
                              {item.estado}
                            </span>
                          </td>
                          <td style={styles.td}>
                            {item.estado !== 'Resuelto' && (
                              <button
                                style={{ ...styles.editBtn, backgroundColor: '#10b981', color: '#fff', marginRight: '0.5rem' }}
                                onClick={() => handleResolverHistorial(item.id)}
                              >
                                Resolver
                              </button>
                            )}
                            <button style={styles.deleteBtn} onClick={() => handleEliminarHistorial(item.id)}>
                              Eliminar
                            </button>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </>
            )}
          </div>
        )}

        {/* 3. TAB BASE DE CONOCIMIENTO */}
        {activeTab === 'kb' && (
          <div>
            <h2 style={styles.sectionTitle}>Gestionar Síntomas</h2>
            <div style={styles.grid}>
              {sintomasDisponibles.map((s) => {
                const isBase = SINTOMAS_BASE.includes(s);
                return (
                  <div key={s} style={styles.kbItem}>
                    <span style={{ color: '#e2e8f0', textTransform: 'capitalize' }}>{s.replace(/_/g, ' ')}</span>
                    <div style={{ display: 'flex', gap: '0.5rem' }}>
                      {!isBase && (
                        <button style={styles.editBtn} onClick={() => handleEditarSintoma(s)}>
                          Editar
                        </button>
                      )}
                      {isBase ? (
                        <span style={styles.badge(true)}>🔒 Base</span>
                      ) : (
                        <button style={styles.deleteBtn} onClick={() => handleEliminarSintoma(s)}>
                          Eliminar
                        </button>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>

            <div style={{ marginBottom: '3rem', backgroundColor: '#0f172a', padding: '1.5rem', borderRadius: '8px' }}>
              <h3 style={{ color: '#38bdf8', marginTop: 0, marginBottom: '1rem' }}>Crear Nuevo Síntoma</h3>
              <form onSubmit={handleCrearSintoma} style={{ display: 'flex', gap: '1rem', alignItems: 'flex-end' }}>
                <div style={{ ...styles.formGroup, flex: 1, marginBottom: 0 }}>
                  <input
                    type="text"
                    value={nuevoSintoma}
                    onChange={(e) => setNuevoSintoma(e.target.value)}
                    placeholder="Ej. pantalla_azul_mientras_juega"
                    style={styles.input}
                    required
                  />
                </div>
                <button type="submit" style={{ ...styles.button, height: '46px' }}>
                  Crear Síntoma
                </button>
              </form>
            </div>

            {/* Gestión de Fallas */}
            <h2 style={styles.sectionTitle}>Gestionar Fallas & Recomendaciones</h2>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', marginBottom: '2rem' }}>
              {fallasDisponibles.map((fallaObj) => {
                const isBase = FALLAS_BASE.includes(fallaObj.falla);
                return (
                  <div key={fallaObj.falla} style={{
                    backgroundColor: '#0f172a',
                    padding: '1.5rem',
                    borderRadius: '8px',
                    border: '1px solid #334155',
                    display: 'flex',
                    flexDirection: 'column',
                    gap: '0.75rem'
                  }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                      <h3 style={{ color: '#38bdf8', margin: 0, textTransform: 'capitalize', fontSize: '1.2rem' }}>
                        {fallaObj.falla.replace(/_/g, ' ')}
                      </h3>
                      <div style={{ display: 'flex', gap: '0.5rem' }}>
                        {!isBase && (
                          <button style={styles.editBtn} onClick={() => handlePrepararEdicionFalla(fallaObj)}>
                            Editar
                          </button>
                        )}
                        {isBase ? (
                          <span style={styles.badge(true)}>🔒 Base</span>
                        ) : (
                          <button style={styles.deleteBtn} onClick={() => handleEliminarFalla(fallaObj.falla)}>
                            Eliminar
                          </button>
                        )}
                      </div>
                    </div>

                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
                      {fallaObj.sintomas && fallaObj.sintomas.map(s => (
                        <span key={s} style={{
                          backgroundColor: '#1e293b',
                          color: '#94a3b8',
                          padding: '0.2rem 0.5rem',
                          borderRadius: '4px',
                          fontSize: '0.75rem',
                          textTransform: 'capitalize'
                        }}>
                          {s.replace(/_/g, ' ')}
                        </span>
                      ))}
                    </div>

                    <p style={{ color: '#e2e8f0', margin: 0, fontSize: '0.9rem', lineHeight: '1.5' }}>
                      <strong>Recomendación:</strong> {fallaObj.recomendacion}
                    </p>
                  </div>
                );
              })}
            </div>

            <div style={{ backgroundColor: '#0f172a', padding: '1.5rem', borderRadius: '8px' }}>
              <h3 style={{ color: '#38bdf8', marginTop: 0, marginBottom: '1rem' }}>
                {isEditingFalla ? `Editar Falla: ${nombreFalla.replace(/_/g, ' ')}` : 'Crear Nueva Falla'}
              </h3>
              <form onSubmit={handleGuardarFalla}>
                <div style={styles.formGroup}>
                  <label style={{ color: '#94a3b8', fontSize: '0.9rem' }}>Nombre de la Falla</label>
                  <input
                    type="text"
                    value={nombreFalla}
                    onChange={(e) => setNombreFalla(e.target.value)}
                    placeholder="Ej. fallo_unidad_ssd"
                    style={styles.input}
                    disabled={isEditingFalla}
                    required
                  />
                </div>

                <div style={styles.formGroup}>
                  <label style={{ color: '#94a3b8', fontSize: '0.9rem' }}>Recomendación Técnica</label>
                  <textarea
                    value={recomendacionFalla}
                    onChange={(e) => setRecomendacionFalla(e.target.value)}
                    placeholder="Ej. Verifique cables SATA, ejecute herramienta SMART..."
                    style={styles.textarea}
                    required
                  />
                </div>

                <div style={styles.formGroup}>
                  <label style={{ color: '#94a3b8', fontSize: '0.9rem', marginBottom: '0.5rem' }}>
                    Seleccione los síntomas asociados a esta falla:
                  </label>
                  <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(200px, 1fr))', gap: '0.75rem' }}>
                    {sintomasDisponibles.map((sintoma) => (
                      <label key={`falla-form-${sintoma}`} style={{
                        display: 'flex',
                        alignItems: 'center',
                        gap: '0.5rem',
                        padding: '0.5rem',
                        backgroundColor: '#1e293b',
                        borderRadius: '6px',
                        cursor: 'pointer',
                        userSelect: 'none'
                      }}>
                        <input
                          type="checkbox"
                          checked={sintomasFalla.includes(sintoma)}
                          onChange={() => handleToggleSintomaFalla(sintoma)}
                          style={{ cursor: 'pointer' }}
                        />
                        <span style={{ color: '#e2e8f0', textTransform: 'capitalize', fontSize: '0.85rem' }}>
                          {sintoma.replace(/_/g, ' ')}
                        </span>
                      </label>
                    ))}
                  </div>
                </div>

                <div style={{ display: 'flex', gap: '1rem', marginTop: '1.5rem' }}>
                  <button type="submit" style={styles.button}>
                    {isEditingFalla ? 'Guardar Cambios' : 'Crear Falla'}
                  </button>
                  {isEditingFalla && (
                    <button
                      type="button"
                      style={{ ...styles.button, backgroundColor: '#475569', color: '#fff' }}
                      onClick={() => {
                        setIsEditingFalla(false);
                        setNombreFalla('');
                        setRecomendacionFalla('');
                        setSintomasFalla([]);
                      }}
                    >
                      Cancelar
                    </button>
                  )}
                </div>
              </form>
            </div>
          </div>
        )}

        {/* 4. TAB GESTIÓN DE REGLAS */}
        {activeTab === 'reglas' && (
          <div>
            <h2 style={styles.sectionTitle}>Reglas de Inferencia Personalizadas</h2>
            <p style={{ color: '#94a3b8', marginBottom: '1.5rem' }}>Defina reglas lógicas directas en Prolog para disparar diagnósticos prioritarios.</p>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', marginBottom: '2rem' }}>
              {reglasDisponibles.length === 0 ? (
                <p style={{ color: '#64748b', fontStyle: 'italic' }}>No hay reglas personalizadas.</p>
              ) : (
                reglasDisponibles.map((reglaObj) => (
                  <div key={reglaObj.nombre} style={{
                    backgroundColor: '#0f172a',
                    padding: '1.5rem',
                    borderRadius: '8px',
                    border: '1px solid #334155',
                    display: 'flex',
                    flexDirection: 'column',
                    gap: '0.75rem'
                  }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                      <h3 style={{ color: '#38bdf8', margin: 0, textTransform: 'capitalize', fontSize: '1.2rem' }}>
                        {reglaObj.nombre.replace(/_/g, ' ')}
                      </h3>
                      <div style={{ display: 'flex', gap: '0.5rem' }}>
                        <button style={styles.editBtn} onClick={() => handlePrepararEdicionRegla(reglaObj)}>
                          Editar
                        </button>
                        <button style={styles.deleteBtn} onClick={() => handleEliminarRegla(reglaObj.nombre)}>
                          Eliminar
                        </button>
                      </div>
                    </div>

                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
                      {reglaObj.sintomas && reglaObj.sintomas.map(s => (
                        <span key={s} style={{
                          backgroundColor: '#1e293b',
                          color: '#38bdf8',
                          padding: '0.2rem 0.5rem',
                          borderRadius: '4px',
                          fontSize: '0.75rem',
                          textTransform: 'capitalize'
                        }}>
                          {s.replace(/_/g, ' ')}
                        </span>
                      ))}
                    </div>

                    <p style={{ color: '#e2e8f0', margin: 0, fontSize: '0.9rem', lineHeight: '1.5' }}>
                      <strong>Efecto / Recomendación:</strong> {reglaObj.recomendacion}
                    </p>
                  </div>
                ))
              )}
            </div>

            <div style={{ backgroundColor: '#0f172a', padding: '1.5rem', borderRadius: '8px' }}>
              <h3 style={{ color: '#38bdf8', marginTop: 0, marginBottom: '1rem' }}>
                {isEditingRegla ? `Editar Regla: ${nombreRegla.replace(/_/g, ' ')}` : 'Crear Nueva Regla de Inferencia'}
              </h3>
              <form onSubmit={handleGuardarRegla}>
                <div style={styles.formGroup}>
                  <label style={{ color: '#94a3b8', fontSize: '0.9rem' }}>Nombre de la Regla (Resultado / Falla)</label>
                  <input
                    type="text"
                    value={nombreRegla}
                    onChange={(e) => setNombreRegla(e.target.value)}
                    placeholder="Ej. regla_sobrecarga_electrica"
                    style={styles.input}
                    disabled={isEditingRegla}
                    required
                  />
                </div>

                <div style={styles.formGroup}>
                  <label style={{ color: '#94a3b8', fontSize: '0.9rem' }}>Recomendación / Acción Deductiva</label>
                  <textarea
                    value={recomendacionRegla}
                    onChange={(e) => setRecomendacionRegla(e.target.value)}
                    placeholder="Ej. Desconecte la fuente inmediatamente. Posible corto en placa..."
                    style={styles.textarea}
                    required
                  />
                </div>

                <div style={styles.formGroup}>
                  <label style={{ color: '#94a3b8', fontSize: '0.9rem', marginBottom: '0.5rem' }}>
                    Seleccione los síntomas requeridos para disparar esta regla:
                  </label>
                  <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(200px, 1fr))', gap: '0.75rem' }}>
                    {sintomasDisponibles.map((sintoma) => (
                      <label key={`regla-form-${sintoma}`} style={{
                        display: 'flex',
                        alignItems: 'center',
                        gap: '0.5rem',
                        padding: '0.5rem',
                        backgroundColor: '#1e293b',
                        borderRadius: '6px',
                        cursor: 'pointer',
                        userSelect: 'none'
                      }}>
                        <input
                          type="checkbox"
                          checked={sintomasRegla.includes(sintoma)}
                          onChange={() => handleToggleSintomaRegla(sintoma)}
                          style={{ cursor: 'pointer' }}
                        />
                        <span style={{ color: '#e2e8f0', textTransform: 'capitalize', fontSize: '0.85rem' }}>
                          {sintoma.replace(/_/g, ' ')}
                        </span>
                      </label>
                    ))}
                  </div>
                </div>

                <div style={{ display: 'flex', gap: '1rem', marginTop: '1.5rem' }}>
                  <button type="submit" style={styles.button}>
                    {isEditingRegla ? 'Guardar Cambios' : 'Crear Regla'}
                  </button>
                  {isEditingRegla && (
                    <button
                      type="button"
                      style={{ ...styles.button, backgroundColor: '#475569', color: '#fff' }}
                      onClick={() => {
                        setIsEditingRegla(false);
                        setNombreRegla('');
                        setRecomendacionRegla('');
                        setSintomasRegla([]);
                      }}
                    >
                      Cancelar
                    </button>
                  )}
                </div>
              </form>
            </div>
          </div>
        )}

        {/* 5. TAB CONFIGURACIÓN DEL BOT */}
        {activeTab === 'bot' && (
          <div>
            <h2 style={styles.sectionTitle}>Configuración del Canal Telegram Bot</h2>
            <p style={{ color: '#94a3b8', marginBottom: '1.5rem' }}>Active o desactive el bot y modifique los tokens o mensajes sin reiniciar la aplicación.</p>

            <form onSubmit={handleGuardarConfig}>
              <div style={styles.formGroup}>
                <label style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', cursor: 'pointer', userSelect: 'none' }}>
                  <input
                    type="checkbox"
                    checked={botActivo}
                    onChange={(e) => setBotActivo(e.target.checked)}
                    style={{ transform: 'scale(1.3)', cursor: 'pointer' }}
                  />
                  <span style={{ color: '#fff', fontWeight: 'bold' }}>Bot Activo (Ejecutar Polling)</span>
                </label>
              </div>

              <div style={styles.formGroup}>
                <label style={{ color: '#94a3b8', fontSize: '0.9rem' }}>Token del Telegram Bot</label>
                <input
                  type="text"
                  value={botToken}
                  onChange={(e) => setBotToken(e.target.value)}
                  placeholder="Ej. 123456789:ABCdefGhIJKlmNoPQRsTUVwxyZ..."
                  style={styles.input}
                  required
                />
              </div>

              <div style={styles.formGroup}>
                <label style={{ color: '#94a3b8', fontSize: '0.9rem' }}>Chat ID / ID del Canal</label>
                <input
                  type="text"
                  value={botChatId}
                  onChange={(e) => setBotChatId(e.target.value)}
                  placeholder="Ej. 987654321"
                  style={styles.input}
                  required
                />
              </div>

              <div style={styles.formGroup}>
                <label style={{ color: '#94a3b8', fontSize: '0.9rem' }}>Mensaje de Bienvenida (/start)</label>
                <textarea
                  value={botBienvenida}
                  onChange={(e) => setBotBienvenida(e.target.value)}
                  placeholder="Mensaje cuando un usuario inicia chat..."
                  style={styles.textarea}
                  required
                />
              </div>

              <div style={styles.formGroup}>
                <label style={{ color: '#94a3b8', fontSize: '0.9rem' }}>Mensaje de Fallo (Sin Diagnóstico)</label>
                <textarea
                  value={botFallo}
                  onChange={(e) => setBotFallo(e.target.value)}
                  placeholder="Mensaje cuando no se encuentra ninguna coincidencia..."
                  style={styles.textarea}
                  required
                />
              </div>

              <button type="submit" style={styles.button} disabled={loading}>
                💾 Guardar Configuración
              </button>
            </form>
          </div>
        )}
      </div>
    </div>
  );
}

export default Dashboard;

// 3. src/components/Dashboard.jsx
import React, { useState, useEffect } from 'react';
import { api } from '../api';

function Dashboard() {
    const [activeTab, setActiveTab] = useState('diagnostico');
    const [sintomasDisponibles, setSintomasDisponibles] = useState([]);
    const [historialData, setHistorialData] = useState([]);
    const [sintomasSeleccionados, setSintomasSeleccionados] = useState([]);
    const [diagnosticoActual, setDiagnosticoActual] = useState(null);
    const [loading, setLoading] = useState(false);

    // Estados de formularios KB
    const [nuevoSintoma, setNuevoSintoma] = useState('');
    const [nombreFalla, setNombreFalla] = useState('');
    const [recomendacionFalla, setRecomendacionFalla] = useState('');
    const [sintomasFalla, setSintomasFalla] = useState([]);

    // Notificaciones o mensajes de estado
    const [mensaje, setMensaje] = useState({ texto: '', tipo: '' }); // tipo: 'success' | 'error'

    const showMensaje = (texto, tipo = 'success') => {
        setMensaje({ texto, tipo });
        setTimeout(() => setMensaje({ texto: '', tipo: '' }), 4000);
    };

    useEffect(() => {
        const fetchData = async () => {
            setLoading(true);
            try {
                if (activeTab === 'diagnostico' || activeTab === 'kb') {
                    const data = await api('/sintomas');
                    setSintomasDisponibles(data.sintomas || []);
                }
                if (activeTab === 'historial') {
                    const data = await api('/historial');
                    setHistorialData(data || []);
                }
            } catch (error) {
                console.error("Error al cargar datos:", error);
                showMensaje("Error de conexión con el servidor", "error");
            } finally {
                setLoading(false);
            }
        };
        fetchData();
    }, [activeTab]);

    // Manejar diagnóstico
    const handleDiagnosticar = async () => {
        if (sintomasSeleccionados.length === 0) {
            showMensaje("Por favor, seleccione al menos un síntoma", "error");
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
                            recomendacion: res.recomendacion
                        }
                    });
                } catch (e) {
                    console.error("No se pudo persistir en el historial:", e);
                }
            }
        } catch (error) {
            console.error(error);
            showMensaje("Error al procesar el diagnóstico", "error");
        } finally {
            setLoading(false);
        }
    };

    // Manejar selección de síntomas para el diagnóstico
    const handleToggleSintoma = (sintoma) => {
        if (sintomasSeleccionados.includes(sintoma)) {
            setSintomasSeleccionados(sintomasSeleccionados.filter(s => s !== sintoma));
        } else {
            setSintomasSeleccionados([...sintomasSeleccionados, sintoma]);
        }
    };

    // Resolver registro de historial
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
                // Actualizar tabla local
                setHistorialData(historialData.map(item => item.id === id ? { ...item, estado: 'Resuelto' } : item));
            }
        } catch (error) {
            showMensaje("Error al actualizar estado", "error");
        }
    };

    // Eliminar registro de historial
    const handleEliminarHistorial = async (id) => {
        if (!window.confirm("¿Seguro que deseas eliminar este registro?")) return;
        try {
            const res = await api(`/historial/${id}`, {
                method: 'DELETE'
            });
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

    // Agregar nuevo síntoma a KB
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
                setSintomasDisponibles([...sintomasDisponibles, nuevoSintoma.trim().toLowerCase().replace(/ /g, '_')]);
                setNuevoSintoma('');
            } else {
                showMensaje(res.error || "Error al agregar síntoma", "error");
            }
        } catch (error) {
            showMensaje("Error en el servidor", "error");
        }
    };

    // Agregar nueva falla a KB
    const handleCrearFalla = async (e) => {
        e.preventDefault();
        if (!nombreFalla.trim() || !recomendacionFalla.trim() || sintomasFalla.length === 0) {
            showMensaje("Complete todos los campos y seleccione al menos un síntoma", "error");
            return;
        }
        try {
            const res = await api('/kb/falla', {
                method: 'POST',
                body: {
                    falla: nombreFalla,
                    sintomas: sintomasFalla,
                    recomendacion: recomendacionFalla
                }
            });
            if (res.success) {
                showMensaje(res.message);
                setNombreFalla('');
                setRecomendacionFalla('');
                setSintomasFalla([]);
            } else {
                showMensaje(res.error || "Error al agregar falla", "error");
            }
        } catch (error) {
            showMensaje("Error en el servidor", "error");
        }
    };

    // Manejar selección de síntomas para agregar falla
    const handleToggleSintomaFalla = (sintoma) => {
        if (sintomasFalla.includes(sintoma)) {
            setSintomasFalla(sintomasFalla.filter(s => s !== sintoma));
        } else {
            setSintomasFalla([...sintomasFalla, sintoma]);
        }
    };

    // Estilos reutilizables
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
            gap: '1rem',
            borderBottom: '1px solid #334155',
            marginBottom: '2rem',
        },
        tabButton: (isActive) => ({
            backgroundColor: 'transparent',
            border: 'none',
            borderBottom: isActive ? '3px solid #38bdf8' : '3px solid transparent',
            color: isActive ? '#38bdf8' : '#94a3b8',
            padding: '0.75rem 1.5rem',
            cursor: 'pointer',
            fontSize: '1rem',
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
        grid: {
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fill, minmax(220px, 1fr))',
            gap: '1rem',
            marginBottom: '2rem',
        },
        checkboxLabel: {
            display: 'flex',
            alignItems: 'center',
            gap: '0.75rem',
            padding: '0.75rem 1rem',
            backgroundColor: '#0f172a',
            borderRadius: '8px',
            cursor: 'pointer',
            border: '1px solid #334155',
            userSelect: 'none',
            transition: 'all 0.15s',
        },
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
        resultCard: {
            marginTop: '2rem',
            padding: '1.5rem',
            backgroundColor: '#0f172a',
            borderRadius: '8px',
            borderLeft: '4px solid #38bdf8',
        },
        table: {
            width: '100%',
            borderCollapse: 'collapse',
            marginTop: '1rem',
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
            marginBottom: '1.5rem',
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
            minHeight: '100px',
            resize: 'vertical',
        },
        badge: (estado) => ({
            display: 'inline-block',
            padding: '0.25rem 0.5rem',
            borderRadius: '4px',
            fontSize: '0.8rem',
            fontWeight: 'bold',
            backgroundColor: estado === 'Resuelto' ? '#10b981' : '#f59e0b',
            color: '#fff',
        }),
        actionBtn: (type) => ({
            backgroundColor: type === 'resolve' ? '#10b981' : '#ef4444',
            color: '#fff',
            border: 'none',
            borderRadius: '4px',
            padding: '0.4rem 0.8rem',
            fontSize: '0.85rem',
            cursor: 'pointer',
            marginRight: '0.5rem',
            fontWeight: '600',
        }),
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
                <p style={styles.subtitle}>Sistema Experto de Diagnóstico para PC</p>
            </header>

            {/* Tabs */}
            <div style={styles.tabs}>
                <button
                    style={styles.tabButton(activeTab === 'diagnostico')}
                    onClick={() => setActiveTab('diagnostico')}
                >
                    Diagnóstico
                </button>
                <button
                    style={styles.tabButton(activeTab === 'historial')}
                    onClick={() => setActiveTab('historial')}
                >
                    Historial
                </button>
                <button
                    style={styles.tabButton(activeTab === 'kb')}
                    onClick={() => setActiveTab('kb')}
                >
                    Base de Conocimiento
                </button>
            </div>

            {/* Toast Notification */}
            <div style={styles.toast}>
                {mensaje.texto}
            </div>

            {/* Main Container */}
            <div style={styles.container}>
                {loading && <div style={{ color: '#38bdf8', marginBottom: '1rem', fontWeight: 'bold' }}>Cargando...</div>}

                {/* Tab 1: Diagnostico */}
                {activeTab === 'diagnostico' && (
                    <div>
                        <h2 style={{ color: '#fff', marginBottom: '1.5rem', fontSize: '1.5rem' }}>Seleccione los síntomas observados:</h2>
                        <div style={styles.grid}>
                            {sintomasDisponibles.map((sintoma) => (
                                <label key={sintoma} style={styles.checkboxLabel}>
                                    <input
                                        type="checkbox"
                                        checked={sintomasSeleccionados.includes(sintoma)}
                                        onChange={() => handleToggleSintoma(sintoma)}
                                        style={{ cursor: 'pointer', transform: 'scale(1.2)' }}
                                    />
                                    <span style={{ color: '#e2e8f0', textTransform: 'capitalize' }}>
                                        {sintoma.replace(/_/g, ' ')}
                                    </span>
                                </label>
                            ))}
                        </div>

                        <button style={styles.button} onClick={handleDiagnosticar} disabled={loading}>
                            Obtener Diagnóstico
                        </button>

                        {diagnosticoActual && (
                            <div style={styles.resultCard}>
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

                {/* Tab 2: Historial */}
                {activeTab === 'historial' && (
                    <div style={{ overflowX: 'auto' }}>
                        <h2 style={{ color: '#fff', marginBottom: '1.5rem', fontSize: '1.5rem' }}>Registro de Diagnósticos Anteriores</h2>
                        {historialData.length === 0 ? (
                            <p style={{ color: '#94a3b8' }}>No hay registros en el historial.</p>
                        ) : (
                            <table style={styles.table}>
                                <thead>
                                    <tr>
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
                                            <td style={styles.td}>
                                                {new Date(item.fecha).toLocaleString()}
                                            </td>
                                            <td style={styles.td}>
                                                {item.sintomas.map(s => s.replace(/_/g, ' ')).join(', ')}
                                            </td>
                                            <td style={{ ...styles.td, textTransform: 'capitalize' }}>
                                                {item.falla.replace(/_/g, ' ')}
                                            </td>
                                            <td style={styles.td}>
                                                <span style={styles.badge(item.estado)}>{item.estado}</span>
                                            </td>
                                            <td style={styles.td}>
                                                {item.estado !== 'Resuelto' && (
                                                    <button
                                                        style={styles.actionBtn('resolve')}
                                                        onClick={() => handleResolverHistorial(item.id)}
                                                    >
                                                        Resolver
                                                    </button>
                                                )}
                                                <button
                                                    style={styles.actionBtn('delete')}
                                                    onClick={() => handleEliminarHistorial(item.id)}
                                                >
                                                    Eliminar
                                                </button>
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        )}
                    </div>
                )}

                {/* Tab 3: KB (Base de Conocimiento) */}
                {activeTab === 'kb' && (
                    <div>
                        <h2 style={{ color: '#fff', marginBottom: '2rem', fontSize: '1.5rem' }}>Administrar Base de Conocimiento</h2>

                        {/* Formulario 1: Nuevo Sintoma */}
                        <div style={{ marginBottom: '3rem', borderBottom: '1px solid #334155', paddingBottom: '2rem' }}>
                            <h3 style={{ color: '#38bdf8', marginBottom: '1rem', fontSize: '1.25rem' }}>Agregar Nuevo Síntoma</h3>
                            <form onSubmit={handleCrearSintoma} style={{ display: 'flex', gap: '1rem', alignItems: 'flex-end' }}>
                                <div style={{ ...styles.formGroup, flex: 1, marginBottom: 0 }}>
                                    <label style={{ color: '#94a3b8', fontSize: '0.9rem' }}>Nombre del Síntoma</label>
                                    <input
                                        type="text"
                                        value={nuevoSintoma}
                                        onChange={(e) => setNuevoSintoma(e.target.value)}
                                        placeholder="Ej. pantalla_azul_mientras_juega"
                                        style={styles.input}
                                        required
                                    />
                                </div>
                                <button type="submit" style={{ ...styles.button, height: '45px' }}>
                                    ➕ Agregar
                                </button>
                            </form>
                        </div>

                        {/* Formulario 2: Nueva Falla */}
                        <div>
                            <h3 style={{ color: '#38bdf8', marginBottom: '1rem', fontSize: '1.25rem' }}>Agregar Nueva Falla</h3>
                            <form onSubmit={handleCrearFalla}>
                                <div style={styles.formGroup}>
                                    <label style={{ color: '#94a3b8', fontSize: '0.9rem' }}>Nombre de la Falla</label>
                                    <input
                                        type="text"
                                        value={nombreFalla}
                                        onChange={(e) => setNombreFalla(e.target.value)}
                                        placeholder="Ej. fallo_unidad_ssd"
                                        style={styles.input}
                                        required
                                    />
                                </div>

                                <div style={styles.formGroup}>
                                    <label style={{ color: '#94a3b8', fontSize: '0.9rem' }}>Recomendación técnica</label>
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
                                    <div style={styles.grid}>
                                        {sintomasDisponibles.map((sintoma) => (
                                            <label key={`falla-${sintoma}`} style={styles.checkboxLabel}>
                                                <input
                                                    type="checkbox"
                                                    checked={sintomasFalla.includes(sintoma)}
                                                    onChange={() => handleToggleSintomaFalla(sintoma)}
                                                    style={{ cursor: 'pointer', transform: 'scale(1.2)' }}
                                                />
                                                <span style={{ color: '#e2e8f0', textTransform: 'capitalize' }}>
                                                    {sintoma.replace(/_/g, ' ')}
                                                </span>
                                            </label>
                                        ))}
                                    </div>
                                </div>

                                <button type="submit" style={styles.button}>
                                    Guardar Falla
                                </button>
                            </form>
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
}

export default Dashboard;

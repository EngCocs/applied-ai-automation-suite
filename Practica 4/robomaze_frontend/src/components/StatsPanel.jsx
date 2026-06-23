import React from 'react';

export default function StatsPanel({
  stats,
  isAnimating,
  bfsStats,
  dfsStats
}) {
  const {
    success,
    algorithm,
    pathLength,
    visitedCount,
    message,
    executionTime,
    hasRun
  } = stats;

  if (!hasRun) {
    return (
      <div className="glass-panel rounded-2xl p-6 shadow-2xl flex flex-col justify-center h-full min-h-[220px]">
        <h2 className="text-xl font-bold text-indigo-400 mb-2">Panel de Estadísticas</h2>
        <p className="text-slate-400 text-sm">Ejecuta el resolvedor para ver las métricas y la comparativa del laberinto.</p>
      </div>
    );
  }

  return (
    <div className="glass-panel rounded-2xl p-6 shadow-2xl flex flex-col gap-4 h-full relative overflow-hidden">
      <h2 className="text-xl font-bold text-indigo-400">Estadísticas de Resolución</h2>
      
      {isAnimating && (
        <div className="absolute inset-0 bg-slate-950/40 backdrop-blur-[2px] flex items-center justify-center z-10">
          <div className="flex items-center gap-3 bg-slate-900 border border-indigo-500/35 px-4 py-2 rounded-xl shadow-lg shadow-indigo-500/10">
            <span className="w-3.5 h-3.5 border-2 border-indigo-400 border-t-transparent rounded-full animate-spin"></span>
            <span className="text-sm font-semibold text-indigo-300">Animando...</span>
          </div>
        </div>
      )}

      {/* Grid de Métricas Principales */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 mt-2">
        <div className="glass-card rounded-xl p-3 flex flex-col items-center justify-center text-center">
          <span className="text-xs text-slate-400 uppercase font-mono">Algoritmo</span>
          <span className="text-lg font-bold text-white uppercase mt-1">{algorithm || '-'}</span>
        </div>
        <div className="glass-card rounded-xl p-3 flex flex-col items-center justify-center text-center">
          <span className="text-xs text-slate-400 uppercase font-mono">Resultado</span>
          {success ? (
            <span className="text-lg font-bold text-emerald-400 flex items-center gap-1 mt-1">
              ✓ Éxito
            </span>
          ) : (
            <span className="text-lg font-bold text-rose-400 flex items-center gap-1 mt-1">
              ✗ Fallido
            </span>
          )}
        </div>
        <div className="glass-card rounded-xl p-3 flex flex-col items-center justify-center text-center">
          <span className="text-xs text-slate-400 uppercase font-mono">Tiempo Búsqueda</span>
          <span className="text-lg font-bold text-emerald-400 mt-1 font-mono">{executionTime} <span className="text-xs font-normal text-slate-400">ms</span></span>
        </div>
        
        <div className="glass-card rounded-xl p-3 flex flex-col items-center justify-center text-center sm:col-span-1">
          <span className="text-xs text-slate-400 uppercase font-mono">Camino Final</span>
          <span className="text-3xl font-extrabold text-amber-400 mt-1 font-mono">{success ? pathLength : 0}</span>
          <span className="text-[10px] text-slate-500">pasos</span>
        </div>
        <div className="glass-card rounded-xl p-3 flex flex-col items-center justify-center text-center sm:col-span-2">
          <span className="text-xs text-slate-400 uppercase font-mono">Nodos Explorados</span>
          <span className="text-3xl font-extrabold text-sky-400 mt-1 font-mono">{visitedCount}</span>
          <span className="text-[10px] text-slate-500 font-mono">nodos del espacio de estados</span>
        </div>
      </div>

      {/* Mensaje del servidor */}
      <div className="p-3 rounded-xl bg-slate-950/60 border border-slate-800 text-sm">
        <p className="text-slate-400 font-mono text-xs">Mensaje del Servidor:</p>
        <p className="text-indigo-200 mt-1 font-medium">{message || 'Listo.'}</p>
      </div>

      {/* Sección de Comparación BFS vs DFS */}
      {(bfsStats || dfsStats) && (
        <div className="mt-2 p-4 rounded-xl bg-slate-900/60 border border-slate-800/80">
          <h3 className="text-xs font-bold text-indigo-300 mb-2.5 uppercase tracking-wider font-mono">Comparativa de Rendimiento</h3>
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse text-xs">
              <thead>
                <tr className="border-b border-slate-800 text-slate-400 font-mono">
                  <th className="py-1 pb-2">Algoritmo</th>
                  <th className="py-1 pb-2 text-center">Camino</th>
                  <th className="py-1 pb-2 text-center">Visitados</th>
                  <th className="py-1 pb-2 text-right">Tiempo</th>
                </tr>
              </thead>
              <tbody>
                <tr className={`border-b border-slate-800/40 ${algorithm === 'bfs' ? 'text-indigo-300 font-semibold' : 'text-slate-350'}`}>
                  <td className="py-2 font-bold">BFS (Anchura)</td>
                  <td className="py-2 text-center font-mono">{bfsStats && bfsStats.success ? `${bfsStats.pathLength} p` : '-'}</td>
                  <td className="py-2 text-center font-mono">{bfsStats ? bfsStats.visitedCount : '-'}</td>
                  <td className="py-2 text-right font-mono text-emerald-400">{bfsStats ? `${bfsStats.executionTime} ms` : '-'}</td>
                </tr>
                <tr className={`${algorithm === 'dfs' ? 'text-indigo-300 font-semibold' : 'text-slate-355'}`}>
                  <td className="py-2 font-bold">DFS (Profundidad)</td>
                  <td className="py-2 text-center font-mono">{dfsStats && dfsStats.success ? `${dfsStats.pathLength} p` : '-'}</td>
                  <td className="py-2 text-center font-mono">{dfsStats ? dfsStats.visitedCount : '-'}</td>
                  <td className="py-2 text-right font-mono text-emerald-400">{dfsStats ? `${dfsStats.executionTime} ms` : '-'}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}

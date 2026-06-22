import React from 'react';

export default function StatsPanel({
  stats,
  isAnimating
}) {
  const {
    success,
    algorithm,
    pathLength,
    visitedCount,
    message,
    hasRun
  } = stats;

  if (!hasRun) {
    return (
      <div className="glass-panel rounded-2xl p-6 shadow-2xl flex flex-col justify-center h-full">
        <h2 className="text-xl font-bold text-indigo-400 mb-2">Panel de Estadísticas</h2>
        <p className="text-slate-400 text-sm">Ejecuta el resolvedor para ver las métricas del laberinto.</p>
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

      <div className="grid grid-cols-2 gap-3 mt-2">
        <div className="glass-card rounded-xl p-3 flex flex-col items-center">
          <span className="text-xs text-slate-400 uppercase font-mono">Algoritmo</span>
          <span className="text-lg font-bold text-white uppercase mt-1">{algorithm || '-'}</span>
        </div>
        <div className="glass-card rounded-xl p-3 flex flex-col items-center">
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
        <div className="glass-card rounded-xl p-3 flex flex-col items-center">
          <span className="text-xs text-slate-400 uppercase font-mono">Camino Final</span>
          <span className="text-3xl font-extrabold text-amber-400 mt-1 font-mono">{pathLength}</span>
          <span className="text-[10px] text-slate-500">pasos</span>
        </div>
        <div className="glass-card rounded-xl p-3 flex flex-col items-center">
          <span className="text-xs text-slate-400 uppercase font-mono">Nodos Visitados</span>
          <span className="text-3xl font-extrabold text-sky-400 mt-1 font-mono">{visitedCount}</span>
          <span className="text-[10px] text-slate-500 font-mono">explorados</span>
        </div>
      </div>

      <div className="mt-3 p-3.5 rounded-xl bg-slate-950/60 border border-slate-800 text-sm">
        <p className="text-slate-400 font-mono text-xs">Mensaje del Servidor:</p>
        <p className="text-indigo-200 mt-1 font-medium">{message || 'Listo.'}</p>
      </div>
    </div>
  );
}

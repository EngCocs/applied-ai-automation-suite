import React from 'react';

export default function ControlPanel({
  algorithm,
  setAlgorithm,
  predefinedMazes,
  loadPredefinedMaze,
  currentMazeId,
  paintTool,
  setPaintTool,
  onSolve,
  onClearAll,
  onClearPath,
  animationSpeed,
  setAnimationSpeed,
  isAnimating
}) {
  return (
    <div className="glass-panel rounded-2xl p-6 flex flex-col gap-6 shadow-2xl">
      <div>
        <h2 className="text-xl font-bold text-indigo-400 mb-2">Algoritmo</h2>
        <div className="grid grid-cols-2 gap-2">
          <button
            onClick={() => setAlgorithm('bfs')}
            disabled={isAnimating}
            className={`py-2.5 px-4 rounded-lg font-medium transition-all ${
              algorithm === 'bfs'
                ? 'bg-indigo-600 text-white shadow-lg shadow-indigo-500/20'
                : 'bg-slate-800/60 hover:bg-slate-800 text-slate-300'
            } disabled:opacity-50`}
          >
            BFS (Anchura)
          </button>
          <button
            onClick={() => setAlgorithm('dfs')}
            disabled={isAnimating}
            className={`py-2.5 px-4 rounded-lg font-medium transition-all ${
              algorithm === 'dfs'
                ? 'bg-indigo-600 text-white shadow-lg shadow-indigo-500/20'
                : 'bg-slate-800/60 hover:bg-slate-800 text-slate-300'
            } disabled:opacity-50`}
          >
            DFS (Profundidad)
          </button>
        </div>
      </div>

      <hr className="border-slate-800" />

      <div>
        <h2 className="text-xl font-bold text-indigo-400 mb-3">Laberintos Predefinidos</h2>
        <div className="flex flex-wrap gap-2">
          {Object.entries(predefinedMazes).map(([id, maze]) => (
            <button
              key={id}
              onClick={() => loadPredefinedMaze(parseInt(id))}
              disabled={isAnimating}
              className={`flex-1 min-w-[70px] py-2 px-3 rounded-lg text-xs font-semibold transition-all ${
                currentMazeId === parseInt(id)
                  ? 'bg-emerald-600 text-white shadow-lg shadow-emerald-500/20'
                  : 'bg-slate-800/60 hover:bg-slate-800 text-slate-300'
              } disabled:opacity-50`}
            >
              Maza {id}
            </button>
          ))}
        </div>
      </div>

      <hr className="border-slate-800" />

      <div>
        <h2 className="text-xl font-bold text-indigo-400 mb-2">Herramientas de Dibujo</h2>
        <div className="grid grid-cols-2 gap-2">
          <button
            onClick={() => setPaintTool('start')}
            disabled={isAnimating}
            className={`py-2 px-3 rounded-lg text-sm flex items-center justify-center gap-2 border transition-all ${
              paintTool === 'start'
                ? 'bg-emerald-500/10 border-emerald-500 text-emerald-400'
                : 'bg-slate-800/40 border-slate-700/50 hover:border-slate-600 text-slate-300'
            } disabled:opacity-50`}
          >
            <span className="w-2.5 h-2.5 rounded-full bg-emerald-500 inline-block animate-pulse"></span>
            Inicio (Start)
          </button>
          <button
            onClick={() => setPaintTool('end')}
            disabled={isAnimating}
            className={`py-2 px-3 rounded-lg text-sm flex items-center justify-center gap-2 border transition-all ${
              paintTool === 'end'
                ? 'bg-rose-500/10 border-rose-500 text-rose-400'
                : 'bg-slate-800/40 border-slate-700/50 hover:border-slate-600 text-slate-300'
            } disabled:opacity-50`}
          >
            <span className="w-2.5 h-2.5 rounded-full bg-rose-500 inline-block animate-pulse"></span>
            Destino (End)
          </button>
          <button
            onClick={() => setPaintTool('wall')}
            disabled={isAnimating}
            className={`py-2 px-3 rounded-lg text-sm flex items-center justify-center gap-2 border transition-all ${
              paintTool === 'wall'
                ? 'bg-slate-600/30 border-slate-500 text-slate-200'
                : 'bg-slate-800/40 border-slate-700/50 hover:border-slate-600 text-slate-300'
            } disabled:opacity-50`}
          >
            <span className="w-2.5 h-2.5 rounded bg-slate-500 inline-block"></span>
            Pintar Pared
          </button>
          <button
            onClick={() => setPaintTool('erase')}
            disabled={isAnimating}
            className={`py-2 px-3 rounded-lg text-sm flex items-center justify-center gap-2 border transition-all ${
              paintTool === 'erase'
                ? 'bg-sky-500/10 border-sky-400 text-sky-400'
                : 'bg-slate-800/40 border-slate-700/50 hover:border-slate-600 text-slate-300'
            } disabled:opacity-50`}
          >
            <span className="w-2.5 h-2.5 rounded border border-dashed border-sky-400 inline-block"></span>
            Borrar Casilla
          </button>
        </div>
      </div>

      <hr className="border-slate-800" />

      <div>
        <div className="flex justify-between items-center mb-1">
          <span className="text-sm font-semibold text-slate-300">Velocidad Animación</span>
          <span className="text-xs text-indigo-400 font-mono font-bold">{animationSpeed}ms</span>
        </div>
        <input
          type="range"
          min="5"
          max="200"
          step="5"
          value={animationSpeed}
          onChange={(e) => setAnimationSpeed(parseInt(e.target.value))}
          disabled={isAnimating}
          className="w-full h-1.5 bg-slate-850 rounded-lg appearance-none cursor-pointer accent-indigo-500"
        />
      </div>

      <div className="flex flex-col gap-2 mt-2">
        <button
          onClick={onSolve}
          disabled={isAnimating}
          className="w-full bg-gradient-to-r from-indigo-500 to-purple-600 hover:from-indigo-600 hover:to-purple-750 text-white font-bold py-3 px-4 rounded-xl shadow-xl shadow-indigo-500/20 active:scale-[0.98] transition-all disabled:opacity-50 disabled:pointer-events-none"
        >
          Resolver Laberinto
        </button>
        <div className="grid grid-cols-2 gap-2">
          <button
            onClick={onClearPath}
            disabled={isAnimating}
            className="bg-slate-800/80 hover:bg-slate-800 text-slate-300 py-2 px-3 rounded-lg text-sm font-semibold transition-all border border-slate-700/50 hover:border-slate-600 active:scale-[0.98]"
          >
            Limpiar Ruta
          </button>
          <button
            onClick={onClearAll}
            disabled={isAnimating}
            className="bg-slate-900/60 hover:bg-red-950/20 hover:text-red-400 py-2 px-3 rounded-lg text-sm font-semibold transition-all border border-slate-800 hover:border-red-900 active:scale-[0.98]"
          >
            Reiniciar Todo
          </button>
        </div>
      </div>
    </div>
  );
}

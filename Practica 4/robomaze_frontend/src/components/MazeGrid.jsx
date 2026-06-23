import React, { useState } from 'react';

export default function MazeGrid({
  grid,
  start,
  end,
  visitedCells,
  pathCells,
  onCellClick,
  isAnimating
}) {
  const [isMouseDown, setIsMouseDown] = useState(false);

  const handleCellInteraction = (row, col) => {
    if (isAnimating) return;
    onCellClick(row, col);
  };

  const handleMouseDown = (row, col) => {
    setIsMouseDown(true);
    handleCellInteraction(row, col);
  };

  const handleMouseEnter = (row, col) => {
    if (isMouseDown) {
      handleCellInteraction(row, col);
    }
  };

  const handleMouseUp = () => {
    setIsMouseDown(false);
  };

  const getCellClassName = (row, col, value) => {
    const isStart = start && start.row === row && start.col === col;
    const isEnd = end && end.row === row && end.col === col;
    const isPath = pathCells.some(cell => cell && cell[0] === row && cell[1] === col);
    const isVisited = visitedCells.some(cell => cell && cell[0] === row && cell[1] === col);

    let base = "aspect-square w-full rounded border flex items-center justify-center transition-all duration-200 select-none cursor-pointer ";

    if (isStart) {
      return base + "bg-emerald-500 border-emerald-400 text-slate-900 font-bold scale-[1.05] shadow-lg shadow-emerald-500/35";
    }
    if (isEnd) {
      return base + "bg-rose-500 border-rose-400 text-slate-900 font-bold scale-[1.05] shadow-lg shadow-rose-500/35";
    }
    if (isPath) {
      return base + "cell-path border-yellow-300 scale-[1.02] shadow-md shadow-yellow-500/20";
    }
    if (isVisited) {
      return base + "cell-visited border-sky-400";
    }
    if (value === 1) {
      return base + "bg-slate-800 border-slate-750 shadow-inner scale-[0.98]";
    }
    
    // Normal cell (walkable path)
    return base + "bg-slate-950/40 border-slate-800 hover:bg-slate-850/30 hover:border-slate-700/60";
  };

  if (!grid || grid.length === 0) {
    return (
      <div className="glass-panel rounded-2xl p-12 flex flex-col items-center justify-center h-full border border-dashed border-slate-800">
        <p className="text-slate-400">Ningún laberinto cargado. Elige uno predefinido o dibuja uno.</p>
      </div>
    );
  }

  const numRows = grid.length;
  const numCols = grid[0].length;

  return (
    <div 
      className="glass-panel rounded-2xl p-6 flex flex-col items-center justify-center shadow-2xl relative overflow-hidden"
      onMouseLeave={handleMouseUp}
    >
      <div className="absolute top-0 right-0 p-3 flex gap-4 text-xs font-mono text-slate-500 select-none">
        <div>Filas: {numRows}</div>
        <div>Columnas: {numCols}</div>
      </div>
      <div 
        className="grid gap-1 w-full max-w-[550px] aspect-square mt-4"
        style={{
          gridTemplateRows: `repeat(${numRows}, minmax(0, 1fr))`,
          gridTemplateColumns: `repeat(${numCols}, minmax(0, 1fr))`
        }}
        onMouseUp={handleMouseUp}
      >
        {grid.map((row, rIdx) =>
          row.map((cellValue, cIdx) => (
            <div
              key={`${rIdx}-${cIdx}`}
              onMouseDown={() => handleMouseDown(rIdx, cIdx)}
              onMouseEnter={() => handleMouseEnter(rIdx, cIdx)}
              className={getCellClassName(rIdx, cIdx, cellValue)}
            >
              {start && start.row === rIdx && start.col === cIdx && (
                <span className="text-[10px] sm:text-xs">S</span>
              )}
              {end && end.row === rIdx && end.col === cIdx && (
                <span className="text-[10px] sm:text-xs">E</span>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  );
}

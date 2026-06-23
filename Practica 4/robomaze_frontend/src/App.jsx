import React, { useState, useEffect } from 'react';
import ControlPanel from './components/ControlPanel';
import MazeGrid from './components/MazeGrid';
import StatsPanel from './components/StatsPanel';
import { fetchPredefinedMazes, solveMaze } from './services/api';
import './App.css';

const DEFAULT_ROWS = 10;
const DEFAULT_COLS = 10;

// Helper to create an empty grid
const createEmptyGrid = (rows, cols) => {
  return Array(rows).fill(null).map(() => Array(cols).fill(0));
};

export default function App() {
  // Grid and positions state
  const [grid, setGrid] = useState([]);
  const [start, setStart] = useState({ row: 0, col: 0 });
  const [end, setEnd] = useState({ row: 9, col: 9 });

  // Tooling state
  const [algorithm, setAlgorithm] = useState('bfs');
  const [paintTool, setPaintTool] = useState('wall'); // 'start', 'end', 'wall', 'erase'
  const [animationSpeed, setAnimationSpeed] = useState(30);

  // Predefined mazes data
  const [predefinedMazes, setPredefinedMazes] = useState({});
  const [currentMazeId, setCurrentMazeId] = useState(null);

  // Solved state and animations
  const [visitedCells, setVisitedCells] = useState([]);
  const [pathCells, setPathCells] = useState([]);
  const [isAnimating, setIsAnimating] = useState(false);
  
  const [bfsStats, setBfsStats] = useState(null);
  const [dfsStats, setDfsStats] = useState(null);
  
  const [stats, setStats] = useState({
    success: false,
    algorithm: '',
    pathLength: 0,
    visitedCount: 0,
    message: '',
    hasRun: false,
    executionTime: 0
  });

  // Load predefined mazes on component mount
  useEffect(() => {
    async function loadMazes() {
      try {
        const data = await fetchPredefinedMazes();
        setPredefinedMazes(data);
        // By default load the first one
        if (data && data["1"]) {
          loadMazeData(1, data["1"]);
        }
      } catch (err) {
        console.error("No se pudieron cargar los laberintos predefinidos:", err);
      }
    }
    
    // Initialize default grid first
    const initGrid = createEmptyGrid(DEFAULT_ROWS, DEFAULT_COLS);
    setGrid(initGrid);
    setStart({ row: 0, col: 0 });
    setEnd({ row: DEFAULT_ROWS - 1, col: DEFAULT_COLS - 1 });

    loadMazes();
  }, []);

  const loadMazeData = (id, maze) => {
    setGrid(JSON.parse(JSON.stringify(maze.grid)));
    setStart({ row: maze.start.row, col: maze.start.col });
    setEnd({ row: maze.end.row, col: maze.end.col });
    setCurrentMazeId(id);
    clearPathAndVisited();
  };

  const loadPredefinedMaze = (id) => {
    if (predefinedMazes[id]) {
      loadMazeData(id, predefinedMazes[id]);
    }
  };

  const clearPathAndVisited = () => {
    setVisitedCells([]);
    setPathCells([]);
    setStats({
      success: false,
      algorithm: '',
      pathLength: 0,
      visitedCount: 0,
      message: '',
      hasRun: false,
      executionTime: 0
    });
    setBfsStats(null);
    setDfsStats(null);
  };

  const onClearAll = () => {
    const initGrid = createEmptyGrid(DEFAULT_ROWS, DEFAULT_COLS);
    setGrid(initGrid);
    setStart({ row: 0, col: 0 });
    setEnd({ row: DEFAULT_ROWS - 1, col: DEFAULT_COLS - 1 });
    setCurrentMazeId(null);
    clearPathAndVisited();
  };

  // Handle cell click / drag paint
  const onCellClick = (row, col) => {
    // Si la celda clickeada ya es start o end y estamos pintando paredes, ignorar
    const isStart = start && start.row === row && start.col === col;
    const isEnd = end && end.row === row && end.col === col;

    if (paintTool === 'start') {
      if (isEnd) return; // start no puede pisar end
      setStart({ row, col });
      // Remover pared si había una
      const newGrid = [...grid];
      newGrid[row][col] = 0;
      setGrid(newGrid);
      setCurrentMazeId(null); // Modificado -> ya no es predefinido puro
      clearPathAndVisited();
    } else if (paintTool === 'end') {
      if (isStart) return; // end no puede pisar start
      setEnd({ row, col });
      // Remover pared si había una
      const newGrid = [...grid];
      newGrid[row][col] = 0;
      setGrid(newGrid);
      setCurrentMazeId(null); // Modificado -> ya no es predefinido puro
      clearPathAndVisited();
    } else if (paintTool === 'wall') {
      if (isStart || isEnd) return;
      if (grid[row][col] === 1) return; // ya es pared
      const newGrid = [...grid];
      newGrid[row][col] = 1;
      setGrid(newGrid);
      setCurrentMazeId(null);
      clearPathAndVisited();
    } else if (paintTool === 'erase') {
      if (isStart || isEnd) return;
      if (grid[row][col] === 0) return; // ya está vacío
      const newGrid = [...grid];
      newGrid[row][col] = 0;
      setGrid(newGrid);
      setCurrentMazeId(null);
      clearPathAndVisited();
    }
  };

  // Animation timeline coordination
  const animateResults = (visitedList = [], pathList = [], success, msg, execTime = 0, algoName = '') => {
    const visitedArr = Array.isArray(visitedList) ? visitedList : [];
    const pathArr = Array.isArray(pathList) ? pathList : [];

    setIsAnimating(true);
    setVisitedCells([]);
    setPathCells([]);

    let visitedIndex = 0;

    const animateVisited = () => {
      if (visitedIndex < visitedArr.length) {
        const nextCell = visitedArr[visitedIndex];
        if (nextCell) {
          setVisitedCells((prev) => [...prev, nextCell]);
        }
        visitedIndex++;
        setTimeout(animateVisited, animationSpeed);
      } else {
        // Start animating path cells
        let pathIndex = 0;
        const animatePath = () => {
          if (pathIndex < pathArr.length) {
            const nextCell = pathArr[pathIndex];
            if (nextCell) {
              setPathCells((prev) => [...prev, nextCell]);
            }
            pathIndex++;
            setTimeout(animatePath, animationSpeed * 1.5);
          } else {
            // Animation finished
            const runStats = {
              success,
              algorithm: algoName,
              pathLength: pathArr.length,
              visitedCount: visitedArr.length,
              message: msg,
              hasRun: true,
              executionTime: execTime
            };
            setStats(runStats);
            if (algoName === 'bfs') {
              setBfsStats(runStats);
            } else if (algoName === 'dfs') {
              setDfsStats(runStats);
            }
            setIsAnimating(false);
          }
        };
        animatePath();
      }
    };

    animateVisited();
  };

  const onSolve = async () => {
    // Note: Do NOT clear bfsStats/dfsStats here, only clear pathCells and visitedCells and current stats
    setVisitedCells([]);
    setPathCells([]);
    setStats({
      success: false,
      algorithm: '',
      pathLength: 0,
      visitedCount: 0,
      message: '',
      hasRun: false,
      executionTime: 0
    });

    try {
      let response;
      if (currentMazeId !== null) {
        // Enviar ID del predefinido si no se modificó
        response = await solveMaze({
          algorithm,
          maze_id: currentMazeId
        });
      } else {
        // Enviar laberinto customizado
        response = await solveMaze({
          algorithm,
          custom_maze: grid,
          start,
          end
        });
      }

      const { success, visited, path, message, execution_time } = response;
      animateResults(visited, path, success, message, execution_time, algorithm);
    } catch (err) {
      alert(`Error resolviendo el laberinto: ${err.message}`);
    }
  };

  return (
    <div className="w-full min-h-screen p-4 md:p-8 flex flex-col items-center">
      {/* Header */}
      <header className="mb-8 text-center select-none">
        <h1 className="text-4xl md:text-5xl font-extrabold text-transparent bg-clip-text bg-gradient-to-r from-indigo-400 via-purple-400 to-pink-400 tracking-tight drop-shadow-md">
          RoboMaze Solver
        </h1>
        <p className="text-slate-400 text-sm md:text-base mt-2 font-medium">
          Visualizador de algoritmos en capas (BFS & DFS) con Clean Architecture
        </p>
      </header>

      {/* Main layout */}
      <main className="w-full max-w-6xl grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
        {/* Left Control Panel */}
        <section className="lg:col-span-4 w-full">
          <ControlPanel
            algorithm={algorithm}
            setAlgorithm={setAlgorithm}
            predefinedMazes={predefinedMazes}
            loadPredefinedMaze={loadPredefinedMaze}
            currentMazeId={currentMazeId}
            paintTool={paintTool}
            setPaintTool={setPaintTool}
            onSolve={onSolve}
            onClearAll={onClearAll}
            onClearPath={clearPathAndVisited}
            animationSpeed={animationSpeed}
            setAnimationSpeed={setAnimationSpeed}
            isAnimating={isAnimating}
          />
        </section>

        {/* Center Grid and Bottom Stats */}
        <section className="lg:col-span-8 flex flex-col gap-6 w-full">
          <MazeGrid
            grid={grid}
            start={start}
            end={end}
            visitedCells={visitedCells}
            pathCells={pathCells}
            onCellClick={onCellClick}
            isAnimating={isAnimating}
          />

          <StatsPanel 
            stats={stats}
            isAnimating={isAnimating}
            bfsStats={bfsStats}
            dfsStats={dfsStats}
          />
        </section>
      </main>
      
      <footer className="mt-12 text-center text-xs text-slate-500 font-mono">
        RoboMaze Backend API | Puerto 5000 | Flask + CORS
      </footer>
    </div>
  );
}

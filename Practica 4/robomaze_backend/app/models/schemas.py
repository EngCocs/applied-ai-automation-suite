from dataclasses import dataclass
from typing import List, Optional

@dataclass
class Position:
    row: int
    col: int

@dataclass
class MazeRequest:
    algorithm: str  # 'bfs' o 'dfs'
    maze_id: Optional[int] = None
    custom_maze: Optional[List[List[int]]] = None
    start: Optional[Position] = None
    end: Optional[Position] = None

@dataclass
class SolveResponse:
    success: bool
    path: List[List[int]]  # Lista de coordenadas [[r, c], ...]
    visited: List[List[int]]  # Nodos explorados en orden
    algorithm: str
    message: str
    execution_time: float = 0.0


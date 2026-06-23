from typing import Optional, List, Dict, Any
from app.data.predefined import PREDEFINED_MAZES
from app.services.bfs_solver import BFSSolver
from app.services.dfs_solver import DFSSolver
from app.models.schemas import MazeRequest, SolveResponse

class MazeService:
    def __init__(self):
        self.bfs_solver = BFSSolver()
        self.dfs_solver = DFSSolver()

    def solve_maze(self, request_data: MazeRequest) -> SolveResponse:
        # 1. Obtener la cuadrícula, punto inicial y punto final
        if request_data.maze_id is not None:
            if request_data.maze_id not in PREDEFINED_MAZES:
                return SolveResponse(
                    success=False,
                    path=[],
                    visited=[],
                    algorithm=request_data.algorithm,
                    message=f"Laberinto con ID {request_data.maze_id} no encontrado."
                )
            maze_info = PREDEFINED_MAZES[request_data.maze_id]
            grid = maze_info["grid"]
            start_pos = (maze_info["start"]["row"], maze_info["start"]["col"])
            end_pos = (maze_info["end"]["row"], maze_info["end"]["col"])
        else:
            if not request_data.custom_maze or not request_data.start or not request_data.end:
                return SolveResponse(
                    success=False,
                    path=[],
                    visited=[],
                    algorithm=request_data.algorithm,
                    message="Se requiere 'custom_maze', 'start' y 'end' si no se provee un 'maze_id'."
                )
            grid = request_data.custom_maze
            start_pos = (request_data.start.row, request_data.start.col)
            end_pos = (request_data.end.row, request_data.end.col)

        import time
        start_time = time.perf_counter()

        # 2. Ejecutar el resolvedor seleccionado
        algo = request_data.algorithm.lower()
        if algo == 'bfs':
            success, path, visited = self.bfs_solver.solve(grid, start_pos, end_pos)
        elif algo == 'dfs':
            success, path, visited = self.dfs_solver.solve(grid, start_pos, end_pos)
        else:
            return SolveResponse(
                success=False,
                path=[],
                visited=[],
                algorithm=request_data.algorithm,
                message=f"Algoritmo '{request_data.algorithm}' no soportado. Use 'bfs' o 'dfs'."
            )

        end_time = time.perf_counter()
        exec_time = round((end_time - start_time) * 1000, 4)

        # Convertir tuplas a listas de coordenadas [[r, c], ...]
        path_list = [list(pos) for pos in path]
        visited_list = [list(pos) for pos in visited]

        return SolveResponse(
            success=success,
            path=path_list,
            visited=visited_list,
            algorithm=algo,
            message="Laberinto procesado exitosamente." if success else "No se encontró solución.",
            execution_time=exec_time
        )

    def get_predefined_mazes(self) -> Dict[int, Any]:
        return PREDEFINED_MAZES

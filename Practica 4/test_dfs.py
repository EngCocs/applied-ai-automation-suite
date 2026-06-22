import sys
import os

# Agregar la ruta del módulo dfs_solver directamente para evitar importar el paquete 'app'
sys.path.append(os.path.join(os.path.dirname(__file__), 'robomaze_backend', 'app', 'services'))

from dfs_solver import DFSSolver

def run_test():
    solver = DFSSolver()
    
    # 5x5 grid with obstacles (1) and paths (0)
    grid = [
        [0, 1, 0, 0, 0],
        [0, 1, 0, 1, 0],
        [0, 0, 0, 1, 0],
        [0, 1, 1, 1, 0],
        [0, 0, 0, 0, 0]
    ]
    
    start = (0, 0)
    end = (4, 4)
    
    success, path, visited = solver.solve(grid, start, end)
    print("--- PRUEBA DFS LOCAL ---")
    print(f"¿Éxito?: {success}")
    print(f"Camino resultante: {path}")
    print(f"Orden de nodos visitados (explorados): {visited}")

if __name__ == "__main__":
    run_test()

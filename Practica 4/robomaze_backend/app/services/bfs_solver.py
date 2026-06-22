from collections import deque
from typing import List, Tuple

class BFSSolver:
    def __init__(self):
        pass

    def solve(self, grid: List[List[int]], start: Tuple[int, int], end: Tuple[int, int]) -> Tuple[bool, List[Tuple[int, int]], List[Tuple[int, int]]]:
        """
        Realiza la búsqueda en anchura (BFS) en una cuadrícula.
        Retorna: (success, path, visited)
        """
        if not grid or not grid[0]:
            return False, [], []
        
        rows = len(grid)
        cols = len(grid[0])
        
        # Validar límites
        if not (0 <= start[0] < rows and 0 <= start[1] < cols):
            return False, [], []
        if not (0 <= end[0] < rows and 0 <= end[1] < cols):
            return False, [], []
            
        # Si inicio o fin son obstáculos
        if grid[start[0]][start[1]] == 1 or grid[end[0]][end[1]] == 1:
            return False, [], []
            
        # Si inicio y fin coinciden
        if start == end:
            return True, [start], [start]

        queue = deque([start])
        visited_set = {start}
        visited = []
        came_from = {}
        
        # Direcciones: Arriba, Abajo, Izquierda, Derecha
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        
        success = False
        
        while queue:
            current = queue.popleft()
            visited.append(current)
            
            if current == end:
                success = True
                break
                
            for dr, dc in directions:
                nr, nc = current[0] + dr, current[1] + dc
                
                # Verificar límites de la matriz
                if 0 <= nr < rows and 0 <= nc < cols:
                    # Verificar camino libre
                    if grid[nr][nc] == 0:
                        neighbor = (nr, nc)
                        if neighbor not in visited_set:
                            visited_set.add(neighbor)
                            came_from[neighbor] = current
                            queue.append(neighbor)
                            
        path = []
        if success:
            curr = end
            while curr != start:
                path.append(curr)
                curr = came_from[curr]
            path.append(start)
            path.reverse()
            
        return success, path, visited


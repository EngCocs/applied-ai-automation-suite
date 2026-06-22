const API_BASE_URL = "http://localhost:5000/api";

export async function fetchPredefinedMazes() {
  try {
    const response = await fetch(`${API_BASE_URL}/mazes`);
    if (!response.ok) {
      throw new Error(`Error en la petición: ${response.statusText}`);
    }
    return await response.json();
  } catch (error) {
    console.error("fetchPredefinedMazes error:", error);
    throw error;
  }
}

export async function solveMaze({ algorithm, maze_id = null, custom_maze = null, start = null, end = null }) {
  try {
    const body = {
      algorithm,
      maze_id,
      custom_maze,
      start,
      end
    };

    const response = await fetch(`${API_BASE_URL}/solve`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify(body)
    });

    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || `Error en la resolución: ${response.statusText}`);
    }
    return data;
  } catch (error) {
    console.error("solveMaze error:", error);
    throw error;
  }
}

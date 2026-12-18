## Algorithms Used

### 1. Breadth-First Search (BFS)
BFS is used for pathfinding in the robot simulation.

- Explores neighbouring cells level by level.
- Finds the shortest path in an unweighted grid.
- Avoids obstacles while calculating the route.
- Uses a queue to manage the cells that need to be explored.

### 2. Frontier-Based Exploration
Frontier-based exploration helps the robot discover unknown areas.

- Detects frontier cells between explored and unexplored areas.
- Selects a reachable frontier as the next target.
- Guides the robot toward unexplored regions.
- Updates the map as the robot scans its surroundings.
- Repeats until no reachable frontiers remain.

### 3. How Both Algorithms Work Together
1. The robot scans its surroundings.
2. Frontier detection identifies unexplored boundaries.
3. A frontier is selected as the next target.
4. BFS calculates the shortest path to that target.
5. The robot follows the path and explores the area.
6. The map is updated, and the process repeats.

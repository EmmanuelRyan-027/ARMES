"""A* pathfinding for the ARMES world.

Conventions (same as the rest of the project):
  * a cell position is an (x, y) tuple, like w.target_charging_coordinates
  * the grid is indexed grid[y][x]
"""
from queue import PriorityQueue

import world as w
import robot as r

BLOCKED = ("#", "!")                               # cells the robot can never enter
DIRECTIONS = ((0, -1), (0, 1), (-1, 0), (1, 0))    # north, south, west, east


def h(p1, p2):
    """Heuristic: Manhattan distance between two (x, y) cells."""
    return abs(p1[0] - p2[0]) + abs(p1[1] - p2[1])


def get_neighbors(pos, grid):
    """Return the walkable cells directly north/south/west/east of pos."""
    x, y = pos
    neighbors = []
    for dx, dy in DIRECTIONS:
        nx, ny = x + dx, y + dy
        inside = 0 <= ny < len(grid) and 0 <= nx < len(grid[0])
        if inside and grid[ny][nx] not in BLOCKED:
            neighbors.append((nx, ny))
    return neighbors


def reconstruct_path(came_from, current):
    """Follow came_from backwards from the end to the start, then reverse."""
    path = [current]
    while current in came_from:
        current = came_from[current]
        path.append(current)
    path.reverse()
    return path


def algorithm(grid, start, end):
    """Return the list of (x, y) cells from start to end, or [] if there is no route."""
    count = 0                                  # tie-breaker: equal f-scores pop in FIFO order
    open_set = PriorityQueue()
    open_set.put((h(start, end), count, start))
    came_from = {}                             # cell -> the cell we reached it from
    g_score = {start: 0}                       # cell -> cheapest known cost from start
    closed_set = set()                         # cells whose best path is finalised

    while not open_set.empty():
        current = open_set.get()[2]

        if current in closed_set:              # stale duplicate entry, already finalised
            continue
        if current == end:
            return reconstruct_path(came_from, current)
        closed_set.add(current)

        for neighbor in get_neighbors(current, grid):
            temp_g_score = g_score[current] + 1
            if temp_g_score < g_score.get(neighbor, float("inf")):
                came_from[neighbor] = current
                g_score[neighbor] = temp_g_score
                f_score = temp_g_score + h(neighbor, end)
                count += 1
                open_set.put((f_score, count, neighbor))

    return []                                  # open set ran dry: end is unreachable


def find_path(robot,target="X6"):
    """Path from the spawn point S to `target` in whichever world is active right now."""
    coords = w.target_charging_coordinates
    # for label in ("S", target):
    #     if label not in coords:
    #         raise ValueError(f"'{label}' does not exist in the current world")
    return algorithm(w.my_world, robot.get_position(), coords[target])


if __name__ == "__main__":
    a = r.Robot("coo")
    print(find_path(a,"X3"))
import heapq
import math


def neighbors(cell, grid):
    r, c = cell
    moves = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]
    for dr, dc in moves:
        nr, nc = r + dr, c + dc
        if nr < 0 or nc < 0 or nr >= grid.shape[0] or nc >= grid.shape[1]:
            continue
        if grid[nr, nc] != 0:
            continue
        yield (nr, nc), math.hypot(dr, dc)


def heuristic(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def plan_path(grid, start, goal):
    if grid[start] != 0 or grid[goal] != 0:
        return []

    frontier = []
    heapq.heappush(frontier, (0.0, start))
    came_from = {start: None}
    cost_so_far = {start: 0.0}

    while frontier:
        _, current = heapq.heappop(frontier)
        if current == goal:
            break

        for nxt, step_cost in neighbors(current, grid):
            new_cost = cost_so_far[current] + step_cost
            if nxt not in cost_so_far or new_cost < cost_so_far[nxt]:
                cost_so_far[nxt] = new_cost
                priority = new_cost + heuristic(nxt, goal)
                heapq.heappush(frontier, (priority, nxt))
                came_from[nxt] = current

    if goal not in came_from:
        return []

    path = []
    cur = goal
    while cur is not None:
        path.append(cur)
        cur = came_from[cur]
    path.reverse()
    return path


from collections import deque
import argparse
from typing import List, Tuple, Optional
Coord = Tuple[int, int]
Maze = List[List[int]]  
def bfs(maze: Maze, start: Coord, goal: Coord) -> Optional[List[Coord]]:
    rows, cols = len(maze), len(maze[0])
    sr, sc = start
    gr, gc = goal
    if not _is_valid_cell(maze, sr, sc) or not _is_valid_cell(maze, gr, gc):
        return None
    visited = [[False]*cols for _ in range(rows)]
    parent = {}
    q = deque([(sr, sc)])
    visited[sr][sc] = True
    while q:
        r, c = q.popleft()
        if (r, c) == (gr, gc):
            return _reconstruct_path(parent, start, goal)
        for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):
            nr, nc = r+dr, c+dc
            if 0 <= nr < rows and 0 <= nc < cols and not visited[nr][nc] and maze[nr][nc] == 0:
                visited[nr][nc] = True
                parent[(nr, nc)] = (r, c)
                q.append((nr, nc))
    return None
def dfs(maze: Maze, start: Coord, goal: Coord) -> Optional[List[Coord]]:
    rows, cols = len(maze), len(maze[0])
    sr, sc = start
    gr, gc = goal
    if not _is_valid_cell(maze, sr, sc) or not _is_valid_cell(maze, gr, gc):
        return None
    visited = [[False]*cols for _ in range(rows)]
    parent = {}
    stack = [(sr, sc)]
    visited[sr][sc] = True
    while stack:
        r, c = stack.pop()
        if (r, c) == (gr, gc):
            return _reconstruct_path(parent, start, goal)
        # push neighbors in an order; using fixed order ensures reproducibility
        for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):
            nr, nc = r+dr, c+dc
            if 0 <= nr < rows and 0 <= nc < cols and not visited[nr][nc] and maze[nr][nc] == 0:
                visited[nr][nc] = True
                parent[(nr, nc)] = (r, c)
                stack.append((nr, nc))
    return None
def _reconstruct_path(parent: dict, start: Coord, goal: Coord) -> List[Coord]:
    path = []
    cur = goal
    while cur != start:
        path.append(cur)
        cur = parent[cur]
    path.append(start)
    path.reverse()
    return path
def _is_valid_cell(maze: Maze, r: int, c: int) -> bool:
    rows, cols = len(maze), len(maze[0])
    return 0 <= r < rows and 0 <= c < cols and maze[r][c] == 0
def parse_maze_from_file(path: str) -> Tuple[Maze, Optional[Coord], Optional[Coord]]:
    maze = []
    start = None
    goal = None
    with open(path, 'r', encoding='utf-8') as f:
        lines = [ln.rstrip('\n') for ln in f if ln.strip() != '']
    for r, line in enumerate(lines):
        tokens = line.strip().split()
        row = []
        if len(tokens) > 1:
            for c, tok in enumerate(tokens):
                tok = tok.strip().strip(',;')
                cell, s, g = _char_to_cell(tok)
                row.append(cell)
                if s is not None: start = (r, c)
                if g is not None: goal = (r, c)
        else:
            chars = [ch for ch in line if ch != ' ']
            for c, ch in enumerate(chars):
                cell, s, g = _char_to_cell(ch)
                row.append(cell)
                if s is not None: start = (r, c)
                if g is not None: goal = (r, c)
        maze.append(row)
    maxlen = max(len(r) for r in maze)
    for r in maze:
        if len(r) < maxlen:
            r.extend([1] * (maxlen - len(r)))  
    return maze, start, goal
def _char_to_cell(ch: str) -> Tuple[int, Optional[bool], Optional[bool]]:
    chs = ch.upper()
    if chs in ('0', '.', 'O'):   
        return 0, None, None
    if chs in ('1', '#', 'X'):   
        return 1, None, None
    if chs == 'S':
        return 0, True, None
    if chs == 'G':
        return 0, None, True
    if chs.isdigit():
        return (0 if chs == '0' else 1), None, None
    return 1, None, None
def pretty_print_maze(maze: Maze, path: Optional[List[Coord]] = None, start: Optional[Coord]=None, goal: Optional[Coord]=None):
    rows, cols = len(maze), len(maze[0])
    char_grid = [[' ']*cols for _ in range(rows)]
    for r in range(rows):
        for c in range(cols):
            char_grid[r][c] = '#' if maze[r][c] == 1 else ' '
    if path:
        for (r,c) in path:
            if (r,c) != start and (r,c) != goal:
                char_grid[r][c] = '.'
    if start:
        sr, sc = start
        char_grid[sr][sc] = 'S'
    if goal:
        gr, gc = goal
        char_grid[gr][gc] = 'G'
    print("\n".join("".join(row) for row in char_grid))
SAMPLE_MAZE = [
    [0,1,0,0,0,0],
    [0,1,0,1,1,0],
    [0,0,0,1,0,0],
    [0,1,1,1,0,1],
    [0,0,0,0,0,0],
]
SAMPLE_START = (0,0)
SAMPLE_GOAL  = (4,5)
def main():
    parser = argparse.ArgumentParser(description="Maze solver using BFS and DFS")
    parser.add_argument("--maze-file", "-m", type=str, help="Path to maze text file")
    parser.add_argument("--algorithm", "-a", type=str, choices=("bfs","dfs"), default="bfs", help="Which algorithm to run")
    parser.add_argument("--start", "-s", type=str, help="Start coordinate as 'row,col' (0-indexed). If omitted, tries to read from file or uses sample.")
    parser.add_argument("--goal", "-g", type=str, help="Goal coordinate as 'row,col' (0-indexed). If omitted, tries to read from file or uses sample.")
    args = parser.parse_args()
    if args.maze_file:
        maze, file_start, file_goal = parse_maze_from_file(args.maze_file)
        start = _parse_coord_arg(args.start) or file_start
        goal = _parse_coord_arg(args.goal) or file_goal
        if start is None or goal is None:
            print("Start or goal not provided in file or args. Provide --start and --goal or include S/G in file.")
            return
    else:
        maze = SAMPLE_MAZE
        start = SAMPLE_START
        goal = SAMPLE_GOAL
    print(f"Algorithm: {args.algorithm.upper()}")
    print("Maze size:", len(maze), "x", len(maze[0]))
    print("Start:", start, " Goal:", goal)
    print("\nMaze (S=start, G=goal, #=wall):")
    pretty_print_maze(maze, start=start, goal=goal)
    if args.algorithm == "bfs":
        path = bfs(maze, start, goal)
    else:
        path = dfs(maze, start, goal)
    if path:
        print("\nPath found! Length (including start):", len(path))
        print(path)
        print("\nMaze with path ('.'):")
        pretty_print_maze(maze, path=path, start=start, goal=goal)
    else:
        print("\nNo path found from start to goal.")
def _parse_coord_arg(s: Optional[str]) -> Optional[Coord]:
    if not s:
        return None
    try:
        parts = s.split(',')
        if len(parts) != 2:
            return None
        return (int(parts[0].strip()), int(parts[1].strip()))
    except Exception:
        return None
if __name__ == "__main__":
    main()

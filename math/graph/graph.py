from __future__ import annotations

import sys
from collections import deque
from itertools import combinations

N = 5


def read_matrix(stream=sys.stdin) -> list[list[int]]:
    lines = [line.strip() for line in stream.read().splitlines() if line.strip()]
    if len(lines) != N:
        raise ValueError(f"Expected {N} rows, got {len(lines)}.")

    matrix: list[list[int]] = []
    for r, line in enumerate(lines, start=1):
        parts = line.split()
        if len(parts) != N:
            raise ValueError(f"Row {r} must have {N} items, got {len(parts)}.")

        row: list[int] = []
        for c, tok in enumerate(parts, start=1):
            try:
                val = int(tok)
            except ValueError as err:
                raise ValueError(f"Invalid integer '{tok}' at ({r}, {c}).") from err
            if val not in (0, 1):
                raise ValueError(f"Expected 0 or 1 at ({r}, {c}), got {val}.")
            row.append(val)
        matrix.append(row)

    for i in range(N):
        if matrix[i][i] != 0:
            raise ValueError(f"Self-loop at vertex {i + 1}.")
        for j in range(i + 1, N):
            if matrix[i][j] != matrix[j][i]:
                raise ValueError(f"Matrix is not symmetric at ({i + 1}, {j + 1}).")

    return matrix


def bfs_visited(adj: list[list[int]], start: int = 0) -> set[int]:
    visited = {start}
    queue = deque([start])
    while queue:
        u = queue.popleft()
        for v in adj[u]:
            if v not in visited:
                visited.add(v)
                queue.append(v)
    return visited


def chromatic_number(adj: list[list[int]]) -> tuple[int, list[int]]:
    def backtrack(vertex: int, k: int, colors: list[int]) -> bool:
        if vertex == N:
            return True
        used = {colors[nb] for nb in adj[vertex] if nb < vertex and colors[nb] != -1}
        for color in range(k):
            if color not in used:
                colors[vertex] = color
                if backtrack(vertex + 1, k, colors):
                    return True
                colors[vertex] = -1
        return False

    for k in range(1, N + 1):
        colors = [-1] * N
        if backtrack(0, k, colors):
            return k, colors

    raise RuntimeError("Unreachable for a finite graph.")


def spanning_trees(edges: list[tuple[int, int]]) -> list[tuple[tuple[int, int], ...]]:
    if len(edges) < N - 1:
        return []

    trees: list[tuple[tuple[int, int], ...]] = []
    for combo in combinations(edges, N - 1):
        sub_adj: list[list[int]] = [[] for _ in range(N)]
        for u, v in combo:
            sub_adj[u].append(v)
            sub_adj[v].append(u)
        if len(bfs_visited(sub_adj, 0)) == N:
            trees.append(combo)
    return trees


import textwrap


def render_report(
    *,
    degs: list[int],
    edge_count: int,
    connected: bool,
    chi: int,
    assignment: list[int],
    trees: list[tuple[tuple[int, int], ...]],
    max_val_width: int = 44,
    out=sys.stdout,
) -> None:
    rows = [
        ("Vertices / Edges", f"{N} vertices / {edge_count} edges"),
        ("Connected", "Yes" if connected else "No"),
        ("Degrees", ", ".join(f"v{i}:{d}" for i, d in enumerate(degs))),
        ("Chromatic Number (χ)", str(chi)),
        ("Sample Coloring", ", ".join(f"v{i}->c{c}" for i, c in enumerate(assignment))),
        ("Optimal Spanning Trees", str(len(trees))),
    ]

    key_w = max(len(k) for k, _ in rows)
    val_w = min(max_val_width, max(len(v) for _, v in rows))
    inner_w = key_w + val_w + 3  # " │ " بین دو ستون

    def hline(
        left: str,
        mid: str,
        right: str,
        fill_k: int = key_w + 2,
        fill_v: int = val_w + 2,
    ) -> str:
        if mid:
            return f"{left}{'─' * fill_k}{mid}{'─' * fill_v}{right}"
        return f"{left}{'─' * (inner_w + 4)}{right}"

    def row_line(k: str, v: str) -> str:
        return f"│ {k:<{key_w}} │ {v:<{val_w}} │"

    title = "GRAPH ANALYSIS REPORT"
    out.write(hline("┌", "", "┐") + "\n")
    out.write(f"│ {title:^{inner_w + 2}} │\n")
    out.write(hline("├", "┬", "┤") + "\n")

    for k, v in rows:
        wrapped = textwrap.wrap(v, width=val_w) or [""]
        out.write(row_line(k, wrapped[0]) + "\n")
        for extra in wrapped[1:]:
            out.write(row_line("", extra) + "\n")

    out.write(hline("├", "┴", "┤") + "\n")

    body_w = inner_w + 2
    if trees:
        header = f"Spanning Trees ({N - 1} edges each):"
        out.write(f"│ {header:<{body_w}} │\n")
        for idx, tree in enumerate(trees, start=1):
            edges_fmt = " ".join(f"({u},{v})" for u, v in tree)
            prefix = f"#{idx:<2}: "
            chunks = textwrap.wrap(edges_fmt, width=max(10, body_w - len(prefix))) or [
                ""
            ]
            out.write(f"│ {prefix + chunks[0]:<{body_w}} │\n")
            pad = " " * len(prefix)
            for chunk in chunks[1:]:
                out.write(f"│ {pad + chunk:<{body_w}} │\n")
    else:
        msg = "Spanning Trees: None (graph is disconnected)"
        out.write(f"│ {msg:<{body_w}} │\n")

    out.write(hline("└", "", "┘") + "\n")


def render_report(
    *,
    degs: list[int],
    edge_count: int,
    connected: bool,
    chi: int,
    assignment: list[int],
    trees: list[tuple[tuple[int, int], ...]],
    out=sys.stdout,
) -> None:
    deg_str = ", ".join(f"v{i}:{d}" for i, d in enumerate(degs))
    color_str = ", ".join(f"v{i}->c{c}" for i, c in enumerate(assignment))
    conn_label = "Connected (Yes)" if connected else "Disconnected (No)"

    lines = [
        f"{N} vertices / {edge_count} edges",
        f"{conn_label}",
        f"Degrees: {deg_str}",
        f"Chromatic Number: {chi}",
        f"Sample Coloring: {color_str}",
        f"Optimal Spanning Trees: {len(trees)}",
    ]

    if trees:
        lines.append("Spanning Trees (n - 1 = 4 edges)")
        for idx, tree in enumerate(trees, start=1):
            edges_fmt = " ".join(f"({u},{v})" for u, v in tree)
            lines.append(f"#{idx:<2} : {edges_fmt}")
    out.write("\n".join(lines) + "\n")


def main() -> int:
    try:
        matrix = read_matrix()
    except ValueError as err:
        sys.stderr.write(f"Input error: {err}\n")
        return 1

    adj = [[j for j, val in enumerate(row) if val == 1] for row in matrix]
    degs = [len(neighbors) for neighbors in adj]
    edge_count = sum(degs) // 2
    edges = [(i, j) for i in range(N) for j in range(i + 1, N) if matrix[i][j] == 1]

    connected = len(bfs_visited(adj, 0)) == N
    chi, assignment = chromatic_number(adj)
    trees = spanning_trees(edges) if connected else []

    render_report(
        degs=degs,
        edge_count=edge_count,
        connected=connected,
        chi=chi,
        assignment=assignment,
        trees=trees,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

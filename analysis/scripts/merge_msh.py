#!/usr/bin/env python3
"""Merge two Gmsh v4.1 ASCII T10 meshes into one compact MSH (entity tags 1,2)."""
import sys
from pathlib import Path

def read_t10(path):
    toks = Path(path).read_text().split()
    def idx(name):
        return toks.index(name)
    i = idx('$Nodes')
    nb = int(toks[i+1]); nn = int(toks[i+2]); k = i+5
    nodes = {}
    for _ in range(nb):
        edim = int(toks[k]); etag = int(toks[k+1]); param = int(toks[k+2]); nin = int(toks[k+3]); k += 4
        tags = [int(x) for x in toks[k:k+nin]]; k += nin
        for t in tags:
            x, y, z = map(float, toks[k:k+3]); k += 3
            if param: k += edim
            nodes[t] = (x, y, z)
    e = idx('$Elements')
    nb = int(toks[e+1]); k = e+5
    t10 = []
    by = {}
    for _ in range(nb):
        edim = int(toks[k]); etag = int(toks[k+1]); etype = int(toks[k+2]); nin = int(toks[k+3]); k += 4
        np = {1:2,2:3,3:4,4:4,5:8,8:3,9:6,11:10,15:1}.get(etype, 0)
        for _ in range(nin):
            et = int(toks[k]); k += 1
            conn = [int(x) for x in toks[k:k+np]]; k += np
            if etype == 11:
                t10.append((etag, conn))
    return nodes, t10

def main():
    out = Path(sys.argv[1])
    inputs = sys.argv[2:]
    all_nodes = {}
    all_elems = []  # (tag, [node coords])
    tag = 1
    for p in inputs:
        nodes, t10 = read_t10(p)
        remap = {}
        next_id = len(all_nodes) + 1
        # find used local ids in order
        used = []
        seen = set()
        for _, conn in t10:
            for nid in conn:
                if nid not in seen:
                    seen.add(nid); used.append(nid)
        for nid in used:
            remap[nid] = next_id
            all_nodes[next_id] = nodes[nid]
            next_id += 1
        for etag, conn in t10:
            all_elems.append((tag, [remap[n] for n in conn]))
        tag += 1
    n = len(all_nodes)
    lines = []
    lines.append('$MeshFormat')
    lines.append('4.1 0 8')
    lines.append('$EndMeshFormat')
    # nodes: one block
    lines.append('$Nodes')
    lines.append(f'1 {n} 1 {n}')
    lines.append(f'3 1 0 {n}')
    lines.append(' '.join(str(i) for i in range(1, n+1)))
    for i in range(1, n+1):
        x, y, z = all_nodes[i]
        lines.append(f'{x:.12g} {y:.12g} {z:.12g}')
    lines.append('$EndNodes')
    # elements grouped by tag
    lines.append('$Elements')
    lines.append(f'{len(set(t for t,_ in all_elems))} {len(all_elems)} 1 {len(all_elems)}')
    eid = 1
    for t in sorted(set(t for t, _ in all_elems)):
        group = [c for tg, c in all_elems if tg == t]
        lines.append(f'3 {t} 11 {len(group)}')
        for conn in group:
            lines.append(str(eid) + ' ' + ' '.join(str(c) for c in conn))
            eid += 1
    lines.append('$EndElements')
    out.write_text('\n'.join(lines) + '\n')
    print('wrote', out, 'nodes', n, 't10', len(all_elems))

if __name__ == '__main__':
    main()

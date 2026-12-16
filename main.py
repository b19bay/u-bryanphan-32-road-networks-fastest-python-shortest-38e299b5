# Packed-edge multi-source Dijkstra with Dial buckets for small weights.
# Reads /input/<id>.in, writes /output/<id>.out (env dirs override).
import os
from heapq import heappop, heappush


def solve(data):
    a = list(map(int, data.split()))
    i = 1
    out = []
    for _ in range(a[0]):
        n = a[i]
        m = a[i + 1]
        s = a[i + 2]
        i += 3
        hubs = a[i:i + s]
        i += s
        adj = [[] for _ in range(n)]
        end = i + 3 * m
        maxw = max(a[i + 2:end:3], default=0)
        for u, v, w in zip(a[i:end:3], a[i + 1:end:3], a[i + 2:end:3]):
            adj[u].append((v << 20) | w)
        i = end
        inf = 1 << 62
        dist = [inf] * n
        if maxw <= 128 and n * maxw <= 400000:
            # Dial ring: queued distances lie within [d, d + maxw].
            buckets = [[] for _ in range(maxw + 1)]
            for h in hubs:
                dist[h] = 0
                buckets[0].append(h)
            d = 0
            bi = 0
            left = s
            ring = maxw + 1
            while left:
                b = buckets[bi]
                if b:
                    while b:
                        u = b.pop()
                        left -= 1
                        if dist[u] != d:
                            continue
                        for e in adj[u]:
                            nd = d + (e & 1048575)
                            v = e >> 20
                            if nd < dist[v]:
                                dist[v] = nd
                                buckets[nd % ring].append(v)
                                left += 1
                d += 1
                bi += 1
                if bi == ring:
                    bi = 0
        else:
            heap = []
            for h in hubs:
                dist[h] = 0
                heap.append(h)
            pop = heappop
            push = heappush
            while heap:
                top = pop(heap)
                d = top >> 13
                u = top & 8191
                if d != dist[u]:
                    continue
                for e in adj[u]:
                    nd = d + (e & 1048575)
                    v = e >> 20
                    if nd < dist[v]:
                        dist[v] = nd
                        push(heap, (nd << 13) | v)
        cnt = n - dist.count(inf)
        out.append(f"{cnt} {sum(dist) - inf * (n - cnt)}")
    return "\n".join(out) + "\n"


def main():
    ind = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    outd = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(ind)[0]
    with open(os.path.join(ind, name), "rb") as f:
        data = f.read()
    with open(os.path.join(outd, name.rsplit(".", 1)[0] + ".out"), "w") as f:
        f.write(solve(data))


if __name__ == "__main__":
    main()

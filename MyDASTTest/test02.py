a=112
from collections import deque

def spfa(graph,source):
    n=len(graph)
    dist=[float('inf')]*n
    dist[source]=0
    in_queue=[False]*n
    queue=deque([source])
    in_queue[source]=True

    while queue:
        u=queue.popleft()
        in_queue[u]=False
        for v,w in graph[u]:
            if dist[u]+w<dist[v]:
                dist[v]=dist[u]+w
                if not in_queue[v]:
                    queue.append(v)
                    in_queue[v]=True

    return dist
graph=[[1,2],[2,3],[3,4],[4,1],[1,3]]
source=0
distances=spfa(graph,source)
print(distances)


# COMPUTER NETWORK FAULT DETECTION AND RECOVERY
# Using Dictionary, List and BFS

from collections import deque

# STEP 1: Create network using dictionary and lists

graph = {
    "Server": ["Router_A", "Router_B"],
    "Router_A": ["Server", "PC_1", "PC_2", "Router_C"],
    "Router_B": ["Server", "PC_3", "Router_C"],
    "Router_C": ["Router_A", "Router_B", "PC_4", "PC_5"],
    "PC_1": ["Router_A"],
    "PC_2": ["Router_A"],
    "PC_3": ["Router_B"],
    "PC_4": ["Router_C"],
    "PC_5": ["Router_C"]
}

# STEP 2: Initially all devices are UP

status = {}

for device in graph:
    status[device] = "UP"

# Store failed connections
failed_links = []


# STEP 3: BFS function

def bfs(start):

    visited = []
    queue = deque()

    if status[start] == "DOWN":
        return visited

    queue.append(start)
    visited.append(start)

    while queue:

        current = queue.popleft()

        for neighbour in graph[current]:

            link = [current, neighbour]

            reverse_link = [neighbour, current]

            if link in failed_links or reverse_link in failed_links:
                continue

            if status[neighbour] == "UP" and neighbour not in visited:

                visited.append(neighbour)
                queue.append(neighbour)

    return visited


# STEP 4: Find cut-off devices

def find_cut_off():

    reachable = bfs("Server")

    cut_off = []

    for device in graph:

        if status[device] == "UP" and device not in reachable:
            cut_off.append(device)

    return cut_off


# STEP 5: Apply network failures

# Router_A to Router_C link fails
failed_links.append(["Router_A", "Router_C"])

# Router_B goes DOWN
status["Router_B"] = "DOWN"


# STEP 6: Display reachable and cut-off devices

reachable = bfs("Server")
cut_off = find_cut_off()

print("\nReachable Devices:", reachable)

print("\nCut-off Devices:", cut_off)


# STEP 7: Test backup connections

backup_links = [
    ["Router_A", "PC_5", 25],
    ["Server", "Router_C", 30]
]

best_backup = None
max_restored = -1
min_cost = float("inf")

for link in backup_links:

    device1 = link[0]
    device2 = link[1]
    cost = link[2]

    # Temporarily add backup connection
    graph[device1].append(device2)
    graph[device2].append(device1)

    new_reachable = bfs("Server")

    restored = 0

    for device in cut_off:
        if device in new_reachable:
            restored += 1

    print("\nTesting:", device1, "-", device2)
    print("Devices restored:", restored)
    print("Cost:", cost)

    # Select maximum restored, then minimum cost
    if restored > max_restored or (
        restored == max_restored and cost < min_cost
    ):

        max_restored = restored
        min_cost = cost
        best_backup = link

    # Remove temporary backup connection
    graph[device1].remove(device2)
    graph[device2].remove(device1)


# STEP 8: Display best backup

print("\nBest Backup:", best_backup[:2])
print("Maximum Devices Restored:", max_restored)
print("Backup Cost:", min_cost)

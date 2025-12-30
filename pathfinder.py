import heapq

class Pathfinder:

    def __init__(self, world):
        self.world = world
    
    def heuristic(self, a, b):
        # manhattan distance as the heuristic
        return abs(a[0] - b[0]) + abs(a[1] - b[1])
    
    def find_path(self, start, goal):
        
        # already at goal
        if start == goal:
            return [start]
        
        # Validate start position
        # if not (0 <= start[0] < self.world.rows and 0 <= start[1] < self.world.cols):
        #     return []
        # if not self.world.is_valid(start[0], start[1]):
        #     return []
        
        # # Validate goal position
        # if not (0 <= goal[0] < self.world.rows and 0 <= goal[1] < self.world.cols):
        #     return []
        # if not self.world.is_valid(goal[0], goal[1]):
        #     return []
        
        # Initialize A* data structures
        counter = 0  # Counter for tie-breaking in priority queue
        open_set = []  # will be used as priority queue
        heapq.heappush(open_set, (0, counter, start))
        counter += 1
        
        came_from = {} 
        g_score = {start: 0}  # Cost from start to each position
        f_score = {start: self.heuristic(start, goal)}  # Estimated total cost
        visited = set()  # Already processed positions
        
        # Main A* loop
        while open_set:
            # Get position with lowest f_score
            x, y, current = heapq.heappop(open_set)
            
            # Skip if already processed
            if current in visited:
                continue
            
            # Check if we reached the goal
            if current == goal:
                return self._reconstruct_path(came_from, current)
            
            # Mark as visited
            visited.add(current)
            
            # Explore neighbors
            for neighbor in self.world.get_neighbors(current):
                if neighbor in visited:
                    continue
                
                # Calculate tentative g_score for this neighbor
                move_cost = self.world.get_movement_cost(neighbor[0], neighbor[1])
                tentative_g = g_score[current] + move_cost
                
                # If this path to neighbor is better than any previous one
                if tentative_g < g_score.get(neighbor, float('inf')):
                    # Record the best path to neighbor
                    came_from[neighbor] = current
                    g_score[neighbor] = tentative_g
                    f_score[neighbor] = tentative_g + self.heuristic(neighbor, goal)
                    
                    # Add to open set for exploration
                    heapq.heappush(open_set, (f_score[neighbor], counter, neighbor))
                    counter += 1
        
        # No path found
        return []
    
    def _reconstruct_path(self, came_from, current):
        
        path = [current]
        while current in came_from:
            current = came_from[current]
            path.append(current)
        path.reverse()
        return path
    
    def find_shortest_distance(self, start, goal):
        path = self.find_path(start, goal)
        return len(path) if path else float('inf')
    
    def is_reachable(self, start, goal):
        return bool(self.find_path(start, goal))
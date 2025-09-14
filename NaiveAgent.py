import random
import networkx as netx
from collections import deque


class WumpusWorld:

    #initialize the class with the requirements stated in assignment 1
    def __init__(self, width=4, height=4, pit_prob=0.2, allow_climb_with_gold=True):
        self.width = width
        self.height = height
        self.pit_prob = pit_prob
        self.allow_climb_with_gold = allow_climb_with_gold
        self.grid = [[{'pit': False, 'wumpus': False, 'gold': False, 'breeze': False, 'stench': False} for _ in range(width)] for _ in range(height- 1, -1, -1)]
        self.agent_position = [0, 0]
        self.agent_direction = 'right'
        self.has_gold = False
        self.has_arrow = True
        self.score = 0
        self.last_reward = 0
        self.generate_environment()


        # Initialize the graph to be used
        self.safe_graph = netx.Graph()
        # Add Agent's position into the graph as a tuple
        self.safe_graph.add_node(tuple(self.agent_position))

    def generate_environment(self):
        for x in range(self.width):
            for y in range(self.height):
                if [x, y] != [0, 0] and random.random() < self.pit_prob:
                    self.grid[x][y]['pit'] = True

        while True:
            wx, wy = random.randint(0, self.width - 1), random.randint(0, self.height - 1)
            if [wx, wy] != [0, 0]:
                self.grid[wx][wy]['wumpus'] = True
                break

        while True:
            gx, gy = random.randint(0, self.width - 1), random.randint(0, self.height - 1)
            if [gx, gy] != [0, 0]:
                self.grid[gx][gy]['gold'] = True
                break

        for x in range(self.width):
            for y in range(self.height):
                if self.grid[x][y]['pit']:
                    for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < self.width and 0 <= ny < self.height:
                            self.grid[nx][ny]['breeze'] = True

                if self.grid[x][y]['wumpus']:
                    for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < self.width and 0 <= ny < self.height:
                            self.grid[nx][ny]['stench'] = True

    def get_percepts(self):
        x, y = self.agent_position
        percepts = {
            'stench': self.grid[x][y]['stench'],
            'breeze': self.grid[x][y]['breeze'],
            'glitter': self.grid[x][y]['gold'],
            'bump': False,
            'scream': False,
            'reward' : self.last_reward
        }

        return percepts

    def move_forward(self):

        x, y = self.agent_position

        if self.agent_direction == 'right':
            if x < self.width - 1:
                self.agent_position = [x + 1, y]


        elif self.agent_direction == 'left':
            if x > 0:
                self.agent_position = [x - 1, y]


        elif self.agent_direction == 'up': 
            if y < self.height - 1:
                self.agent_position = [x, y + 1]


        elif self.agent_direction == 'down':
            if y > 0:
                self.agent_position = [x, y - 1]


        else:
            self.last_reward = -1
            self.score -= 1
            return 'bump'

        self.last_reward = -1
        self.score -= 1


        x, y = self.agent_position


        if self.grid[x][y]['pit'] or self.grid[x][y]['wumpus']:
            self.last_reward = -1000
            self.score -= 1000
            return 'dead'

        if tuple(self.agent_position) not in self.safe_graph.nodes:
            self.safe_graph.add_node(tuple(self.agent_position))
            self.safe_graph.add_edge(tuple([x - 1, y]), tuple(self.agent_position))

        return 'move'



    def go_up(self):
        x, y = self.agent_position

        #update the position of the agent
        if self.agent_direction == 'up': 

            if 0 <= y < self.height -1 :
                self.agent_position = [x, y + 1]
            else:
                self.agent_position =[x, y]
                return 'bump'

        directions = ['right', 'up', 'left', 'down']
        self.agent_direction = directions[(directions.index(self.agent_direction) + 1) % 4]
        self.last_reward = -1
        self.score -= 1


    
    def go_down(self):
        x, y = self.agent_position

        #update the position of the agent 
        if self.agent_direction == 'down':
            if 0 < y <= self.height - 1 :
                self.agent_position = [x, y -1]
            else:
                self.agent_position =[x, y]
                return 'bump'


        directions = ['right', 'up', 'left', 'down']
        self.agent_direction = directions[(directions.index(self.agent_direction - 1 ) % 4)]
        self.last_reward = -1
        self.score -= 1


    def turn_left(self):

        x, y = self.agent_position
        print("turn_left")
        print(self.agent_position)
        print(self.agent_direction)
        
        #update the position of the agent
        if self.agent_direction == 'left':
            if 0 < x <= ww.width -1:
                self.agent_position = [x - 1, y]

            else:
                self.agent_position =[x, y]
                return 'bump'
                
        directions = ['right', 'up', 'left', 'down']
        self.agent_direction = directions[(directions.index(self.agent_direction) + 1) % 4]
        # self.agent_position[0] -= 1
        self.last_reward = -1
        self.score -= 1



    def turn_right(self):
        x, y = self.agent_position
        print("turn_right")
        print(self.agent_position)
        print(self.agent_direction)
        #update the agent's position
        if self.agent_direction == 'right':
            if 0<= x < self.width - 1 :
                self.agent_position = [x + 1, y]
            else:
                self.agent_position =[x, y]
                return 'bump'


        directions = ['right', 'up', 'left', 'down']

        self.agent_direction = directions[(directions.index(self.agent_direction) - 1) % 4]     #update the direction of the agent 
        self.last_reward = -1               #update the last known value of the reward
        self.score -= 1                     #update the score of the agent 



    def grab(self):
        x, y = self.agent_position

        if self.grid[x][y]['gold']:
            self.grid[x][y]['gold'] = False
            self.has_gold = True
            self.last_reward = 1000
            self.score += 1000

            escape_plan = self.generate_escape_plan()
            self.execute_escape_plan(escape_plan)

        else:
            self.last_reward = -1
            self.score -= 1



    def shoot(self):

        if not self.has_arrow:
            self.last_reward = -1
            self.score -= 1
            return 'no_arrow'


        self.has_arrow = False
        self.last_reward = -10
        self.score -= 10

        x, y = self.agent_position

        if self.agent_direction == 'right':
            for i in range(x, self.width):
                if self.grid[i][y]['wumpus']:
                    self.grid[i][y]['wumpus'] = False
                    self.last_reward = -10
                    return 'scream'


        elif self.agent_direction == 'left':
            for i in range(x, -1, -1):
                if self.grid[i][y]['wumpus']:
                    self.grid[i][y]['wumpus'] = False
                    self.last_reward = -10
                    return 'scream'


        elif self.agent_direction == 'up':
            for j in range(y, self.height):
                if self.grid[x][j]['wumpus']:
                    self.grid[x][j]['wumpus'] = False
                    self.last_reward = -10
                    return 'scream'


        elif self.agent_direction == 'down':
            for j in range(y, -1, -1):
                if self.grid[x][j]['wumpus']:
                    self.grid[x][j]['wumpus'] = False
                    self.last_reward = -10
                    return 'scream'
        return 'miss'


    ###--if Agent falls into the pit--###
    def check_agent_in_pit(self):
        x, y = self.agent_position
        if self.grid[x][y]['pit']:
            print("The agent has fallen into a pit!")
            self.score -= 1000
            return 'dead'
        return 'safe'


    def eaten_by_Wumpus(self):
        x, y = self .agent_position
        if self.grid[x][y]['pit']:
            print("The Wumpus ate the agent!")
            self.score -= 1000
            return 'dead'
        return 'safe'


    def climb(self):
        if self.agent_position == [0, 0]:
            if self.has_gold or self.allow_climb_with_gold:
                self.last_reward = 1000
                self.score += 1000
                return 'exit'
        self.last_reward = -1
        self.score -= 1

    def get_score(self):
        return self.score



    #Generate and execute escape plan
    def generate_escape_plan(self):
        start = tuple(self.agent_position)
        goal = (0, 0)

        queue = deque([(start, [])])
        visited = set()

        while queue:
            current, path = queue.popleft()

            if current in visited:
                continue

            visited.add(current)

            if current == goal:
                return path

            for neighbor in self.safe_graph.neighbors(current):
                if neighbor not in visited:
                    direction = self.get_direction(current, neighbor)
                    queue.append((neighbor, path + [direction]))

        return []



    def execute_escape_plan(self, escape_plan):
        for direction in escape_plan:
            if direction == 'move':
                self.move_forward()
            elif direction == 'turn_left':
                self.turn_left()
            elif direction == 'turn_right':
                self.turn_right()

        self.climb()


    def get_direction(self, from_pos, to_pos):
        fx, fy = from_pos
        tx, ty = to_pos

        if tx > fx:
            return 'right'
        elif tx < fx:
            return 'left'
        elif ty > fy:
            return 'up'
        elif ty < fy:
            return 'down'



class PrintSensors:
    @staticmethod
    def print_grid(ww):
        
        for y in range(ww.height- 1, -1, -1):
            for x in range(ww.width):
                if [x, y] == ww.agent_position:
                    print('A', end=" ")
                elif ww.grid[x][y]['wumpus']:
                    print('W', end=" ")
                elif ww.grid[x][y]['pit']:
                    print('P', end=" ")
                elif ww.grid[x][y]['gold']:
                    print('G', end=" ")
                else:
                    print('|', end=" ")
            print()

    @staticmethod
    def print_breeze(ww):
        for y in range(ww.height- 1, -1, -1):
            for x in range(ww.width):
                if ww.grid[x][y]['breeze'] and not ww.grid[x][y]['pit']:
                    print('B', end=" ")
                else:
                    print('|', end=" ")
            print()

    @staticmethod
    def print_stench(ww):
        for y in range(ww.height- 1, -1, -1):
            for x in range(ww.width):
                if ww.grid[x][y]['stench']:
                    print('S', end=" ")
                else:
                    print('|', end=" ")
            print()

    @staticmethod
    def print_glitter(ww):
        for y in range(ww.height- 1, -1, -1):
            for x in range(ww.width):
                if ww.grid[x][y]['gold']:
                    print('G', end=" ")
                else:
                    print('|', end=" ")
            print()






class NaiveAgent:
    def __init__(self):
        self.actions = ['move_forward','turn_left', 'turn_right', 'shoot', 'climb', 'grab']

    def choose_action(self):
        return random.choice(self.actions)


    '''add code to the agent so it only does a Grab 
    when it first senses a glitter and a Climb if it is 
    in (1,1) and has the gold.'''


    def addGrab (self):
        x,y = self.agentPosition
        
        if self.grid[x][y]['gold']:
            self.grid[x][y]['gold'] = False
            self.actions = 'grab'
            return True
        return False

        

    def addClimb (self):
        x,y = self.agentPosition

        if self.agentPosition == [0,0] and ww.hasGold:
            self.actions = 'climb'






class MovePlanningAgent(NaiveAgent):
    def __init__(self):
        super().__init__()
        self.actions.remove('climb')  # Step 1: Remove climb action
        self.actions.remove('grab')   # Step 1: Remove grab action
        self.visited = set()          # Step 2: Track visited cells
        self.has_gold = False         # Step 2: Track gold possession
        self.ww = WumpusWorld                  # Reference to WumpusWorld instance
        self.safe_graph = netx.Graph()
        self.safe_graph.add_node(tuple(self.ww.agent_position))
        self.percepts = WumpusWorld.get_percepts()
        self.action_plan = deque()

    #get the neighbouring grids
    def get_neighbours(self, node):
        x, y = node
        neighbors = []
        for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
            nx, ny = x + dx, y + dy
            if 0 <= nx < self.wumpus_world.width and 0 <= ny < self.wumpus_world.height:
                if tuple([nx, ny]) in self.wumpus_world.safe_graph.nodes:
                    neighbors.append((nx, ny))
        return neighbors

    
    #calculate the manhattan distance
    def manhattan_distance(self, node1, node2):
        return abs(node1[0] - node2[0]) + abs(node1[1] - node2[1])


    # A* Search 
    def a_star_search(self, start, goal):
        open_set = set()
        open_set.add(start)
        came_from = {}

        g_score = {node: float('inf') for node in self.wumpus_world.safe_graph.nodes}
        g_score[start] = 0

        f_score = {node: float('inf') for node in self.wumpus_world.safe_graph.nodes}
        f_score[start] = self.manhattan_distance(start, goal)

        while open_set:
            current = min(open_set, key=lambda x: f_score[x])
            if current == goal:
                return self.reconstruct_path(came_from, current)

            open_set.remove(current)

            for neighbor in self.get_neighbors(current):
                tentative_g_score = g_score[current] + 1

                if tentative_g_score < g_score[neighbor]:
                    came_from[neighbor] = current
                    g_score[neighbor] = tentative_g_score
                    f_score[neighbor] = g_score[neighbor] + self.manhattan_distance(neighbor, goal)
                    if neighbor not in open_set:
                        open_set.add(neighbor)

        return []

    

    def reconstruct_path(self, came_from, current):
        path = [current]
        while current in came_from:
            current = came_from[current]
            path.append(current)
        path.reverse()
        return path

    def generate_action_plan(self, path):
        actions = []
        for i in range(1, len(path)):
            current = path[i - 1]
            next_node = path[i]
            cx, cy = current
            nx, ny = next_node

            if nx == cx + 1:
                if self.wumpus_world.agent_direction == 'right':
                    actions.append('forward')
                elif self.wumpus_world.agent_direction == 'up':
                    actions.append('turn_right')
                    actions.append('forward')
                elif self.wumpus_world.agent_direction == 'down':
                    actions.append('turn_left')
                    actions.append('forward')
                elif self.wumpus_world.agent_direction == 'left':
                    actions.append('turn_right')
                    actions.append('turn_right')
                    actions.append('forward')

            elif nx == cx - 1:
                if self.wumpus_world.agent_direction == 'left':
                    actions.append('forward')
                elif self.wumpus_world.agent_direction == 'up':
                    actions.append('turn_left')
                    actions.append('forward')
                elif self.wumpus_world.agent_direction == 'down':
                    actions.append('turn_right')
                    actions.append('forward')
                elif self.wumpus_world.agent_direction == 'right':
                    actions.append('turn_right')
                    actions.append('turn_right')
                    actions.append('forward')

            elif ny == cy + 1:
                if self.wumpus_world.agent_direction == 'up':
                    actions.append('forward')
                elif self.wumpus_world.agent_direction == 'right':
                    actions.append('turn_left')
                    actions.append('forward')
                elif self.wumpus_world.agent_direction == 'left':
                    actions.append('turn_right')
                    actions.append('forward')
                elif self.wumpus_world.agent_direction == 'down':
                    actions.append('turn_right')
                    actions.append('turn_right')
                    actions.append('forward')

            elif ny == cy - 1:
                if self.wumpus_world.agent_direction == 'down':
                    actions.append('forward')
                elif self.wumpus_world.agent_direction == 'right':
                    actions.append('turn_right')
                    actions.append('forward')
                elif self.wumpus_world.agent_direction == 'left':
                    actions.append('turn_left')
                    actions.append('forward')
                elif self.wumpus_world.agent_direction == 'up':
                    actions.append('turn_right')
                    actions.append('turn_right')
                    actions.append('forward')

        return actions



    def get_next_action(self):
        if self.action_plan:
            return self.action_plan.popleft()

        percepts = self.wumpus_world.get_percepts()

        if percepts['glitter']:
            self.action_plan.append('grab')
            path_to_start = self.a_star_search(tuple(self.wumpus_world.agent_position), (0, 0))
            self.action_plan.extend(self.generate_action_plan(path_to_start))
            self.action_plan.append('climb')
            return self.action_plan.popleft()

        self.explore_environment()
        return self.action_plan.popleft() if self.action_plan else 'climb'



    def explore_environment(self):
        # If there are unexplored safe nodes, move towards them
        current_pos = tuple(self.wumpus_world.agent_position)
        for node in self.wumpus_world.safe_graph.nodes:
            if node != current_pos:
                path = self.a_star_search(current_pos, node)
                if path:
                    self.action_plan.extend(self.generate_action_plan(path))
                    break




    def choose_action(self, percepts):
        x, y = ww.agent_position
        self.visited.add((x, y))  # Track the current cell as visited

        # Add edges to the safe graph
        self.update_safe_graph(x, y)

        if percepts['glitter'] and not self.has_gold:
            self.has_gold = True
            return 'grab'

        if x == 0 and y == 0 and self.has_gold:
            return 'climb'

        return self.plan_move(x, y)



    def plan_move(self, x, y):
        # Find the shortest path to any unvisited safe node
        unvisited_safe_nodes = [node for node in self.safe_graph.nodes if node not in self.visited]
        if not unvisited_safe_nodes:
            return random.choice(['turn_left', 'turn_right'])

        shortest_path = self.find_shortest_path((x, y), unvisited_safe_nodes)
        if not shortest_path:
            return random.choice(['turn_left', 'turn_right'])

        next_move = shortest_path[1]
        return self.get_action_to_move_to(x, y, next_move)

        


    def update_safe_graph(self, x, y):
        # Update the safe graph with the current node and edges to adjacent safe nodes
        directions = {'right': (1, 0), 'left': (-1, 0), 'up': (0, 1), 'down': (0, -1)}
        for direction, (dx, dy) in directions.items():
            nx, ny = x + dx, y + dy
            if 0 <= nx < self.ww.width and 0 <= ny < self.ww.height:
                if not self.ww.grid[nx][ny]['pit'] and not self.ww.grid[nx][ny]['wumpus']:
                    self.safe_graph.add_node((nx, ny))
                    self.safe_graph.add_edge((x, y), (nx, ny))



    def find_shortest_path(self, start, goals):
        queue = deque([(start, [])])
        visited = set()
        while queue:
            current_node, path = queue.popleft()
            if current_node in goals:
                return path + [current_node]
            visited.add(current_node)
            for neighbor in self.safe_graph.neighbors(current_node):
                if neighbor not in visited:
                    queue.append((neighbor, path + [current_node]))
        return None



    def get_action_to_move_to(self, x, y, next_move):
        nx, ny = next_move
        if nx == x + 1 and ny == y:
            return 'move_forward' if self.ww.agent_direction == 'right' else 'turn_right'
        elif nx == x - 1 and ny == y:
            return 'move_forward' if self.ww.agent_direction == 'left' else 'turn_left'
        elif nx == x and ny == y + 1:
            return 'move_forward' if self.ww.agent_direction == 'up' else 'turn_left'
        elif nx == x and ny == y - 1:
            return 'move_forward' if self.ww.agent_direction == 'down' else 'turn_right'
        return 'turn_left'  # Default action if no match









# Example usage:
ww = WumpusWorld()
agent = NaiveAgent()

print('\n\nPrinting Grid\n\n')
PrintSensors.print_grid(ww)
print('\n\nPrinting Breeze\n\n')
PrintSensors.print_breeze(ww)
print('\n\nPrinting Stench\n\n')
PrintSensors.print_stench(ww)
print('\n\nPrinting Glitter\n\n')
PrintSensors.print_glitter(ww)

'''
while ww.agent_position[x][y] != ww.grid[x][y]['gold']:

    action = agent.choose_action()
    result = getattr(ww, action)()
    percepts = ww.get_percepts()
    score = ww.get_score()
    print(f'Action: {action}, Result: {result}, Percepts: {percepts}, Score: {score}')
    PrintSensors.print_grid(ww)
    
'''

count = 0
# Example interaction


found_gold = False
while not found_gold:
    count += 1              #count to see how many times the code executes to find the code
    action = agent.choose_action()
    result = getattr(ww, action)()
    percepts = ww.get_percepts()
    score = ww.get_score()
    print(f'Action: {action}, Result: {result}, Percepts: {percepts}, Score: {score}')
    PrintSensors.print_grid(ww)
    
    x, y = ww.agent_position
    if ww.grid[x][y]['gold']:
        found_gold = True
        print("Gold found!")
        print("Number of times the code is executed: ",count)








    
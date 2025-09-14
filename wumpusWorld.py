import random

class WumpusWorld:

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
        print("turn_left");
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

# Example interaction
'''
while ww.agent_position[x][y] != ww.grid[x][y]['gold']:

    action = agent.choose_action()
    result = getattr(ww, action)()
    percepts = ww.get_percepts()
    score = ww.get_score()
    print(f'Action: {action}, Result: {result}, Percepts: {percepts}, Score: {score}')
    PrintSensors.print_grid(ww)
    
'''
# Example interaction
found_gold = False
while not found_gold:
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


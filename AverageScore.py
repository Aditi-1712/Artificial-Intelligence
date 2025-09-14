import numpy as np
from wumpusWorld import WumpusWorld
from wumpusWorld import NaiveAgent
from ProbAgent import ProbAgent

# Define a function to simulate a single game with the ProbAgent
def simulate_game():
    # Initialize the Wumpus World environment
    world = WumpusWorld()
    naive = NaiveAgent()
    # Initialize the ProbAgent
    agent = ProbAgent()
    
    found_gold = False
    # Run the agent in the environment
    while not found_gold():
        percepts = world.get_percepts(agent.position)
        action = agent.choose_action(percepts)
        naive.choose_action()

        x, y = world.agent_position
        if world.grid[x][y]['gold']:
            found_gold = True
    # Return the final score
    return world.get_score()

# Number of simulations
num_simulations = 1000

# Run the simulations
scores = [simulate_game() for _ in range(num_simulations)]

# Calculate the average score
average_score = np.mean(scores)

print(f"Average Score over {num_simulations} games: {average_score}")

import numpy as np
import wumpusWorld
from NaiveAgent import MovePlanningAgent
from pomegranate import *
from queue import PriorityQueue
from pomegranate.factor_graph import *
from pomegranate.distributions import DiscreteDistribution
from pomegranate.factor_graph import BayesianModel
from pomegranate.distributions import ConditionalProbabilityTable

class Node:
    def __init__(self, value):
        self.value = value
        self.next = None
        self.prev = None

    def __repr__(self):
        if not self:
            return "{}()".format(self.__class__.__name__)
        return "{}({})".format(self.__class__.__name__, self.value)



class ProbAgent(MovePlanningAgent):

        def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                self.belief_states = {}  # Dictionary to hold belief states for each location
                self.initialize_belief_states()
                
                # Initialize Bayesian Networks
                self.pit_network = self.build_pit_bayesian_network()
                self.wumpus_network = self.build_wumpus_bayesian_network()

        def initialize_belief_states(self):
                # Initialize belief states for pits and Wumpuses at each location
                for x in range(self.width):
                        for y in range(self.height):
                                self.belief_states[(x, y)] = {'pit': 0.5, 'wumpus': 0.5}

        def build_pit_bayesian_network(self):
                # Define nodes and edges for pit Bayesian network
                # Simplified example; expand according to actual grid relationships
                pit_node = Node(DiscreteDistribution({'pit': 0.5}), name="Pit")
                breeze_node = Node(ConditionalProbabilityTable(
                np.array([[0.5, 0.5], [0.5, 0.5]]), [pit_node]), name="Breeze")
                
                model = BayesianModel([pit_node, breeze_node])
                model.add_edge(pit_node, breeze_node)
                model.bake()
                return model

        def build_wumpus_bayesian_network(self):
                # Similar structure for Wumpus Bayesian network
                wumpus_node = Node(DiscreteDistribution({'wumpus': 0.5}), name="Wumpus")
                stench_node = Node(ConditionalProbabilityTable(
                np.array([[0.5, 0.5], [0.5, 0.5]]), [wumpus_node]), name="Stench")
                
                model = BayesianModel([wumpus_node, stench_node])
                model.add_edge(wumpus_node, stench_node)
                model.bake()
                return model

        def choose_action(self, percepts):
                self.update_beliefs(percepts)

                # Decision making
                if percepts['glitter'] and not self.has_gold:
                        return 'grab'

                if self.wumpus_world.agent_position == [0, 0] and self.has_gold:
                        return 'climb'

                if self.should_abort():
                        return 'climb'

                next_move = self.find_safest_cell()
                if next_move:
                        return self.move_towards(next_move)

                return super().choose_action(percepts)

        def should_abort(self):
                # Determine if the agent should abort based on the probability of dying
                probability_of_death = self.calculate_probability_of_death()
                return probability_of_death > 0.5

        def calculate_probability_of_death(self):
                # Calculate the probability of death based on the Wumpus graph
                death_prob = 0.0
                for (x, y) in self.get_neighbors(self.wumpus_world.agent_position):
                        if (x, y) not in self.visited:
                                prob = self.wumpus_graph.probability({'wumpus': 'wumpus'})
                                death_prob = max(death_prob, prob)
                return death_prob


        def find_safest_cell(self):
                # Use the causal graph to find the safest cell
                min_prob = float('inf')
                safest_cell = None
                for (x, y) in self.get_neighbors(self.wumpus_world.agent_position):
                        if (x, y) not in self.visited:
                                pit_prob = self.pit_graph.probability({'pit': 'pit'})
                                stench_prob = self.wumpus_graph.probability({'wumpus': 'wumpus'})
                                prob = pit_prob + stench_prob
                                if prob < min_prob:
                                        min_prob = prob
                                        safest_cell = (x, y)
                        return safest_cell

        def move_towards(self, target):
                # Find the shortest path to the target cell
                path = self.find_path(self.wumpus_world.agent_position, target)
                if path:
                        return self.get_next_move(path)
                return 'forward'

        def find_path(self, start, goal):
                # Use A* or similar algorithm to find the shortest path
                open_set = PriorityQueue()
                open_set.put((0, start))
                came_from = {}
                g_score = {start: 0}
                f_score = {start: self.heuristic(start, goal)}

                while not open_set.empty():
                         current = open_set.get()

                if current == goal:
                        return self.reconstruct_path(came_from, current)

                for neighbor in self.get_neighbors(current):
                        tentative_g_score = g_score[current] + 1
                        if neighbor not in g_score or tentative_g_score < g_score[neighbor]:
                                came_from[neighbor] = current
                                g_score[neighbor] = tentative_g_score
                                f_score[neighbor] = g_score[neighbor] + self.heuristic(neighbor, goal)
                                open_set.put((f_score[neighbor], neighbor))

                return None

        def heuristic(self, a, b):
                # Manhattan distance
                return abs(a[0] - b[0]) + abs(a[1] - b[1])

        def reconstruct_path(self, came_from, current):
                path = [current]
                while current in came_from:
                        current = came_from[current]
                        path.append(current)
                        path.reverse()
                return path

        def get_next_move(self, path):
                # Get the next move towards the target
                if len(path) > 1:
                        next_step = path[1]
                        return self.direction_to_move(next_step)
                return 'forward'


        def direction_to_move(self, position):
                # Determine the direction to move to reach the given position
                x, y = self.wumpus_world.agent_position
                target_x, target_y = position
                if target_x > x:
                        return 'right'
                elif target_x < x:
                        return 'left'
                elif target_y > y:
                        return 'up'
                elif target_y < y:
                        return 'down'
                return 'forward'

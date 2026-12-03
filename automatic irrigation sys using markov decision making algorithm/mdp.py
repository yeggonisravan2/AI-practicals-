class IrrigationMDP:
    STATES = [
        "Critical Dry",  # 0: 0–20%
        "Dry",           # 1: 20–40%
        "Optimal",       # 2: 40–70%
        "Moist",         # 3: 70–85%
        "Waterlogged",   # 4: 85–100%
    ]
    ACTIONS = ["WAIT", "WATER"]

    def __init__(self, gamma=0.9, theta=1e-4):
        self.gamma = gamma
        self.theta = theta
        self.num_states = len(self.STATES)
        self.values = [0.0] * self.num_states
        self.policy = ["WAIT"] * self.num_states
        self.solve_value_iteration()

    @staticmethod
    def moisture_to_state(moisture: float) -> int:
        if moisture < 20:
            return 0
        if moisture < 40:
            return 1
        if moisture < 70:
            return 2
        if moisture < 85:
            return 3
        return 4

    def get_transitions(self, state: int, action: str):
        """Returns a list of (probability, next_state) tuples."""
        transitions = []
        if action == "WAIT":
            # Natural evaporation mostly lowers moisture; small chance of light rain
            transitions.append((0.65, max(0, state - 1)))
            transitions.append((0.30, state))
            transitions.append((0.05, min(self.num_states - 1, state + 1)))
        elif action == "WATER":
            # Irrigation raises moisture by 1 or 2 states
            transitions.append((0.60, min(self.num_states - 1, state + 1)))
            transitions.append((0.30, min(self.num_states - 1, state + 2)))
            transitions.append((0.10, state))
        return transitions

    def get_reward(self, next_state: int, action: str) -> float:
        state_rewards = {
            0: -18.0,  # Critical Dry (crop damage)
            1: -6.0,   # Dry (wilting)
            2: 12.0,   # Optimal (maximum growth)
            3: 4.0,    # Moist (acceptable)
            4: -12.0,  # Waterlogged (root rot)
        }
        water_cost = -2.5 if action == "WATER" else 0.0
        return state_rewards[next_state] + water_cost

    def solve_value_iteration(self):
        """Computes optimal state values V*(s) and optimal policy pi*(s)."""
        while True:
            delta = 0.0
            new_values = self.values[:]

            for s in range(self.num_states):
                action_values = {}
                for a in self.ACTIONS:
                    q_val = sum(
                        prob * (self.get_reward(ns, a) + self.gamma * self.values[ns])
                        for prob, ns in self.get_transitions(s, a)
                    )
                    action_values[a] = q_val

                best_action = max(action_values, key=action_values.get)
                best_val = action_values[best_action]

                delta = max(delta, abs(best_val - self.values[s]))
                new_values[s] = best_val
                self.policy[s] = best_action

            self.values = new_values
            if delta < self.theta:
                break

    def choose_action(self, moisture: float) -> tuple[int, str]:
        state_idx = self.moisture_to_state(moisture)
        return state_idx, self.policy[state_idx]

    def summary(self):
        return [
            {
                "state_id": i,
                "name": self.STATES[i],
                "value": round(self.values[i], 2),
                "optimal_action": self.policy[i],
            }
            for i in range(self.num_states)
        ]
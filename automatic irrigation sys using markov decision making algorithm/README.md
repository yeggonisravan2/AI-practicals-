# Greenfield Smart Farm — MDP Automated Irrigation

A Python Flask web application that simulates a smart virtual farm using a **Markov Decision Process (MDP)** solved via **Value Iteration**. Each raised bed continuously measures soil moisture, maps it to a discrete MDP state, and automatically triggers overhead sprinkler irrigation when the optimal policy dictates watering.

---

## Features

- **Markov Decision Process Engine (`mdp.py`)**: Computes the optimal irrigation policy $\pi^*(s)$ and state values $V^*(s)$ using Value Iteration to balance crop health against water conservation.
- **Realistic Virtual Farm UI**: 3×3 raised-bed farm featuring granular soil textures, drought cracks, shimmering puddles, swaying SVG crops that visibly wilt or thrive, and animated sprinkler mist/droplets.
- **Interactive Weather & Controls**: Toggle **Heatwave** mode (increased evaporation), trigger a sudden **Dry Spell / Drought**, switch **MDP Auto-Water** on or off, or click any individual bed to irrigate manually.
- **Live Telemetry**: Displays cycle count, average farm moisture, total irrigations, and the live MDP policy table.

---

## Markov Decision Process (MDP) Algorithm

The irrigation controller is formulated as a finite-state, discrete-time MDP defined by the tuple $(S, A, P, R, \gamma)$.

### 1. State Space ($S$)
Continuous soil moisture sensor readings ($0\%\text{–}100\%$) are discretized into 5 states:

| State ID | State Name | Moisture Range | Visual Effect |
| :--- | :--- | :--- | :--- |
| `0` | **Critical Dry** | $0\% - 19.9\%$ | Deep soil cracks, severely wilted brown crops |
| `1` | **Dry** | $20\% - 39.9\%$ | Light soil cracks, yellowing/drooping crops |
| `2` | **Optimal** | $40\% - 69.9\%$ | Rich dark soil, tall swaying green crops |
| `3` | **Moist** | $70\% - 84.9\%$ | Dark damp soil, healthy crops |
| `4` | **Waterlogged** | $85\% - 100\%$ | Standing water puddles, stressed crops |

### 2. Action Space ($A$)
At each time step, the agent selects one of two actions per plot:
- `WAIT`: Do not irrigate (conserves water; soil is subject to natural evaporation).
- `WATER`: Activate the overhead sprinkler (increases soil moisture at a resource cost).

### 3. Transition Probabilities ($P(s' \mid s, a)$)
The environment is stochastic to model real-world weather and soil absorption:

- **When `action == "WAIT"`:**
  - $65\%$ chance moisture drops by 1 state ($s \to \max(0, s - 1)$) due to evaporation.
  - $30\%$ chance moisture remains unchanged ($s \to s$).
  - $5\%$ chance moisture rises by 1 state ($s \to \min(4, s + 1)$) due to light rain.
- **When `action == "WATER"`:**
  - $60\%$ chance moisture rises by 1 state ($s \to \min(4, s + 1)$).
  - $30\%$ chance moisture rises by 2 states ($s \to \min(4, s + 2)$).
  - $10\%$ chance moisture remains unchanged ($s \to s$) due to runoff/heat.

### 4. Reward Function ($R(s, a, s')$)
The reward function encourages keeping crops in the **Optimal** band while penalizing drought damage, root rot (waterlogging), and unnecessary water usage:

| Next State ($s'$) | State Reward |
| :--- | :--- |
| Critical Dry (`0`) | `-18.0` |
| Dry (`1`) | `-6.0` |
| Optimal (`2`) | `+12.0` |
| Moist (`3`) | `+4.0` |
| Waterlogged (`4`) | `-12.0` |

- **Watering Cost:** `-2.5` applied whenever `action == "WATER"`.
- **Total Reward:** $R(s, a, s') = R_{\text{state}}(s') + R_{\text{cost}}(a)$

### 5. Value Iteration
The optimal value function $V^*(s)$ is computed iteratively using the Bellman Optimality Equation with discount factor $\gamma = 0.9$ and convergence threshold $\theta = 10^{-4}$:

$$V_{k+1}(s) = \max_{a \in A} \sum_{s' \in S} P(s' \mid s, a) \left[ R(s, a, s') + \gamma V_k(s') \right]$$

Once $\max_s \vert{}V_{k+1}(s) - V_k(s)\vert{} < \theta$, the optimal policy $\pi^*(s)$ is extracted:

$$\pi^*(s) = \arg\max_{a \in A} \sum_{s' \in S} P(s' \mid s, a) \left[ R(s, a, s') + \gamma V^*(s') \right]$$

**Resulting Policy:** The agent automatically chooses `WATER` for **Critical Dry** and **Dry** states, and `WAIT` for **Optimal**, **Moist**, and **Waterlogged** states.

---

## Project Structure

```text
smart_farm_mdp/
├── app.py              # Flask server, simulation physics, and REST API
├── mdp.py              # Markov Decision Process & Value Iteration engine
├── README.md           # Project documentation
└── templates/
    └── index.html      # Interactive virtual farm frontend & animations
from flask import Flask, render_template, request, jsonify
import math
import heapq

app = Flask(__name__)

# In-memory graph storage
graph_nodes = {}
graph_edges = {}


def calculate_distance(lat1, lon1, lat2, lon2):
    # Haversine formula to calculate real-world distance between coordinates
    R = 6371e3  # Earth radius in meters
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)
    a = (
        math.sin(delta_phi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2) ** 2
    )
    return 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a)) * R


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/add_node', methods=['POST'])
def add_node():
    data = request.json
    node_id = data['id']

    # Store node
    graph_nodes[node_id] = {
        'lat': data['lat'],
        'lng': data['lng'],
        'name': data['name']
    }
    graph_edges[node_id] = {}

    # Automatically connect to all other nodes (Fully connected graph for simulation)
    for other_id, other_data in graph_nodes.items():
        if other_id != node_id:
            dist = calculate_distance(
                data['lat'], data['lng'], other_data['lat'], other_data['lng']
            )
            graph_edges[node_id][other_id] = dist
            graph_edges[other_id][node_id] = dist

    return jsonify({"status": "success"})


@app.route('/api/reset', methods=['POST'])
def reset_graph():
    graph_nodes.clear()
    graph_edges.clear()
    return jsonify({"status": "success"})


@app.route('/api/plan_route', methods=['POST'])
def plan_route():
    data = request.json
    start = data['start']
    destination = data['destination']
    intermediate_goals = data.get('goals', [])

    if start not in graph_nodes or destination not in graph_nodes:
        return jsonify({"status": "error", "message": "Invalid start or destination node."})

    # STRIPS + UCS Implementation
    # Priority Queue tuple: (cumulative_cost, current_node, visited_goals_set, path_history)
    initial_state = (0, start, frozenset(), [start])
    pq = [initial_state]
    visited_states = set()
    target_goals = frozenset(intermediate_goals)

    while pq:
        cost, curr_node, visited_goals, path = heapq.heappop(pq)
        state_key = (curr_node, visited_goals)

        if state_key in visited_states:
            continue
        visited_states.add(state_key)

        # STRIPS Goal Test: Are we at the destination AND have we visited all intermediate goals?
        if curr_node == destination and visited_goals == target_goals:
            full_path = [
                {'id': n, 'lat': graph_nodes[n]['lat'], 'lng': graph_nodes[n]['lng']}
                for n in path
            ]
            return jsonify({"status": "success", "path": full_path, "cost": cost})

        # Action formulation: Move to any connected neighbor
        if curr_node in graph_edges:
            for neighbor, dist in graph_edges[curr_node].items():
                new_visited = set(visited_goals)
                if neighbor in target_goals:
                    new_visited.add(neighbor)

                new_state_key = (neighbor, frozenset(new_visited))
                if new_state_key not in visited_states:
                    heapq.heappush(
                        pq,
                        (cost + dist, neighbor, frozenset(new_visited), path + [neighbor])
                    )

    return jsonify({"status": "error", "message": "No valid route found."})


if __name__ == '__main__':
    app.run(debug=True)
import osmnx as ox
import networkx as nx
import random
import datetime
from itertools import islice

# -----------------------------
# GLOBAL GRAPH CACHE
# -----------------------------
GRAPH = None


# -----------------------------
# LOAD GRAPH (ONLY ONCE)
# -----------------------------
def get_graph():
    global GRAPH
    if GRAPH is None:
        G = ox.graph_from_place("Vijayawada, India", network_type='drive')

        # 🔥 Convert MultiDiGraph → DiGraph (FIXED)
        GRAPH = nx.DiGraph(G)

        # Add speeds + base travel time
        add_edge_speeds(GRAPH)

    return GRAPH


# -----------------------------
# ADD BASE SPEED + TIME
# -----------------------------
def add_edge_speeds(graph):
    for u, v, data in graph.edges(data=True):
        length = data.get('length', 1)

        highway = data.get('highway', 'residential')

        if isinstance(highway, list):
            highway = highway[0]

        # Assign realistic speeds
        if highway in ['motorway', 'trunk']:
            speed = 60
        elif highway in ['primary']:
            speed = 45
        elif highway in ['secondary']:
            speed = 35
        else:
            speed = 25

        data['speed_kph'] = speed

        # Base travel time (seconds)
        data['base_time'] = length / (speed * 1000 / 3600)


# -----------------------------
# HYBRID TRAFFIC MODEL
# -----------------------------
def apply_hybrid_traffic(graph):
    current_hour = datetime.datetime.now().hour

    for u, v, data in graph.edges(data=True):

        base_time = data.get('base_time', 1)

        # 🟡 Time-based traffic
        if 8 <= current_hour <= 10:
            time_factor = 1.8
        elif 17 <= current_hour <= 20:
            time_factor = 2.0
        else:
            time_factor = 1.0

        # 🟢 Random variation
        random_factor = random.uniform(0.7, 1.5)

        # 🔴 Incident simulation
        incident_factor = 1.0
        if random.random() < 0.1:
            incident_factor = random.uniform(2.0, 4.0)

        # Final dynamic travel time
        data['dynamic_time'] = base_time * time_factor * random_factor * incident_factor


# -----------------------------
# NEAREST NODE
# -----------------------------
def get_nearest_node(graph, lat, lon):
    return ox.distance.nearest_nodes(graph, lon, lat)


# -----------------------------
# GET MULTIPLE ROUTES
# -----------------------------
def compute_k_routes(graph, start, end, k=3):
    try:
        return list(islice(
            nx.shortest_simple_paths(graph, start, end, weight='dynamic_time'),
            k
        ))
    except:
        return []


# -----------------------------
# SELECT BEST ROUTE BASED ON TRAFFIC
# -----------------------------
def compute_best_route(graph, start, end):

    # Handle same node case
    if start == end:
        return [start]

    routes = compute_k_routes(graph, start, end, k=3)

    if not routes:
        return None

    best_route = None
    best_cost = float('inf')

    for route in routes:
        total_time = 0

        for i in range(len(route) - 1):
            edge_data = graph.get_edge_data(route[i], route[i + 1])

            if edge_data is None:
                continue

            total_time += edge_data.get('dynamic_time', 1)

        if total_time < best_cost:
            best_cost = total_time
            best_route = route

    return best_route


# -----------------------------
# CONVERT NODES TO COORDINATES
# -----------------------------
def nodes_to_coordinates(graph, route):
    if not route:
        return []

    return [
        (graph.nodes[node]['y'], graph.nodes[node]['x'])
        for node in route
    ]


# -----------------------------
# MAIN ROUTE FUNCTION
# -----------------------------
def get_osm_route(ambulance_loc, patient_loc, hospital_loc):
    graph = get_graph()

    apply_hybrid_traffic(graph)

    amb_node = get_nearest_node(graph, *ambulance_loc)
    pat_node = get_nearest_node(graph, *patient_loc)
    hos_node = get_nearest_node(graph, *hospital_loc)

    print("Nodes:", amb_node, pat_node, hos_node)

    # 🚑 Ambulance → Patient
    route1 = compute_best_route(graph, amb_node, pat_node)

    # 🏥 Patient → Hospital
    route2 = compute_best_route(graph, pat_node, hos_node)

    # 🔥 ADD THIS HERE
    if not route2 or len(route2) < 2:
        print("⚠️ Route2 invalid, using fallback shortest path")

        try:
            route2 = nx.shortest_path(graph, pat_node, hos_node, weight='base_time')
        except:
            route2 = []

    route1_coords = nodes_to_coordinates(graph, route1)
    route2_coords = nodes_to_coordinates(graph, route2)

    full_route = route1_coords + route2_coords[1:] if route2_coords else route1_coords

    return {
        "ambulance_to_patient": route1_coords,
        "patient_to_hospital": route2_coords,
        "full_route": full_route,

        # 🔥 ADD THIS
        "ambulance_location": ambulance_loc
    }
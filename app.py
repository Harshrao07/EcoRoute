"""
EcoRoute - AI-Based Eco-Friendly Route Planner
Flask Backend Application (UPDATED)
"""

import os
import io
import csv
from datetime import datetime

from flask import (
    Flask, render_template, request, jsonify, send_file,
    url_for, send_from_directory
)

import networkx as nx
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
import numpy as np
import skfuzzy as fuzz

# Create Flask app
app = Flask(__name__)

# Ensure static folder exists
static_dir = app.static_folder if os.path.isabs(app.static_folder) else os.path.join(app.root_path, app.static_folder)
os.makedirs(static_dir, exist_ok=True)

# ============= TUNABLE PARAMETERS =============
# Weights for eco cost function
ALPHA = 0.3   # Weight for distance
BETA = 0.4    # Weight for emission (higher = more eco-focused)
GAMMA = 0.3   # Weight for fuel consumption
# ==============================================

# Global variables
G = None  # NetworkX graph
nodes_list = []  # List of all nodes


def load_graph():
    """Load graph from CSV file into NetworkX DiGraph."""
    global G, nodes_list
    try:
        df = pd.read_csv('eco_routes.csv')
        G = nx.DiGraph()
        for _, row in df.iterrows():
            src = row['source']
            tgt = row['target']
            G.add_edge(
                src,
                tgt,
                distance=float(row['distance']),
                fuel=float(row['fuel']),
                emission=float(row['emission'])
            )
        nodes_list = sorted(list(G.nodes()))
        print(f"[INFO] Graph loaded successfully with {len(G.nodes())} nodes and {len(G.edges())} edges")
        return True
    except Exception as e:
        print(f"[ERROR] Error loading graph: {e}")
        return False


def eco_cost(u, v, edge_data):
    """
    Calculate eco cost for an edge based on distance, emission, and fuel.
    Lower cost = more eco-friendly
    """
    distance = edge_data.get('distance', 0)
    emission = edge_data.get('emission', 0)
    fuel = edge_data.get('fuel', 0)
    cost = ALPHA * distance + BETA * emission + GAMMA * fuel
    return cost


def heuristic(u, v):
    """
    Heuristic function for A* algorithm.
    No coordinates available -> zero heuristic (Dijkstra-like)
    """
    return 0


def compute_eco_route(source, destination):
    """
    Compute eco-friendly route using A* with custom eco_cost weight.
    Returns dict with path, distance, fuel, emission, found flag.
    """
    try:
        def weight_func(u, v, d):
            # d is edge attribute dict
            return eco_cost(u, v, d)

        path = nx.astar_path(G, source, destination, heuristic=heuristic, weight=weight_func)

        total_distance = 0.0
        total_fuel = 0.0
        total_emission = 0.0
        for i in range(len(path) - 1):
            edge_data = G[path[i]][path[i + 1]]
            total_distance += edge_data.get('distance', 0)
            total_fuel += edge_data.get('fuel', 0)
            total_emission += edge_data.get('emission', 0)

        return {
            'path': path,
            'distance': round(total_distance, 2),
            'fuel': round(total_fuel, 2),
            'emission': round(total_emission, 2),
            'found': True
        }
    except nx.NetworkXNoPath:
        return {'found': False, 'error': 'No path exists'}
    except Exception as e:
        return {'found': False, 'error': str(e)}


def compute_baseline(source, destination):
    """
    Compute baseline shortest-distance route using Dijkstra.
    """
    try:
        path = nx.dijkstra_path(G, source, destination, weight='distance')

        total_distance = 0.0
        total_fuel = 0.0
        total_emission = 0.0
        for i in range(len(path) - 1):
            edge_data = G[path[i]][path[i + 1]]
            total_distance += edge_data.get('distance', 0)
            total_fuel += edge_data.get('fuel', 0)
            total_emission += edge_data.get('emission', 0)

        return {
            'path': path,
            'distance': round(total_distance, 2),
            'fuel': round(total_fuel, 2),
            'emission': round(total_emission, 2),
            'found': True
        }
    except nx.NetworkXNoPath:
        return {'found': False, 'error': 'No path exists'}
    except Exception as e:
        return {'found': False, 'error': str(e)}


def compute_fuzzy_score(distance, emission):
    """
    Compute EcoScore using fuzzy logic (0-100).
    Rules:
      - short distance AND low emission -> good (70-100)
      - medium distance AND medium emission -> average (40-70)
      - long distance OR high emission -> poor (0-40)
    """
    try:
        # Define ranges and membership functions
        distance_range = np.arange(0, 51, 1)
        distance_short = fuzz.trimf(distance_range, [0, 0, 15])
        distance_medium = fuzz.trimf(distance_range, [10, 20, 30])
        distance_long = fuzz.trimf(distance_range, [25, 50, 50])

        emission_range = np.arange(0, 51, 1)
        emission_low = fuzz.trimf(emission_range, [0, 0, 15])
        emission_medium = fuzz.trimf(emission_range, [10, 20, 30])
        emission_high = fuzz.trimf(emission_range, [25, 50, 50])

        score_range = np.arange(0, 101, 1)
        score_poor = fuzz.trimf(score_range, [0, 0, 40])
        score_average = fuzz.trimf(score_range, [30, 50, 70])
        score_good = fuzz.trimf(score_range, [60, 100, 100])

        # Clip inputs
        distance = float(max(0, min(50, distance)))
        emission = float(max(0, min(50, emission)))

        # membership degrees
        dist_short_degree = fuzz.interp_membership(distance_range, distance_short, distance)
        dist_medium_degree = fuzz.interp_membership(distance_range, distance_medium, distance)
        dist_long_degree = fuzz.interp_membership(distance_range, distance_long, distance)

        emis_low_degree = fuzz.interp_membership(emission_range, emission_low, emission)
        emis_medium_degree = fuzz.interp_membership(emission_range, emission_medium, emission)
        emis_high_degree = fuzz.interp_membership(emission_range, emission_high, emission)

        # rules
        rule1 = np.fmin(dist_short_degree, emis_low_degree)
        activation_good = np.fmin(rule1, score_good)

        rule2 = np.fmin(dist_medium_degree, emis_medium_degree)
        activation_average = np.fmin(rule2, score_average)

        rule3 = np.fmax(dist_long_degree, emis_high_degree)
        activation_poor = np.fmin(rule3, score_poor)

        aggregated = np.fmax(activation_good, np.fmax(activation_average, activation_poor))

        # defuzzify
        score = fuzz.defuzz(score_range, aggregated, 'centroid')
        if np.isnan(score):
            # fallback if defuzzification fails
            normalized_score = 100 - (distance * 1.5 + emission * 2)
            return max(0, min(100, round(normalized_score, 1)))
        return round(float(score), 1)
    except Exception as e:
        print(f"[WARN] Fuzzy score error: {e}")
        normalized_score = 100 - (distance * 1.5 + emission * 2)
        return max(0, min(100, round(normalized_score, 1)))


def check_constraints(route_data, max_distance, max_emission):
    """Return whether route satisfies constraint thresholds."""
    distance_ok = route_data.get('distance', float('inf')) <= max_distance
    emission_ok = route_data.get('emission', float('inf')) <= max_emission
    return {
        'satisfied': distance_ok and emission_ok,
        'distance_ok': distance_ok,
        'emission_ok': emission_ok
    }


def draw_route_image(eco_route, baseline_route, filename='route_map.png'):
    """
    Draw graph with both routes highlighted and save to app.static_folder.
    Returns the absolute filepath if saved, otherwise None.
    """
    try:
        static_dir = app.static_folder if os.path.isabs(app.static_folder) else os.path.join(app.root_path, app.static_folder)
        os.makedirs(static_dir, exist_ok=True)
        filepath = os.path.join(static_dir, filename)

        plt.figure(figsize=(10, 6))
        # use fixed layout for reproducibility
        pos = nx.spring_layout(G, seed=42, k=1.2)

        # base edges
        nx.draw_networkx_edges(G, pos, edge_color='lightgray', width=1, alpha=0.5)

        # baseline (blue dashed)
        if baseline_route and baseline_route.get('found'):
            baseline_edges = [(baseline_route['path'][i], baseline_route['path'][i+1])
                              for i in range(len(baseline_route['path']) - 1)]
            nx.draw_networkx_edges(G, pos, edgelist=baseline_edges,
                                   edge_color='royalblue', width=3, alpha=0.6,
                                   style='dashed', label='Baseline')

        # eco route (green solid)
        if eco_route and eco_route.get('found'):
            eco_edges = [(eco_route['path'][i], eco_route['path'][i+1])
                         for i in range(len(eco_route['path']) - 1)]
            nx.draw_networkx_edges(G, pos, edgelist=eco_edges,
                                   edge_color='green', width=4, alpha=0.9,
                                   label='Eco Route')

        # nodes and labels
        nx.draw_networkx_nodes(G, pos, node_color='#66c2a5', node_size=700, edgecolors='black', linewidths=1.2)
        nx.draw_networkx_labels(G, pos, font_size=12, font_weight='bold')

        # edge labels
        edge_labels = {}
        for u, v, data in G.edges(data=True):
            edge_labels[(u, v)] = f"{data.get('distance','?')} km\n{data.get('emission','?')} kg"
        nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=8)

        plt.title('EcoRoute Network Map', fontsize=14)
        plt.axis('off')

        # legend (only if any handles)
        handles, labels = plt.gca().get_legend_handles_labels()
        if handles:
            plt.legend(loc='lower center', ncol=2)

        plt.tight_layout()
        plt.savefig(filepath, dpi=150, bbox_inches='tight')
        plt.close()

        print(f"[INFO] Route image saved: {filepath}")
        return filepath
    except Exception as e:
        print(f"[ERROR] Error drawing route: {e}")
        return None


@app.route('/')
def index():
    """Main page"""
    return render_template('index.html', nodes=nodes_list)


@app.route('/compute', methods=['POST'])
def compute():
    """Compute routes and return results"""
    try:
        source = request.form.get('source')
        destination = request.form.get('destination')
        max_distance = float(request.form.get('max_distance', 50))
        max_emission = float(request.form.get('max_emission', 50))

        # Validate inputs
        if not source or not destination:
            return render_template('result.html', error="Please select both source and destination.")

        if source == destination:
            return render_template('result.html', error="Source and destination must be different!")

        if source not in nodes_list or destination not in nodes_list:
            return render_template('result.html', error="Invalid source or destination!")

        # Compute eco route
        eco_route = compute_eco_route(source, destination)
        if not eco_route.get('found'):
            return render_template('result.html', error=f"No eco route found: {eco_route.get('error', 'Unknown error')}")

        # Compute baseline route (if possible)
        baseline_route = compute_baseline(source, destination)
        if not baseline_route.get('found'):
            # If baseline not found, create a safe placeholder (so template doesn't break)
            baseline_route = {
                'found': False,
                'path': [],
                'distance': 0.0,
                'fuel': 0.0,
                'emission': 0.0,
                'error': 'No baseline path'
            }

        # Compute fuzzy scores
        eco_score = compute_fuzzy_score(eco_route['distance'], eco_route['emission'])
        baseline_score = compute_fuzzy_score(baseline_route['distance'], baseline_route['emission'])

        # Check constraints
        eco_constraints = check_constraints(eco_route, max_distance, max_emission)
        baseline_constraints = check_constraints(baseline_route, max_distance, max_emission)

        # Emission reduction (guard against zero)
        if baseline_route.get('emission', 0) > 0:
            emission_reduction = ((baseline_route['emission'] - eco_route['emission']) / baseline_route['emission']) * 100
        else:
            emission_reduction = 0.0

        # Draw and save route image
        saved = draw_route_image(eco_route, baseline_route)
        if saved and os.path.exists(saved):
            # Build template-facing URL (cache-buster)
            image_url = url_for('static', filename=os.path.basename(saved)) + '?t=' + str(int(datetime.now().timestamp()))
        else:
            image_url = None

        # Prepare results for template and CSV
        results = {
            'source': source,
            'destination': destination,
            'eco_route': eco_route,
            'baseline_route': baseline_route,
            'eco_score': eco_score,
            'baseline_score': baseline_score,
            'eco_constraints': eco_constraints,
            'baseline_constraints': baseline_constraints,
            'emission_reduction': round(emission_reduction, 2),
            'max_distance': max_distance,
            'max_emission': max_emission,
            'image_path': image_url
        }

        # Save for CSV download
        app.config['LAST_RESULTS'] = results

        return render_template('result.html', **results)

    except Exception as e:
        print(f"[ERROR] Exception in /compute: {e}")
        return render_template('result.html', error=f"An error occurred: {str(e)}")


@app.route('/route_map.png')
def serve_route_map():
    """
    Fallback route to serve the generated route_map.png directly.
    This helps in case static mapping has issues.
    """
    static_dir = app.static_folder if os.path.isabs(app.static_folder) else os.path.join(app.root_path, app.static_folder)
    filename = 'route_map.png'
    filepath = os.path.join(static_dir, filename)
    if os.path.exists(filepath):
        return send_from_directory(static_dir, filename)
    return "Route image not found", 404


@app.route('/download_results')
def download_results():
    """Download comparison results as CSV"""
    try:
        results = app.config.get('LAST_RESULTS', {})
        if not results:
            return "No results available", 404

        output = io.StringIO()
        writer = csv.writer(output)

        # headers
        writer.writerow(['Metric', 'Eco Route', 'Baseline Route'])
        writer.writerow(['Path',
                         ' → '.join(results['eco_route'].get('path', [])),
                         ' → '.join(results['baseline_route'].get('path', []))])
        writer.writerow(['Distance (km)',
                         results['eco_route'].get('distance', 0),
                         results['baseline_route'].get('distance', 0)])
        writer.writerow(['Fuel (liters)',
                         results['eco_route'].get('fuel', 0),
                         results['baseline_route'].get('fuel', 0)])
        writer.writerow(['Emission (kg CO2)',
                         results['eco_route'].get('emission', 0),
                         results['baseline_route'].get('emission', 0)])
        writer.writerow(['EcoScore (0-100)',
                         results.get('eco_score', 0),
                         results.get('baseline_score', 0)])
        writer.writerow(['Constraints Satisfied',
                         'Yes' if results['eco_constraints'].get('satisfied') else 'No',
                         'Yes' if results['baseline_constraints'].get('satisfied') else 'No'])
        writer.writerow(['Emission Reduction (%)',
                         results.get('emission_reduction', 0),
                         '0'])

        output.seek(0)
        return send_file(
            io.BytesIO(output.getvalue().encode()),
            mimetype='text/csv',
            as_attachment=True,
            download_name='ecoroute_results.csv'
        )
    except Exception as e:
        print(f"[ERROR] Exception in /download_results: {e}")
        return f"Error generating CSV: {str(e)}", 500


if __name__ == '__main__':
    if load_graph():
        print("[INFO] Starting EcoRoute application...")
        print("[INFO] Open http://127.0.0.1:5000 in your browser")
        # debug True is useful for development; turn off in production
        app.run(debug=True, host='0.0.0.0', port=5000)
    else:
        print("[ERROR] Failed to load graph. Make sure eco_routes.csv exists!")

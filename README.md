🌱 EcoRoute - AI-Powered Eco-Friendly Route Planner
A Flask-based web application that uses A* algorithm, Fuzzy Logic, and Constraint Satisfaction Programming (CSP) to find eco-friendly routes that balance distance, fuel consumption, and emissions.

📋 Features
A Algorithm*: Finds optimal routes using custom eco-cost function
Fuzzy Logic: Calculates EcoScore (0-100) based on distance and emissions
CSP Constraints: Validates routes against user-defined limits
Baseline Comparison: Compares eco route with shortest distance route
Visual Analytics: Interactive graphs showing both routes
CSV Export: Download comparison results for analysis
🛠️ Technology Stack
Python 3.8+
Flask (Web Framework)
NetworkX (Graph Processing)
Pandas (Data Handling)
Matplotlib (Visualization)
scikit-fuzzy (Fuzzy Logic)
NumPy (Numerical Computing)
📁 Project Structure
EcoRoute/
├── app.py                  # Main Flask application
├── eco_routes.csv          # Sample dataset
├── requirements.txt        # Python dependencies
├── templates/
│   ├── index.html         # Main UI
│   └── result.html        # Results page
├── static/
│   ├── style.css          # Custom styling
│   └── route_map.png      # Generated route visualization
└── README.md              # This file
🚀 Installation & Setup
Step 1: Clone or Download Project Files
Create a new directory and save all the provided files in the structure shown above.

Step 2: Create Virtual Environment
bash
# On Windows
python -m venv venv
venv\Scripts\activate

# On macOS/Linux
python3 -m venv venv
source venv/bin/activate
Step 3: Install Dependencies
bash
pip install -r requirements.txt
Step 4: Run the Application
bash
python app.py
Step 5: Open in Browser
Navigate to: http://127.0.0.1:5000

📊 Sample Dataset
The included eco_routes.csv contains a network of 5 locations (A, B, C, D, E) with the following edges:

Source	Target	Distance (km)	Fuel (L)	Emission (kg CO₂)
A	B	5	3	10
A	C	7	4	8
B	C	2	1	3
B	D	3	2	6
C	D	2	1	4
C	E	8	5	9
D	E	4	2	5
B	E	6	3	9
🎮 How to Use
Select Source and Destination: Choose from available locations (A, B, C, D, E)
Set Constraints: Use sliders to set maximum distance and emission limits
Find Route: Click "Find Eco Route" or "Compare with Baseline"
View Results: See both routes visualized with detailed metrics
Download: Export results as CSV for further analysis
🧮 Algorithm Details
Eco-Cost Function
python
eco_cost = ALPHA × distance + BETA × emission + GAMMA × fuel
Default weights:

ALPHA = 0.3 (Distance weight)
BETA = 0.4 (Emission weight - prioritizes eco-friendliness)
GAMMA = 0.3 (Fuel weight)
Fuzzy Logic Rules
Short distance AND Low emission → Good Score (70-100)
Medium distance AND Medium emission → Average Score (40-70)
Long distance OR High emission → Poor Score (0-40)
CSP Constraints
Maximum Distance Constraint
Maximum Emission Constraint
Routes must satisfy both to be feasible
📸 Screenshots for Submission
For your college project submission, capture screenshots of:

Home Page - Main UI with route selection
Dataset Table - The eco_routes.csv content
Route Visualization - Graph showing both routes (green = eco, blue = baseline)
Results Page - Complete metrics comparison
CSV Download - Downloaded results file
Code Snippets:
Fuzzy logic implementation
A* algorithm with eco-cost
CSP constraint checking
🔧 Customization
Modify Weights
Edit the values at the top of app.py:

python
ALPHA = 0.3   # Distance weight
BETA = 0.4    # Emission weight
GAMMA = 0.3   # Fuel weight
Add More Locations
Edit eco_routes.csv to add more edges:

csv
source,target,distance,fuel,emission
F,G,10,6,12
Adjust Fuzzy Rules
Modify the membership functions in the compute_fuzzy_score() function in app.py.

🐛 Troubleshooting
Issue: "No module named 'skfuzzy'"
Solution: Ensure scikit-fuzzy is installed:

bash
pip install scikit-fuzzy
Issue: "Port 5000 already in use"
Solution: Change port in app.py:

python
app.run(debug=True, host='0.0.0.0', port=5001)
Issue: Graph visualization not showing
Solution: Check that the static/ folder exists and is writable.

📝 Key Concepts Demonstrated
✅ A Algorithm* - Pathfinding with custom heuristic ✅ Fuzzy Logic - EcoScore calculation with membership functions ✅ CSP - Constraint satisfaction checking ✅ Graph Theory - NetworkX for network representation ✅ Data Visualization - Matplotlib for route plotting ✅ Web Development - Flask framework ✅ Comparative Analysis - Eco route vs baseline comparison

👨‍💻 For Developers
API Endpoints
GET / - Main page
POST /compute - Process route calculation
GET /download_results - Download CSV results
Testing Different Routes
Try these interesting combinations:

A → E (longest route)
A → B (shortest route)
B → D (medium route)
Adjust constraints to see how CSP validation works!

📄 License
This is a college project demo. Free to use for educational purposes.

🙏 Acknowledgments
Built using open-source libraries:

Flask Web Framework
NetworkX for graph algorithms
scikit-fuzzy for fuzzy logic
Matplotlib for visualization
Made with ❤️ for College Project Demo

🌱 Promoting eco-friendly route planning through AI!


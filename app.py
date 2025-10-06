# app.py
from flask import Flask, render_template, jsonify, request
from flask_swagger_ui import get_swaggerui_blueprint
from datetime import datetime, timedelta
import json
import os
from collections import defaultdict

app = Flask(__name__)

# Configuration
RESULTS_DIR = 'test_results'
os.makedirs(RESULTS_DIR, exist_ok=True)

# Swagger Configuration
SWAGGER_URL = '/api/docs'
API_URL = '/static/swagger.json'
swaggerui_blueprint = get_swaggerui_blueprint(
    SWAGGER_URL,
    API_URL,
    config={'app_name': "Test Reporting Dashboard API"}
)
app.register_blueprint(swaggerui_blueprint, url_prefix=SWAGGER_URL)

# Sample test data generator (simulates pytest results)
def generate_sample_data():
    """Generate sample test data for demonstration"""
    test_categories = {
        'sensor_faults': ['Temperature Sensor', 'Pressure Sensor', 'Humidity Sensor', 'Flow Sensor'],
        'preventive_maintenance': ['Calibration Check', 'Component Wear', 'System Health', 'Performance Degradation'],
        'integration_tests': ['API Integration', 'Database Connection', 'External Service', 'Data Pipeline']
    }
    
    results = []
    test_id = 1
    
    for category, tests in test_categories.items():
        for test_name in tests:
            for i in range(50):  # Generate 50 tests per type
                status = 'passed' if i % 10 != 0 else ('failed' if i % 20 == 0 else 'skipped')
                execution_time = round(0.5 + (i % 5) * 0.3, 2)
                
                results.append({
                    'id': test_id,
                    'name': f'test_{test_name.lower().replace(" ", "_")}_{i+1}',
                    'category': category,
                    'subcategory': test_name,
                    'status': status,
                    'execution_time': execution_time,
                    'timestamp': (datetime.now() - timedelta(hours=i)).isoformat(),
                    'error_message': f'AssertionError: {test_name} threshold exceeded' if status == 'failed' else None,
                    'severity': 'high' if status == 'failed' and 'sensor' in category else 'medium'
                })
                test_id += 1
    
    return results

# Load or generate test data
def load_test_data():
    """Load test results from file or generate sample data"""
    results_file = os.path.join(RESULTS_DIR, 'latest_results.json')
    
    if os.path.exists(results_file):
        with open(results_file, 'r') as f:
            return json.load(f)
    else:
        data = generate_sample_data()
        save_test_data(data)
        return data

def save_test_data(data):
    """Save test results to file"""
    results_file = os.path.join(RESULTS_DIR, 'latest_results.json')
    with open(results_file, 'w') as f:
        json.dump(data, f, indent=2)

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('index.html')

@app.route('/api/test-results', methods=['GET'])
def get_test_results():
    """Get all test results with optional filtering"""
    data = load_test_data()
    
    # Apply filters
    category = request.args.get('category')
    status = request.args.get('status')
    
    if category:
        data = [t for t in data if t['category'] == category]
    if status:
        data = [t for t in data if t['status'] == status]
    
    return jsonify(data)

@app.route('/api/dashboard-stats', methods=['GET'])
def get_dashboard_stats():
    """Get aggregated dashboard statistics"""
    data = load_test_data()
    
    total_tests = len(data)
    passed = sum(1 for t in data if t['status'] == 'passed')
    failed = sum(1 for t in data if t['status'] == 'failed')
    skipped = sum(1 for t in data if t['status'] == 'skipped')
    
    # Category breakdown
    category_stats = defaultdict(lambda: {'passed': 0, 'failed': 0, 'skipped': 0})
    for test in data:
        category_stats[test['category']][test['status']] += 1
    
    # Trend data (last 24 hours)
    trend_data = []
    for hour in range(24):
        hour_start = datetime.now() - timedelta(hours=hour+1)
        hour_end = datetime.now() - timedelta(hours=hour)
        
        hour_tests = [t for t in data if hour_start.isoformat() <= t['timestamp'] < hour_end.isoformat()]
        trend_data.append({
            'hour': hour_start.strftime('%H:00'),
            'passed': sum(1 for t in hour_tests if t['status'] == 'passed'),
            'failed': sum(1 for t in hour_tests if t['status'] == 'failed')
        })
    
    trend_data.reverse()
    
    return jsonify({
        'total_tests': total_tests,
        'passed': passed,
        'failed': failed,
        'skipped': skipped,
        'pass_rate': round((passed / total_tests * 100) if total_tests > 0 else 0, 2),
        'category_stats': dict(category_stats),
        'trend_data': trend_data,
        'critical_failures': [t for t in data if t['status'] == 'failed' and t['severity'] == 'high'][:10]
    })

@app.route('/api/test-results/<int:test_id>', methods=['GET'])
def get_test_detail(test_id):
    """Get detailed information for a specific test"""
    data = load_test_data()
    test = next((t for t in data if t['id'] == test_id), None)
    
    if test:
        return jsonify(test)
    return jsonify({'error': 'Test not found'}), 404

@app.route('/api/refresh-data', methods=['POST'])
def refresh_data():
    """Regenerate sample test data"""
    data = generate_sample_data()
    save_test_data(data)
    return jsonify({'message': 'Data refreshed successfully', 'total_tests': len(data)})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
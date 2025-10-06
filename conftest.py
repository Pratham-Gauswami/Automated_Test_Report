# conftest.py
"""
Pytest configuration and fixtures
"""
import pytest
import json
import os
from datetime import datetime

def pytest_html_report_title(report):
    """Customize HTML report title"""
    report.title = "Sensor Fault Detection Test Report"

@pytest.hookimpl(tryfirst=True)
def pytest_configure(config):
    """Configure pytest"""
    config._metadata = {
        'Project': 'Automated Test Reporting Dashboard',
        'Test Suite': 'Sensor Fault Detection',
        'Environment': 'Development',
        'Python': '3.9+',
        'Timestamp': datetime.now().isoformat()
    }

def pytest_collection_modifyitems(items):
    """Mark slow tests"""
    for item in items:
        if "slow" not in item.keywords:
            item.add_marker(pytest.mark.fast)

@pytest.fixture(scope="session")
def test_results_dir():
    """Create directory for test results"""
    results_dir = "test_results"
    os.makedirs(results_dir, exist_ok=True)
    return results_dir
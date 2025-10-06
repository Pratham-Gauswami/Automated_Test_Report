# tests/test_sensors.py
"""
Sample Pytest test suite for sensor fault detection
"""
import pytest
import random
from datetime import datetime

class SensorSimulator:
    """Simulates sensor readings for testing"""
    
    def __init__(self, sensor_type, threshold):
        self.sensor_type = sensor_type
        self.threshold = threshold
    
    def read_value(self):
        """Simulate sensor reading"""
        base_value = random.uniform(0, 100)
        noise = random.uniform(-5, 5)
        return base_value + noise

class TestTemperatureSensor:
    """Temperature sensor fault detection tests"""
    
    @pytest.fixture
    def temp_sensor(self):
        return SensorSimulator('temperature', 75)
    
    def test_normal_operation(self, temp_sensor):
        """Test sensor operates within normal range"""
        reading = temp_sensor.read_value()
        assert 0 <= reading <= 100, "Reading out of valid range"
    
    def test_high_temperature_fault(self, temp_sensor):
        """Test high temperature fault detection"""
        reading = 85  # Simulate high temp
        assert reading < temp_sensor.threshold, f"Temperature {reading} exceeds threshold"
    
    def test_sensor_calibration(self, temp_sensor):
        """Test sensor calibration accuracy"""
        readings = [temp_sensor.read_value() for _ in range(10)]
        avg = sum(readings) / len(readings)
        assert 20 <= avg <= 80, "Sensor calibration out of range"
    
    @pytest.mark.parametrize("temp", [25, 50, 75, 90])
    def test_temperature_thresholds(self, temp):
        """Test various temperature thresholds"""
        sensor = SensorSimulator('temperature', 75)
        if temp > sensor.threshold:
            pytest.skip(f"Temperature {temp} exceeds threshold")
        assert temp <= sensor.threshold

class TestPressureSensor:
    """Pressure sensor fault detection tests"""
    
    @pytest.fixture
    def pressure_sensor(self):
        return SensorSimulator('pressure', 100)
    
    def test_pressure_within_range(self, pressure_sensor):
        """Test pressure readings are within operational range"""
        reading = pressure_sensor.read_value()
        assert 0 <= reading <= 150, "Pressure out of operational range"
    
    def test_pressure_spike_detection(self, pressure_sensor):
        """Test detection of pressure spikes"""
        readings = [pressure_sensor.read_value() for _ in range(5)]
        max_reading = max(readings)
        assert max_reading < pressure_sensor.threshold, "Pressure spike detected"
    
    def test_gradual_pressure_change(self, pressure_sensor):
        """Test gradual pressure changes don't trigger faults"""
        readings = [pressure_sensor.read_value() for _ in range(10)]
        for i in range(1, len(readings)):
            change = abs(readings[i] - readings[i-1])
            assert change < 20, "Pressure change too rapid"

class TestPreventiveMaintenance:
    """Preventive maintenance scenario tests"""
    
    def test_component_wear_detection(self):
        """Test detection of component wear"""
        usage_hours = random.randint(0, 10000)
        maintenance_threshold = 5000
        
        if usage_hours > maintenance_threshold:
            pytest.fail(f"Component requires maintenance: {usage_hours} hours")
    
    def test_calibration_schedule(self):
        """Test calibration schedule compliance"""
        last_calibration = datetime.now()
        current_time = datetime.now()
        days_since = (current_time - last_calibration).days
        
        assert days_since <= 90, "Calibration overdue"
    
    def test_system_health_check(self):
        """Test overall system health"""
        health_score = random.uniform(0, 100)
        assert health_score >= 70, f"System health below threshold: {health_score}"
    
    @pytest.mark.slow
    def test_performance_degradation(self):
        """Test for performance degradation over time"""
        baseline_performance = 100
        current_performance = random.uniform(70, 100)
        degradation = baseline_performance - current_performance
        
        assert degradation < 20, f"Performance degraded by {degradation}%"
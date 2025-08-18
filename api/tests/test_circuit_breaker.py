"""
Test circuit breaker implementation
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import time
from app.core.circuit_breaker import (
    CircuitBreaker,
    CircuitBreakerConfig,
    CircuitState,
    CircuitOpenError,
    get_circuit_breaker
)


def test_circuit_breaker_basic():
    """Test basic circuit breaker functionality"""
    config = CircuitBreakerConfig(
        failure_threshold=2,
        recovery_timeout=1,
        success_threshold=1
    )
    breaker = CircuitBreaker("test", config)
    
    # Initial state should be CLOSED
    assert breaker.state == CircuitState.CLOSED
    
    # Successful call
    def success_func():
        return "success"
    
    result = breaker.call(success_func)
    assert result == "success"
    assert breaker.state == CircuitState.CLOSED
    
    print("✓ Circuit breaker basic functionality works")


def test_circuit_opens_on_failures():
    """Test that circuit opens after threshold failures"""
    config = CircuitBreakerConfig(
        failure_threshold=2,
        recovery_timeout=1
    )
    breaker = CircuitBreaker("test_failures", config)
    
    def failing_func():
        raise Exception("Test failure")
    
    # First failure
    try:
        breaker.call(failing_func)
    except Exception:
        pass
    assert breaker.state == CircuitState.CLOSED
    
    # Second failure - should open circuit
    try:
        breaker.call(failing_func)
    except Exception:
        pass
    assert breaker.state == CircuitState.OPEN
    
    # Circuit is open - should raise CircuitOpenError
    try:
        breaker.call(failing_func)
        assert False, "Should have raised CircuitOpenError"
    except CircuitOpenError:
        pass
    
    print("✓ Circuit opens correctly on failures")


def test_circuit_recovery():
    """Test circuit recovery after timeout"""
    config = CircuitBreakerConfig(
        failure_threshold=1,
        recovery_timeout=0.5,  # 500ms
        success_threshold=1
    )
    breaker = CircuitBreaker("test_recovery", config)
    
    def failing_func():
        raise Exception("Test failure")
    
    def success_func():
        return "success"
    
    # Open the circuit
    try:
        breaker.call(failing_func)
    except Exception:
        pass
    assert breaker.state == CircuitState.OPEN
    
    # Wait for recovery timeout
    time.sleep(0.6)
    
    # Should be HALF_OPEN now
    assert breaker.state == CircuitState.HALF_OPEN
    
    # Successful call should close circuit
    result = breaker.call(success_func)
    assert result == "success"
    assert breaker.state == CircuitState.CLOSED
    
    print("✓ Circuit recovery works correctly")


def test_singleton_circuit_breakers():
    """Test that get_circuit_breaker returns singleton instances"""
    breaker1 = get_circuit_breaker("test_service")
    breaker2 = get_circuit_breaker("test_service")
    
    assert breaker1 is breaker2
    
    breaker3 = get_circuit_breaker("other_service")
    assert breaker3 is not breaker1
    
    print("✓ Circuit breaker singleton pattern works")


def main():
    """Run all circuit breaker tests"""
    print("\n=== Testing Circuit Breaker Implementation ===\n")
    
    try:
        test_circuit_breaker_basic()
        test_circuit_opens_on_failures()
        test_circuit_recovery()
        test_singleton_circuit_breakers()
        
        print("\n✅ All circuit breaker tests passed!\n")
        return 0
    except AssertionError as e:
        print(f"\n❌ Test failed: {e}\n")
        return 1
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}\n")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit(main())
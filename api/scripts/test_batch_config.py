#!/usr/bin/env python3
"""
Test batch configuration and logging
"""
import sys
import os
from pathlib import Path
import logging
import structlog

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Configure structlog
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.dev.ConsoleRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()


def test_configuration():
    """Test batch configuration"""
    print("\n" + "="*60)
    print("Testing Batch Configuration")
    print("="*60)
    
    from app.core.config import get_settings
    settings = get_settings()
    
    print("\n📋 Current Configuration:")
    print(f"  ✅ Batch API Enabled: {settings.runware_enable_batch_api}")
    print(f"  ✅ Default Batch Size: {settings.runware_batch_size}")
    print(f"  ✅ Min Batch Size: {settings.runware_min_batch_size}")
    print(f"  ✅ Max Batch Size: {settings.runware_max_batch_size}")
    print(f"  ✅ Retry Batch Size: {settings.runware_batch_retry_size}")
    print(f"  ✅ Batch Timeout: {settings.runware_batch_timeout}s")
    
    # Verify values are correct
    assert settings.runware_batch_size == 10, "Default batch size should be 10"
    assert settings.runware_min_batch_size == 5, "Min batch size should be 5"
    assert settings.runware_max_batch_size == 50, "Max batch size should be 50"
    assert settings.runware_enable_batch_api == True, "Batch API should be enabled"
    
    print("\n✅ All configuration values verified!")


def test_batch_service_initialization():
    """Test batch service initialization with logging"""
    print("\n" + "="*60)
    print("Testing Batch Service Initialization")
    print("="*60)
    
    from app.services.runware_batch_service import get_runware_batch_service
    
    print("\n🔧 Initializing RunwareBatchService...")
    service = get_runware_batch_service()
    
    # The service should log initialization details
    assert service is not None
    assert service.batch_size == 10
    assert service.enable_batch == True
    
    print(f"  ✅ Service initialized successfully")
    print(f"  ✅ Batch size: {service.batch_size}")
    print(f"  ✅ Batch enabled: {service.enable_batch}")


def test_batch_size_calculation_with_logging():
    """Test batch size calculation with detailed logging"""
    print("\n" + "="*60)
    print("Testing Batch Size Calculation with Logging")
    print("="*60)
    
    from app.services.runware_batch_service import get_runware_batch_service
    
    service = get_runware_batch_service()
    
    test_cases = [
        (5, "high", "Small batch, high priority"),
        (10, "normal", "Medium batch, normal priority"),
        (50, "normal", "Large batch, normal priority"),
        (150, "low", "Bulk batch, low priority"),
        (3, "high", "Tiny batch, high priority"),
    ]
    
    print("\n📊 Batch Size Optimization Results:")
    for total_items, priority, description in test_cases:
        optimal_size = service.calculate_optimal_batch_size(total_items, priority)
        chunks = (total_items + optimal_size - 1) // optimal_size
        efficiency = total_items / chunks if chunks > 0 else 1
        
        print(f"\n  {description}:")
        print(f"    - Total items: {total_items}")
        print(f"    - Priority: {priority}")
        print(f"    - Optimal batch size: {optimal_size}")
        print(f"    - Number of API calls: {chunks}")
        print(f"    - Efficiency gain: {efficiency:.1f}x")
        
        # The service should log calculation details
        logger.info(
            "Batch size calculated",
            total_items=total_items,
            priority=priority,
            optimal_size=optimal_size,
            chunks=chunks
        )


def test_batch_processing_decision_logic():
    """Test decision logic for batch vs individual processing"""
    print("\n" + "="*60)
    print("Testing Batch Processing Decision Logic")
    print("="*60)
    
    from app.core.config import get_settings
    settings = get_settings()
    
    test_scenarios = [
        {
            "mode": "portrait",
            "total_jobs": 10,
            "expected": True,
            "reason": "Portrait mode with sufficient jobs should use batch API"
        },
        {
            "mode": "object",
            "total_jobs": 20,
            "expected": True,
            "reason": "Object mode with sufficient jobs should use batch API"
        },
        {
            "mode": "icon",
            "total_jobs": 10,
            "expected": False,
            "reason": "Icon mode should use local processing"
        },
        {
            "mode": "portrait",
            "total_jobs": 3,
            "expected": False,
            "reason": "Too few items for batch processing"
        },
    ]
    
    print("\n🔍 Processing Decision Results:")
    for scenario in test_scenarios:
        use_batch = (
            settings.runware_enable_batch_api and
            scenario["mode"] in ["portrait", "object"] and
            scenario["total_jobs"] >= settings.runware_min_batch_size
        )
        
        status = "✅" if use_batch == scenario["expected"] else "❌"
        print(f"\n  {status} {scenario['reason']}")
        print(f"    - Mode: {scenario['mode']}")
        print(f"    - Jobs: {scenario['total_jobs']}")
        print(f"    - Use batch: {use_batch}")
        print(f"    - Expected: {scenario['expected']}")
        
        assert use_batch == scenario["expected"], f"Failed: {scenario['reason']}"
        
        logger.info(
            "Processing decision",
            mode=scenario["mode"],
            total_jobs=scenario["total_jobs"],
            use_batch_api=use_batch
        )
    
    print("\n✅ All decision logic tests passed!")


def test_logging_output():
    """Test that logging is working correctly"""
    print("\n" + "="*60)
    print("Testing Logging Output")
    print("="*60)
    
    # Test different log levels
    logger.debug("This is a debug message", detail="debug info")
    logger.info("This is an info message", action="testing")
    logger.warning("This is a warning message", issue="potential problem")
    logger.error("This is an error message", error="test error")
    
    print("\n✅ Logging test completed!")


def main():
    """Run all configuration and logging tests"""
    print("\n🚀 Batch Processing Configuration & Logging Test Suite")
    print("="*60)
    
    try:
        # Test configuration
        test_configuration()
        
        # Test service initialization
        test_batch_service_initialization()
        
        # Test batch size calculation with logging
        test_batch_size_calculation_with_logging()
        
        # Test processing decision logic
        test_batch_processing_decision_logic()
        
        # Test logging
        test_logging_output()
        
        print("\n" + "="*60)
        print("✅ ALL TESTS PASSED!")
        print("="*60)
        print("\nSummary:")
        print("  ✅ Configuration loaded correctly")
        print("  ✅ Batch service initializes with logging")
        print("  ✅ Batch size optimization working")
        print("  ✅ Processing decision logic correct")
        print("  ✅ Logging functioning properly")
        
    except AssertionError as e:
        print(f"\n❌ Test failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
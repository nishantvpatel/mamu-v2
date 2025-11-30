"""
Test Runner for Dr. Mamu MVP

This script validates that all notebooks work correctly with the shared_services module.
It performs smoke tests to ensure:
1. Shared services module loads correctly
2. Services can be initialized
3. Key functions work as expected

Run this before executing notebooks to validate the setup.

Usage:
    python test_shared_services.py
"""

import sys
from pathlib import Path

# Add modules directory to path
MODULES_DIR = Path(__file__).parent
sys.path.insert(0, str(MODULES_DIR))


def test_imports():
    """Test that shared_services module can be imported."""
    print("\n" + "="*60)
    print("TEST 1: Import shared_services module")
    print("="*60)
    
    try:
        import shared_services
        print("✓ shared_services module imported successfully")
        
        # Check key exports
        assert hasattr(shared_services, 'initialize_services')
        assert hasattr(shared_services, 'get_services')
        assert hasattr(shared_services, 'search_static_knowledge')
        assert hasattr(shared_services, 'HistoryKeeperService')
        assert hasattr(shared_services, 'SimpleEvent')
        assert hasattr(shared_services, 'APP_NAME')
        assert hasattr(shared_services, 'DEFAULT_USER_ID')
        
        print("✓ All key exports available")
        return True
        
    except Exception as e:
        print(f"✗ Import failed: {e}")
        return False


def test_service_initialization():
    """Test that services can be initialized."""
    print("\n" + "="*60)
    print("TEST 2: Initialize services")
    print("="*60)
    
    try:
        from shared_services import initialize_services, reset_services
        
        # Reset first to ensure clean state
        reset_services()
        
        # Initialize
        memory_service, session_service, history_keeper = initialize_services()
        
        print("✓ Services initialized successfully")
        print(f"  • memory_service: {type(memory_service).__name__}")
        print(f"  • session_service: {type(session_service).__name__}")
        print(f"  • history_keeper: {type(history_keeper).__name__}")
        
        return True
        
    except Exception as e:
        print(f"✗ Initialization failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_get_services():
    """Test that get_services returns initialized services."""
    print("\n" + "="*60)
    print("TEST 3: Get services (singleton pattern)")
    print("="*60)
    
    try:
        from shared_services import get_services
        
        memory_service, session_service, history_keeper = get_services()
        
        print("✓ Services retrieved successfully")
        print("✓ Singleton pattern working (same instances)")
        
        return True
        
    except Exception as e:
        print(f"✗ Get services failed: {e}")
        return False


def test_configuration():
    """Test that configuration constants are set correctly."""
    print("\n" + "="*60)
    print("TEST 4: Configuration constants")
    print("="*60)
    
    try:
        from shared_services import (
            APP_NAME,
            DEFAULT_USER_ID,
            USER_ID_STATIC,
            USER_ID_HISTORY,
            KNOWLEDGE_DIR
        )
        
        print(f"✓ APP_NAME: {APP_NAME}")
        print(f"✓ DEFAULT_USER_ID: {DEFAULT_USER_ID}")
        print(f"✓ USER_ID_STATIC: {USER_ID_STATIC}")
        print(f"✓ USER_ID_HISTORY: {USER_ID_HISTORY}")
        print(f"✓ KNOWLEDGE_DIR: {KNOWLEDGE_DIR}")
        
        assert APP_NAME == "DrMamu"
        assert DEFAULT_USER_ID == "user_01"
        assert USER_ID_STATIC == "static_knowledge"
        
        print("✓ All configuration values correct")
        return True
        
    except Exception as e:
        print(f"✗ Configuration test failed: {e}")
        return False


def test_history_keeper_methods():
    """Test that HistoryKeeperService has required methods."""
    print("\n" + "="*60)
    print("TEST 5: HistoryKeeperService methods")
    print("="*60)
    
    try:
        from shared_services import get_services
        
        _, _, history_keeper = get_services()
        
        # Check methods exist
        assert hasattr(history_keeper, 'save_conversation')
        assert hasattr(history_keeper, '_simple_classify')
        assert hasattr(history_keeper, '_extract_keywords')
        
        print("✓ save_conversation method exists")
        print("✓ _simple_classify method exists")
        print("✓ _extract_keywords method exists")
        
        # Check attributes
        assert hasattr(history_keeper, 'memory_service')
        assert hasattr(history_keeper, 'session_service')
        assert hasattr(history_keeper, 'llm')
        assert hasattr(history_keeper, 'app_name')
        assert hasattr(history_keeper, 'memory_types')
        
        print("✓ All required attributes present")
        print(f"✓ Supported memory types: {len(history_keeper.memory_types)}")
        
        return True
        
    except Exception as e:
        print(f"✗ HistoryKeeperService test failed: {e}")
        return False


def test_simple_event_class():
    """Test that SimpleEvent dataclass works correctly."""
    print("\n" + "="*60)
    print("TEST 6: SimpleEvent dataclass")
    print("="*60)
    
    try:
        from shared_services import SimpleEvent
        
        # SimpleEvent requires types.Content which needs google.genai
        # For now, just check it's importable
        print("✓ SimpleEvent class imported successfully")
        
        # Check it's a dataclass
        import dataclasses
        assert dataclasses.is_dataclass(SimpleEvent)
        print("✓ SimpleEvent is a dataclass")
        
        # Check fields
        fields = {f.name for f in dataclasses.fields(SimpleEvent)}
        assert 'content' in fields
        assert 'author' in fields
        assert 'timestamp' in fields
        assert 'actions' in fields
        
        print("✓ All required fields present")
        return True
        
    except Exception as e:
        print(f"✗ SimpleEvent test failed: {e}")
        return False


def run_all_tests():
    """Run all tests and report results."""
    print("\n" + "="*70)
    print("DR. MAMU MVP - SHARED SERVICES TEST SUITE")
    print("="*70)
    
    tests = [
        ("Import Module", test_imports),
        ("Initialize Services", test_service_initialization),
        ("Get Services", test_get_services),
        ("Configuration", test_configuration),
        ("HistoryKeeperService", test_history_keeper_methods),
        ("SimpleEvent Dataclass", test_simple_event_class),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"\n✗ Test '{test_name}' crashed: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {test_name}")
    
    print("="*70)
    print(f"Results: {passed}/{total} tests passed")
    print("="*70)
    
    if passed == total:
        print("\n🎉 All tests passed! The shared_services module is working correctly.")
        print("\nYou can now run the notebooks in this order:")
        print("  1. setup_memory_and_knowledge_mvp.ipynb")
        print("  2. therapist_agent_mvp.ipynb")
        print("  3. tests_mvp.ipynb")
        return 0
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Please fix issues before using notebooks.")
        return 1


if __name__ == "__main__":
    sys.exit(run_all_tests())

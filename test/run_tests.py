#!/usr/bin/env python3
"""
Test runner script - runs all tests
"""
import sys
import subprocess
from pathlib import Path

def run_test(script_name, description):
    """Run a test script and report results"""
    print(f"\n{'='*50}")
    print(f"Running: {description}")
    print(f"{'='*50}")

    try:
        # Change to parent directory since test scripts are in test/ subfolder
        parent_dir = Path(__file__).parent.parent

        # Use venv python
        venv_python = parent_dir / "venv" / "bin" / "python"
        if not venv_python.exists():
            venv_python = sys.executable  # Fallback to current python

        result = subprocess.run(
            [str(venv_python), script_name],
            cwd=parent_dir,
            capture_output=True,
            text=True,
            timeout=300  # 5 minute timeout
        )

        if result.returncode == 0:
            print(f"✅ {description} PASSED")
            print(result.stdout.split('\n')[-3:])  # Show last few lines
            return True
        else:
            print(f"❌ {description} FAILED")
            print("STDOUT:", result.stdout[-500:])  # Last 500 chars
            print("STDERR:", result.stderr[-500:])  # Last 500 chars
            return False

    except subprocess.TimeoutExpired:
        print(f"⏰ {description} TIMED OUT")
        return False
    except Exception as e:
        print(f"💥 {description} ERROR: {e}")
        return False

def main():
    """Run all tests"""
    print("🧪 Running PDF Processing Tests")
    print("=" * 60)

    tests = [
        ("test/test_api.py", "API Connectivity Test"),
        ("simple_extract.py", "Simple PDF Extraction Test"),
    ]

    passed = 0
    total = len(tests)

    for script, description in tests:
        if run_test(script, description):
            passed += 1

    print(f"\n{'='*60}")
    print(f"Test Results: {passed}/{total} tests passed")

    if passed == total:
        print("🎉 All tests passed!")
        return 0
    else:
        print("⚠️  Some tests failed")
        return 1

if __name__ == '__main__':
    sys.exit(main())
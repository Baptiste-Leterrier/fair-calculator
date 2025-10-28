#!/usr/bin/env python3
"""
Test script to verify FAIR Calculator installation
Run this to check if all dependencies are installed correctly
"""

import sys

def test_imports():
    """Test that all required packages can be imported"""
    print("Testing package imports...")

    packages = {
        'flask': 'Flask',
        'numpy': 'NumPy',
        'scipy': 'SciPy',
        'pandas': 'Pandas',
        'plotly': 'Plotly',
        'reportlab': 'ReportLab',
        'pydantic': 'Pydantic',
    }

    failed = []

    for package, name in packages.items():
        try:
            __import__(package)
            print(f"  ✓ {name}")
        except ImportError as e:
            print(f"  ✗ {name} - {e}")
            failed.append(package)

    if failed:
        print(f"\n❌ Failed to import: {', '.join(failed)}")
        print(f"\nInstall missing packages with:")
        print(f"  pip install {' '.join(failed)}")
        return False

    print("\n✓ All packages installed correctly!")
    return True


def test_fair_engine():
    """Test the FAIR calculation engine"""
    print("\nTesting FAIR calculation engine...")

    try:
        from app.calculations import FAIRCalculator, DistributionParams

        # Create simple test
        calc = FAIRCalculator(iterations=1000)

        # Test distribution generation
        dist = DistributionParams(
            dist_type='beta_pert',
            min_val=1.0,
            most_likely=5.0,
            max_val=10.0
        )

        samples = calc.generate_distribution(dist, 100)

        if len(samples) == 100:
            print("  ✓ FAIR engine working correctly")
            print(f"    Sample mean: {samples.mean():.2f} (expected ~5.0)")
            return True
        else:
            print("  ✗ FAIR engine test failed")
            return False

    except Exception as e:
        print(f"  ✗ Error: {e}")
        return False


def test_models():
    """Test data models"""
    print("\nTesting data models...")

    try:
        from app.models import RiskScenario, Distribution, DistributionType, ThreatType, LossType

        # Create a simple scenario
        scenario = RiskScenario(
            name="Test Scenario",
            asset="Test Asset",
            threat_type=ThreatType.EXTERNAL_ATTACKER,
            loss_type=LossType.CONFIDENTIALITY,
            tef=Distribution(
                dist_type=DistributionType.BETA_PERT,
                min_val=1.0,
                most_likely=5.0,
                max_val=10.0
            ),
            susceptibility=Distribution(
                dist_type=DistributionType.BETA_PERT,
                min_val=0.1,
                most_likely=0.2,
                max_val=0.3
            )
        )

        print("  ✓ Data models working correctly")
        print(f"    Created scenario: {scenario.name}")
        return True

    except Exception as e:
        print(f"  ✗ Error: {e}")
        return False


def main():
    """Run all tests"""
    print("="*60)
    print("FAIR Calculator Installation Test")
    print("="*60)

    tests = [
        test_imports(),
        test_fair_engine(),
        test_models()
    ]

    print("\n" + "="*60)

    if all(tests):
        print("✓ All tests passed! Installation is complete.")
        print("\nYou can now run the application with:")
        print("  python run.py")
        print("\nThen open: http://localhost:5000")
        return 0
    else:
        print("✗ Some tests failed. Please check the errors above.")
        return 1


if __name__ == '__main__':
    sys.exit(main())

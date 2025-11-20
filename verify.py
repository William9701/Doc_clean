"""
Verification script to check project completeness
Runs without external dependencies
"""

import os
from pathlib import Path


def check_file_exists(filepath, description):
    """Check if a file exists"""
    exists = os.path.exists(filepath)
    status = "[OK]" if exists else "[MISSING]"
    print(f"{status} {description}: {filepath}")
    return exists


def count_lines(filepath):
    """Count lines in a file"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return len(f.readlines())
    except:
        return 0


def main():
    print("\n" + "="*60)
    print("PROJECT VERIFICATION - Kramasoft Assignment")
    print("="*60 + "\n")

    root = Path(__file__).parent
    all_good = True

    # Check core documentation
    print("CORE DOCUMENTATION:")
    docs = [
        ("ASSIGNMENT_ANSWERS.md", "Main assignment submission"),
        ("README.md", "Project overview"),
        ("START_HERE.md", "Quick start guide"),
        ("QUICKSTART.md", "Setup instructions"),
        ("requirements.txt", "Dependencies"),
    ]

    for filepath, desc in docs:
        all_good &= check_file_exists(root / filepath, desc)

    # Check source code
    print("\nSOURCE CODE MODULES:")
    modules = [
        ("src/classification/classifier.py", "Classification module"),
        ("src/trimming/trimmer.py", "Trimming module"),
        ("src/extraction/extractor.py", "Extraction module"),
        ("src/api/main.py", "FastAPI application"),
    ]

    for filepath, desc in modules:
        all_good &= check_file_exists(root / filepath, desc)

    # Check tests
    print("\nTESTS:")
    tests = [
        ("tests/test_classifier.py", "Classifier tests"),
        ("tests/test_extractor.py", "Extractor tests"),
    ]

    for filepath, desc in tests:
        all_good &= check_file_exists(root / filepath, desc)

    # Check documentation
    print("\nTECHNICAL DOCUMENTATION:")
    tech_docs = [
        ("docs/RESEARCH_SOLUTIONS.md", "Research document"),
        ("docs/ARCHITECTURE.md", "Architecture guide"),
        ("docs/API_GUIDE.md", "API documentation"),
    ]

    for filepath, desc in tech_docs:
        all_good &= check_file_exists(root / filepath, desc)

    # Check demo
    print("\nDEMO & EXAMPLES:")
    all_good &= check_file_exists(root / "demo.py", "Demo script")

    # Count statistics
    print("\n" + "="*60)
    print("PROJECT STATISTICS")
    print("="*60)

    python_files = list(root.glob("**/*.py"))
    md_files = list(root.glob("**/*.md"))

    python_lines = sum(count_lines(f) for f in python_files)
    md_lines = sum(count_lines(f) for f in md_files)

    print(f"\nPython Files: {len(python_files)}")
    print(f"   Total Lines: {python_lines:,}")

    print(f"\nDocumentation Files: {len(md_files)}")
    print(f"   Total Lines: {md_lines:,}")

    print(f"\nTotal Project Files: {len(python_files) + len(md_files)}")

    # Key modules
    print("\nCore Module Sizes:")
    for filepath, desc in modules:
        full_path = root / filepath
        if full_path.exists():
            lines = count_lines(full_path)
            print(f"   {filepath}: {lines} lines")

    # Documentation
    print("\nDocumentation Sizes:")
    for filepath, desc in tech_docs:
        full_path = root / filepath
        if full_path.exists():
            lines = count_lines(full_path)
            print(f"   {filepath}: {lines} lines")

    # Final verdict
    print("\n" + "="*60)
    if all_good:
        print("[SUCCESS] PROJECT COMPLETE - All files present!")
        print("\nReady for submission to Kramasoft!")
        print("\nNext Steps:")
        print("   1. Read ASSIGNMENT_ANSWERS.md (main submission)")
        print("   2. Install: pip install -r requirements.txt")
        print("   3. Run demo: python demo.py")
        print("   4. Start API: python -m uvicorn src.api.main:app --reload")
    else:
        print("[ERROR] Some files are missing - please review")

    print("="*60 + "\n")

    return all_good


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)

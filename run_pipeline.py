import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

SCRIPTS = [
    "data_ingestion.py",
    "clean_and_load.py",
]


def run_step(script_name: str) -> None:
    """Execute a single pipeline script and stop on failure."""
    script_path = BASE_DIR / script_name
    if not script_path.exists():
        raise FileNotFoundError(f"Missing script: {script_path}")

    print(f"\n=== Running {script_name} ===")
    result = subprocess.run(
        [sys.executable, str(script_path)],
        cwd=BASE_DIR,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(f"{script_name} failed with exit code {result.returncode}")
    print(f"=== Completed {script_name} ===")


def main() -> None:
    """Run the full Mutual Fund Analytics ETL pipeline."""
    for script in SCRIPTS:
        run_step(script)
    print("\nPipeline completed successfully.")


if __name__ == "__main__":
    main()
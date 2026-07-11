from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from apps.api.database import run_migrations, seed_initial_data


if __name__ == "__main__":
    migrations = run_migrations()
    print(f"Applied migrations: {[str(path) for path in migrations]}")
    result = seed_initial_data()
    print(f"Seeded initial data: {result}")

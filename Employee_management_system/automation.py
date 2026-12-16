
import shutil
from pathlib import Path
from datetime import datetime

DATA_DIR = Path("data")
BACKUP_DIR = Path("backups")


def backup_data():

    BACKUP_DIR.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime(
        "%Y-%m-%d_%H-%M-%S"
    )

    backup_folder = BACKUP_DIR / timestamp

    backup_folder.mkdir()

    if not DATA_DIR.exists():
        print("Data folder does not exist.")
        return

    files = list(DATA_DIR.glob("*.csv"))

    for file in files:

        shutil.copy2(
            file,
            backup_folder / file.name
        )

    print("Automatic backup completed!")
    print(f"Backup location: {backup_folder}")


if __name__ == "__main__":
    backup_data()

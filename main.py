
import json
from pathlib import Path

from src.extractor import extract_resume_data


DATA_DIR = Path("data")

RESUME_FILES = [
    "messy_resume.txt",
    "empty_resume.txt"
]


def main():

    print("=" * 60)
    print("AI RESUME ANALYZER - VALIDATION AND RETRY")
    print("=" * 60)

    for filename in RESUME_FILES:

        file_path = DATA_DIR / filename

        print(f"\nProcessing: {filename}")
        print("-" * 60)

        if not file_path.exists():
            print(f"File not found: {file_path}")
            continue

        resume_text = file_path.read_text(encoding="utf-8")

        result = extract_resume_data(
            resume_text=resume_text,
            filename=filename
        )

        print("\nFinal Result:")
        print(json.dumps(result, indent=4, ensure_ascii=False))


if __name__ == "__main__":
    main()

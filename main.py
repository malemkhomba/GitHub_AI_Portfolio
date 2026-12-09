import sys
from uploader import run_uploader

def main() -> None:
    """Entry point to initiate agent generation and content uploading."""
    try:
        print("Starting process to generate agents and upload content to GitHub...")
        run_uploader()
        print("Process completed successfully.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
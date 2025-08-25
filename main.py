import sys
import subprocess


def chunk_list(lst, chunk_size):
    """Yield successive chunk_size-sized chunks from lst."""
    for i in range(0, len(lst), chunk_size):
        yield lst[i:i + chunk_size]


def run_salt_command(minion_str, chunk_idx):
    """Execute command to OS and append stdout/stderr to files."""
    cmd = ["salt", "-L", minion_str, "network.connect", "google.com", "80", "--out=json"]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True)
        with open("salt_stdout.log", "a", encoding="utf-8") as f_out:
            f_out.write(f"{result.stdout}\n")
        with open("salt_stderr.log", "a", encoding="utf-8") as f_err:
            f_err.write(f"Chunk {chunk_idx}:\n{result.stderr}\n")
    except Exception as exc:
        print(f"Error running command: {exc}")


def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py <minion_id_file> [chunk_size]")
        sys.exit(1)

    minion_file = sys.argv[1]
    try:
        chunk_size = int(sys.argv[2]) if len(sys.argv) > 2 else 100
    except ValueError:
        print("Chunk size must be an integer.")
        sys.exit(1)

    try:
        with open(minion_file, "r", encoding="utf-8") as f:
            minion_ids = [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        print(f"File not found: {minion_file}")
        sys.exit(1)

    for idx, chunk in enumerate(chunk_list(minion_ids, chunk_size)):
        minion_str = ",".join(chunk)
        run_salt_command(minion_str, idx)


if __name__ == "__main__":
    main()
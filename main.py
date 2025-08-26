# -*- coding: utf-8 -*-
from __future__ import print_function  # cho cú pháp print(...) trên Py2.6
import sys
import subprocess
import codecs


def chunk_list(lst, chunk_size):
    """Yield successive chunk_size-sized chunks from lst."""
    # Phòng lỗi chunk_size <= 0 trên Py2
    if chunk_size is None or int(chunk_size) <= 0:
        chunk_size = 100
    for i in range(0, len(lst), int(chunk_size)):
        yield lst[i:i + int(chunk_size)]


def _safe_decode(b):
    """Decode bytes về unicode UTF-8 an toàn trên Py2.6."""
    try:
        return b.decode('utf-8', 'replace')
    except Exception:
        # Trong trường hợp b không phải bytes (đã là unicode) thì trả lại
        return b


def run_salt_command(minion_str, chunk_idx):
    """Execute command to OS and append stdout/stderr to files."""
    cmd = ["salt", "-L", minion_str, "network.connect", "google.com", "80", "--out=json"]

    try:
        # Dùng Popen + communicate trên Py2.6
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        out_b, err_b = proc.communicate()

        out_s = _safe_decode(out_b)
        err_s = _safe_decode(err_b)

        # Dùng codecs.open để ghi UTF-8 trên Py2.6
        with codecs.open("salt_stdout.log", "a", encoding="utf-8") as f_out:
            f_out.write(out_s + u"\n")

        with codecs.open("salt_stderr.log", "a", encoding="utf-8") as f_err:
            f_err.write(u"Chunk {0}:\n{1}\n".format(chunk_idx, err_s))

        # Nếu muốn, có thể kiểm tra mã thoát:
        # if proc.returncode != 0:
        #     print("Command exited with code", proc.returncode)

    except Exception as exc:
        print("Error running command: {0}".format(exc))


def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py <minion_id_file> [chunk_size]")
        sys.exit(1)

    minion_file = sys.argv[1]

    # Parse chunk_size (mặc định 100)
    if len(sys.argv) > 2:
        try:
            chunk_size = int(sys.argv[2])
        except Exception:
            print("Chunk size must be an integer.")
            sys.exit(1)
    else:
        chunk_size = 100

    # Đọc danh sách minion IDs (UTF-8)
    try:
        with codecs.open(minion_file, "r", encoding="utf-8") as f:
            minion_ids = [line.strip() for line in f if line.strip()]
    except IOError:
        print("File not found: {0}".format(minion_file))
        sys.exit(1)

    for idx, chunk in enumerate(chunk_list(minion_ids, chunk_size)):
        minion_str = ",".join(chunk)
        run_salt_command(minion_str, idx)


if __name__ == "__main__":
    main()

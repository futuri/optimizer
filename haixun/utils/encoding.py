import glob
import os
from typing import Iterable, List


class EncodingUtils:
    @staticmethod
    def encode_to_utf8(folder):
        if not folder:
            return

        if isinstance(folder, (list, tuple, set)):
            folders: Iterable[str] = folder
        else:
            folders = [folder]

        files_to_process: List[str] = []
        for item in folders:
            if not item:
                continue
            normalized = os.path.normpath(item)
            if not os.path.isdir(normalized):
                continue
            for name in os.listdir(normalized):
                candidate = os.path.join(normalized, name)
                if os.path.isfile(candidate) and name.lower().endswith(".nc"):
                    files_to_process.append(candidate)

        for path in files_to_process:
            if not os.path.isfile(path):
                continue
            try:
                with open(path, "rb") as source:
                    raw_data = source.read()
                try:
                    text = raw_data.decode("utf-8-sig")
                except UnicodeDecodeError:
                    # Fallback avoids data loss when file is not UTF-8 based.
                    text = raw_data.decode("latin-1")
                with open(path, "w", encoding="utf-8", newline="") as target:
                    target.write(text)
            except (OSError, UnicodeError):
                continue

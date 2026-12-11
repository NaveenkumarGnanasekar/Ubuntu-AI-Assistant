import os
import platform
import shutil
from pathlib import Path


HOME = Path.home()

EXCLUDED_DIRS = {
    ".ssh",
    ".gnupg",
    ".aws",
    ".cache",
    "__pycache__",
    "node_modules",
    ".venv"
}


# 1. List files and folders
def list_directory(path="~"):

    directory = Path(path).expanduser().resolve()

    # Restrict access to the home directory
    if not directory.is_relative_to(HOME.resolve()):
        return "Access restricted to your home directory."

    if not directory.is_dir():
        return "Directory does not exist."

    results = []

    try:
        for item in sorted(directory.iterdir()):
            if item.name in EXCLUDED_DIRS:
                continue

            item_type = "DIR" if item.is_dir() else "FILE"
            results.append(f"[{item_type}] {item.name}")

    except PermissionError:
        return "Permission denied."

    return "\n".join(results) if results else "Directory is empty."


# 2. Search for files
def search_files(extension=None, keyword=None):

    results = []

    for root, dirs, files in os.walk(HOME):

        # Skip sensitive and unnecessary folders
        dirs[:] = [
            d for d in dirs
            if d not in EXCLUDED_DIRS
        ]

        for filename in files:

            if extension and not filename.lower().endswith(extension.lower()):
                continue

            if keyword and keyword.lower() not in filename.lower():
                continue

            results.append(str(Path(root) / filename))

            if len(results) >= 100:
                return "\n".join(results) + "\nSearch limited to 100 results."

    return "\n".join(results) if results else "No matching files found."


# 3. Get Ubuntu system information
def system_info():

    disk = shutil.disk_usage("/")

    info = {
        "Operating System": platform.system(),
        "OS Version": platform.version(),
        "Architecture": platform.machine(),
        "Python Version": platform.python_version(),
        "Home Directory": str(HOME),
        "Disk Total": f"{disk.total / (1024**3):.2f} GB",
        "Disk Used": f"{disk.used / (1024**3):.2f} GB",
        "Disk Free": f"{disk.free / (1024**3):.2f} GB"
    }

    # Read RAM information from Ubuntu
    try:
        with open("/proc/meminfo", "r") as file:
            for line in file:
                if line.startswith(("MemTotal:", "MemAvailable:")):
                    key, value = line.split(":", 1)
                    info[key] = value.strip()

    except OSError:
        info["RAM"] = "Unable to retrieve RAM information."

    return "\n".join(
        f"{key}: {value}"
        for key, value in info.items()
    )
    # 4. Find a directory by name
def find_directory(directory_name):

    matches = []

    for root, dirs, files in os.walk(HOME):

        dirs[:] = [
            d for d in dirs
            if d not in EXCLUDED_DIRS
        ]

        for dirname in dirs:

            if dirname.lower() == directory_name.lower():

                matches.append(
                    str(Path(root) / dirname)
                )

    return matches if matches else None


# 5. Inspect directory structure
def inspect_tree(path, max_depth=3):

    directory = Path(path).expanduser().resolve()

    if not directory.is_relative_to(HOME.resolve()):
        return "Access restricted to your home directory."

    if not directory.is_dir():
        return "Directory does not exist."

    output = [directory.name]

    def scan(current, depth):

        if depth >= max_depth:
            return

        try:
            items = sorted(
                current.iterdir(),
                key=lambda x: (not x.is_dir(), x.name.lower())
            )

            for item in items:

                if item.name in EXCLUDED_DIRS:
                    continue

                prefix = "    " * depth

                if item.is_dir():

                    output.append(
                        f"{prefix}├── {item.name}/"
                    )

                    scan(item, depth + 1)

                else:

                    output.append(
                        f"{prefix}├── {item.name}"
                    )

        except PermissionError:
            output.append("Permission denied")

    scan(directory, 1)

    return "\n".join(output)
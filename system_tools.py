import os
import platform
import shutil
from pathlib import Path


HOME = Path.home()

# Hidden files and folders (.ssh, .config, .mozilla, .venv ...) are always skipped
EXCLUDED_DIRS = {"__pycache__", "node_modules", "venv", "snap"}

# Generated folders, skipped only inside a ROS 2 workspace (one that has src/)
ROS_BUILD_DIRS = {"build", "install", "log"}

KEY_FILES = ("package.xml", "setup.py", "CMakeLists.txt")


def _visible(name):
    return not name.startswith(".") and name not in EXCLUDED_DIRS


def _walk():
    for root, dirs, files in os.walk(HOME):
        skip = ROS_BUILD_DIRS if "src" in dirs else set()
        dirs[:] = sorted(d for d in dirs if _visible(d) and d not in skip)
        yield root, dirs, sorted(f for f in files if not f.startswith("."))


def _inside_home(path):
    return path.resolve().is_relative_to(HOME.resolve())


# 1. List files and folders
def list_directory(path="~"):

    directory = Path(path).expanduser().resolve()

    # Restrict access to the home directory
    if not _inside_home(directory):
        return "Access restricted to your home directory."

    if not directory.is_dir():
        return "Directory does not exist."

    try:
        results = [
            f"[{'DIR' if item.is_dir() else 'FILE'}] {item.name}"
            for item in sorted(directory.iterdir())
            if _visible(item.name)
        ]
    except PermissionError:
        return "Permission denied."

    return "\n".join(results) if results else "Directory is empty."


# 2. Search for files
def search_files(extension=None, keyword=None, limit=50):

    results = []

    for root, _, files in _walk():
        for filename in files:
            name = filename.lower()

            if extension and not name.endswith(extension.lower()):
                continue

            if keyword and keyword.lower() not in name:
                continue

            results.append(str(Path(root) / filename))

            if len(results) >= limit:
                return "\n".join(results) + f"\nSearch limited to {limit} results."

    return "\n".join(results) if results else "No matching files found."


# 3. Get Ubuntu system information
def system_info():

    disk = shutil.disk_usage("/")
    gb = 1024 ** 3

    try:
        name = platform.freedesktop_os_release().get("PRETTY_NAME")
    except OSError:
        name = platform.system()

    info = {
        "Operating System": name,
        "Kernel": platform.release(),
        "Architecture": platform.machine(),
        "CPU Cores": os.cpu_count(),
        "Python Version": platform.python_version(),
        "Home Directory": str(HOME),
        "Disk Total": f"{disk.total / gb:.2f} GB",
        "Disk Used": f"{disk.used / gb:.2f} GB",
        "Disk Free": f"{disk.free / gb:.2f} GB",
    }

    # Read RAM information from Ubuntu
    try:
        with open("/proc/meminfo") as file:
            for line in file:
                if line.startswith(("MemTotal:", "MemAvailable:")):
                    key, value = line.split(":", 1)
                    info[key] = f"{int(value.split()[0]) / 1024 ** 2:.2f} GB"
    except OSError:
        info["RAM"] = "Unable to retrieve RAM information."

    return "\n".join(f"{key}: {value}" for key, value in info.items())


# 4. Find directories by name (one pass for all candidate names)
def find_directory(*names, limit=3):

    wanted = {name.lower() for name in names}
    matches = []

    for root, dirs, _ in _walk():
        for dirname in dirs:
            if dirname.lower() in wanted:
                matches.append(str(Path(root) / dirname))
                if len(matches) >= limit:
                    return matches

    return matches


# 5. Inspect directory structure
def inspect_tree(path, max_depth=4, max_entries=150):

    directory = Path(path).expanduser().resolve()

    if not _inside_home(directory):
        return "Access restricted to your home directory."

    if not directory.is_dir():
        return "Directory does not exist."

    output = [directory.name + "/"]

    def scan(current, depth):

        if depth > max_depth:
            return

        try:
            items = sorted(
                current.iterdir(),
                key=lambda x: (not x.is_dir(), x.name.lower()),
            )
        except PermissionError:
            output.append("    " * depth + "(permission denied)")
            return

        skip = ROS_BUILD_DIRS if (current / "src").is_dir() else set()

        for item in items:
            if len(output) > max_entries:
                return

            if not _visible(item.name) or item.name in skip:
                continue

            is_dir = item.is_dir()
            output.append("    " * depth + item.name + ("/" if is_dir else ""))

            # Do not follow links: they can loop or leave the home directory
            if is_dir and not item.is_symlink():
                scan(item, depth + 1)

    scan(directory, 1)

    if len(output) > max_entries:
        output.append("(tree truncated)")

    return "\n".join(output)


# 6. Read the files that describe a ROS 2 package
def read_key_files(path, per_file=1500, total=6000):

    found = []
    used = 0

    for root, dirs, files in os.walk(path):
        skip = ROS_BUILD_DIRS if "src" in dirs else set()
        dirs[:] = sorted(d for d in dirs if _visible(d) and d not in skip)

        for name in KEY_FILES:
            file = Path(root) / name

            if name not in files or not _inside_home(file) or not file.is_file():
                continue

            with open(file, errors="replace") as handle:
                text = handle.read(min(per_file, total - used))

            used += len(text)
            found.append(f"--- {file.relative_to(path)} ---\n{text}")

            if used >= total:
                return "\n".join(found)

    return "\n".join(found)

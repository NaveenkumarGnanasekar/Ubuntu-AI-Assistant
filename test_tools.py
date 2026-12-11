from system_tools import (
    list_directory,
    search_files,
    system_info
)

print("\n========== HOME DIRECTORY ==========")
print(list_directory())

print("\n========== PYTHON FILES ==========")
print(search_files(extension=".py"))

print("\n========== UBUNTU SYSTEM ==========")
print(system_info())

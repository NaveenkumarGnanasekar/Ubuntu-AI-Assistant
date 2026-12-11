from llm import ask_llm
from system_tools import (
    list_directory,
    search_files,
    system_info,
    find_directory,
    inspect_tree
)


def get_system_context(question):

    q = question.lower()

    # 1. Home directory questions
    if any(word in q for word in [
        "home directory",
        "home folder",
        "files in my home",
        "folders in my home"
    ]):
        return (
            "HOME DIRECTORY INFORMATION:\n"
            + list_directory()
        )

    # 2. Search for Python files
    if any(word in q for word in [
        "python files",
        ".py files",
        "python scripts"
    ]):
        return (
            "PYTHON FILE SEARCH RESULTS:\n"
            + search_files(extension=".py")
        )

    # 3. Search by extension
    if ".pdf" in q:
        return (
            "PDF FILE SEARCH RESULTS:\n"
            + search_files(extension=".pdf")
        )

    if ".txt" in q:
        return (
            "TEXT FILE SEARCH RESULTS:\n"
            + search_files(extension=".txt")
        )

    if ".cpp" in q:
        return (
            "C++ FILE SEARCH RESULTS:\n"
            + search_files(extension=".cpp")
        )

    # 4. General file search
    if "find" in q or "search" in q:
        return (
            "FILE SEARCH RESULTS:\n"
            + search_files()
        )
    # ROS 2 workspace exploration
    if "workspace" in q or "file structure" in q:

        words = question.split()

        workspace_name = None

        for word in words:

            cleaned = word.strip(".,!?\"'")

            if cleaned.lower().endswith("_bot"):
                workspace_name = cleaned
                break

        if not workspace_name:
            return "Please provide the workspace folder name."

        matches = find_directory(workspace_name)

        if not matches:
            return f"Workspace '{workspace_name}' was not found."

        results = []

        for path in matches:

            tree = inspect_tree(path, max_depth=4)

            results.append(
                f"WORKSPACE LOCATION: {path}\n\n"
                f"DIRECTORY STRUCTURE:\n{tree}"
            )

        return "\n\n".join(results)

    # 5. Ubuntu system information
    if any(word in q for word in [
        "system information",
        "ubuntu information",
        "ram",
        "memory",
        "disk space",
        "storage",
        "operating system"
    ]):
        return (
            "UBUNTU SYSTEM INFORMATION:\n"
            + system_info()
        )

    return None


def main():

    print("\n======================================")
    print("       UBUNTU LOCAL AI ASSISTANT")
    print("======================================")
    print("Model: Qwen 2.5 1.5B")
    print("Type 'exit' to quit.")
    print("--------------------------------------")

    while True:

        question = input("\nYou: ").strip()

        if question.lower() in ["exit", "quit", "bye"]:
            print("\nAI: Goodbye!")
            break

        if not question:
            continue

        try:

            context = get_system_context(question)

            if context:

                prompt = f"""
You are an expert ROS 2 and Ubuntu assistant.

USER QUESTION:
{question}

ACTUAL INFORMATION COLLECTED FROM UBUNTU:
{context}

INSTRUCTIONS:

1. Explain the actual directory structure.
2. Identify ROS 2 packages where possible.
3. Explain the purpose of package.xml.
4. Explain setup.py or CMakeLists.txt when present.
5. Identify launch, config, urdf, meshes and scripts folders.
6. Explain the relationship between the folders.
7. Never invent files or directories.
8. If information is insufficient, clearly mention it.
9. Distinguish confirmed information from assumptions.

Give a detailed but easy-to-understand explanation.
"""
            print("\nAI: Thinking...\n")

            response = ask_llm(prompt)

            print("AI:", response)

        except Exception as error:

            print("\nError:", error)


if __name__ == "__main__":
    main()

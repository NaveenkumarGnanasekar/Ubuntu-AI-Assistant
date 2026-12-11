import unittest
from unittest.mock import patch

import main


class Routing(unittest.TestCase):

    def setUp(self):
        fakes = {
            "list_directory": lambda: "HOME",
            "search_files": lambda **kw: str(kw),
            "system_info": lambda: "SYSTEM",
            "find_directory": lambda *n: [f"/h/{x}" for x in n
                                          if x in ("my_bot", "ros2_ws")],
            "inspect_tree": lambda p: "TREE",
            "read_key_files": lambda p: "",
        }
        for name, fake in fakes.items():
            patcher = patch.object(main, name, fake)
            patcher.start()
            self.addCleanup(patcher.stop)

    def kind(self, question):
        return main.get_system_context(question)[0]

    def test_general_questions_go_to_the_model(self):
        for q in ["write a python program to add numbers",
                  "what is a ROS parameter?",
                  "how do I find my IP address",
                  "how do I free disk space",
                  "what is a ROS 2 workspace?"]:
            self.assertEqual(self.kind(q), "chat", q)

    def test_workspaces(self):
        for q in ["find my_bot workspace", "explain the workspace ros2_ws",
                  "show the file structure of ~/ros2_ws/"]:
            self.assertEqual(self.kind(q), "explain", q)

    def test_file_search(self):
        self.assertEqual(main.file_query("find report.pdf"),
                         {"keyword": "report.pdf"})
        self.assertEqual(main.file_query("list my python files"),
                         {"extension": ".py"})
        self.assertEqual(main.file_query("search for .cpp files"),
                         {"extension": ".cpp"})
        self.assertEqual(main.file_query("find files named budget"),
                         {"keyword": "budget"})

    def test_system_and_home(self):
        self.assertEqual(main.get_system_context("how much RAM do I have"),
                         ("direct", "SYSTEM"))
        self.assertEqual(main.get_system_context("show my home folder"),
                         ("direct", "HOME"))


if __name__ == "__main__":
    unittest.main()

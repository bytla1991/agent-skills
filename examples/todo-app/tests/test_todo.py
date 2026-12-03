import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from todo import TodoList


class TodoTests(unittest.TestCase):
    def test_add_and_complete(self):
        todos = TodoList()
        todos.add("Write plan")
        todos.complete("Write plan")
        self.assertEqual(todos.open_tasks(), [])

    def test_empty_title_rejected(self):
        with self.assertRaises(ValueError):
            TodoList().add("   ")


if __name__ == "__main__":
    unittest.main()

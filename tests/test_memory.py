import unittest

import memory


class TestMemory(unittest.TestCase):
    def setUp(self):
        memory.clear_history()

    def tearDown(self):
        memory.clear_history()

    def test_keeps_last_ten_exchanges(self):
        for i in range(15):
            memory.add_to_memory("user", f"q{i}")
            memory.add_to_memory("assistant", f"a{i}")
        history = memory.get_history()
        self.assertEqual(len(history), 20)
        self.assertEqual(history[0]["content"], "q5")
        self.assertEqual(history[-1]["content"], "a14")

    def test_get_history_returns_a_copy(self):
        memory.add_to_memory("user", "hi")
        memory.get_history().append({"role": "user", "content": "injected"})
        self.assertEqual(len(memory.get_history()), 1)

    def test_clear_history(self):
        memory.add_to_memory("user", "hi")
        memory.clear_history()
        self.assertEqual(memory.get_history(), [])


if __name__ == "__main__":
    unittest.main()

import unittest

from app.services.scope import classify_scope


class ScopeClassifierTest(unittest.TestCase):
    def test_deposit_question(self) -> None:
        result = classify_scope("房東不退押金")
        self.assertTrue(result.in_scope)
        self.assertEqual(result.category, "deposit")

    def test_termination_question(self) -> None:
        result = classify_scope("租期未滿可以提前退租嗎？")
        self.assertTrue(result.in_scope)
        self.assertEqual(result.category, "termination")

    def test_repair_question(self) -> None:
        result = classify_scope("租屋處漏水，房東不修繕")
        self.assertTrue(result.in_scope)
        self.assertEqual(result.category, "repair")

    def test_out_of_scope_question(self) -> None:
        result = classify_scope("公司沒有支付加班費")
        self.assertFalse(result.in_scope)
        self.assertIsNone(result.category)


if __name__ == "__main__":
    unittest.main()

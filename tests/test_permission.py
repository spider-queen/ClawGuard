import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from clawguard.core.permission import RiskLevel, build_policy_index, get_tool_policy
from clawguard.core.tools.builtins import calculator
from clawguard.core.tools.sandbox_tools import execute_office_shell


class TestToolPolicies(unittest.TestCase):

    def test_builtin_tools_expose_policy_metadata(self):
        self.assertEqual(get_tool_policy(calculator).risk, RiskLevel.SAFE)

        shell_policy = get_tool_policy(execute_office_shell)
        self.assertEqual(shell_policy.risk, RiskLevel.HIGH)
        self.assertTrue(shell_policy.requires_approval)

    def test_policy_index_uses_tool_names(self):
        index = build_policy_index([calculator, execute_office_shell])

        self.assertIn("calculator", index)
        self.assertEqual(index["execute_office_shell"].risk, RiskLevel.HIGH)


if __name__ == '__main__':
    unittest.main()

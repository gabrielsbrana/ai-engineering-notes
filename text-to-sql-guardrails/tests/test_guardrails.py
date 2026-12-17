import pathlib, sys, unittest
sys.path.insert(0, str(pathlib.Path(__file__).parents[1] / "src"))
from guardrails import validate, SqlRejected

ALLOWED = {"sales", "customers"}

class GuardrailsTest(unittest.TestCase):
    def ok(self, sql):
        return validate(sql, ALLOWED)
    def test_valid_select_with_tenant(self):
        self.assertIn("sales", self.ok("SELECT sum(amount) FROM sales WHERE tenant_id = 42"))
    def test_join_allowed_tables(self):
        self.ok("SELECT * FROM sales JOIN customers ON customers.id = sales.customer_id WHERE sales.tenant_id = 1")
    def test_rejects_delete(self):
        with self.assertRaises(SqlRejected): self.ok("DELETE FROM sales WHERE tenant_id = 1")
    def test_rejects_stacked(self):
        with self.assertRaises(SqlRejected): self.ok("SELECT * FROM sales WHERE tenant_id=1; DROP TABLE sales")
    def test_rejects_unknown_table(self):
        with self.assertRaises(SqlRejected): self.ok("SELECT * FROM users WHERE tenant_id = 1")
    def test_rejects_missing_tenant(self):
        with self.assertRaises(SqlRejected): self.ok("SELECT * FROM sales")
    def test_rejects_comment_trick(self):
        with self.assertRaises(SqlRejected): self.ok("SELECT * FROM sales WHERE tenant_id=1 -- x")
    def test_literal_keyword_is_not_a_statement(self):
        self.ok("SELECT * FROM sales WHERE tenant_id=1 AND note = 'delete later'")

if __name__ == "__main__":
    unittest.main()

import unittest

from QueueFlow.util.db_connection import get_connection


class TestDatabaseTransaction(unittest.TestCase):

    def test_rollback_on_invalid_customer_tier(self):
        connection = get_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("BEGIN TRANSACTION")

            cursor.execute(
                """
                INSERT INTO Customer (FirstName, LastName, Tier)
                VALUES (?, ?, ?)
                """,
                ("Rollback", "Test", "Standard")
            )

            cursor.execute(
                """
                UPDATE Customer
                SET Tier = ?
                WHERE FirstName = ? AND LastName = ?
                """,
                ("InvalidTier", "Rollback", "Test")
            )

            connection.commit()

        except Exception:
            connection.rollback()

        finally:
            connection.close()

        connection = get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                SELECT COUNT(*) FROM Customer
                WHERE FirstName = ? AND LastName = ?
                """,
                ("Rollback", "Test")
            )
            self.assertEqual(cursor.fetchone()[0], 0)
        finally:
            connection.close()


if __name__ == "__main__":
    unittest.main()

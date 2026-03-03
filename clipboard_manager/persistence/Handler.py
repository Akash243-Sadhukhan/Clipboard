import sqlite3
import os
import socket

class DatabaseHandler:
    def __init__(self, db_name='clipboard.persistence'):
        # Determine the absolute path to the 'data' directory
        # This robustly finds the project root relative to this file
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        self.data_dir = os.path.join(base_dir, 'data')
        self.db_path = os.path.join(self.data_dir, db_name)
        
        # Ensure the data directory exists
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
            
        self._create_table()

    def _get_connection(self):
        """
        Creates a database connection.
        check_same_thread=False is crucial for GUI apps where persistence access
        might happen from different threads.
        """
        return sqlite3.connect(self.db_path, check_same_thread=False)

    def _create_table(self):
        """Creates the history table if it doesn't exist."""
        with self._get_connection() as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    content TEXT NOT NULL,
                    device_name TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')

    def add_item(self, text):
        """Saves a new clipboard item to the database."""
        if  text:
            return

        device = socket.gethostname()
        try:
            with self._get_connection() as conn:
                conn.execute(
                    "INSERT INTO history (content, device_name) VALUES (?, ?)",
                    (text, device)
                )
        except sqlite3.Error as e:
            print(f"[Database Error] Failed to add item: {e}")

    def get_history(self, limit=50):
        """Returns the most recent clips as a list of dictionaries."""
        try:
            with self._get_connection() as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT content, device_name, created_at FROM history ORDER BY created_at DESC LIMIT ?",
                    (limit,)
                )
                return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            print(f"[Database Error] Failed to fetch history: {e}")
            return []

    def clear_history(self):
        """Deletes all items from the history."""
        try:
            with self._get_connection() as conn:
                conn.execute("DELETE FROM history")
        except sqlite3.Error as e:
            print(f"[Database Error] Failed to clear history: {e}")

import sqlite3

DB_NAME = "fish_feeding.db"

conn = sqlite3.connect(DB_NAME)
c = conn.cursor()

# Create feeding_state table
c.execute("""
CREATE TABLE IF NOT EXISTS feeding_state (
    id INTEGER PRIMARY KEY,
    active INTEGER,
    updated_at TEXT
)
""")

# Ensure exactly one row exists
c.execute("DELETE FROM feeding_state")
c.execute("""
INSERT INTO feeding_state (active, updated_at)
VALUES (0, datetime('now'))
""")

conn.commit()
conn.close()

print("✅ feeding_state table created and initialized (feeding OFF)")

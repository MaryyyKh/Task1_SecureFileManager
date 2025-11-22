import sqlite3
from contextlib import contextmanager
from config import DB_PATH

@contextmanager
def get_db():
	conn = sqlite3.connect(DB_PATH)
	conn.execute("PRAGMA foreign_keys = ON;")
	yield conn
	conn.commit()
	conn.close()

def init_db():
	with get_db() as db:
		db.executescript(open("db/schema.sql").read())

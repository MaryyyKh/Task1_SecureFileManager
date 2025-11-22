import bcrypt
from db.database import get_db

def register_user(username, password):
	password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
	with get_db() as db:
		db.execute("INSERT INTO Users (username, password_hash) VALUES (?, ?)", (username, password_hash))

def login_user(username, password):
	with get_db() as db:
		cur = db.execute("SELECT id, password_hash FROM Users WHERE username = ?", (username,))
		row = cur.fetchone()
		if not row: return None
		if bcrypt.checkpw(password.encode(), row[1]):
			return row[0]
	return None

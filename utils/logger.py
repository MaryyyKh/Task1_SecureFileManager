from db.database import get_db

def log_operation(user_id, op_type, filename):
	with get_db() as db:
		db.execute("""
			INSERT INTO Operations (operation_type, file_id, user_id)
			VALUES (?,
				(SELECT id FROM Files WHERE filename=? LIMIT 1),
			?)""",
			(op_type, filename, user_id)
		)

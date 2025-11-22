import os
from config import BASE_DIR

def safe_join(base, *paths):
	final_path = os.path.abspath(os.path.join(base, *paths))
	if not final_path.startswith(base):
		raise PermissionError("Попытка выхода за пределы рвзрешённого каталога")
	return final_path

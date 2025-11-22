import os
import tempfile

def atomic_write(path, content):
	dir_name = os.path.dirname(path)
	fd, temp_path = tempfile.mkstemp(dir=dir_name)
	with os.fdopen(fd, 'w', encoding='utf-8') as tmp:
		tmp.write(content)
	os.replace(temp_path, path)

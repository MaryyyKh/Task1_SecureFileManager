import shutil
import os
import stat
import pwd
from datetime import datetime
from config import BASE_DIR, MAX_FILE_SIZE
from security.access_control import safe_join
from security.sanitizer import sanitize_filename
from utils.logger import log_operation
from utils.atomic_ops import atomic_write
from db.database import get_db

def create_file(user_id, filename, content):
	filename = sanitize_filename(filename)
	path = safe_join(BASE_DIR, filename)
	if len(content.encode()) > MAX_FILE_SIZE:
		raise ValueError("Ошибка: размер файла превышает допустимый лимит.")
	# Создаём директории, если их нет
	os.makedirs(os.path.dirname(path), exist_ok=True)
	# Атомарная запись
	atomic_write(path, content)
	file_size = os.path.getsize(path)
	# Добавляем информацию о файле в базу
	with get_db() as db:
		db.execute("""
			INSERT OR IGNORE INTO Files (filename, size, location, owner_id)
			VALUES (?, ?, ?, ?)
		""", (filename, file_size, path, user_id))
	log_operation(user_id, "create", filename)

def read_file(user_id, filename):
	filename = sanitize_filename(filename)
	path = safe_join(BASE_DIR, filename)
	if not os.path.exists(path):
		raise FileNotFoundError("Файл не найден.")
	# Проверяем владельца файла
	with get_db() as db:
		cur = db.execute("SELECT owner_id FROM Files WHERE filename = ?", (filename,))
		row = cur.fetchone()
		if row and row[0] != user_id:
			raise PermissionError("Доступ запрещён: файл принадлежит другому пользователю.")
	with open(path, "r", encoding="utf-8") as f:
		return f.read()

def delete_file(user_id, filename):
	filename = sanitize_filename(filename)
	path = safe_join(BASE_DIR, filename)
	if not os.path.exists(path):
		raise FileNotFoundError("Файл не найден.")
	# Проверяем владельца файла
	with get_db() as db:
		cur = db.execute("SELECT owner_id FROM Files WHERE filename = ?", (filename,))
		row = cur.fetchone()
		if row and row[0] != user_id:
			raise PermissionError("Удаление запрещено: файл принадлежит другому пользователю.")
	os.remove(path)
# Удаляем запись из таблицы Files
	with get_db() as db:
		db.execute("DELETE FROM Files WHERE filename = ?", (filename,))
	log_operation(user_id, "delete", filename)

def create_dir(user_id, dirname):
	dirname = sanitize_filename(dirname)
	path = safe_join(BASE_DIR, dirname)
	if path == BASE_DIR:
		raise ValueError("Нельзя создавать директорию в корне без имени.")

	try:
		os.makedirs(path, mode=0o750, exist_ok=False)
	except FileExistsError:
		pass
	except PermissionError:
		raise PermissionError("Нет прав для создания директории.")
	except OSError as e:
		raise ValueError(f"Ошибка при создании директории: {e}")
	# Добавляем запись в таблицу Files
	with get_db() as db:
		db.execute("""
			INSERT OR IGNORE INTO Files (filename, size, location, owner_id)
			VALUES (?, ?, ?, ?)
		""", (dirname, 0, path, user_id))
	log_operation(user_id, "create", dirname)
	return path

def delete_directory(user_id, dirname):
	dirname = sanitize_filename(dirname)
	path = safe_join(BASE_DIR, dirname)
	if not os.path.exists(path):
		raise FileNotFoundError("❌ Директория не найдена.")
	if not os.path.isdir(path):
		raise ValueError("❌ Указанный путь не является директорией.")
	with get_db() as db:
		cur = db.execute("SELECT owner_id FROM Files WHERE filename = ?", (dirname,))
		row = cur.fetchone()
		if row and row[0] != user_id:
			raise PermissionError("❌ Удаление запрещено: каталог принадлежит другому пользователю.")
	shutil.rmtree(path)
	with get_db() as db:
		db.execute("DELETE FROM Files WHERE filename = ?", (dirname,))
	log_operation(user_id, "delete", dirname)

def list_files_detailed(user_id, rel_path=""):
	rel_path = rel_path.strip()
	safe_rel = rel_path or "."
	base = safe_join(BASE_DIR, safe_rel)
	if not os.path.exists(base):
		raise FileNotFoundError("Путь не найден.")
	entries = []
	try:
		with os.scandir(base) as it:
			for entry in it:
				try:
					st = entry.stat(follow_symlinks=False)
				except FileNotFoundError:
					continue # Файл был удалён между вызовами
				try:
					owner_name = pwd.getpwuid(st.st_uid).pw_name
				except KeyError:
					owner_name = str(st.st_uid)
				mode = stat.filemode(st.st_mode)
				entries.append({
					"name": entry.name,
					"is_dir": entry.is_dir(follow_symlinks=False),
					"size": st.st_size,
					"mode": mode,
					"owner_unix": owner_name,
					"created_at": datetime.fromtimestamp(st.st_ctime).strftime("%Y-%m-%d %H:%M:%S"),
				})
	except PermissionError:
		raise PermissionError("Доступ запрещён к указанной директории.")
# Сортируем: сначала каталоги, потом файлы
	entries.sort(key=lambda x: (not x["is_dir"], x["name"].lower()))
	return entries

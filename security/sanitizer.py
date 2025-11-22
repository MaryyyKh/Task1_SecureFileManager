import re
import html
import os
# Разрешаем только безопасные имена (буквы, цифры, дефис, подчёркивание, точка)
FILENAME_PATTERN = re.compile(r'^[\w\-. /]+$')

def sanitize_filename(filename: str) -> str:
	name = filename.strip()

	if os.path.isabs(name):
		raise ValueError("Недопустимое имя: абсолютные пути запрещены.")
	if ".." in name.split(os.path.sep):
		raise ValueError("Недопустимое имя: переход к родительским директориям запрещен.")
	if not FILENAME_PATTERN.match(name):
		raise ValueError("Имя файла содержит недопустимые символы.")
	return name

def sanitize_input(user_input: str) -> str:
	# Экранируем HTML
	cleaned = html.escape(user_input.strip())
	# Удаляем потенциально опасные SQL конструкции
	cleaned = re.sub(r"(--|\b(SELECT|INSERT|DELETE|DROP|UPDATE|UNION|EXEC)\b)", "", cleaned, flags=re.IGNORECASE)
	return cleaned

def sanitize_path(path: str) -> str:
	path = path.replace("..", "").replace("//", "/")
	return path.strip("/")

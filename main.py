#!/usr/bin/env python3
import argparse
import sys
from security.auth import login_user, register_user
from security.sanitizer import sanitize_filename, sanitize_input
from core import file_manager

def safe_excepthook(exc_type, exc_value, exc_traceback):
	if issubclass(exc_type, KeyboardInterrupt):
		sys.__excepthook__(exc_type, exc_value, exc_traceback)
		return
	print(f"❌ {exc_value}")

sys.excepthook = safe_excepthook

def main():
	parser = argparse.ArgumentParser(description=" Secure File Manager")
	parser.add_argument(
		"action",
		choices=["register", "login", "create", "read", "delete", "mkdir", "rmdir", "ls"],
		help="Тип действия",
	)
	parser.add_argument("--username", required=True, help="Имя пользователя")
	parser.add_argument("--password", required=True, help="Пароль пользователя")
	parser.add_argument("--file", help="Имя файла для операций")
	parser.add_argument("--content", help="Содержимое файла (для create)")
	parser.add_argument("--content-file", help="Путь к файлу, откуда брать содержимое")
	parser.add_argument("--path", help="Относительный путь для mkdir или ls")
	args = parser.parse_args()
	username = sanitize_input(args.username)
	password = sanitize_input(args.password)
	if args.action == "register":
		register_user(username, password)
		print(f"✅ Пользователь '{username}' успешно зарегистрирован.")
		return
	user_id = login_user(username, password)
	if not user_id:
		print("❌ Неверное имя пользователя или пароль.")
		return
	if args.action == "create":
		if not args.file:
			print("⚠️ Укажите --file для создания файла.")
			return
		filename = sanitize_filename(args.file)
		if args.content:
			content = sanitize_input(args.content)
		elif args.content_file:
			with open(args.content_file, "r", encoding="utf-8") as f:
				content = f.read()
		else:
			print("⚠️ Укажите либо --content, либо --content-file.")
			return
		file_manager.create_file(user_id, filename, content)
		print(f"✅ Файл '{filename}' успешно создан.")
		return
	if args.action == "read":
		if not args.file:
			print("⚠️ Укажите --file для чтения.")
			return
		filename = sanitize_filename(args.file)
		data = file_manager.read_file(user_id, filename)
		print(f"\n Содержимое файла '{filename}':\n")
		print(data)
		return
	if args.action == "delete":
		if not args.file:
			print("⚠️ Укажите --file для удаления.")
			return
		filename = sanitize_filename(args.file)
		file_manager.delete_file(user_id, filename)
		print(f"️ Файл '{filename}' удалён.")
		return
	if args.action == "mkdir":
		if not args.path:
			print("⚠️ Укажите --path (имя или путь каталога).")
			return
		dirname = sanitize_filename(args.path)
		created_path = file_manager.create_dir(user_id, dirname)
		print(f" Директория создана: {dirname}")
		return
	if args.action == "rmdir":
                if not args.path:
                        print("⚠️ Укажите --path (имя или путь каталога).")
                        return
                dirname = sanitize_filename(args.path)
                file_manager.delete_directory(user_id, dirname)
                print(f" Директория {dirname} удалена")
                return
	if args.action == "ls":
		rel_path = args.path or ""
		items = file_manager.list_files_detailed(user_id, rel_path)
		if not items:
			print(" Пусто.")
			return
		print(" Список файлов и директорий:\n")
		for it in items:
			typ = "DIR " if it["is_dir"] else "FILE"
			print(
				f"{typ:4} {it['mode']:10} {it['owner_unix']:10} "
				f"{it['size']:8} байт {it['created_at']} {it['name']}"
			)
		return
	if args.action == "login":
		print(f"✅ Пользователь '{username}' успешно вошёл (ID={user_id}).")
		return

if __name__ == "__main__":
	main()

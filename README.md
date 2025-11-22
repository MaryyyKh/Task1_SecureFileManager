# Secure File Manager (Linux Utility)
**Secure File Manager** — это консольная утилита на Python для безопасной работы с файловой системой и базой данных.
Она обеспечивает:
- безопасное управление файлами и директориями  
- защиту от path traversal  
- безопасную работу с JSON/XML  
- защиту от ZIP-бомб  
- атомарные операции записи  
- защиту от SQL-инъекций  
- логирование всех действий  
- аутентификацию с bcrypt
- строгую валидацию ввода  
---
## Структура проекта
```python
task1_secureFM/
│
├── main.py # CLI утилита
├── config.py # Настройки пути, лимитов
│
├── core/
│ ├── file_manager.py # Создание/удаление файлов
│ ├── zip_manager.py # Проверка ZIP, защита от бомб
│
├── security/
│ ├── auth.py # Регистрация/логин (bcrypt)
│ ├── access_control.py # safe_join: защита пути
│ ├── sanitizer.py # Валидация входных данных
│
├── utils/
│ ├── atomic_ops.py # Атомарная запись
│ ├── logger.py # Логирование операций
│
├── db/
│ ├── database.py # Работа с sqlite, prepared statements
│ ├── schema.sql # Структура БД
│
└── requirements.txt
```
---
## Защита от уязвимостей
### 1. Path Traversal
Используется безопасная функция:
```python
safe_join(BASE_DIR, filename)
```
- Запрещает ../
- Запрещает абсолютные пути
- Не даёт выйти из рабочей директории
### 2. Инъекции XML (XXE)
Для обработки XML применяется:
```python
import defusedxml.ElementTree as ET
```
Защищает от:
- XXE
- Billion Laughs Attack
- Recursive entity expansion
### 3. ZIP Bomb Protection
Проверяется:
- info.file_size
- info.compress_size
- file_size / compress_size > MAX_RATIO
- суммарный размер распаковки
### 4. Race Condition (гонка процессов)
Используется атомарная запись:
```python
atomic_write(path, content)
```
- пишем во временный файл
- затем os.replace()
### 5. SQL Injection
Все запросы используют заготовленные выражения:
```python
cursor.execute("SELECT * FROM Users WHERE username=?", (username,))
```
- никакой конкатенации строк
### 6. Ограничение размеров
При загрузке файлов:
```python
if len(content) > MAX_FILE_SIZE:
    raise ValueError("Размер превышен")
```
### 7. Логирование
Таблица Operations записывает:
- пользователя
- действие
- файл/директорию
- timestamp
---
## Установка
1. Установить зависимости
```python
pip install -r requirements.txt
```
2. Инициализировать базу
```python
python3 -c "from db.database import init_db; init_db()"
```
3. Подключить утилиту глобально
```python
sudo ln -s $(pwd)/main.py /usr/local/bin/secure_fm
chmod +x main.py
```
Проверка:
```python
secure_fm --help
```
### Команды
Создать пользователя
```python
secure_fm register --username user1 --password pass1
```
Войти
```python
secure_fm login --username user1 --password pass1
```
Создать файл
```python
secure_fm create --username user1 --password pass1 --file notes.txt --content "Hello"
```
Создать файл из внешнего источника
```python
secure_fm create --username user1 --password pass1 --file data.txt --content-file input.txt
```
Создать директорию
```python
secure_fm mkdir --username user1 --password pass1 --path folder/subfolder
```
Создать файл в папке
```python
secure_fm create --username user1 --password pass1 --file folder/subfolder/file.txt --content "test"
```
Прочитать файл
```python
secure_fm read --username user1 --password pass1 --file notes.txt
```
Удалить файл
```python
secure_fm delete --username user1 --password pass1 --file notes.txt
```
Удалить директорию
```python
secure_fm rmdir --username user1 --password pass1 --path folder/subfolder
```
Список файлов
```python
secure_fm ls --username user1 --password pass1
```
### Проверка работы
<img width="1195" height="504" alt="image" src="https://github.com/user-attachments/assets/55681a24-d620-4ab2-99d3-8a9bb553a012" />
<img width="1196" height="270" alt="image" src="https://github.com/user-attachments/assets/7638d1da-7753-4e42-acac-7ad892b03699" />
<img width="1193" height="92" alt="image" src="https://github.com/user-attachments/assets/e6e071ba-128a-47c5-8dc5-f708fb672f67" />
<img width="1190" height="238" alt="image" src="https://github.com/user-attachments/assets/5331a282-69b5-48ae-92df-8a999f6b1c73" />




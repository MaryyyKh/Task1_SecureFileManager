import zipfile
import os
from config import MAX_ZIP_EXTRAXT_SIZE
from security.access_control import safe_join

def extract_zip(user_id, zip_path, extract_to):
	zip_path = safe_join(zip_path)
	extract_to = safe_join(extract_to)
	total_size = 0

	with zipfile.ZipFile(zip_path, 'r') as zf:
		for info in zf.infolist():
			if info.compress_size == 0:
				ratio = float("inf")
			else:
				ratio = info.file_size / info.compress_size
			if ratio > MAX_ZIP_COMPRESSION_RATIO:
				raise ValueError(f"Архив отклонен: слишком высокий коэффициент сжатия.")
			total_size += info.file_size
			if total_size > MAX_ZIP_EXTRACT_SIZE:
				raise ValueError("ZIP-бомба: превышен лимит размера")
			safe_target_path = safe_join(extract_to, info.filename)
			os.makedirs(os.path.dirname(safe_target_path), exist_ok=True)
			with zf.open(info) as src, open(safe_target_path, 'wb') as dst:
				dst.write(src.read())

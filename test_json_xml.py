from core.json_xml_handler import safe_load_json, safe_load_xml

print(safe_load_json('{"key": "value"}'))

xml_data = """<?xml version="1.0"?>
<!DOCTYPE foo [ <!ENTITY xxe SYSTEM "file:///etc/passwd"> ]>
<root>&xxe;</root>"""

try:
	safe_load_xml(xml_data)
except Exception as e:
	print("Защита от XXE сработала:", e)

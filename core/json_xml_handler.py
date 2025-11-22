import json
from defusedxml.ElementTree import fromstring as safe_xml_parse

def safe_load_json(json_str):
	return json.loads(json_str)

def safe_load_xml(xml_str):
	return safe_xml_parse(xml_str)

# Teste isolado: descobrir como comparar TagObjectType com seguranca.

provider = "example_provider"
base_path = "[" + provider + "]Sites/RegionA/Stations/STA-00001"

results = system.tag.browse(base_path)
items = results.getResults()

for result in items:
	tag_type = result.get("tagType")
	print("=== item ===")
	print("name:", result["name"])

	try:
		print("name() ->", tag_type.name())
	except Exception as e:
		print("name() falhou:", e)

	try:
		print("toString() ->", tag_type.toString())
	except Exception as e:
		print("toString() falhou:", e)

	try:
		from com.inductiveautomation.ignition.common.tags.config.types import TagObjectType
		print("== Folder? ->", tag_type == TagObjectType.Folder)
	except Exception as e:
		print("comparacao com enum Java falhou:", e)

	try:
		print("repr == 'Folder'? ->", repr(tag_type) == "u'Folder'")
	except Exception as e:
		print("repr compare falhou:", e)

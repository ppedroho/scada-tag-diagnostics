# Rodar no Ignition Script Console.
# Procura STB-001 dentro das duas pastas Estacoes candidatas.

provider = "example_provider"

def list_children(base):
	results = system.tag.browse(base)
	names = []
	for r in results.getResults():
		names.append(r["name"])
	return names

for path in ["Sites/RegionC/Stations", "Sites/RegionB/Stations"]:
	base = "[" + provider + "]" + path
	print("Filhos de", base, ":")
	try:
		children = list_children(base)
		print(children)
		print("STB-001 presente?", u"STB-001" in children)
	except Exception as e:
		print("erro:", e)
	print("")

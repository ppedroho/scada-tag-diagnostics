# Rodar no Ignition Script Console.
# Lista os tag providers configurados, navegando a raiz (sem provider).

results = system.tag.browse("")
for r in results.getResults():
	print(r["name"], "|", r["fullPath"])

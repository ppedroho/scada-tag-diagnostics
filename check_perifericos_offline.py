# Rodar no Ignition Script Console (Designer).
# Varre uma lista fixa de estacoes (STB e STA) em Comms/PLC/PeripheralStatus
# e reporta qualquer tag folha com valor 0 (sensor/equipamento desligado/inoperante).
#
# Mesmas convencoes de scan_stb00001_tags.py / find_stb_folder.py:
# system.tag.browse() ja traz o value em result["value"] = [valor, qualidade, timestamp],
# nao precisa (e nao deve) reler com system.tag.readBlocking.

provider = "example_provider"
perifericos_subpath = "Comms/PLC/PeripheralStatus"

stb_base = "Sites/RegionB/Stations"
sta_base = "Sites/RegionA/Stations"

estacoes = [
	("STB-00002", stb_base),
	("STB-00003", stb_base),
	("STB-00004", stb_base),
	("STB-00005", stb_base),
	("STB-00006", stb_base),
	("STB-00007", stb_base),
	("STA-00002", sta_base),
	("STA-00003", sta_base),
	("STA-00004", sta_base),
	("STA-00005", sta_base),
]

offline = []
erros = []


def enum_text(x):
	if x is None:
		return "None"
	try:
		return x.toString()
	except Exception:
		return repr(x)


def plain_text(x):
	if x is None:
		return "None"
	return x


def path_text(p):
	try:
		return p.toString()
	except Exception:
		pass
	try:
		return unicode(p)
	except Exception:
		return repr(p)


def extract_value(qv):
	if qv is None:
		return None
	try:
		return qv[0]
	except Exception:
		pass
	try:
		return qv.value
	except Exception:
		pass
	try:
		return qv.getValue()
	except Exception:
		return None


def is_zero(v):
	if v is None:
		return False
	if isinstance(v, bool):
		return v is False
	try:
		return float(v) == 0.0
	except Exception:
		return False


def scan_perifericos(path, estacao):
	try:
		results = system.tag.browse(path)
	except Exception as e:
		erros.append((estacao, path_text(path), repr(e)))
		return

	for result in results.getResults():
		try:
			full_path = result["fullPath"]
			name = plain_text(result["name"])
			tag_type_text = enum_text(result.get("tagType"))
			has_children = result.get("hasChildren", False)

			if tag_type_text in ("Folder", "UdtInstance"):
				if has_children:
					scan_perifericos(full_path, estacao)
			else:
				qv = result.get("value")
				valor = extract_value(qv)
				if is_zero(valor):
					offline.append((estacao, path_text(full_path), name, valor))
				if has_children:
					scan_perifericos(full_path, estacao)
		except Exception as e:
			erros.append((estacao, path_text(path) + u"/" + plain_text(result.get("name", "?")), repr(e)))


print("Estacoes a verificar:", len(estacoes))

for estacao, base_path in estacoes:
	perifericos_path = "[" + provider + "]" + base_path + "/" + estacao + "/" + perifericos_subpath
	scan_perifericos(perifericos_path, estacao)

print("")
print("=== Tags com valor 0 (possivel inoperante) ===")
if not offline:
	print("Nenhuma encontrada.")
else:
	for estacao, path, name, valor in offline:
		print(estacao, "|", name, "|", path, "| valor =", valor)

if erros:
	print("")
	print("=== Erros durante a varredura ===")
	for estacao, path, err in erros:
		print(estacao, "|", path, "|", err)

print("")
print("Total offline:", len(offline), "| Total erros:", len(erros))

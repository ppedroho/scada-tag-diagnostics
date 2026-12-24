# Rodar no Ignition Script Console (Designer).
# Escaneia recursivamente a pasta da estacao no tag provider e grava
# um CSV em disco (na maquina do Designer) em vez de so imprimir.
#
# Licoes aprendidas debugando:
# - tagType/dataType sao enums Java: use .toString(), nao str()/%s.
# - name/fullPath ja vem como unicode puro do Jython: NAO chamar
#   .toString() nelas, senao vira repr (aparece "u'Nome'" no print).
# - UdtInstance nao tem valor escalar legivel; pulamos leitura pra ele.
# - system.tag.browse ja retorna o valor em result["value"] como
#   [valor, qualidade, timestamp] (um QualifiedValue). Chamar
#   system.tag.readBlocking de novo em cima disso estourava
#   TypeError: expected a str (tags Document/DataSet). Solucao: usar
#   o value que ja veio no browse, sem reler.

provider = "example_provider"
base_path = "[" + provider + "]Sites/RegionA/Stations/STA-00001"
output_path = u"sta00001_tags.csv"

rows = []
rows.append(["path", "nivel", "tagType", "dataType", "value", "erro"])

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

def value_text(qv):
	try:
		v = qv[0]
	except Exception:
		return repr(qv)
	if v is None:
		return "None"
	try:
		return str(v)
	except Exception:
		try:
			return v.toString()
		except Exception:
			return repr(v)

def csv_escape(s):
	s = plain_text(s)
	if s is None:
		s = ""
	s = unicode(s) if not isinstance(s, unicode) else s
	s = s.replace(u'"', u'""')
	return u'"' + s + u'"'

def scan_folder(path, indent=0):
	results = system.tag.browse(path)
	for result in results.getResults():
		try:
			full_path = result["fullPath"]
			name = plain_text(result["name"])
			tag_type_text = enum_text(result.get("tagType"))
			data_type_text = enum_text(result.get("dataType"))
			has_children = result.get("hasChildren", False)

			if tag_type_text == "Folder":
				rows.append([path_text(full_path), indent, tag_type_text, "", "", ""])
				scan_folder(full_path, indent + 1)
			elif tag_type_text == "UdtInstance":
				rows.append([path_text(full_path), indent, tag_type_text, "", "", ""])
				if has_children:
					scan_folder(full_path, indent + 1)
			else:
				qv = result.get("value")
				value = value_text(qv) if qv is not None else "N/A"
				rows.append([path_text(full_path), indent, tag_type_text, data_type_text, value, ""])
				if has_children:
					scan_folder(full_path, indent + 1)
		except Exception as e:
			rows.append([path_text(path) + u"/" + plain_text(result.get("name", "?")), indent, "", "", "", repr(e)])

scan_folder(base_path)

lines = []
for row in rows:
	lines.append(u",".join([csv_escape(c) for c in row]))
csv_text = u"\n".join(lines)

system.file.writeFile(output_path, csv_text.encode("utf-8"))

print("CSV gravado em:", output_path)
print("Total de linhas (com cabecalho):", len(rows))

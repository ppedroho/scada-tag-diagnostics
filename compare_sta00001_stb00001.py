import csv
import re
from pathlib import Path

BASE_DIR = Path(__file__).parent

REFERENCE_CSV = BASE_DIR / "sta00001_tags.csv"
REFERENCE_PREFIX = "[example_provider]Sites/RegionA/Stations/STA-00001"

TARGET_CSV = BASE_DIR / "stb00001_tags.csv"
TARGET_PREFIX = "[example_provider]Sites/RegionB/Stations/STB-00001"


def load_structure(csv_path, prefix):
	structure = {}
	with open(csv_path, "r", encoding="utf-8", errors="replace") as f:
		reader = csv.DictReader(f)
		for row in reader:
			full_path = row["path"]
			if not full_path.startswith(prefix):
				continue
			rel_path = full_path[len(prefix):].lstrip("/")
			if rel_path == "":
				continue
			structure[rel_path] = {
				"tagType": row["tagType"],
				"dataType": row["dataType"],
			}
	return structure


def normalize_key(rel_path):
	return re.sub(r"\s*-\s*\d+", "", rel_path)


reference = load_structure(REFERENCE_CSV, REFERENCE_PREFIX)
target = load_structure(TARGET_CSV, TARGET_PREFIX)

ref_norm = {}
for rel_path, info in reference.items():
	ref_norm.setdefault(normalize_key(rel_path), []).append((rel_path, info))

tgt_norm = {}
for rel_path, info in target.items():
	tgt_norm.setdefault(normalize_key(rel_path), []).append((rel_path, info))

missing_in_target = []
extra_in_target = []
type_mismatch = []

for key, ref_entries in ref_norm.items():
	if key not in tgt_norm:
		for rel_path, info in ref_entries:
			missing_in_target.append((rel_path, info))
		continue

for key, tgt_entries in tgt_norm.items():
	if key not in ref_norm:
		for rel_path, info in tgt_entries:
			extra_in_target.append((rel_path, info))

common_keys = set(ref_norm.keys()) & set(tgt_norm.keys())
for key in sorted(common_keys):
	ref_entries = ref_norm[key]
	tgt_entries = tgt_norm[key]
	if len(ref_entries) != len(tgt_entries):
		continue
	for (ref_path, ref_info), (tgt_path, tgt_info) in zip(sorted(ref_entries), sorted(tgt_entries)):
		if ref_info["tagType"] != tgt_info["tagType"] or ref_info["dataType"] != tgt_info["dataType"]:
			type_mismatch.append((ref_path, ref_info, tgt_path, tgt_info))

print("=" * 90)
print("COMPARACAO DE ESTRUTURA: STA-00001 (referencia) vs STB-00001")
print("=" * 90)
print("Total de itens na referencia (STA-00001):", len(reference))
print("Total de itens no alvo (STB-00001):", len(target))
print("")

print("-" * 90)
print("FALTANDO em STB-00001 (existe na referencia, nao no alvo):", len(missing_in_target))
print("-" * 90)
for rel_path, info in sorted(missing_in_target):
	print("  ", rel_path, "|", info["tagType"], info["dataType"])

print("")
print("-" * 90)
print("EXTRA em STB-00001 (nao existe na referencia):", len(extra_in_target))
print("-" * 90)
for rel_path, info in sorted(extra_in_target):
	print("  ", rel_path, "|", info["tagType"], info["dataType"])

print("")
print("-" * 90)
print("TIPOS DIFERENTES (mesmo path normalizado, tagType/dataType diferente):", len(type_mismatch))
print("-" * 90)
for ref_path, ref_info, tgt_path, tgt_info in type_mismatch:
	print("  ref:", ref_path, "|", ref_info["tagType"], ref_info["dataType"])
	print("  alvo:", tgt_path, "|", tgt_info["tagType"], tgt_info["dataType"])
	print("")

print("=" * 90)
if not missing_in_target and not extra_in_target and not type_mismatch:
	print("RESULTADO: estrutura de STB-00001 esta IDENTICA a referencia STA-00001.")
else:
	print("RESULTADO: STB-00001 tem diferencas em relacao a referencia STA-00001 (ver acima).")
print("=" * 90)

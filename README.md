# ignition — diagnóstico de tags e periféricos

Scripts Jython (Ignition Script Console) para explorar a tag tree e
diagnosticar periféricos/CLPs das estações STA/STB.

## Scripts

- `list_tag_providers.py`, `find_stb_folder.py` — exploração da estrutura
  de tag providers (layout de pastas difere entre STA e STB: `RegionA`
  vs. `RegionB`, numeração com 5 dígitos em STB).
- `scan_sta00001_tags.py`, `scan_stb00001_tags.py` — dump completo da tag
  tree de uma estação (path, tipo, valor) para CSV, usado como base de
  comparação estrutural entre estações de redes diferentes.
- `compare_sta00001_stb00001.py` — diff estrutural entre os dois dumps acima,
  para achar divergências de nomenclatura/estrutura entre uma estação STA
  e uma STB.
- `check_perifericos_offline.py` — varre uma lista de estações em
  `Comms/PLC/PeripheralStatus` e reporta qualquer tag com
  valor 0 (sensor/equipamento inoperante).
- `test_print.py`, `test_tagtype.py` — scripts de teste pontual usados
  durante a exploração inicial da API `system.tag`.

## Notas

- `system.tag.browse()` já traz o valor em `result["value"]` — não precisa
  (e não deve) reler com `system.tag.readBlocking`.
- Nomes de tag e pasta usam ASCII sem acento.
- CSVs de export (`*_tags.csv`) e resultado de diff (`compare_result.txt`)
  não entram no repositório — contêm dados operacionais reais de estações
  de cliente (ver `.gitignore`).

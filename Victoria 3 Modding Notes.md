# Victoria 3 Modding Notes

## Avoiding Localization Failures

### Critical rules
- Victoria 3 localization `.yml` files must be encoded as `UTF-8 with BOM`.
- If a localization file is missing BOM, the game may skip it and show raw keys in UI (for example `building_tourism_industries`).
- Keep localization under `localization/english/` with filenames ending in `_l_english.yml`.
- Always include the language header as the first logical line: `l_english:`.

### Recommended file/format pattern
- Path example: `localization/english/0_modname_l_english.yml`
- Entry example: `my_loc_key:0 "My Text"`

### Pre-launch checklist
- Confirm the localization file exists in the active mod path.
- Confirm UTF-8 BOM is present.
- Confirm key names in localization exactly match script keys (`building_*`, `pmg_*`, `pm_*`, etc.).
- Confirm there are no duplicate old localization files with conflicting keys.

### Quick validation commands
Check BOM bytes (`efbbbf` expected):

```bash
python3 - <<'PY'
from pathlib import Path
p = Path("/Users/mitchellswayn/Documents/Paradox Interactive/Victoria 3/mod/victoria_3_tourism_mod/localization/english/0_tourism_l_english.yml")
print(p.read_bytes()[:3].hex())
PY
```

Rewrite with BOM if needed:

```bash
python3 - <<'PY'
from pathlib import Path
p = Path("/Users/mitchellswayn/Documents/Paradox Interactive/Victoria 3/mod/victoria_3_tourism_mod/localization/english/0_tourism_l_english.yml")
text = p.read_text(encoding="utf-8").lstrip("\ufeff")
p.write_text(text, encoding="utf-8-sig")
PY
```

### Log signatures to watch for
- Localization encoding failure:
  - `Missing UTF8 BOM in 'localization/english/...yml'`
  - `Localization file '...yml' should be in utf-8-bom encoding`
- Resulting symptom:
  - `Building type is missing loc key!`
  - `Production Method Group is missing loc key!`
  - `Production Method is missing loc key!`

### Additional compatibility tip
- Prefer saving all mod script `.txt` files as UTF-8 BOM too. The game can load some without BOM, but logs warnings (`will try to use it anyways`), which makes debugging harder.

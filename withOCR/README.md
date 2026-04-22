# Merge Duplex

Sloučení jednostranných skenů do jednoho oboustranného PDF, když máš skener s feederem, který umí scanovat jen jednostranně. Volitelně umí přidat **OCR vrstvu**, takže výsledné PDF bude prohledávatelné a text v něm půjde označit a kopírovat.

## Jak to funguje

1. Naskenuješ všechny **přední strany** (od prvního listu k poslednímu) → uložíš jako PDF, jehož název **začíná číslicí `1`** (např. `1_predni.pdf`).
2. Otočíš celou hromadu a naskenuješ všechny **zadní strany** → uložíš jako PDF, jehož název **začíná číslicí `2`** (např. `2_zadni.pdf`). Zadní strany budou kvůli otočení v obráceném pořadí, ale to skript vyřeší sám.
3. Skript poskládá strany do správného pořadí: 1f, 1b, 2f, 2b, 3f, 3b, ...
4. (Volitelně) přidá OCR vrstvu, aby v PDF šlo vyhledávat a kopírovat text.

## Požadavky

### Pro základní sloučení

- **Python 3.8+**
- Knihovna **`pypdf`**

```
pip install pypdf
```

### Pro OCR (volitelně)

- Knihovna **`ocrmypdf`**
- **Tesseract OCR** (systémová instalace) + jazykový balíček

```
pip install ocrmypdf
```

#### Instalace Tesseractu

**Windows:**
1. Stáhni instalátor z https://github.com/UB-Mannheim/tesseract/wiki
2. Při instalaci zaškrtni jazykový balíček **Czech** (a případně další)
3. Při instalaci zaškrtni „Add to PATH" (nebo přidej cestu ručně, typicky `C:\Program Files\Tesseract-OCR`)

**macOS:**
```
brew install tesseract tesseract-lang
```

**Linux (Debian/Ubuntu):**
```
sudo apt install tesseract-ocr tesseract-ocr-ces
```
(pro angličtinu navíc `tesseract-ocr-eng`, ta bývá ve výchozí instalaci)

Ověření, že Tesseract funguje:
```
tesseract --list-langs
```
V seznamu musí být `ces` (čeština).

## Struktura složek

Vedle skriptu musí být složka `input/`. Složka `output/` se vytvoří automaticky.

```
merge_duplex/
├── merge_duplex.py
├── README.md
├── input/
│   ├── 1_predni.pdf
│   └── 2_zadni.pdf
└── output/
    └── (sem se uloží výsledek)
```

V `input/` smí být **vždy jen jeden soubor začínající `1`** a **jen jeden začínající `2`**. Co je za tou číslicí v názvu, nehraje roli.

## Spuštění z command line

Otevři terminál ve složce, kde je `merge_duplex.py`.

### Bez OCR (jen sloučení)
```
python merge_duplex.py vystup.pdf
```

### S OCR v češtině (default)
```
python merge_duplex.py vystup.pdf --ocr
```

### S OCR ve více jazycích
```
python merge_duplex.py vystup.pdf --ocr --lang ces+eng
```

Výsledek najdeš jako `output/vystup.pdf`. Pokud koncovku `.pdf` vynecháš, skript ji doplní sám.

### Windows (PowerShell nebo cmd)
```
cd C:\cesta\ke\slozce\merge_duplex
python merge_duplex.py vystup.pdf --ocr
```
Pokud `python` nefunguje, zkus `py merge_duplex.py vystup.pdf --ocr`.

### macOS / Linux
```
cd /cesta/ke/slozce/merge_duplex
python3 merge_duplex.py vystup.pdf --ocr
```

## Zobrazení nápovědy
```
python merge_duplex.py --help
```

## Příklad výpisu

```
Přední strany: 1_predni.pdf
Zadní strany:  2_zadni.pdf
Sloučeno: vystup.pdf (48 stran)
Spouštím OCR (jazyk: ces)...
[OCR progress bar]
OCR hotovo: /home/user/merge_duplex/output/vystup.pdf
```

## Časté problémy

| Chyba | Co s tím |
|---|---|
| `ModuleNotFoundError: No module named 'pypdf'` | `pip install pypdf` |
| `ModuleNotFoundError: No module named 'ocrmypdf'` | `pip install ocrmypdf` |
| `Ve složce 'input' chybí PDF soubor začínající číslicí '1'.` | Zkontroluj, že soubor opravdu začíná číslicí 1 (a má příponu `.pdf`) |
| `Ve složce 'input' je více PDF souborů začínajících '1': ...` | Nech tam jen jeden soubor s daným prefixem, ostatní přesuň jinam |
| `Chyba: počet stran nesedí` | Nejspíš se ti zasekly dva listy ve feederu. Naskenuj znovu. |
| `Složka 'input' neexistuje` | Vytvoř složku `input/` vedle skriptu a vlož do ní oba PDF soubory |
| `OCR selhalo: ... tesseract not found` | Nemáš nainstalovaný Tesseract, viz výše |
| `OCR selhalo: ... language 'ces' not available` | Chybí český jazykový balíček pro Tesseract |

## Poznámky k OCR

- OCR je o dost pomalejší než samotné sloučení — počítej s několika sekundami až minutou na stránku podle stroje.
- Skript používá `deskew=True` (narovná nakloněné stránky) a `skip_text=True` (přeskočí stránky, kde už text je). Pokud bys chtěl jiné chování, uprav volání `ocrmypdf.ocr(...)` přímo ve skriptu.
- Originální vzhled stránek se nezmění — OCR jen přidá neviditelnou textovou vrstvu pod obrázek.

## Tip

Pokud děláš víc dávek za sebou, stačí ve složce `input/` přepsat oba soubory novými skeny a znovu spustit skript s jiným názvem výstupu — staré výstupy v `output/` zůstanou.

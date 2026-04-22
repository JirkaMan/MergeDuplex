# Merge Duplex

Sloučení jednostranných skenů do jednoho oboustranného PDF, když máš skener s feederem, který umí scanovat jen jednostranně.

## Jak to funguje

1. Naskenuješ všechny **přední strany** (od prvního listu k poslednímu) → uložíš jako PDF, jehož název **začíná číslicí `1`** (např. `1_predni.pdf`).
2. Otočíš celou hromadu a naskenuješ všechny **zadní strany** → uložíš jako PDF, jehož název **začíná číslicí `2`** (např. `2_zadni.pdf`). Zadní strany budou kvůli otočení v obráceném pořadí, ale to skript vyřeší sám.
3. Skript poskládá strany do správného pořadí: 1f, 1b, 2f, 2b, 3f, 3b, ...

## Požadavky

- **Python 3.8+**
- Knihovna **`pypdf`**

Instalace knihovny:

```
pip install pypdf
```

(na některých systémech se používá `pip3` místo `pip`)

## Struktura složek

Vedle skriptu musí být složka `input/`. Složka `output/` se vytvoří automaticky.

```
merge_duplex.py
README.md
input/
    1_predni.pdf
    2_zadni.pdf
output/
    (sem se uloží výsledek)
```

V `input/` smí být **vždy jen jeden soubor začínající `1`** a **jen jeden začínající `2`**. Co je za tou číslicí v názvu, nehraje roli.

## Spuštění z command line

Otevři terminál ve složce, kde je `merge_duplex.py`, a spusť:

```
python merge_duplex.py vystup.pdf
```

Výsledek najdeš jako `output/vystup.pdf`. Pokud koncovku `.pdf` vynecháš, skript ji doplní sám.

### Windows (PowerShell nebo cmd)

```
cd C:\cesta\ke\slozce\merge_duplex
python merge_duplex.py vystup.pdf
```

Pokud `python` nefunguje, zkus `py merge_duplex.py vystup.pdf`.

### macOS / Linux

```
cd /cesta/ke/slozce/merge_duplex
python3 merge_duplex.py vystup.pdf
```

## Příklad výpisu

```
Přední strany: 1_predni.pdf
Zadní strany:  2_zadni.pdf
Hotovo: /home/user/merge_duplex/output/vystup.pdf (48 stran)
```

## Časté problémy

| Chyba | Co s tím |
|---|---|
| `ModuleNotFoundError: No module named 'pypdf'` | Nainstaluj závislost: `pip install pypdf` |
| `Ve složce 'input' chybí PDF soubor začínající číslicí '1'.` | Zkontroluj, že soubor opravdu začíná číslicí 1 (a má příponu `.pdf`) |
| `Ve složce 'input' je více PDF souborů začínajících '1': ...` | Nech tam jen jeden soubor s daným prefixem, ostatní přesuň jinam |
| `Chyba: počet stran nesedí` | Nejspíš se ti zasekly dva listy ve feederu. Naskenuj znovu. |
| `Složka 'input' neexistuje` | Vytvoř složku `input/` vedle skriptu a vlož do ní oba PDF soubory |

## Tip

Pokud děláš víc dávek za sebou, stačí ve složce `input/` přepsat oba soubory novými skeny a znovu spustit skript s jiným názvem výstupu — staré výstupy v `output/` zůstanou.

#!/usr/bin/env python3
"""
Sloučení jednostranných skenů do oboustranného PDF, volitelně s OCR.

Scénář: skener z feederu umí jen jednostranně, takže jsi:
  1) Naskenoval všechny přední strany (od prvního listu k poslednímu).
     -> soubor musí mít název začínající číslicí "1"
  2) Otočil hromadu a naskenoval všechny zadní strany.
     -> soubor musí mít název začínající číslicí "2"
     (zadní strany jsou tím pádem v opačném pořadí, což skript vyřeší)

Struktura složek (vedle skriptu):
    merge_duplex.py
    input/
        1_predni.pdf   <- přední strany v pořadí 1, 2, 3, ..., N
        2_zadni.pdf    <- zadní strany v pořadí N, N-1, ..., 1
    output/
        <vystup>.pdf   <- sem se uloží výsledek (složka vznikne automaticky)

Použití:
    python merge_duplex.py vystup.pdf
    python merge_duplex.py vystup.pdf --ocr
    python merge_duplex.py vystup.pdf --ocr --lang ces+eng

Závislosti:
    pip install pypdf
    pip install ocrmypdf       (jen pokud chceš OCR)

Pro OCR navíc musí být v systému nainstalovaný Tesseract a jazykové
balíčky (viz README).
"""

import argparse
from pathlib import Path

from pypdf import PdfReader, PdfWriter


SCRIPT_DIR = Path(__file__).resolve().parent
INPUT_DIR = SCRIPT_DIR / "input"
OUTPUT_DIR = SCRIPT_DIR / "output"


def find_single_pdf(prefix: str) -> Path:
    """Najde ve složce input právě jeden PDF soubor začínající daným prefixem."""
    matches = sorted(
        p for p in INPUT_DIR.iterdir()
        if p.is_file()
        and p.name.startswith(prefix)
        and p.suffix.lower() == ".pdf"
    )
    if not matches:
        raise SystemExit(
            f"Ve složce '{INPUT_DIR}' chybí PDF soubor začínající číslicí '{prefix}'."
        )
    if len(matches) > 1:
        names = ", ".join(p.name for p in matches)
        raise SystemExit(
            f"Ve složce '{INPUT_DIR}' je více PDF souborů začínajících '{prefix}': "
            f"{names}. Nech tam vždy jen jeden."
        )
    return matches[0]


def merge_duplex(front_path: Path, back_path: Path, output_path: Path) -> None:
    front = PdfReader(str(front_path))
    back = PdfReader(str(back_path))

    n_front = len(front.pages)
    n_back = len(back.pages)

    if n_front != n_back:
        raise SystemExit(
            f"Chyba: počet stran nesedí (přední: {n_front}, zadní: {n_back}). "
            "Zkontroluj, jestli některý list neuvízl ve feederu."
        )

    writer = PdfWriter()
    for i in range(n_front):
        writer.add_page(front.pages[i])
        # Zadní strany jsou v opačném pořadí, takže bereme od konce.
        writer.add_page(back.pages[n_back - 1 - i])

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "wb") as f:
        writer.write(f)

    print(f"Sloučeno: {output_path.name} ({n_front * 2} stran)")


def run_ocr(pdf_path: Path, language: str) -> None:
    """Přidá k PDF textovou vrstvu pomocí OCR (na místě)."""
    try:
        import ocrmypdf
    except ImportError:
        raise SystemExit(
            "Pro OCR je potřeba knihovna 'ocrmypdf'.\n"
            "Nainstaluj: pip install ocrmypdf\n"
            "A v systému musí být Tesseract (viz README)."
        )

    print(f"Spouštím OCR (jazyk: {language})...")

    # OCR provedeme do dočasného souboru a pak přepíšeme původní.
    temp_path = pdf_path.with_suffix(".ocr.tmp.pdf")

    try:
        ocrmypdf.ocr(
            input_file=str(pdf_path),
            output_file=str(temp_path),
            language=language,
            deskew=True,        # narovná nakloněné stránky
            skip_text=True,     # přeskočí stránky, které už text mají
            progress_bar=True,
        )
        temp_path.replace(pdf_path)
        print(f"OCR hotovo: {pdf_path}")
    except Exception as exc:
        if temp_path.exists():
            temp_path.unlink()
        raise SystemExit(f"OCR selhalo: {exc}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Sloučí jednostranné skeny (přední + zadní hromada) "
            "do oboustranného PDF, volitelně přidá OCR vrstvu."
        ),
    )
    parser.add_argument(
        "output",
        help="Název výstupního PDF (uloží se do složky output/).",
    )
    parser.add_argument(
        "--ocr",
        action="store_true",
        help="Po sloučení přidat textovou vrstvu pomocí OCR (Tesseract).",
    )
    parser.add_argument(
        "--lang",
        default="ces",
        help=(
            "Jazyk(y) pro OCR. Default 'ces' (čeština). "
            "Více jazyků odděl '+', např. 'ces+eng'."
        ),
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    if not INPUT_DIR.is_dir():
        raise SystemExit(
            f"Složka '{INPUT_DIR}' neexistuje. Vytvoř ji a vlož do ní oba PDF soubory "
            "(přední začínající '1', zadní začínající '2')."
        )

    output_name = args.output
    if not output_name.lower().endswith(".pdf"):
        output_name += ".pdf"

    front = find_single_pdf("1")
    back = find_single_pdf("2")
    output = OUTPUT_DIR / output_name

    print(f"Přední strany: {front.name}")
    print(f"Zadní strany:  {back.name}")

    merge_duplex(front, back, output)

    if args.ocr:
        run_ocr(output, args.lang)


if __name__ == "__main__":
    main()

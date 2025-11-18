#!/usr/bin/env python3
import sys
import os
from typing import Optional
from pypdf import PdfReader, PdfWriter, Transformation


def analyse_pages(reader: PdfReader):
    """
    Bepaal per pagina:
    - keep_width: effectieve breedte na 'trimmen'
    - left_tx: horizontale verschuiving als de pagina links staat
    - right_tx: idem, als de pagina rechts staat
    - max_width, max_height: formaat van de booklet-pagina
    We gebruiken TrimBox (of ArtBox) alleen als referentie voor de snijlijn.
    """
    keep_width = []
    left_tx = []
    heights = []

    for i, page in enumerate(reader.pages):
        mb = page.mediabox
        mb_left = float(mb.left)
        mb_bottom = float(mb.bottom)
        mb_right = float(mb.right)
        mb_top = float(mb.top)

        tb = getattr(page, "trimbox", None) or getattr(page, "artbox", None)
        if tb is not None:
            tb_left = float(tb.left)
            tb_right = float(tb.right)
        else:
            # Geen trimbox/artbox: doe niets speciaals
            tb_left = mb_left
            tb_right = mb_right

        page_num = i + 1  # 1-based

        # Oneven pagina -> links trimmen: alles links van tb_left valt buiten beeld
        if page_num % 2 == 1:
            cut_left = max(mb_left, tb_left)
            width = mb_right - cut_left
            base_tx = -cut_left  # schuif zo dat snijlijn op x=0 komt

        # Even pagina -> rechts trimmen: alles rechts van tb_right valt buiten beeld
        else:
            cut_right = min(mb_right, tb_right)
            width = cut_right - mb_left
            base_tx = -mb_left  # linkerzijde blijft waar hij is

        keep_width.append(width)
        heights.append(mb_top - mb_bottom)
        left_tx.append(base_tx)

    max_width = max(keep_width)
    max_height = max(heights)
    right_tx = [tx + max_width for tx in left_tx]

    return keep_width, left_tx, right_tx, max_width, max_height


def make_booklet(input_path: str, output_path: Optional[str] = None) -> str:
    reader = PdfReader(input_path)
    num_pages = len(reader.pages)

    if num_pages == 0:
        raise ValueError("PDF bevat geen pagina's.")

    if output_path is None:
        base, ext = os.path.splitext(input_path)
        output_path = f"{base}_PRINT.pdf"

    # Analyseer trim-links/rechts per pagina
    keep_width, left_tx, right_tx, max_w, max_h = analyse_pages(reader)

    # Aantal logische pagina's aanvullen tot veelvoud van 4
    total = num_pages
    while total % 4 != 0:
        total += 1  # extra witte pagina's

    writer = PdfWriter()

    def add_side(sheet_page, logical_index: int, on_left: bool):
        """
        Plaats logische pagina 'logical_index' links of rechts op 'sheet_page'.
        Als logical_index buiten num_pages valt, laten we die kant wit.
        """
        if logical_index < 0 or logical_index >= total:
            return
        if logical_index >= num_pages:
            # Dit is een extra witpagina
            return

        src = reader.pages[logical_index]

        if on_left:
            tx = left_tx[logical_index]
        else:
            tx = right_tx[logical_index]

        tr = Transformation().translate(tx=tx, ty=0)
        sheet_page.merge_transformed_page(src, tr)

    # Booklet-impositie
    for s in range(total // 4):
        # indices van logische pagina's
        LF = total - 1 - 2 * s  # left front
        RF = 2 * s              # right front
        LB = 2 * s + 1          # left back
        RB = total - 2 - 2 * s  # right back

        # Voorzijde
        front = writer.add_blank_page(width=2 * max_w, height=max_h)
        add_side(front, LF, True)   # links
        add_side(front, RF, False)  # rechts

        # Achterzijde
        back = writer.add_blank_page(width=2 * max_w, height=max_h)
        add_side(back, LB, True)    # links
        add_side(back, RB, False)   # rechts

    with open(output_path, "wb") as f_out:
        writer.write(f_out)

    return output_path


def main():
    if len(sys.argv) < 2:
        print("Usage: python make_booklet.py input.pdf")
        sys.exit(1)

    input_path = sys.argv[1]
    out_path = None
    if len(sys.argv) >= 3:
        out_path = sys.argv[2]

    result = make_booklet(input_path, out_path)
    print("Booklet created:", result)


if __name__ == "__main__":
    main()

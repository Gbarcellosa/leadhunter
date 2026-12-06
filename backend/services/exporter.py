"""
services/exporter.py — Gera planilha Excel formatada.
"""

import io
from datetime import datetime
from typing import List

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from models.lead import Lead

HEADER_COLOR = "1E3A5F"
ACCENT_COLOR = "2E86AB"
STATUS_FILLS = {
    "Não Contatado": "F0F0F0",
    "Contatado":     "D4EDDA",
    "Em Negociação": "FFF3CD",
    "Cliente":       "CCE5FF",
    "Perdido":       "F8D7DA",
}


def _border():
    s = Side(style="thin", color="D0D0D0")
    return Border(left=s, right=s, top=s, bottom=s)


def export_to_bytes(leads: List[Lead]) -> bytes:
    wb  = openpyxl.Workbook()
    ws  = wb.active
    ws.title = "Leads"

    headers    = ["#", "Nome", "Categoria", "Cidade", "Bairro",
                  "Endereço", "Telefone", "Status", "Observações", "Cadastrado em"]
    col_widths = [5,   35,     22,          20,       20,
                  38,          18,        18,       45,             14]

    hfill  = PatternFill("solid", fgColor=HEADER_COLOR)
    hfont  = Font(name="Calibri", color="FFFFFF", bold=True, size=11)
    center = Alignment(horizontal="center", vertical="center")

    for i, (h, w) in enumerate(zip(headers, col_widths), 1):
        cell = ws.cell(row=1, column=i, value=h)
        cell.fill = hfill; cell.font = hfont; cell.alignment = center
        ws.column_dimensions[get_column_letter(i)].width = w

    ws.row_dimensions[1].height = 28
    ws.freeze_panes = "A2"

    for ri, lead in enumerate(leads, 2):
        fill   = PatternFill("solid", fgColor=STATUS_FILLS.get(lead.status, "FFFFFF"))
        border = _border()
        align  = Alignment(vertical="center", wrap_text=True)
        font   = Font(name="Calibri", size=10)
        date   = lead.created_at[:10] if lead.created_at else ""

        for ci, val in enumerate([
            ri - 1, lead.name, lead.category, lead.city, lead.neighborhood,
            lead.address, lead.phone, lead.status, lead.observations, date
        ], 1):
            cell = ws.cell(row=ri, column=ci, value=val)
            cell.fill = fill; cell.border = border
            cell.alignment = align; cell.font = font

        ws.row_dimensions[ri].height = 22

    # Aba Resumo
    ws2 = wb.create_sheet("Resumo")
    ws2.column_dimensions["A"].width = 25
    ws2.column_dimensions["B"].width = 15

    accent = PatternFill("solid", fgColor=ACCENT_COLOR)
    hf2    = Font(name="Calibri", bold=True, size=11, color="FFFFFF")
    bf     = Font(name="Calibri", size=10)

    ws2["A1"] = "Relatório LeadHunter"
    ws2["A1"].font = Font(name="Calibri", bold=True, size=14, color=HEADER_COLOR)
    ws2["A2"] = f"Gerado em {datetime.now().strftime('%d/%m/%Y %H:%M')}"
    ws2["A2"].font = Font(name="Calibri", size=9, color="888888")
    ws2.append([])
    ws2.append(["Total de Leads", len(leads)])
    ws2.append([])

    status_counts: dict   = {}
    category_counts: dict = {}
    for lead in leads:
        status_counts[lead.status]     = status_counts.get(lead.status, 0) + 1
        category_counts[lead.category] = category_counts.get(lead.category, 0) + 1

    r = ws2.max_row + 1
    ws2.cell(r, 1, "STATUS").font    = hf2; ws2.cell(r, 1).fill = accent
    ws2.cell(r, 2, "QUANTIDADE").font = hf2; ws2.cell(r, 2).fill = accent
    for s, c in sorted(status_counts.items()):
        r = ws2.max_row + 1
        ws2.cell(r, 1, s).font = bf; ws2.cell(r, 2, c).font = bf

    ws2.append([])
    r = ws2.max_row + 1
    ws2.cell(r, 1, "CATEGORIA").font  = hf2; ws2.cell(r, 1).fill = accent
    ws2.cell(r, 2, "QUANTIDADE").font = hf2; ws2.cell(r, 2).fill = accent
    for cat, cnt in sorted(category_counts.items(), key=lambda x: -x[1]):
        r = ws2.max_row + 1
        ws2.cell(r, 1, cat).font = bf; ws2.cell(r, 2, cnt).font = bf

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return buf.read()

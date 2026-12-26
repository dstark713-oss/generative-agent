"""Render a compact human-readable DOCX report from the MOEX probe JSON."""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_INPUT = ROOT / "data/interim/moex_probe.json"
DEFAULT_OUTPUT = ROOT / "data/interim/moex_probe_report.docx"


def _block(value: Any) -> dict:
    return value if isinstance(value, dict) else {}


def _status(item: dict, key: str) -> str:
    return str(_block(item.get(key)).get("status", "not_run"))


def _first_row(item: dict, key: str) -> dict:
    section = _block(item.get(key))
    rows = section.get("security", [])
    columns = section.get("columns", [])
    if rows and columns and isinstance(rows[0], list):
        return dict(zip(columns, rows[0]))
    return rows[0] if rows and isinstance(rows[0], dict) else {}


def _borders(item: dict) -> list:
    section = _block(item.get("candleborders"))
    columns = section.get("borders_columns", [])
    rows = section.get("borders", [])
    if rows and columns and isinstance(rows[0], list):
        return [dict(zip(columns, row)) for row in rows if isinstance(row, list)]
    return [row for row in rows if isinstance(row, dict)]


def _fmt(value: Any) -> str:
    if value is None or value == "":
        return "—"
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False)
    return str(value)


def _date_range(item: dict) -> str:
    rows = _borders(item)
    if not rows:
        return "не получен"
    parts = []
    for row in rows[:4]:
        start = row.get("begin", row.get("from", row.get("date")))
        end = row.get("end", row.get("till"))
        interval = row.get("interval", row.get("duration"))
        text = f"{_fmt(start)} — {_fmt(end)}"
        if interval is not None:
            text += f" (interval/duration: {_fmt(interval)})"
        parts.append(text)
    if len(rows) > 4:
        parts.append(f"… ещё {len(rows) - 4} записей")
    return "; ".join(parts)


def build_report(payload: dict, output: Path) -> None:
    results = payload.get("results", [])
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(0.55)
    section.bottom_margin = Inches(0.55)
    section.left_margin = Inches(0.65)
    section.right_margin = Inches(0.65)

    styles = doc.styles
    styles["Normal"].font.name = "Arial"
    styles["Normal"].font.size = Pt(9)
    styles["Title"].font.name = "Arial"
    styles["Title"].font.size = Pt(22)
    styles["Heading 1"].font.name = "Arial"
    styles["Heading 1"].font.size = Pt(14)
    styles["Heading 2"].font.name = "Arial"
    styles["Heading 2"].font.size = Pt(11)

    title = doc.add_heading("MOEX ISS · отчёт проверки доступа", 0)
    title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p = doc.add_paragraph()
    p.add_run("Источник: ").bold = True
    p.add_run(_fmt(payload.get("source", "MOEX ISS")))
    p.add_run("    Метод: ").bold = True
    p.add_run(_fmt(payload.get("method", "—")))
    p.add_run("    Транспорт: ").bold = True
    p.add_run(_fmt(payload.get("transport", "—")))
    p = doc.add_paragraph(
        "Сформировано: " + datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    )
    p.runs[0].font.color.rgb = RGBColor(100, 100, 100)

    ok_count = sum(
        1 for item in results
        if all(_status(item, key) == "ok" for key in (
            "security_metadata", "market_security", "candleborders", "candles_first_page"
        ))
    )
    doc.add_heading("Краткий итог", level=1)
    doc.add_paragraph(
        f"Инструментов в отчёте: {len(results)}. Полностью успешных проверок: "
        f"{ok_count}. Проверка считается полной, только если успешны metadata, "
        "market route, candleborders и первая страница candles."
    )

    doc.add_heading("Сводная таблица", level=1)
    table = doc.add_table(rows=1, cols=7)
    table.style = "Light Shading Accent 1"
    headers = ["SECID", "Маршрут", "Metadata", "Market", "Borders", "Candles", "Доступный диапазон"]
    for cell, label in zip(table.rows[0].cells, headers):
        cell.text = label
    for item in results:
        cells = table.add_row().cells
        cells[0].text = _fmt(item.get("secid"))
        cells[1].text = f"{_fmt(item.get('engine'))}/{_fmt(item.get('market'))}/{_fmt(item.get('board_configured'))}"
        cells[2].text = _status(item, "security_metadata")
        cells[3].text = _status(item, "market_security")
        cells[4].text = _status(item, "candleborders")
        cells[5].text = _status(item, "candles_first_page")
        cells[6].text = _date_range(item)
        for cell in cells:
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER

    doc.add_heading("Карточки инструментов", level=1)
    for item in results:
        doc.add_heading(f"{_fmt(item.get('secid'))} · {_fmt(item.get('id'))}", level=2)
        p = doc.add_paragraph()
        p.add_run("Предварительный маршрут: ").bold = True
        p.add_run(
            f"{_fmt(item.get('engine'))} / {_fmt(item.get('market'))} / "
            f"board={_fmt(item.get('board_configured'))}; interval={_fmt(item.get('interval'))}"
        )
        security = _first_row(item, "market_security") or _first_row(item, "security_metadata")
        if security:
            p = doc.add_paragraph()
            p.add_run("Идентификация: ").bold = True
            preferred = ("secid", "shortname", "name", "is_trading", "primary_boardid", "boardid")
            summary = [f"{key}={_fmt(security[key])}" for key in preferred if key in security]
            p.add_run("; ".join(summary) if summary else _fmt(security))
        candle = _block(item.get("candles_first_page"))
        if candle.get("columns"):
            p = doc.add_paragraph()
            p.add_run("Колонки свечей: ").bold = True
            p.add_run(", ".join(map(str, candle["columns"])))
        if candle.get("sample"):
            p = doc.add_paragraph()
            p.add_run("Пример первой свечи: ").bold = True
            p.add_run(_fmt(candle["sample"][0]))
        doc.add_paragraph("Диапазон candleborders: " + _date_range(item))

        for key, label in (
            ("security_metadata", "Metadata"),
            ("market_security", "Market route"),
            ("candleborders", "Candleborders"),
            ("candles_first_page", "Candles"),
        ):
            part = _block(item.get(key))
            if part.get("status") != "ok":
                p = doc.add_paragraph()
                p.add_run(f"{label}: ").bold = True
                p.add_run(_fmt(part.get("error", part.get("status", "нет результата"))))

    doc.add_heading("Как читать результат", level=1)
    doc.add_paragraph(
        "Этот отчёт показывает только ответы probe-запросов. Он не подтверждает "
        "полноту истории, непрерывность торговых сессий, корректность методологии "
        "индекса или пригодность ряда для моделирования. Даты и board следует "
        "сверить с фактическими полями ответа ISS перед массовой загрузкой."
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    doc.save(output)


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a compact DOCX report from MOEX probe JSON.")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    if not args.input.exists():
        parser.error(f"Input file not found: {args.input}")
    payload = json.loads(args.input.read_text(encoding="utf-8"))
    if not isinstance(payload, dict) or not isinstance(payload.get("results"), list):
        parser.error("Input JSON must be an object containing a 'results' list")
    build_report(payload, args.output)
    print(f"DOCX report saved: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

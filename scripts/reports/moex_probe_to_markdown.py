"""Render a Markdown report from the complete MOEX probe JSON."""
from __future__ import annotations
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_INPUT = ROOT / "data/interim/moex_probe.json"
DEFAULT_OUTPUT = ROOT / "docs/data_audit/moex_probe_report.md"


def _block(value: Any) -> dict:
    return value if isinstance(value, dict) else {}


def _status(item: dict, key: str) -> str:
    return str(_block(item.get(key)).get("status", "not_run"))


def _rows(section: dict, data_key: str, columns_key: str) -> list[dict]:
    rows, columns = section.get(data_key, []), section.get(columns_key, [])
    if not isinstance(rows, list):
        return []
    result = []
    for row in rows:
        if isinstance(row, dict):
            result.append(row)
        elif isinstance(row, list) and isinstance(columns, list) and columns:
            result.append(dict(zip(columns, row)))
    return result


def _fmt(value: Any) -> str:
    if value is None or value == "":
        return "—"
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    return str(value)


def _cell(value: Any) -> str:
    return _fmt(value).replace("|", "\\|").replace("\n", " ").replace("\r", " ")


def _border_rows(item: dict) -> list[dict]:
    return _rows(_block(item.get("candleborders")), "borders", "borders_columns")


def _range_summary(rows: list[dict]) -> str:
    parts = []
    for row in rows:
        lower = {str(k).lower(): v for k, v in row.items()}
        start = lower.get("from", lower.get("begin", lower.get("date")))
        end = lower.get("till", lower.get("to", lower.get("end")))
        board = lower.get("boardid", lower.get("board", lower.get("board_group_id")))
        interval = lower.get("interval")
        parts.append(f"{_fmt(start)} → {_fmt(end)} [BOARD/BOARD_GROUP={_fmt(board)}, INTERVAL={_fmt(interval)}]")
    return "; ".join(parts) if parts else "не получен"


def _append_rows(lines: list[str], title: str, section: dict,
                 data_key: str, columns_key: str) -> None:
    columns = section.get(columns_key, [])
    rows = _rows(section, data_key, columns_key)
    lines.extend([f"#### {title}", ""])
    if not isinstance(columns, list) or not columns:
        lines.extend(["- Columns: not returned", "- Rows: none", ""])
        return
    lines.append("- Columns: " + ", ".join(f"`{_cell(c)}`" for c in columns))
    if not rows:
        lines.extend(["- Rows: none", ""])
        return
    lines.extend(["", "| # | " + " | ".join(_cell(c) for c in columns) + " |",
                  "|---:|" + "|".join("---" for _ in columns) + "|"])
    for index, row in enumerate(rows, 1):
        lines.append("| " + str(index) + " | " +
                     " | ".join(_cell(row.get(str(c))) for c in columns) + " |")
    lines.append("")


def _security_summary(item: dict) -> dict:
    for key in ("market_security", "security_metadata"):
        section = _block(item.get(key))
        rows = _rows(section, "security", "columns")
        if rows:
            return rows[0]
    return {}


def build_report(payload: dict, output: Path) -> None:
    results = payload.get("results", [])
    generated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    required = ("security_metadata", "market_security", "candleborders", "candles_first_page")
    complete = sum(all(_status(item, key) == "ok" for key in required) for item in results)
    lines = [
        "# MOEX ISS probe report", "",
        f"- Source: **{_cell(payload.get('source', 'MOEX ISS'))}**",
        f"- Method: **{_cell(payload.get('method', '—'))}**",
        f"- Transport: **{_cell(payload.get('transport', '—'))}**",
        f"- Generated (UTC): **{generated}**",
        f"- Instruments: **{len(results)}**",
        f"- Fully successful probes: **{complete}/{len(results)}**", "",
        "> Generated from the local probe JSON. Keep the JSON in data/interim/; commit this Markdown report instead.", "",
        "## Summary", "",
        "| SECID | Configured route | Metadata | Market route | Candleborders | First candle page | Border rows | Reported ranges |",
        "|---|---|---|---|---|---|---:|---|",
    ]
    for item in results:
        route = "/".join(_fmt(item.get(k)) for k in ("engine", "market", "board_configured"))
        borders = _border_rows(item)
        cells = [item.get("secid"), route, _status(item, "security_metadata"),
                 _status(item, "market_security"), _status(item, "candleborders"),
                 _status(item, "candles_first_page"), len(borders), _range_summary(borders)]
        lines.append("| " + " | ".join(_cell(v) for v in cells) + " |")

    lines.extend(["", "## Instrument details", ""])
    for item in results:
        secid = _fmt(item.get("secid"))
        lines.extend([
            f"### {secid} ({_fmt(item.get('id'))})", "",
            f"- Configured route: {_fmt(item.get('engine'))}/{_fmt(item.get('market'))}/{_fmt(item.get('board_configured'))}",
            f"- Data class: {_fmt(item.get('data_class'))}",
            f"- Candle interval: {_fmt(item.get('interval'))}",
        ])
        security = _security_summary(item)
        if security:
            preferred = ("secid", "shortname", "name", "is_trading", "primary_boardid", "boardid", "decimals")
            fields = [f"{key}={_cell(security[key])}" for key in preferred if key in security]
            if fields:
                lines.append("- Security identity: " + "; ".join(fields))
        candle = _block(item.get("candles_first_page"))
        if candle.get("columns"):
            lines.append("- Candle columns: " + ", ".join(_cell(c) for c in candle["columns"]))
        if candle.get("sample"):
            lines.append("- First candle sample: " + _cell(candle["sample"][0]))
        borders = _block(item.get("candleborders"))
        _append_rows(lines, "candleborders: complete structure", borders, "borders", "borders_columns")
        _append_rows(lines, "candleborders: durations", borders, "durations", "durations_columns")
        for key, label in (("security_metadata", "Metadata"), ("market_security", "Market route"),
                           ("candleborders", "Candleborders"), ("candles_first_page", "Candles")):
            part = _block(item.get(key))
            if part.get("status") != "ok":
                lines.append(f"- **{label} error:** {_cell(part.get('error', part.get('status', 'no result')))}")
        lines.append("")

    lines.extend([
        "## Interpretation limits", "",
        "- Every returned candleborders row is shown with its original column names and all values, including BOARDID or BOARD_GROUP_ID and INTERVAL where supplied.",
        "- Candleborders reports server-provided bounds; it does not prove continuous trading-session coverage.",
        "- A market-level candle request is not automatically equivalent to downloading each board separately. Board semantics must be resolved before treating board rows as independent series.",
        "- A successful first-page request proves endpoint access for the tested route, not full-history availability.",
        "- Missing sessions must not be inferred from calendar dates alone; an authoritative trading calendar is required.", "",
    ])
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a Markdown report from MOEX probe JSON.")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    if not args.input.exists():
        parser.error(f"Input file not found: {args.input}")
    payload = json.loads(args.input.read_text(encoding="utf-8"))
    if not isinstance(payload, dict) or not isinstance(payload.get("results"), list):
        parser.error("Input JSON must be an object containing a results list")
    build_report(payload, args.output)
    print(f"Markdown report saved: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

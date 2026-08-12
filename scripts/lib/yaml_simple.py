"""Minimal YAML subset loader/dumper for workbench manifests (stdlib only).

Supports: maps, lists, scalars (str/int/float/bool/null), block scalars (|),
flow sequences ([a, b]), nested indentation. Not a full YAML 1.2 implementation.
"""
from __future__ import annotations

import re
from typing import Any


def load(text: str) -> Any:
    lines = text.splitlines()
    cleaned: list[str] = []
    for line in lines:
        if re.match(r"^\s*#", line):
            continue
        cleaned.append(line.rstrip())
    while cleaned and cleaned[-1] == "":
        cleaned.pop()
    value, _ = _parse_block(cleaned, 0, 0)
    return value


def load_file(path: str) -> Any:
    with open(path, encoding="utf-8") as f:
        return load(f.read())


def dump(data: Any) -> str:
    return _dump(data, 0).rstrip() + "\n"


def _parse_block(lines: list[str], idx: int, indent: int) -> tuple[Any, int]:
    if idx >= len(lines):
        return None, idx
    line = lines[idx]
    if not line.strip():
        return _parse_block(lines, idx + 1, indent)
    cur = _indent(line)
    if cur < indent:
        return None, idx
    stripped = line.strip()
    if stripped == "-" or stripped.startswith("- "):
        return _parse_list(lines, idx, cur)
    if ":" in stripped and not stripped.startswith(":"):
        return _parse_map(lines, idx, cur)
    return _parse_scalar(stripped), idx + 1


def _is_list_item(stripped: str) -> bool:
    return stripped == "-" or stripped.startswith("- ")


def _parse_map(lines: list[str], idx: int, indent: int) -> tuple[dict, int]:
    result: dict[str, Any] = {}
    while idx < len(lines):
        line = lines[idx]
        if not line.strip():
            idx += 1
            continue
        cur = _indent(line)
        if cur < indent:
            break
        if cur > indent:
            raise ValueError(f"Unexpected indent at line {idx + 1}: {line}")
        stripped = line.strip()
        if _is_list_item(stripped):
            break
        if ":" not in stripped:
            raise ValueError(f"Expected key: value at line {idx + 1}: {line}")
        key, rest = _split_key(stripped)
        rest = rest.strip()
        if rest in ("|", ">"):
            value, idx = _parse_block_scalar(lines, idx + 1, indent + 2)
            result[key] = value
            continue
        if rest == "":
            if idx + 1 < len(lines):
                nxt = lines[idx + 1]
                if nxt.strip() and _indent(nxt) > indent:
                    if _is_list_item(nxt.strip()):
                        value, idx = _parse_list(lines, idx + 1, _indent(nxt))
                    else:
                        value, idx = _parse_map(lines, idx + 1, _indent(nxt))
                    result[key] = value
                    continue
            result[key] = None
            idx += 1
            continue
        result[key] = _parse_scalar(rest)
        idx += 1
    return result, idx


def _parse_list(lines: list[str], idx: int, indent: int) -> tuple[list, int]:
    result: list[Any] = []
    while idx < len(lines):
        line = lines[idx]
        if not line.strip():
            idx += 1
            continue
        cur = _indent(line)
        if cur < indent:
            break
        stripped = line.strip()
        if not _is_list_item(stripped):
            break
        item_text = "" if stripped == "-" else stripped[2:].strip()
        if item_text == "" or item_text in ("|", ">"):
            if item_text in ("|", ">"):
                value, idx = _parse_block_scalar(lines, idx + 1, indent + 2)
                result.append(value)
                continue
            if idx + 1 < len(lines) and lines[idx + 1].strip() and _indent(lines[idx + 1]) > indent:
                nxt = lines[idx + 1]
                if _is_list_item(nxt.strip()):
                    value, idx = _parse_list(lines, idx + 1, _indent(nxt))
                else:
                    value, idx = _parse_map(lines, idx + 1, _indent(nxt))
                result.append(value)
                continue
            result.append(None)
            idx += 1
            continue
        if ":" in item_text and not item_text.startswith('"') and not item_text.startswith("'"):
            key, rest = _split_key(item_text)
            obj: dict[str, Any] = {}
            rest = rest.strip()
            if rest == "":
                if idx + 1 < len(lines) and _indent(lines[idx + 1]) > indent:
                    nested, idx = _parse_map(lines, idx + 1, _indent(lines[idx + 1]))
                    obj[key] = nested
                else:
                    obj[key] = None
                    idx += 1
            elif rest in ("|", ">"):
                value, idx = _parse_block_scalar(lines, idx + 1, indent + 2)
                obj[key] = value
            else:
                obj[key] = _parse_scalar(rest)
                idx += 1
            while idx < len(lines):
                nline = lines[idx]
                if not nline.strip():
                    idx += 1
                    continue
                nindent = _indent(nline)
                if nindent <= indent:
                    break
                if _is_list_item(nline.strip()):
                    break
                if nindent >= indent + 2 and ":" in nline:
                    nested_map, idx = _parse_map(lines, idx, indent + 2)
                    obj.update(nested_map)
                    break
                break
            result.append(obj)
            continue
        result.append(_parse_scalar(item_text))
        idx += 1
    return result, idx


def _parse_block_scalar(lines: list[str], idx: int, indent: int) -> tuple[str, int]:
    collected: list[str] = []
    while idx < len(lines):
        line = lines[idx]
        if line.strip() == "":
            collected.append("")
            idx += 1
            continue
        if _indent(line) < indent:
            break
        collected.append(line[indent:] if len(line) >= indent else line.lstrip())
        idx += 1
    while collected and collected[-1] == "":
        collected.pop()
    return "\n".join(collected), idx


def _split_key(stripped: str) -> tuple[str, str]:
    in_single = False
    in_double = False
    for i, ch in enumerate(stripped):
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif ch == ":" and not in_single and not in_double:
            return stripped[:i].strip(), stripped[i + 1 :]
    raise ValueError(f"No key separator in: {stripped}")


def _indent(line: str) -> int:
    return len(line) - len(line.lstrip(" "))


def _parse_scalar(text: str) -> Any:
    if text in ("null", "~", ""):
        return None
    if text == "true":
        return True
    if text == "false":
        return False
    if re.match(r"^-?\d+$", text):
        return int(text)
    if re.match(r"^-?\d+\.\d+$", text):
        return float(text)
    if (text.startswith('"') and text.endswith('"')) or (
        text.startswith("'") and text.endswith("'")
    ):
        return text[1:-1]
    if " #" in text:
        text = text.split(" #", 1)[0].rstrip()
    if text.startswith("[") and text.endswith("]"):
        inner = text[1:-1].strip()
        if not inner:
            return []
        parts: list[str] = []
        buf = ""
        in_q = None
        for ch in inner:
            if in_q:
                buf += ch
                if ch == in_q:
                    in_q = None
                continue
            if ch in ('"', "'"):
                in_q = ch
                buf += ch
                continue
            if ch == ",":
                parts.append(buf.strip())
                buf = ""
                continue
            buf += ch
        if buf.strip():
            parts.append(buf.strip())
        return [_parse_scalar(p) for p in parts]
    return text


def _dump(data: Any, indent: int) -> str:
    pad = "  " * indent
    if data is None:
        return "null\n"
    if isinstance(data, bool):
        return ("true" if data else "false") + "\n"
    if isinstance(data, (int, float)):
        return f"{data}\n"
    if isinstance(data, str):
        if data == "":
            return '""\n'
        if "\n" in data or data.strip() != data:
            out = "|\n"
            for line in data.splitlines() or [""]:
                out += f"{pad}  {line}\n"
            return out
        if data in ("true", "false", "null") or re.match(r"^-?\d+(\.\d+)?$", data):
            return f'"{data}"\n'
        if any(c in data for c in ":#{}[]&*!|>%@`'\"\\") or data.startswith("- "):
            escaped = data.replace("\\", "\\\\").replace('"', '\\"')
            return f'"{escaped}"\n'
        return f"{data}\n"
    if isinstance(data, list):
        if not data:
            return "[]\n"
        out = ""
        for item in data:
            if isinstance(item, dict):
                if not item:
                    out += f"{pad}- {{}}\n"
                    continue
                first = True
                for key, value in item.items():
                    prefix = f"{pad}- " if first else f"{pad}  "
                    first = False
                    if isinstance(value, (dict, list)) and value:
                        out += f"{prefix}{key}:\n{_dump(value, indent + 2)}"
                    elif isinstance(value, list) and not value:
                        out += f"{prefix}{key}: []\n"
                    else:
                        out += f"{prefix}{key}: {_dump(value, 0).rstrip()}\n"
            elif isinstance(item, list):
                out += f"{pad}-\n{_dump(item, indent + 1)}"
            else:
                out += f"{pad}- {_dump(item, 0).rstrip()}\n"
        return out
    if isinstance(data, dict):
        if not data:
            return "{}\n"
        out = ""
        for key, value in data.items():
            if isinstance(value, (dict, list)) and value:
                out += f"{pad}{key}:\n{_dump(value, indent + 1)}"
            elif isinstance(value, list) and not value:
                out += f"{pad}{key}: []\n"
            else:
                out += f"{pad}{key}: {_dump(value, 0).rstrip()}\n"
        return out
    return f"{data}\n"

"""Conservative canonicalisation of explicitly evidenced percentage-point targets.

This module operates on reference annotations before evaluation, never on model
predictions. It preserves the original target unless a restricted arithmetic
unit trace demonstrates that the reference uses percentage points while the
declared response format requires a fraction. Ambiguous cases remain unchanged.
"""

from __future__ import annotations

import math
import re
from typing import Any


_NUM = r"[+-]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:[eE][+-]?\d+)?"
_NUMBER = re.compile(r"(?<![\w.])" + _NUM + r"(?![\w.])")
_PERCENT = re.compile(r"(?<![\w.])(?:(?P<plain>" + _NUM + r")\s*%|\(\s*(?P<accounting>" + _NUM + r")\s*\)\s*%)")
_CALL = re.compile(r"([a-z_]+)\(([^()]*)\)", re.I)
_CUE = re.compile(r"percent|percentage|%|\b(?:interest|tax|discount|inflation|risk.free|growth)\s+rates?\b|\b(?:gross|operating|profit)\s+margin\b", re.I)


def _float(value: str) -> float:
    number = float(value.replace(",", "").replace("−", "-"))
    if not math.isfinite(number) or abs(number) > 1e100:
        raise ValueError("Unbounded numeric reference")
    return number


def _close(left: float, right: float) -> bool:
    return math.isclose(left, right, rel_tol=1e-10, abs_tol=1e-10)


def _context_strings(row: dict):
    context = row.get("context", {})
    for i, cells in enumerate(context.get("table", [])):
        for j, text in enumerate(cells):
            yield f"table[{i}][{j}]", str(text)
    for key in ("pre_text", "post_text"):
        for i, text in enumerate(context.get(key, [])):
            yield f"{key}[{i}]", str(text)
    for i, paragraph in enumerate(context.get("paragraphs", [])):
        yield f"paragraphs[{i}]", str(paragraph.get("text", ""))


def _source_numbers(row: dict):
    percentage, bare = [], []
    for location, original in _context_strings(row):
        text = original.replace("−", "-")
        spans = []
        for match in _PERCENT.finditer(text):
            value = _float(match.group("plain") or match.group("accounting"))
            if match.group("accounting") is not None:
                value = -abs(value)
            percentage.append({"value": value, "location": location, "literal": match.group(), "text": original[:180]})
            spans.append(match.span())
        for match in _NUMBER.finditer(text):
            if any(start <= match.start() and match.end() <= end for start, end in spans):
                continue
            bare.append({"value": _float(match.group()), "location": location, "literal": match.group()})
    return percentage, bare


def _written_fraction(answer: Any, raw: float) -> bool:
    text = str(answer).strip().replace("−", "-")
    match = re.fullmatch(r"\s*(" + _NUM + r")\s*%\s*", text)
    return bool(match and abs(_float(match.group(1)) / 100 - raw) <= max(1e-4, .02 * abs(raw)))


def canonical_finqa_target(row: dict, gold: dict) -> dict[str, Any]:
    """Return canonical target plus an auditable, conservative unit decision.

    Numerical literals matching explicit report percentages are percentage-point
    operands only if the same value has no bare occurrence in the supplied
    report context. Explicit ``75%`` program tokens already denote fractions.
    FinQA ``const_*`` operands are dimensionless. Addition/subtraction preserve
    percentage points; their ratio is dimensionless. Multiplication/division by
    a declared constant preserves the unit, except factors 100 and .01, whose
    potential scale-conversion meaning is treated as ambiguous. Raw literal
    counts are not silently promoted to dimensionless constants.
    """
    raw = gold.get("execution_answer", gold.get("target"))
    if isinstance(raw, bool) or not isinstance(raw, (int, float)) or not math.isfinite(raw):
        raise ValueError("A finite numeric execution_answer is required")
    raw = float(raw)
    result: dict[str, Any] = {
        "raw_target": raw, "target": raw, "transformed": False, "factor": 1.0,
        "status": "unchanged", "reason": "No demonstrated percentage-point output",
        "operand_evidence": [], "propagation_trace": [], "possible_ambiguity": False,
    }
    question = row.get("question", "")
    if re.search(r"basis\s+points?|\bbps\b", question, re.I):
        result["reason"] = "Question explicitly requests basis-point units"
        return result
    if _written_fraction(gold.get("answer"), raw):
        result["reason"] = "Written percentage already agrees with fractional execution target"
        return result
    if not _CUE.search(question):
        result["reason"] = "No explicit percentage or percentage-rate question cue"
        return result
    percentages, bare = _source_numbers(row)
    if not percentages:
        result["reason"] = "No explicit percent-valued source operands"
        return result
    values: list[dict[str, Any]] = []
    used_percent_evidence = False
    uncertain_operand = False

    def operand(token: str) -> dict[str, Any]:
        nonlocal used_percent_evidence, uncertain_operand
        token = token.strip()
        if re.fullmatch(r"#\d+", token):
            index = int(token[1:])
            if index >= len(values):
                raise ValueError("Invalid reference in gold program")
            return values[index]
        if token.startswith("const_"):
            literal = token[6:]
            if literal.startswith("m"):
                literal = "-" + literal[1:]
            if re.fullmatch(r"-?\d+_\d+", literal):
                literal = literal.replace("_", ".")
            return {"value": _float(literal), "unit": "dimensionless", "declared_constant": True}
        if token.endswith("%"):
            return {"value": _float(token[:-1]) / 100, "unit": "dimensionless", "declared_constant": False}
        value = _float(token)
        percent_matches = [item for item in percentages if _close(item["value"], value)]
        bare_matches = [item for item in bare if _close(item["value"], value)]
        if percent_matches:
            used_percent_evidence = True
            result["operand_evidence"].append({"operand": token, "percent_occurrences": percent_matches[:5], "bare_occurrences": bare_matches[:5]})
            if bare_matches:
                uncertain_operand = True
                return {"value": value, "unit": "ambiguous", "declared_constant": False}
            return {"value": value, "unit": "percent_point", "declared_constant": False}
        return {"value": value, "unit": "untyped", "declared_constant": False}

    program = str(gold.get("program") or "")
    position = 0
    try:
        for match in _CALL.finditer(program):
            if program[position:match.start()].strip(" ,;\n\t"):
                raise ValueError("Unsupported gold-program syntax")
            op = match.group(1).lower()
            arguments = match.group(2).split(",")
            if len(arguments) != 2 or op not in {"add", "subtract", "multiply", "divide"}:
                raise ValueError("Unsupported operation for conservative unit tracing")
            a, b = [operand(token) for token in arguments]
            if op == "add": value = a["value"] + b["value"]
            elif op == "subtract": value = a["value"] - b["value"]
            elif op == "multiply": value = a["value"] * b["value"]
            else: value = a["value"] / b["value"]
            if not math.isfinite(value) or abs(value) > 1e100:
                raise ValueError("Unbounded program result")
            unit = "untyped"
            if op in {"add", "subtract"} and a["unit"] == b["unit"] and a["unit"] in {"percent_point", "dimensionless"}:
                unit = a["unit"]
            elif op == "divide" and a["unit"] == b["unit"] == "percent_point":
                unit = "dimensionless"
            elif a["unit"] == b["unit"] == "dimensionless":
                unit = "dimensionless"
            elif op in {"multiply", "divide"} and a["unit"] == "percent_point" and b["declared_constant"]:
                unit = "ambiguous_scale" if abs(b["value"]) in {100.0, .01} else "percent_point"
            elif op == "multiply" and b["unit"] == "percent_point" and a["declared_constant"]:
                unit = "ambiguous_scale" if abs(a["value"]) in {100.0, .01} else "percent_point"
            elif "ambiguous" in a["unit"] or "ambiguous" in b["unit"]:
                unit = "ambiguous"
            values.append({"value": value, "unit": unit, "declared_constant": False})
            result["propagation_trace"].append({"operation": match.group(), "left_unit": a["unit"], "right_unit": b["unit"], "result_unit": unit, "result_value": value})
            position = match.end()
        if not values or program[position:].strip(" ,;\n\t"):
            raise ValueError("Incomplete or unsupported gold program")
    except (ValueError, ZeroDivisionError, OverflowError) as exc:
        result.update(status="unresolved", reason=str(exc), possible_ambiguity=used_percent_evidence)
        return result
    final = values[-1]
    result["final_program_unit"] = final["unit"]
    if abs(final["value"] - raw) > max(1e-4, .01 * abs(raw)):
        result.update(status="unresolved", reason="Arithmetic program does not agree with raw execution target", possible_ambiguity=used_percent_evidence)
    elif final["unit"] == "percent_point":
        result.update(target=raw / 100, transformed=True, factor=.01, status="normalised",
                      reason="Explicit percent-valued operands propagate to a percentage-point output; declared response format is fractional")
    elif final["unit"] == "dimensionless":
        result["reason"] = "Arithmetic output is dimensionless; no blanket percentage rescaling"
    elif used_percent_evidence:
        result.update(status="unresolved", reason="Percentage evidence exists but unit propagation is ambiguous", possible_ambiguity=True)
    else:
        result["reason"] = "Program operands do not establish percentage-point output units"
    if uncertain_operand:
        result["ambiguous_source_operand"] = True
    return result


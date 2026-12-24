"""Bounded numerical evaluation and paired, cluster-level benchmark statistics.

Targets must already use the experiment's canonical units. In particular, TAT-QA
percentage targets are fractions, and FinQA targets are its execution answers.
No reference answer is consulted while extracting or evaluating a prediction.
"""

from __future__ import annotations

import ast
import math
import random
import re
from collections import defaultdict
from typing import Any, Hashable, Mapping, Sequence


class EvaluationError(ValueError):
    """The supplied expression is unsupported, non-finite, or outside limits."""


def _bounded(value: Any, max_abs: float) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise EvaluationError("Only real numerical values are allowed")
    try:
        result = float(value)
    except (OverflowError, ValueError) as exc:
        raise EvaluationError("Numerical conversion overflow") from exc
    if not math.isfinite(result) or abs(result) > max_abs:
        raise EvaluationError("Non-finite value or magnitude limit exceeded")
    return result


def safe_evaluate(
    expression: str,
    *,
    max_abs: float = 1e100,
    max_exponent: float = 12.0,
    max_nodes: int = 128,
    max_depth: int = 24,
) -> float:
    """Evaluate constants and +, -, *, /, ** using a restricted AST walker.

    Function calls, attributes, names, collections, comparisons, boolean values,
    modulo, and floor division are rejected. Every intermediate result is
    bounded. An exponent's absolute value may not exceed ``max_exponent``.
    The operation is deliberately not Python ``eval``.
    """
    if not isinstance(expression, str) or not expression.strip():
        raise EvaluationError("Empty expression")
    if len(expression) > 4096:
        raise EvaluationError("Expression length limit exceeded")
    if not math.isfinite(max_abs) or max_abs <= 0 or max_exponent < 0:
        raise ValueError("Invalid evaluation limits")
    try:
        tree = ast.parse(expression.strip(), mode="eval")
    except (SyntaxError, ValueError, RecursionError, MemoryError) as exc:
        raise EvaluationError("Invalid arithmetic syntax") from exc
    if sum(1 for _ in ast.walk(tree)) > max_nodes:
        raise EvaluationError("Expression node limit exceeded")

    def visit(node: ast.AST, depth: int = 0) -> float:
        if depth > max_depth:
            raise EvaluationError("Expression depth limit exceeded")
        if isinstance(node, ast.Expression):
            return visit(node.body, depth + 1)
        if isinstance(node, ast.Constant):
            return _bounded(node.value, max_abs)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            value = visit(node.operand, depth + 1)
            return _bounded(-value if isinstance(node.op, ast.USub) else value, max_abs)
        if not isinstance(node, ast.BinOp):
            raise EvaluationError(f"Unsupported syntax: {type(node).__name__}")
        if not isinstance(node.op, (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow)):
            raise EvaluationError(f"Unsupported operation: {type(node.op).__name__}")
        left, right = visit(node.left, depth + 1), visit(node.right, depth + 1)
        try:
            if isinstance(node.op, ast.Add):
                result = left + right
            elif isinstance(node.op, ast.Sub):
                result = left - right
            elif isinstance(node.op, ast.Mult):
                result = left * right
            elif isinstance(node.op, ast.Div):
                result = left / right
            else:
                if abs(right) > max_exponent:
                    raise EvaluationError("Exponent limit exceeded")
                result = left**right
        except (OverflowError, ZeroDivisionError, ValueError) as exc:
            if isinstance(exc, EvaluationError):
                raise
            raise EvaluationError("Undefined or overflowing arithmetic") from exc
        return _bounded(result, max_abs)

    return visit(tree)


_DSL_CALL = re.compile(r"([A-Za-z_]\w*)\s*\(([^()]*)\)")
_DSL_OPS = {"add": "+", "subtract": "-", "multiply": "*", "divide": "/", "exp": "**"}
_NUMBER = re.compile(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?\Z")


def _evaluate_dsl(program: str) -> float:
    """Evaluate arithmetic FinQA steps, with backward #k references only."""
    text = re.sub(r"(?:,\s*)?\bEOF\s*$", "", program.strip(), flags=re.I).strip()
    results: list[float] = []
    position = 0

    def operand(token: str) -> float:
        token = token.strip()
        if re.fullmatch(r"#\d+", token):
            index = int(token[1:])
            if index >= len(results):
                raise EvaluationError("Forward or missing FinQA reference")
            return results[index]
        if token.startswith("const_"):
            token = token[len("const_"):]
            if token.startswith("m"):
                token = "-" + token[1:]
            if re.fullmatch(r"-?\d+_\d+", token):
                token = token.replace("_", ".")
        if not _NUMBER.fullmatch(token):
            raise EvaluationError("Unsupported FinQA operand")
        return _bounded(float(token), 1e100)

    for match in _DSL_CALL.finditer(text):
        if text[position:match.start()].strip(" ,;\n\r\t"):
            raise EvaluationError("Unexpected text between FinQA steps")
        op = match.group(1).lower()
        if op not in _DSL_OPS:
            raise EvaluationError(f"Unsupported FinQA operation: {op}")
        arguments = match.group(2).split(",")
        if len(arguments) != 2:
            raise EvaluationError("A FinQA arithmetic step needs two operands")
        left, right = (operand(arg) for arg in arguments)
        results.append(safe_evaluate(f"({left!r}){_DSL_OPS[op]}({right!r})"))
        if len(results) > 32:
            raise EvaluationError("FinQA step limit exceeded")
        position = match.end()
    if not results or text[position:].strip(" ,;\n\r\t"):
        raise EvaluationError("Invalid FinQA program")
    return results[-1]


def _candidate(raw: Any) -> str:
    if isinstance(raw, (int, float)) and not isinstance(raw, bool):
        return str(raw)
    if not isinstance(raw, str):
        raise EvaluationError("Prediction must be text or a number")
    if len(raw) > 16384:
        raise EvaluationError("Response length limit exceeded")
    text = re.sub(r"<think>.*?</think>", "", raw, flags=re.I | re.S).strip()
    if re.search(r"</?think\b", text, flags=re.I):
        raise EvaluationError("Incomplete thinking block")
    # Explicit final markers take precedence; incidental numbers in prose do not.
    markers = list(re.finditer(
        r"(?:^|\n)\s*(?:final(?:\s+answer)?|answer|expression|result)\s*[:=]\s*(.*)",
        text, flags=re.I,
    ))
    if markers:
        last = markers[-1]
        remainder = text[last.start():]
        text = re.sub(
            r"^\s*(?:final(?:\s+answer)?|answer|expression|result)\s*[:=]\s*",
            "", remainder, count=1, flags=re.I,
        ).strip()
    fence = re.fullmatch(r"```(?:python|text|json|math)?\s*\n?(.*?)\n?```", text, flags=re.I | re.S)
    if fence:
        text = fence.group(1).strip()
    if text.startswith("`") and text.endswith("`") and not text.startswith("``"):
        text = text[1:-1].strip()
    if text.startswith("$") and text.endswith("$") and len(text) > 2:
        text = text[1:-1].strip()
    boxed = re.fullmatch(r"\\boxed\{([^{}]*)\}", text, flags=re.S)
    if boxed:
        text = boxed.group(1).strip()
    text = text.replace("−", "-").replace("×", "*").replace("÷", "/")
    if not text or len(text) > 4096:
        raise EvaluationError("Empty expression or expression length limit exceeded")
    return text


def parse_prediction(raw: Any) -> dict[str, Any]:
    """Extract a single explicit expression and return its value or a parse error.

    Closed thinking blocks, explicit final-answer labels, and whole code fences
    are accepted. Bare explanatory prose and equation chains are rejected.
    A trailing percent sign divides the expression by 100. Thousands separators
    are accepted in ordinary arithmetic, but not inside FinQA DSL operands.
    """
    expression: str | None = None
    try:
        expression = _candidate(raw)
        if re.search(r"\b[A-Za-z_]\w*\s*\(", expression):
            value = _evaluate_dsl(expression)
        else:
            expression = re.sub(
                r"(?<![\w.])\d{1,3}(?:,\d{3})+(?:\.\d+)?(?![\w.])",
                lambda match: match.group().replace(",", ""), expression,
            )
            if expression.endswith("%"):
                expression = f"({expression[:-1].strip()})/100"
            value = safe_evaluate(expression)
        return {"value": value, "expression": expression, "parse_error": None}
    except (EvaluationError, OverflowError, ValueError, TypeError) as exc:
        return {"value": None, "expression": expression, "parse_error": str(exc)}


def score_prediction(raw: Any, target: float) -> dict[str, Any]:
    """Score a model output against a finite canonical numerical target.

    Correctness tolerance is max(1e-4, .01 * abs(target)); execution_exact uses
    equality after rounding both values to five decimal places. Severe errors
    include every invalid output and absolute error / max(abs(target), .01) > .5.
    Sign and scale flags are false for invalid outputs, which are counted by the
    separate invalid flag and severe rate. Scale errors mean approximately 100x
    or .01x target magnitude, each within a 1% relative tolerance.
    """
    target = _bounded(target, 1e100)
    parsed = parse_prediction(raw)
    value = parsed["value"]
    result: dict[str, Any] = {
        **parsed, "target": target, "invalid": value is None,
        "correct": False, "execution_exact": False, "severe": True,
        "sign_error": False, "scale_error": False,
        "absolute_error": None, "relative_absolute_error": None,
    }
    if value is None:
        return result
    absolute_error = abs(value - target)
    relative_error = absolute_error / max(abs(target), .01)
    ratio = abs(value / target) if abs(target) > 1e-12 else None
    result.update(
        correct=absolute_error <= max(1e-4, .01 * abs(target)),
        execution_exact=round(value, 5) == round(target, 5),
        severe=relative_error > .5,
        sign_error=(value * target < 0),
        scale_error=(ratio is not None and (
            math.isclose(ratio, 100.0, rel_tol=.01, abs_tol=0.0)
            or math.isclose(ratio, .01, rel_tol=.01, abs_tol=0.0)
        )),
        absolute_error=absolute_error,
        relative_absolute_error=relative_error,
    )
    return result


def _percentile(values: Sequence[float], probability: float) -> float:
    ordered = sorted(values)
    index = (len(ordered) - 1) * probability
    lower, upper = math.floor(index), math.ceil(index)
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (index - lower)


def _indicator(score: Mapping[str, Any], key: str) -> float:
    value = score[key]
    if value not in (False, True, 0, 1) or value is None:
        raise ValueError(f"Score {key!r} must be a binary indicator")
    return float(value)


def paired_cluster_bootstrap(
    baseline_scores: Sequence[Mapping[str, Any]],
    candidate_scores: Sequence[Mapping[str, Any]],
    clusters: Sequence[Hashable],
    *,
    n_boot: int = 4000,
    seed: int = 20261209,
    confidence: float = .95,
) -> dict[str, Any]:
    """Compare aligned policies using a paired, question-weighted cluster bootstrap.

    Whole supplied clusters are sampled with replacement; every question in a
    sampled report/company is retained, including multiplicity. Replicate rates
    use that replicate's question count. Differences are candidate minus
    baseline: positive accuracy differences and negative severe differences are
    improvements. Intervals describe benchmark sampling uncertainty conditional
    on frozen systems and do not certify risk under distribution shift.
    """
    n = len(baseline_scores)
    if not n or len(candidate_scores) != n or len(clusters) != n:
        raise ValueError("Scores and clusters must be nonempty and aligned")
    if n_boot < 1 or not 0 < confidence < 1:
        raise ValueError("n_boot must be positive and confidence between 0 and 1")
    metrics = {"accuracy": "correct", "severe_rate": "severe", "invalid_rate": "invalid"}
    grouped: dict[Hashable, list[int]] = defaultdict(list)
    for index, group in enumerate(clusters):
        if group is None:
            raise ValueError("A cluster identifier is required for every item")
        grouped[group].append(index)
    arrays: dict[str, tuple[list[float], list[float]]] = {}
    estimates: dict[str, Any] = {}
    for name, key in metrics.items():
        base = [_indicator(score, key) for score in baseline_scores]
        candidate = [_indicator(score, key) for score in candidate_scores]
        arrays[name] = (base, candidate)
        base_rate, candidate_rate = sum(base) / n, sum(candidate) / n
        estimates[name] = {
            "baseline": base_rate, "candidate": candidate_rate,
            "difference": candidate_rate - base_rate,
            "baseline_ci": None, "candidate_ci": None, "difference_ci": None,
        }
    result: dict[str, Any] = {
        "n_items": n, "n_clusters": len(grouped), "n_boot": n_boot,
        "seed": seed, "confidence": confidence,
        "resampling_unit": "supplied report/company cluster",
        "weighting": "question-weighted paired ratio bootstrap",
        "difference_direction": "candidate minus baseline",
        "metrics": estimates,
        "corrected_errors": sum(
            not bool(base["correct"]) and bool(candidate["correct"])
            for base, candidate in zip(baseline_scores, candidate_scores)
        ),
        "introduced_errors": sum(
            bool(base["correct"]) and not bool(candidate["correct"])
            for base, candidate in zip(baseline_scores, candidate_scores)
        ),
        "warnings": [],
    }
    if len(grouped) < 2:
        result["warnings"].append("Fewer than two clusters: no bootstrap interval computed.")
        return result
    if len(grouped) < 10:
        result["warnings"].append("Few clusters: percentile intervals may be unstable.")
    groups = list(grouped.values())
    sizes = [len(indices) for indices in groups]
    group_sums = {
        name: [
            (sum(base[index] for index in indices), sum(candidate[index] for index in indices))
            for indices in groups
        ]
        for name, (base, candidate) in arrays.items()
    }
    draws = {name: {"baseline": [], "candidate": [], "difference": []} for name in metrics}
    rng = random.Random(seed)
    for _ in range(n_boot):
        selected = [rng.randrange(len(groups)) for _ in groups]
        denominator = sum(sizes[index] for index in selected)
        for name in metrics:
            base_rate = sum(group_sums[name][index][0] for index in selected) / denominator
            candidate_rate = sum(group_sums[name][index][1] for index in selected) / denominator
            draws[name]["baseline"].append(base_rate)
            draws[name]["candidate"].append(candidate_rate)
            draws[name]["difference"].append(candidate_rate - base_rate)
    tail = (1 - confidence) / 2
    for name in metrics:
        for field in ("baseline", "candidate", "difference"):
            estimates[name][f"{field}_ci"] = [
                _percentile(draws[name][field], tail),
                _percentile(draws[name][field], 1 - tail),
            ]
    return result


def compare_policies(
    policy_scores: Mapping[str, Sequence[Mapping[str, Any]]],
    clusters: Sequence[Hashable],
    baseline_name: str,
    *,
    n_boot: int = 4000,
    seed: int = 20261209,
    confidence: float = .95,
) -> dict[str, Any]:
    """Return aligned comparisons with common resampling against one baseline."""
    if baseline_name not in policy_scores:
        raise ValueError("The named baseline is absent")
    return {
        "baseline": baseline_name,
        "comparisons": {
            name: paired_cluster_bootstrap(
                policy_scores[baseline_name], scores, clusters,
                n_boot=n_boot, seed=seed, confidence=confidence,
            )
            for name, scores in policy_scores.items() if name != baseline_name
        },
    }


paired_bootstrap_stats = paired_cluster_bootstrap

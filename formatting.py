"""Markdown math formatting helpers for Streamlit display."""

from __future__ import annotations

import re

_MATH_OR_CODE_RE = re.compile(
    r"(\$\$.*?\$\$|\$[^$\n]+\$|`[^`\n]+`)",
    flags=re.DOTALL,
)
_PLACEHOLDER = "@@EASYAPMATH{}@@"
_NAMED_MATH_RE = re.compile(
    r"(?P<function>\b(?P<name>sqrt|sin|cos|tan|sec|csc|cot|arcsin|arccos|arctan|ln|log|exp)"
    r"\s*\((?P<arg>[^()]*)\))"
    r"|(?P<limit>\blim_\{(?P<limit_arg>[^{}]*)\})",
    flags=re.IGNORECASE,
)
_INFINITY_RE = re.compile(r"\binfinity\b", flags=re.IGNORECASE)
_PI_RE = re.compile(r"\bpi\b", flags=re.IGNORECASE)
_GREEK_WORDS = {
    "alpha": r"\alpha",
    "beta": r"\beta",
    "gamma": r"\gamma",
    "delta": r"\delta",
    "Delta": r"\Delta",
    "epsilon": r"\epsilon",
    "theta": r"\theta",
    "lambda": r"\lambda",
    "mu": r"\mu",
    "sigma": r"\sigma",
    "Sigma": r"\Sigma",
    "omega": r"\omega",
    "Omega": r"\Omega",
    "phi": r"\phi",
    "rho": r"\rho",
    "tau": r"\tau",
}
_GREEK_RE = re.compile(
    r"\b(" + "|".join(re.escape(word) for word in _GREEK_WORDS) + r")\b"
)
_WORD_OPERATORS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bnot\s+equal\s+to\b", flags=re.IGNORECASE), r"\neq"),
    (re.compile(r"\bgreater\s+than\s+or\s+equal\s+to\b", flags=re.IGNORECASE), r"\ge"),
    (re.compile(r"\bless\s+than\s+or\s+equal\s+to\b", flags=re.IGNORECASE), r"\le"),
    (re.compile(r"\bplus\s+or\s+minus\b", flags=re.IGNORECASE), r"\pm"),
    (re.compile(r"\bapproximately\s+equal\s+to\b", flags=re.IGNORECASE), r"\approx"),
)
_UNIT_WORDS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bmicrocoulombs?\b", flags=re.IGNORECASE), r"\mu\text{C}"),
    (re.compile(r"\bmicrofarads?\b", flags=re.IGNORECASE), r"\mu\text{F}"),
    (re.compile(r"\bmicrometers?\b", flags=re.IGNORECASE), r"\mu\text{m}"),
    (re.compile(r"\bmicroamperes?\b", flags=re.IGNORECASE), r"\mu\text{A}"),
)
_DEGREES_RE = re.compile(r"(?P<num>\d+(?:\.\d+)?)\s*degrees?\b", flags=re.IGNORECASE)
_OHMS_RE = re.compile(r"(?P<num>\d+(?:\.\d+)?)\s*ohms?\b", flags=re.IGNORECASE)
_INVERSE_FN_RE = re.compile(
    r"\b(?P<fn>[A-Za-z])\s+inverse\s+of\s+(?P<arg>[A-Za-z0-9.-]+)\b",
    flags=re.IGNORECASE,
)
_SUBSCRIPT_RE = re.compile(
    r"(?<![A-Za-z0-9_])(?P<base>[A-Za-z])_(?P<sub>[A-Za-z0-9]{1,4})(?![A-Za-z0-9_])"
)
_INNER_FUNCTION_RE = re.compile(
    r"\b(?P<name>sin|cos|tan|sec|csc|cot|arcsin|arccos|arctan|ln|log|exp)\s*(?=\()",
    flags=re.IGNORECASE,
)
_INTEGRAL_BOUNDS_RE = re.compile(
    r"\b(?:the\s+)?definite\s+integral\s+of\s+(?P<body>.+?)\s+from\s+"
    r"(?P<var>[A-Za-z])\s*=\s*(?P<lo>.+?)\s+to\s+"
    r"(?:(?P<var2>[A-Za-z])\s*=\s*)?(?P<hi>.+?)"
    r"(?=\s*(?:[.;?!]|\b(?:Enter|equals|is|are|when|where)\b|$))",
    flags=re.IGNORECASE,
)
_INTEGRAL_WRT_RE = re.compile(
    r"\b(?:the\s+)?(?:antiderivative|indefinite\s+integral|integral)\s+of\s+"
    r"(?P<body>.+?)\s+with\s+respect\s+to\s+(?P<var>[A-Za-z])\b",
    flags=re.IGNORECASE,
)
_ANTIDERIVATIVE_STATEMENT_RE = re.compile(
    r"\b[Aa]n\s+antiderivative\s+of\s+(?P<body>.+?)\s+is\s+(?P<result>.+?)(?=[.;?!]|$)",
    flags=re.IGNORECASE,
)
_SUMMATION_BOUNDS_RE = re.compile(
    r"\b(?:sum|summation)\s+from\s+"
    r"(?P<var>[A-Za-z])\s*=\s*(?P<lo>.+?)\s+to\s+(?P<hi>.+?)\s+of\s+"
    r"(?P<body>.+?)(?=\s*(?:[.;?!]|\b(?:equals|is|are|when|where|can|which)\b|$))",
    flags=re.IGNORECASE,
)
_SUMMATION_OF_BOUNDS_RE = re.compile(
    r"\b(?:sum|summation)\s+of\s+(?P<body>.+?)\s+from\s+"
    r"(?P<var>[A-Za-z])\s*=\s*(?P<lo>.+?)\s+to\s+(?P<hi>.+?)"
    r"(?=\s*(?:[.;?!]|\b(?:equals|is|are|when|where|can|which)\b|$))",
    flags=re.IGNORECASE,
)
_PRODUCT_BOUNDS_RE = re.compile(
    r"\b(?:product|prod)(?:\s+notation)?\s+from\s+"
    r"(?P<var>[A-Za-z])\s*=\s*(?P<lo>.+?)\s+to\s+(?P<hi>.+?)\s+of\s+"
    r"(?P<body>.+?)(?=\s*(?:[.;?!]|\b(?:equals|is|are|when|where|can|which)\b|$))",
    flags=re.IGNORECASE,
)
_PRODUCT_OF_BOUNDS_RE = re.compile(
    r"\b(?:product|prod)(?:\s+notation)?\s+of\s+(?P<body>.+?)\s+from\s+"
    r"(?P<var>[A-Za-z])\s*=\s*(?P<lo>.+?)\s+to\s+(?P<hi>.+?)"
    r"(?=\s*(?:[.;?!]|\b(?:equals|is|are|when|where|can|which)\b|$))",
    flags=re.IGNORECASE,
)
_DERIVATIVE_WRT_RE = re.compile(
    r"\b(?:the\s+)?derivative\s+of\s+(?P<body>.+?)\s+with\s+respect\s+to\s+"
    r"(?P<var>[A-Za-z])\b",
    flags=re.IGNORECASE,
)
_DERIVATIVE_IS_RE = re.compile(
    r"\b[Tt]he\s+derivative\s+is\s+(?P<func>[A-Za-z]+)'"
    r"(?:\((?P<arg>[^)]*)\))?\s*=\s*(?P<rhs>.+?)(?=[.;?!]|$)",
    flags=re.IGNORECASE,
)
_LIMIT_OF_RE = re.compile(
    r"\b(?:the\s+)?limit\s+of\s+(?P<body>.+?)\s+as\s+(?P<var>[A-Za-z])\s+"
    r"(?:approaches|goes\s+to|tends\s+to)\s+(?P<target>.+?)"
    r"(?=\s*(?:[.;?!]|\b(?:is|equals|are|when|where)\b|$))",
    flags=re.IGNORECASE,
)
_POWER = (
    r"(?P<base>\([^()]*\)|[A-Za-z0-9_.]+)"
    r"\^(?P<exp>\{[^{}]+\}|\([^()\s]+\)|[+-]?\d+(?:\.\d+)?|[A-Za-z])"
)
_POWER_RE = re.compile(_POWER)
_MATH_TOKEN_RE = re.compile(
    r"(?<![A-Za-z0-9_.])"
    r"(?:"
    r"(?P<times_coef>\d+(?:\.\d+)?)\s*\*\s*10\^(?P<times_exp>\{[^{}]+\}|[+-]?\d+)"
    r"|"
    r"(?P<sci_coef>\d+(?:\.\d+)?)[eE](?P<sci_exp>[+-]?\d+)"
    r"|"
    + _POWER
    + r")"
)


def _clean_exponent(value: str) -> str:
    if value.startswith("{") and value.endswith("}"):
        return value[1:-1]
    if value.startswith("(") and value.endswith(")"):
        return value[1:-1]
    return value


def _format_inner_math(text: str) -> str:
    formatted = text.replace("->", r"\to ")
    formatted = _INNER_FUNCTION_RE.sub(
        lambda match: f"\\{match.group('name').lower()}", formatted
    )
    formatted = _INFINITY_RE.sub(lambda _: r"\infty", formatted)
    formatted = _PI_RE.sub(lambda _: r"\pi", formatted)
    formatted = _GREEK_RE.sub(lambda match: _GREEK_WORDS[match.group(1)], formatted)
    formatted = formatted.replace("*", r" \cdot ")
    formatted = _POWER_RE.sub(
        lambda match: (
            f"{match.group('base')}^{{{_clean_exponent(match.group('exp'))}}}"
        ),
        formatted,
    )
    return re.sub(r"\s+", " ", formatted).strip()


def _replace_math_token(match: re.Match[str]) -> str:
    coefficient = match.group("times_coef") or match.group("sci_coef")
    if not coefficient:
        base = match.group("base")
        return f"${base}^{{{_clean_exponent(match.group('exp'))}}}$"
    exponent = _clean_exponent(match.group("times_exp") or match.group("sci_exp"))
    return f"${coefficient} \\times 10^{{{exponent}}}$"


def _integral_bounds_latex(match: re.Match[str]) -> str:
    body = _format_inner_math(match.group("body"))
    lower = _format_inner_math(match.group("lo"))
    upper = _format_inner_math(match.group("hi"))
    variable = match.group("var")
    return f"\\int_{{{lower}}}^{{{upper}}} {body}\\,d{variable}"


def _series_bounds_latex(match: re.Match[str], operator: str) -> str:
    body = _format_inner_math(match.group("body"))
    lower = _format_inner_math(match.group("lo"))
    upper = _format_inner_math(match.group("hi"))
    variable = match.group("var")
    return f"\\{operator}_{{{variable}={lower}}}^{{{upper}}} {body}"


def _format_plain_segment(text: str) -> str:
    stored: list[str] = []

    def store(latex: str) -> str:
        stored.append(f"${latex}$")
        return _PLACEHOLDER.format(len(stored) - 1)

    def render_named(match: re.Match[str]) -> str:
        if match.group("function"):
            name = match.group("name").lower()
            argument = _format_inner_math(match.group("arg"))
            if name == "sqrt":
                return store(f"\\sqrt{{{argument}}}")
            return store(f"\\{name}({argument})")
        argument = _format_inner_math(match.group("limit_arg"))
        return store(f"\\lim_{{{argument}}}")

    def render_integral_wrt(match: re.Match[str]) -> str:
        body = _format_inner_math(match.group("body"))
        variable = match.group("var")
        return store(f"\\int {body}\\,d{variable}")

    def render_antiderivative(match: re.Match[str]) -> str:
        body = _format_inner_math(match.group("body"))
        result = _format_inner_math(match.group("result"))
        return store(f"\\int {body}\\,dx = {result} + C")

    def render_derivative_wrt(match: re.Match[str]) -> str:
        body = _format_inner_math(match.group("body"))
        variable = match.group("var")
        return store(f"\\frac{{d}}{{d{variable}}}\\left({body}\\right)")

    def render_derivative_is(match: re.Match[str]) -> str:
        function = match.group("func")
        argument = _format_inner_math(match.group("arg") or "x")
        rhs = _format_inner_math(match.group("rhs"))
        return store(
            f"\\frac{{d}}{{dx}}\\left({function}({argument})\\right) = {rhs}"
        )

    def render_limit_of(match: re.Match[str]) -> str:
        body = _format_inner_math(match.group("body"))
        variable = match.group("var")
        target = _format_inner_math(match.group("target"))
        return store(f"\\lim_{{{variable} \\to {target}}} {body}")

    formatted = _INTEGRAL_BOUNDS_RE.sub(
        lambda match: store(_integral_bounds_latex(match)), text
    )
    formatted = _INTEGRAL_WRT_RE.sub(render_integral_wrt, formatted)
    formatted = _ANTIDERIVATIVE_STATEMENT_RE.sub(render_antiderivative, formatted)
    formatted = _SUMMATION_BOUNDS_RE.sub(
        lambda match: store(_series_bounds_latex(match, "sum")), formatted
    )
    formatted = _SUMMATION_OF_BOUNDS_RE.sub(
        lambda match: store(_series_bounds_latex(match, "sum")), formatted
    )
    formatted = _PRODUCT_BOUNDS_RE.sub(
        lambda match: store(_series_bounds_latex(match, "prod")), formatted
    )
    formatted = _PRODUCT_OF_BOUNDS_RE.sub(
        lambda match: store(_series_bounds_latex(match, "prod")), formatted
    )
    formatted = _DERIVATIVE_WRT_RE.sub(render_derivative_wrt, formatted)
    formatted = _DERIVATIVE_IS_RE.sub(render_derivative_is, formatted)
    formatted = _LIMIT_OF_RE.sub(render_limit_of, formatted)
    formatted = _NAMED_MATH_RE.sub(render_named, formatted)
    formatted = _INVERSE_FN_RE.sub(
        lambda match: store(f"{match.group('fn')}^{{-1}}({match.group('arg')})"),
        formatted,
    )
    formatted = _DEGREES_RE.sub(
        lambda match: store(f"{match.group('num')}^\\circ"),
        formatted,
    )
    formatted = _OHMS_RE.sub(
        lambda match: f"{match.group('num')} {store(r'\Omega')}",
        formatted,
    )
    for pattern, latex in _UNIT_WORDS:
        formatted = pattern.sub(lambda _, tex=latex: store(tex), formatted)
    for pattern, latex in _WORD_OPERATORS:
        formatted = pattern.sub(lambda _, tex=latex: store(tex), formatted)
    formatted = _INFINITY_RE.sub(lambda _: store(r"\infty"), formatted)
    formatted = _PI_RE.sub(lambda _: store(r"\pi"), formatted)
    formatted = _GREEK_RE.sub(
        lambda match: store(_GREEK_WORDS[match.group(1)]), formatted
    )
    formatted = _SUBSCRIPT_RE.sub(
        lambda match: store(f"{match.group('base')}_{{{match.group('sub')}}}"),
        formatted,
    )
    formatted = _MATH_TOKEN_RE.sub(_replace_math_token, formatted)
    for index, latex in enumerate(stored):
        formatted = formatted.replace(_PLACEHOLDER.format(index), latex)
    return formatted


def format_math_markdown(text: str | None) -> str:
    """Render caret, scientific, and function notation as inline LaTeX."""
    if not text:
        return ""
    parts = _MATH_OR_CODE_RE.split(str(text))
    for index in range(0, len(parts), 2):
        parts[index] = _format_plain_segment(parts[index])
    return "".join(parts)

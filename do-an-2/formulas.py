"""Công thức toán dạng OMML để Word hiển thị và chỉnh sửa được."""
from lxml import etree

M = "http://schemas.openxmlformats.org/officeDocument/2006/math"
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def _m(tag, *children, **attrs):
    node = etree.Element(f"{{{M}}}{tag}", nsmap={"m": M, "w": W})
    for key, value in attrs.items():
        node.set(f"{{{M}}}{key}", str(value))
    for child in children:
        node.append(child)
    return node


def t(text, plain=False):
    run = _m("r")
    if plain:
        run.append(_m("rPr", _m("sty", val="p")))
    rpr = etree.SubElement(run, f"{{{W}}}rPr")
    fonts = etree.SubElement(rpr, f"{{{W}}}rFonts")
    fonts.set(f"{{{W}}}ascii", "Cambria Math")
    fonts.set(f"{{{W}}}hAnsi", "Cambria Math")
    body = _m("t")
    body.text = text
    body.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    run.append(body)
    return run


def group(tag, items):
    return _m(tag, *(items if isinstance(items, (list, tuple)) else [items]))


def sub(base, low):
    return _m("sSub", group("e", base), group("sub", low))


def sup(base, high):
    return _m("sSup", group("e", base), group("sup", high))


def frac(num, den):
    return _m("f", group("num", num), group("den", den))


def total(low, high, body):
    props = _m("naryPr", _m("chr", val="\u2211"), _m("limLoc", val="undOvr"))
    return _m("nary", props, group("sub", low), group("sup", high), group("e", body))


FORMULAS = {
    "cosine": [t("cos", True), t("(a, b) = "), frac(t("a \u00b7 b"), t("\u2016a\u2016 \u00b7 \u2016b\u2016"))],
    "score": [t("S = "), sub(t("w"), t("fit", True)), t(" \u00b7 fit \u2212 "), sub(t("w"), t("load", True)),
              t(" \u00b7 load + "), sub(t("w"), t("perf", True)), t(" \u00b7 perf")],
    "ogd": [sub(t("w"), t("t+1")), t(" = \u03a0 ( "), sub(t("w"), t("t")), t(" + "), sub(t("\u03b7"), t("t")),
            t(" ("), sup(t("x"), t("+", True)), t(" \u2212 "), sup(t("x"), t("\u2212", True)), t(") )")],
    "mrr": [t("MRR", True), t(" = "), frac(t("1"), t("N")),
            total(t("i=1"), t("N"), frac(t("1"), sub(t("r"), t("i"))))],
    "alpha": [sub(t("w"), t("fit", True)), t(" = 0,88 \u00b7 \u03b1 ;   "), sub(t("w"), t("load", True)),
              t(" = 0,88 \u00b7 (1 \u2212 \u03b1) ;   "), sub(t("w"), t("perf", True)), t(" = 0,12")],
}


def omath(key):
    return _m("oMath", *FORMULAS[key])

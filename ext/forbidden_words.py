import re
from docutils import nodes
from sphinx.util import logging
from sphinx.errors import ExtensionError

logger = logging.getLogger(__name__)


def check_doctree(app, doctree):
    words = app.config.forbidden_words
    if not words:
        return

    flags = 0 if app.config.forbidden_words_case_sensitive else re.IGNORECASE
    pattern = re.compile(
        r"\b(" + "|".join(re.escape(w) for w in words) + r")\b", flags
    )
    found = False

    for node in doctree.findall(nodes.Text):
        for m in pattern.finditer(node.astext()):
            logger.error(
                "Forbidden word found: %r", m.group(0),
                location=node,           # reports file and line where possible
                type="forbidden_words",  # lets you suppress via suppress_warnings
            )
            found = True

    if found:
        raise ExtensionError(f"Forbidden words found in {doctree.document['source']}.")


def setup(app):
    app.add_config_value("forbidden_words", [], "env")
    app.add_config_value("forbidden_words_case_sensitive", False, "env")
    app.connect("doctree-read", check_doctree)
    return {"version": "1.0", "parallel_read_safe": True, "parallel_write_safe": True}

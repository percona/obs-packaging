"""Build-time stand-in for sphinx_github_style, which no distribution packages.

Patroni's docs/conf.py imports get_linkcode_resolve() at module level (master,
not yet in the 4.1 releases).  The extension itself is disabled by
debian/patches/disable_sphinx_github_style.patch, so the resolver is never
called; it only has to be importable.  debian/rules puts this directory on
PYTHONPATH for the docs build.
"""


def get_linkcode_resolve(*args, **kwargs):
    return lambda domain, info: None

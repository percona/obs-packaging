#!/usr/bin/env python3
"""Check that versioned dependencies on our packages include the epoch.

All Percona server packages have an epoch (RPM: 1, Debian: 2 or 3). A
versioned dependency written without the epoch counts as epoch 0, and the
package managers compare the epoch first:

    Requires: percona-postgresql18-libs >= 18.7       (read as >= 0:18.7)
    installed: percona-postgresql18-libs-1:18.6        1:18.6 > 0:18.7: satisfied

So the minimum version is never enforced (>=, >), and an exact or upper bound
(=, <=, <) can never be met. This is how percona-postgis35_18, built against
18.7.1, was installed next to an 18.6 server and failed to load (undefined
symbol heap_datum_check).

The check reads the published repository indexes only (no installs). For
every versioned Requires / Recommends (RPM) or Depends / Pre-Depends /
Recommends (Debian) without an epoch, whose target package in the same
repository has an epoch, it reports:

    bug    the version check does not work: a real minimum is not enforced,
           or an exact/upper bound can never be met
    wrong  the required version is higher than every version of the target
           (e.g. percona-pgaudit18 >= 18.7 while pgaudit is 18.1): it only
           installs BECAUSE the epoch is missing, so adding the epoch alone
           would break the install; the version itself must be fixed

Minimums below every version of the target's line (Debian's automatic
libpq5 >= 9.0~, ...) change nothing and are not reported. The same dependency
line seen in several repositories, architectures or releases is reported once.

Exit status: 0, unless --strict and a finding is not in the config's
epoch.allowed list (1); 2 when no repository could be read.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "package_dep_parity", Path(__file__).with_name("package_dep_parity.py")
)
pdp = importlib.util.module_from_spec(_spec)
sys.modules.setdefault(_spec.name, pdp)
_spec.loader.exec_module(pdp)

NS = pdp.RPM_NS
RPM_OPS = {"GE": ">=", "GT": ">", "EQ": "=", "LE": "<=", "LT": "<"}
DEB_OPS = {">=": ">=", ">>": ">", "=": "=", "<=": "<=", "<<": "<"}
DEB_DEP = re.compile(
    r"^\s*([a-z0-9][a-z0-9+.-]*)(?::\w+)?\s*"
    r"(?:\(\s*(>=|<=|>>|<<|=)\s*([^)\s]+)\s*\))?"
)


# ----------------------------------------------------------------- parsing


def _evr(epoch, ver, rel) -> str:
    out = "%s:%s" % (epoch, ver) if epoch not in (None, "", "0") else (ver or "")
    return out + ("-%s" % rel if rel else "")


def rpm_findings(primary: bytes) -> list:
    """Versioned requirements without an epoch on a package that has one."""
    root = ET.fromstring(primary)
    epochs: dict = defaultdict(set)  # provided name -> epochs it comes with
    versions: dict = defaultdict(set)  # provided name -> "e:v-r" of real packages
    pkgs = []
    for p in root.findall("c:package", NS):
        if p.get("type") != "rpm" or p.findtext("c:arch", "", NS) == "src":
            continue
        name = p.findtext("c:name", "", NS)
        v = p.find("c:version", NS)
        pe = (v.get("epoch") if v is not None else "0") or "0"
        fmt = p.find("c:format", NS)
        srpm = fmt.findtext("rpm:sourcerpm", "", NS) if fmt is not None else ""
        source = (
            srpm[: -len(".src.rpm")].rsplit("-", 2)[0]
            if srpm.endswith(".src.rpm")
            else name
        )
        pkgs.append((name, fmt, source))
        epochs[name].add(pe)
        if v is not None:
            versions[name].add(_evr(pe, v.get("ver"), v.get("rel")))
        for e in fmt.findall("rpm:provides/rpm:entry", NS) if fmt is not None else []:
            # a versioned provide carries its own epoch, an unversioned one the package's
            epochs[e.get("name")].add((e.get("epoch") or "0") if e.get("flags") else pe)
    out = []
    for name, fmt, source in pkgs:
        if fmt is None:
            continue
        for kind in ("requires", "recommends"):
            for e in fmt.findall("rpm:%s/rpm:entry" % kind, NS):
                flags, dep = e.get("flags"), e.get("name") or ""
                if flags not in RPM_OPS or (e.get("epoch") or "0") != "0":
                    continue
                with_epoch = sorted(x for x in epochs.get(dep, ()) if x != "0")
                if with_epoch:
                    out.append(
                        finding(
                            name,
                            source,
                            dep,
                            kind,
                            RPM_OPS[flags],
                            _evr(None, e.get("ver"), e.get("rel")),
                            with_epoch,
                            sorted(versions.get(dep, ())),
                        )
                    )
    return out


def _stanzas(text: str):
    for stanza in re.split(r"\n\s*\n", text.strip()):
        fields: dict = {}
        last = None
        for line in stanza.splitlines():
            if line[:1] in (" ", "\t") and last:
                fields[last] += " " + line.strip()
            elif ":" in line:
                last, _, v = line.partition(":")
                fields[last.strip()] = v.strip()
        if fields.get("Package"):
            yield fields


def _deb_epoch(version: str) -> str:
    return version.split(":", 1)[0] if ":" in version else "0"


def deb_findings(text: str) -> list:
    stanzas = list(_stanzas(text))
    epochs: dict = defaultdict(set)
    versions: dict = defaultdict(set)
    for f in stanzas:
        e = _deb_epoch(f.get("Version", ""))
        epochs[f["Package"]].add(e)
        versions[f["Package"]].add(f.get("Version", ""))
        for part in f.get("Provides", "").split(","):
            m = DEB_DEP.match(part)
            if m:  # "foo (= 1:2.0)" carries its own epoch, plain "foo" the package's
                epochs[m.group(1)].add(_deb_epoch(m.group(3)) if m.group(3) else e)
    out = []
    for f in stanzas:
        source = (f.get("Source") or f["Package"]).split("(")[0].strip()
        for field, kind in (
            ("Depends", "depends"),
            ("Pre-Depends", "pre-depends"),
            ("Recommends", "recommends"),
        ):
            for group in f.get(field, "").split(","):
                for alt in group.split("|"):
                    m = DEB_DEP.match(alt)
                    if not m or not m.group(2) or ":" in m.group(3):
                        continue
                    with_epoch = sorted(
                        x for x in epochs.get(m.group(1), ()) if x != "0"
                    )
                    if with_epoch:
                        out.append(
                            finding(
                                f["Package"],
                                source,
                                m.group(1),
                                kind,
                                DEB_OPS[m.group(2)],
                                m.group(3),
                                with_epoch,
                                sorted(versions.get(m.group(1), ())),
                            )
                        )
    return out


# ----------------------------------------------------------------- verdict


def _nums(version: str) -> list:
    """Leading numbers of the upstream version: '1:18.7.1-2.el9' -> [18, 7, 1]."""
    v = re.split(r"[-~+]", version.split(":", 1)[-1], maxsplit=1)[0]
    return [int(x) for x in re.findall(r"\d+", v)[:3]]


def verdict(op: str, wanted: str, target_versions: list) -> str:
    """bug, wrong or harmless (see the module docstring)."""
    if op not in (">=", ">"):
        return "bug"  # an exact or upper bound with the wrong epoch never matches
    want = _nums(wanted)
    have = [_nums(t) for t in target_versions if _nums(t)]
    if not want or not have:
        return "bug"  # a virtual target (postgresql-18): nothing to compare with
    if all(want > h for h in have):
        return "wrong"
    if len(want) < 2 or want[0] < min(h[0] for h in have):
        return "harmless"  # a floor below the whole line (libpq5 >= 9.0~)
    return "bug"


def finding(pkg, source, dep, kind, op, wanted, target_epochs, target_versions):
    return {
        "package": pkg,
        "source": source,
        "dependency": dep,
        "kind": kind,
        "op": op,
        "wanted": wanted,
        "target_epoch": ",".join(target_epochs),
        "target_version": ", ".join(target_versions[:2]),
        "verdict": verdict(op, wanted, target_versions),
    }


# ----------------------------------------------------------------- report


def _plain(name: str) -> str:
    """percona-postgresql18-libs(x86-64) -> percona-postgresql18-libs."""
    return re.sub(r"\([a-z0-9_]+-64\)$", "", name)


def _upstream(version: str) -> str:
    """14.25-4.2.el9 -> 14.25: the release differs per OS."""
    return version.split("-", 1)[0] if re.match(r"^[0-9][^-]*-", version) else version


def group(per_repo: dict) -> dict:
    """{cause: {...}}: the same dependency line (source, package, dependency,
    operator) seen in several repositories, architectures or releases."""
    causes: dict = {}
    for repo, found in per_repo.items():
        for f in found:
            key = (
                f["verdict"],
                f["source"],
                _plain(f["package"]),
                _plain(f["dependency"]),
                f["op"],
                f["kind"],
            )
            c = causes.setdefault(
                key,
                {"repos": set(), "wanted": set(), "target": f["target_version"]},
            )
            c["repos"].add(repo)
            c["wanted"].add(_upstream(f["wanted"]))
            c["target"] = c["target"] or f["target_version"]
    return causes


def allowed(cause: tuple, allowlist: list) -> dict | None:
    _, source, pkg, dep, _, _ = cause
    for a in allowlist:
        if re.fullmatch(str(a.get("package")), pkg) or a.get("package") == "*":
            d = str(a.get("dependency", "*"))
            if d == "*" or re.fullmatch(d, dep):
                return a
    return None


NOTHING_CHECKED = '**Nothing was checked**: no repository could be read (see "Not checked" above). This is an error, not a pass.'

TITLES = {
    "bug": "Bugs: the version check does not work",
    "wrong": "Wrong version: installs only because the epoch is missing (adding the epoch alone breaks the install)",
}
EFFECT = {
    ">=": "minimum not enforced",
    ">": "minimum not enforced",
    "=": "can never be met",
    "<=": "can never be met",
    "<": "can never be met",
}


def report_markdown(
    project: str, causes: dict, read: list, missing: dict, allowlist: list
) -> tuple:
    shown = {k: c for k, c in causes.items() if k[0] != "harmless"}
    new = {k: c for k, c in shown.items() if not allowed(k, allowlist)}
    lines = [
        "### 4. Dependencies without the epoch: `%s`" % project,
        "",
        "%d repositories checked; **%d bug(s)**, **%d wrong version(s)**, %d allowlisted."
        % (
            len(read),
            sum(1 for k in new if k[0] == "bug"),
            sum(1 for k in new if k[0] == "wrong"),
            len(shown) - len(new),
        ),
        "",
    ]
    if new:
        per_source: dict = defaultdict(
            lambda: {"verdicts": set(), "pkgs": set(), "n": 0}
        )
        for k in new:
            s = per_source[k[1]]
            s["verdicts"].add(k[0])
            s["pkgs"].add(k[2])
            s["n"] += 1
        lines += [
            "What to fix, by source package:",
            "",
            "| Source package | Problem | Binary packages | Dependency lines |",
            "|---|---|---|---|",
        ]
        for src, s in sorted(per_source.items()):
            problem = " + ".join(
                {"bug": "version check does not work", "wrong": "wrong version"}[v]
                for v in ("bug", "wrong")
                if v in s["verdicts"]
            )
            lines.append(
                "| %s | %s | %s | %d |"
                % (src, problem, ", ".join(sorted(s["pkgs"])), s["n"])
            )
        lines.append("")
        for v in ("bug", "wrong"):
            keys = sorted(k for k in new if k[0] == v)
            if not keys:
                continue
            lines += [
                "**%s** (%d):" % (TITLES[v], len(keys)),
                "",
                "| Package | Dependency | Target is | Effect | Repositories |",
                "|---|---|---|---|---|",
            ]
            for k in sorted(keys, key=lambda k: (k[1], k[2], k[3])):
                _, _, pkg, dep, op, kind = k
                c = new[k]
                lines.append(
                    "| %s | `%s %s %s` (%s) | %s | %s | %s |"
                    % (
                        pkg,
                        dep,
                        op,
                        " / ".join(sorted(c["wanted"])),
                        kind,
                        c["target"] or "a package with an epoch",
                        EFFECT[op],
                        ", ".join(sorted(c["repos"])),
                    )
                )
            lines.append("")
        lines.append(
            "Fix: write the epoch in the dependency, e.g. `>= 1:%{pgminorversion}` or "
            "`= %{epoch}:%{version}-%{release}` (RPM), `(>= 2:18.7)` (Debian). "
            "A wrong version needs the right version too.\n"
        )
    if missing:
        lines.append(
            "Not checked: "
            + ", ".join("%s (%s)" % (r, why) for r, why in sorted(missing.items()))
            + "\n"
        )
    if not read:
        lines.append("%s\n" % NOTHING_CHECKED)
    return "\n".join(lines), new


# ----------------------------------------------------------------- main


def load_findings(url: str, fmt: str) -> list:
    """Findings of one repository; SystemExit (with the reason) when it
    cannot be read, like the other package-deps checks."""
    if fmt == "rpm":
        repomd = pdp.fetch(url + "repodata/repomd.xml")
        if repomd is None:
            raise SystemExit("no RPM repository at %s" % url)
        for data in ET.fromstring(repomd).findall("r:data", NS):
            if data.get("type") == "primary":
                href = data.find("r:location", NS).get("href")
                primary = pdp.fetch(url + href)
                if primary is None:
                    raise SystemExit(
                        "no %s at %s (repository is being republished?)" % (href, url)
                    )
                return rpm_findings(pdp.decompress(primary, href))
        raise SystemExit("no primary metadata in %srepodata/repomd.xml" % url)
    for name in ("Packages.xz", "Packages.gz", "Packages"):
        data = pdp.fetch(url + name)
        if data is not None:
            return deb_findings(pdp.decompress(data, name).decode("utf-8", "replace"))
    raise SystemExit("no Debian Packages index at %s" % url)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument(
        "--project", required=True, help="OBS project, e.g. isv:percona:ppg:staging:17"
    )
    ap.add_argument("--rpm-repos", help="comma separated; default from the config")
    ap.add_argument("--deb-repos", help="comma separated; default from the config")
    ap.add_argument("--base-url", default="https://download.opensuse.org")
    ap.add_argument("--config", default=".github/package-deps-qa.yaml")
    ap.add_argument("--json", help="write the full result here")
    ap.add_argument(
        "--summary", help="append the Markdown report here (e.g. $GITHUB_STEP_SUMMARY)"
    )
    ap.add_argument(
        "--strict", action="store_true", help="exit 1 on findings not in the allowlist"
    )
    args = ap.parse_args(argv)
    cfg = pdp.load_qa_config(args.config)
    repos_cfg = cfg.get("repos") or {}
    rpm_repos = (
        args.rpm_repos.split(",")
        if args.rpm_repos is not None
        else list(repos_cfg.get("rpm") or ["RockyLinux_9"])
    )
    deb_repos = (
        args.deb_repos.split(",")
        if args.deb_repos is not None
        else list(repos_cfg.get("deb") or ["Debian_12"])
    )
    allowlist = list((cfg.get("epoch") or {}).get("allowed") or [])
    for i, e in enumerate(allowlist, 1):
        # an entry without "package" (only a reason, or a typo) would allow everything
        if "package" not in (e or {}):
            ap.error(
                'epoch allowlist entry %d has no package (use "*" for any): %r' % (i, e)
            )

    per_repo, missing = {}, {}
    for fmt, repos in (("rpm", rpm_repos), ("deb", deb_repos)):
        for repo in filter(None, repos):
            url = pdp.repo_url(args.base_url, args.project, repo)
            try:
                per_repo[repo] = load_findings(url, fmt)
            except SystemExit as e:
                missing[repo] = str(e)
    causes = group(per_repo)
    md, new = report_markdown(args.project, causes, list(per_repo), missing, allowlist)
    print(md)
    if args.summary:
        with open(args.summary, "a") as f:
            f.write(md + "\n")
    if args.json:
        Path(args.json).write_text(
            json.dumps(
                {
                    "findings": {
                        r: [f for f in fs if f["verdict"] != "harmless"]
                        for r, fs in per_repo.items()
                    },
                    "missing": missing,
                    "new": ["%s: %s %s" % (k[2], k[3], k[4]) for k in sorted(new)],
                },
                indent=2,
                sort_keys=True,
            )
        )
    if not per_repo:
        return 2  # nothing checked is an error, in report-only mode too
    return 1 if (args.strict and new) else 0


if __name__ == "__main__":
    sys.exit(main())

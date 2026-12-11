#!/usr/bin/env python3
"""Check that every package of an OBS project can be installed on its OS.

For each repository (OS) of the project, a throw-away container of that OS
gets the OBS repository added, and every package in it (amd64 and
architecture-independent) is checked against the OS repositories plus the
OBS repository. Nothing is really installed:

  EL (Rocky 8/9/10)  dnf repoclosure --check obs, twice:
                       - with EPEL and CRB/PowerTools: what our install docs
                         ask for. A package that fails here is a FAILURE.
                       - with the base OS repositories only: packages that
                         fail only here "need EPEL/CRB" (information, to keep
                         the install docs right).
  Debian / Ubuntu    apt-get install --simulate <package>, for every package.
                     A package that fails is a FAILURE.
  SUSE (SLE, Leap)   zypper install --dry-run <package>, for every package.
                     A package that fails is a FAILURE. A SLES image is
                     registered (SCC_REGCODE, passed by name only) with the
                     base product only: Package Hub is never enabled. Leap is
                     checked against the same SLE_N repository.

installable.images.<repository> in the config is an image (one container
image) or a list of {name, image, register?}: one result per OS image, shown as
"<repository> (<name>)". A target with register: true and no SCC_REGCODE is
"no-subscription": could not be checked (a failure with --strict).

A repository the project does not publish is shown as "not published".

Exit status: 0, unless --strict and there are failures not in the config's
installable.allowed list.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import subprocess
import sys
import time
import uuid
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "package_dep_parity", Path(__file__).with_name("package_dep_parity.py")
)
pdp = importlib.util.module_from_spec(_spec)
sys.modules.setdefault(_spec.name, pdp)
_spec.loader.exec_module(pdp)

DEFAULT_IMAGES = {
    "RockyLinux_8": "docker.io/rockylinux/rockylinux:8",
    "RockyLinux_9": "docker.io/rockylinux/rockylinux:9",
    "RockyLinux_10": "docker.io/rockylinux/rockylinux:10",
    "Debian_12": "docker.io/library/debian:12",
    "Debian_13": "docker.io/library/debian:13",
    "Ubuntu_22.04": "docker.io/library/ubuntu:22.04",
    "Ubuntu_24.04": "docker.io/library/ubuntu:24.04",
    "Ubuntu_26.04": "docker.io/library/ubuntu:26.04",
}

# Runs inside the EL container. Prints repoclosure's report, then
# "RESULT <status> checked=<n>".
EL_SCRIPT = r"""
dnf -y -q install dnf-plugins-core >/dev/null 2>&1 || { echo "RESULT base-setup-failed checked=0"; exit 0; }
if [ "$WITH_EPEL" = 1 ]; then
  # without EPEL/CRB every EPEL-only dependency would look missing: fail instead
  dnf -y -q install epel-release >/dev/null 2>&1 ||
    dnf -y -q install "https://dl.fedoraproject.org/pub/epel/epel-release-latest-$EL.noarch.rpm" >/dev/null 2>&1 ||
    { echo "REASON could not install epel-release"; echo "RESULT repo-unreachable checked=0"; exit 0; }
  dnf config-manager --set-enabled crb >/dev/null 2>&1 ||
    dnf config-manager --set-enabled powertools >/dev/null 2>&1 ||
    { echo "REASON could not enable CRB/PowerTools"; echo "RESULT repo-unreachable checked=0"; exit 0; }
fi
# the install docs disable the distribution's postgresql module on EL8
[ "$EL" = 8 ] && dnf -y -q module disable postgresql >/dev/null 2>&1
printf "[obs]\nname=obs\nbaseurl=%s\nenabled=1\ngpgcheck=0\n" "$URL" > /etc/yum.repos.d/obs.repo
# the OBS repository was found published before the container started, so a
# failure here (ours, or a Rocky/EPEL mirror) is a failure, not "not published"
dnf -q makecache >/tmp/makecache.log 2>&1 || { tail -3 /tmp/makecache.log | sed "s/^/REASON /"; echo "RESULT repo-unreachable checked=0"; exit 0; }
n=$(dnf -q repoquery --repo obs --latest-limit 1 --arch x86_64,noarch --qf "%{name}" 2>/dev/null | sort -u | wc -l)
[ "$n" -eq 0 ] && { echo "RESULT no-packages checked=0"; exit 0; }
dnf -q repoclosure --check obs --newest --arch x86_64 --arch noarch 2>&1
echo "RESULT ok checked=$n"
"""

# Runs inside the Debian/Ubuntu container. Prints "package: <name>" and the
# indented reason for every package that cannot be installed.
DEB_SCRIPT = r"""
export DEBIAN_FRONTEND=noninteractive
{ apt-get update -qq && apt-get install -y -qq ca-certificates curl gnupg xz-utils; } >/tmp/setup.log 2>&1 ||
  { tail -3 /tmp/setup.log | sed "s/^/REASON /"; echo "RESULT base-setup-failed checked=0"; exit 0; }
curl -fsSL "$URL/Release.key" 2>/tmp/key.log | gpg --dearmor -o /usr/share/keyrings/obs.gpg 2>>/tmp/key.log ||
  { tail -2 /tmp/key.log | sed "s/^/REASON /"; echo "RESULT repo-unreachable checked=0"; exit 0; }
echo "deb [signed-by=/usr/share/keyrings/obs.gpg] $URL/ /" > /etc/apt/sources.list.d/obs.list
# if this update fails (or only warns about our repository), every package
# would look not installable: report the repository as unreachable instead
apt-get update -qq >/tmp/update.log 2>&1; rc=$?
if [ $rc != 0 ] || grep -E "^(E|W):" /tmp/update.log | grep -qF "$URL"; then
  grep -E "^(E|W):" /tmp/update.log | tail -3 | sed "s/^/REASON /"
  echo "RESULT repo-unreachable checked=0"; exit 0
fi
{ curl -fsSL "$URL/Packages.gz" | gzip -dc || curl -fsSL "$URL/Packages.xz" | xz -dc; } > /tmp/P 2>/dev/null
awk '/^Package:/{p=$2} /^Architecture:/{a=$2}
     /^$/{if(p!=""&&(a=="amd64"||a=="all"))print p; p="";a=""}
     END{if(p!=""&&(a=="amd64"||a=="all"))print p}' /tmp/P | sort -u > /tmp/pkgs
n=$(wc -l < /tmp/pkgs)
[ "$n" -eq 0 ] && { echo "RESULT no-packages checked=0"; exit 0; }
while read -r p; do
  if ! out=$(apt-get install -s -qq "$p" 2>&1); then
    echo "package: $p"
    echo "$out" | grep -E "Depends:|Breaks:|Conflicts:|Pre-Depends:|not installable|not going to be installed|E: " | sed "s/^/    /"
  fi
done < /tmp/pkgs
echo "RESULT ok checked=$n"
"""

# Runs inside the SUSE (SLES / Leap) container. Prints "package: <name>" and the
# indented reason for every package that cannot be installed. With REGISTER=1
# the SLES base product is registered first (never Package Hub) and
# deregistered on exit, whatever happens.
ZYPPER_SCRIPT = r"""
if [ "$REGISTER" = 1 ]; then
  zypper -n -q install suseconnect-ng >/tmp/setup.log 2>&1 ||
    { tail -3 /tmp/setup.log | sed "s/^/REASON /"; echo "RESULT base-setup-failed checked=0"; exit 0; }
  trap 'suseconnect -d >/dev/null 2>&1' EXIT
  suseconnect -r "$SCC_REGCODE" >/tmp/reg.log 2>&1 ||
    { tail -2 /tmp/reg.log | sed -e "s/$SCC_REGCODE/***/g" -e "s/^/REASON /"; echo "RESULT registration-failed checked=0"; exit 0; }
fi
zypper -n -q addrepo --no-gpgcheck "$URL" obs >/tmp/add.log 2>&1 && zypper -n -q refresh >>/tmp/add.log 2>&1 ||
  { tail -3 /tmp/add.log | sed "s/^/REASON /"; echo "RESULT repo-unreachable checked=0"; exit 0; }
zypper -n --no-refresh packages -r obs 2>/dev/null |
  awk -F'|' 'NR>2 && $5 ~ /x86_64|noarch/ {gsub(/ /,"",$3); print $3}' | sort -u > /tmp/pkgs
n=$(wc -l < /tmp/pkgs)
[ "$n" -eq 0 ] && { echo "RESULT no-packages checked=0"; exit 0; }
while read -r p; do
  if ! out=$(zypper -n --no-refresh install --dry-run "$p" 2>&1); then
    echo "package: $p"
    echo "$out" | grep -E "nothing provides|conflicts with|not installable|Problem:" | sed "s/^/    /"
  fi
done < /tmp/pkgs
echo "RESULT ok checked=$n"
"""


def repo_url(base_url: str, project: str, repo: str) -> str:
    return "%s/repositories/%s/%s" % (
        base_url.rstrip("/"),
        project.replace(":", ":/"),
        repo,
    )


def parse_output(text: str) -> tuple:
    """(status, checked, {package name: [reason lines]}) from a container run."""
    status, checked = "container-failed", 0
    failures: dict = {}
    current = None
    for line in text.splitlines():
        m = re.match(r"RESULT (\S+) checked=(\d+)", line)
        if m:
            status, checked = m.group(1), int(m.group(2))
            continue
        m = re.match(r"package: (\S+)", line)
        if m:
            current = package_name(m.group(1))
            failures.setdefault(current, [])
            continue
        if current and line.startswith("    ") and line.strip():
            failures[current].append(line.strip())
    return status, checked, failures


def reason_of(text: str) -> str:
    """The "REASON ..." lines a container printed (why it could not check)."""
    return "; ".join(
        line[len("REASON ") :].strip()
        for line in text.splitlines()
        if line.startswith("REASON ") and line[len("REASON ") :].strip()
    )[:300]


def package_name(nevra: str) -> str:
    """percona-pgaudit17-llvmjit-1:17.2-2.2.el9.x86_64 -> percona-pgaudit17-llvmjit.
    Debian names (no version) are returned unchanged."""
    m = re.match(r"(.+)-(?:\d+:)?[^-]+-[^-]+\.(?:x86_64|aarch64|noarch)$", nevra)
    return m.group(1) if m else nevra


def run_container(
    docker: str,
    image: str,
    script: str,
    env: dict,
    timeout: int = 3600,
    pass_env: tuple = (),
) -> str:
    # the image was pulled once at the start of the run (pull_images)
    # a registering run is named, so that a timeout can deregister and remove it
    name = "pkginst-" + uuid.uuid4().hex[:12] if "SCC_REGCODE" in pass_env else ""
    cmd = [docker, "run", "--rm", "--pull=never"] + (["--name", name] if name else [])
    for k, v in env.items():
        cmd += ["-e", "%s=%s" % (k, v)]
    for k in pass_env:  # by name only: docker reads the value from our environment
        cmd += ["-e", k]
    cmd += [image, "bash", "-c", script]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        out = p.stdout + p.stderr
    except subprocess.TimeoutExpired:
        if name:
            # the timeout only killed the docker client: the container still
            # holds the SCC registration (its EXIT trap may never run)
            for extra, limit in (
                (["exec", name, "suseconnect", "-d"], 120),
                (["rm", "-f", name], 60),
            ):
                try:
                    subprocess.run(
                        [docker] + extra, capture_output=True, text=True, timeout=limit
                    )
                except (subprocess.SubprocessError, OSError):
                    pass
        return "RESULT timeout checked=0"
    for k in pass_env:  # a secret must never reach the report or the JSON
        if os.environ.get(k):
            out = out.replace(os.environ[k], "***")
    return out


def is_el(repo: str) -> bool:
    return repo.startswith(("RockyLinux_", "RHEL_", "AlmaLinux_", "OracleLinux_"))


def is_zypper(repo: str) -> bool:
    return repo.startswith(("SLE_", "openSUSE_"))


def targets_for(repo: str, entry) -> list:
    """The (repository, OS image) pairs to check: an image string is one
    target keyed by the repository; a list of {name, image, register?} is one
    target per OS, keyed "<repository> (<name>)"."""
    if isinstance(entry, str):
        return [
            {
                "key": repo,
                "repo": repo,
                "name": "",
                "image": entry,
                "register": False,
            }
        ]
    targets: list = []
    for e in entry:
        if not isinstance(e, dict) or not e.get("name") or not e.get("image"):
            raise SystemExit(
                "installable.images.%s: every entry needs a name and an image: %r"
                % (repo, e)
            )
        if not isinstance(e.get("register", False), bool):
            raise SystemExit(
                "installable.images.%s (%s): register must be true or false, not %r"
                % (repo, e["name"], e["register"])
            )
        if any(t["name"] == e["name"] for t in targets):
            raise SystemExit(
                "installable.images.%s: two entries are named %r" % (repo, e["name"])
            )
        targets.append(
            {
                "key": "%s (%s)" % (repo, e["name"]),
                "repo": repo,
                "name": e["name"],
                "image": e["image"],
                "register": e.get("register", False),
            }
        )
    return targets


def obs_repo_state(repo: str, url: str, attempts: int = 3) -> str:
    """ "published", "not-published" (the index file is a 404: the project does
    not build for this OS) or "obs-unreachable" (anything else: a failure)."""
    index = url + (
        "/repodata/repomd.xml" if is_el(repo) or is_zypper(repo) else "/Release"
    )
    for i in range(attempts):
        try:
            with urllib.request.urlopen(index, timeout=60):
                return "published"
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return "not-published"
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            pass
        if i < attempts - 1:
            time.sleep(5 * (i + 1))
    return "obs-unreachable"


def pull_images(docker: str, images: list, attempts: int = 3) -> dict:
    """Pull each image once per run, newest version: {image: error or ""}.
    One pull per image (not per container) also keeps Docker Hub's anonymous
    rate limit in check when several majors run at once."""
    errors = {}
    for image in sorted(set(images)):
        err = ""
        for i in range(attempts):
            p = subprocess.run(
                [docker, "pull", "-q", image], capture_output=True, text=True
            )
            err = (
                ""
                if p.returncode == 0
                else (p.stderr.strip().splitlines() or ["pull failed"])[-1]
            )
            if not err:
                break
            time.sleep(10 * (i + 1))
        errors[image] = err
    return errors


def empty_result(status: str, why: str = "") -> dict:
    return {
        "status": status,
        "checked": 0,
        "failures": {},
        "needs_epel": {},
        "why": why,
    }


def check_repo(
    repo: str, url: str, image: str, docker: str, register: bool = False
) -> dict:
    """One repository on one OS image: {"repo", "status", "checked",
    "failures", "needs_epel", "why"}."""
    return dict(_check_repo(repo, url, image, docker, register), repo=repo)


def _check_repo(repo: str, url: str, image: str, docker: str, register: bool) -> dict:
    state = obs_repo_state(repo, url)
    if state != "published":
        return empty_result(state)
    if register and not os.environ.get("SCC_REGCODE"):
        return empty_result(
            "no-subscription", "SCC_REGCODE is not set (SLES must be registered)"
        )
    if is_zypper(repo):
        env = {"URL": url, "REGISTER": "1" if register else "0"}
        out = run_container(
            docker,
            image,
            ZYPPER_SCRIPT,
            env,
            pass_env=("SCC_REGCODE",) if register else (),
        )
        status, checked, failures = parse_output(out)
        return {
            "status": status,
            "checked": checked,
            "failures": failures,
            "needs_epel": {},
            "why": reason_of(out) if status != "ok" else "",
        }
    if is_el(repo):
        el = repo.rsplit("_", 1)[1].split(".")[0]
        env = {"URL": url + "/", "EL": el}
        full_out = run_container(docker, image, EL_SCRIPT, dict(env, WITH_EPEL=1))
        base_out = run_container(docker, image, EL_SCRIPT, dict(env, WITH_EPEL=0))
        full, base = parse_output(full_out), parse_output(base_out)
        needs = {p: r for p, r in base[2].items() if p not in full[2]}
        return {
            "status": full[0],
            "checked": full[1],
            "failures": full[2],
            "needs_epel": needs,
            "why": reason_of(full_out) if full[0] != "ok" else "",
        }
    out = run_container(docker, image, DEB_SCRIPT, {"URL": url})
    status, checked, failures = parse_output(out)
    return {
        "status": status,
        "checked": checked,
        "failures": failures,
        "needs_epel": {},
        "why": reason_of(out) if status != "ok" else "",
    }


def check_allowlist(entries, path: str) -> list:
    """The allowlist, refusing entries without "package" (use "*" for any): an
    entry with only a reason, or a typo, would otherwise allow everything."""
    entries = list(entries or [])
    for i, e in enumerate(entries, 1):
        if "package" not in (e or {}):
            raise SystemExit(
                '%s: installable allowlist entry %d has no package (use "*" for any): %r'
                % (path, i, e)
            )
    return entries


def allowed(package: str, repo: str, major: str, allowlist: list) -> dict | None:
    for a in allowlist:
        if str(a.get("major", "*")) not in ("*", str(major)):
            continue
        if str(a.get("repo", "*")) not in ("*", repo):
            continue
        if a.get("package", "*") == "*" or re.fullmatch(str(a["package"]), package):
            return a
    return None


def report_markdown(project: str, major: str, results: dict, allowlist: list) -> tuple:
    fails: dict = {}
    needs: dict = {}
    for repo, r in results.items():
        for p, why in r["failures"].items():
            fails.setdefault(p, {"repos": [], "why": set()})
            fails[p]["repos"].append(repo)
            fails[p]["why"].update(why)
        for p, why in r["needs_epel"].items():
            needs.setdefault(p, {"repos": [], "why": set()})
            needs[p]["repos"].append(repo)
            needs[p]["why"].update(why)
    new = {
        p: v
        for p, v in fails.items()
        if not all(
            allowed(p, results[x].get("repo", x), major, allowlist) for x in v["repos"]
        )
    }
    checked = [r for r in results.values() if r["status"] == "ok"]
    broken = {
        repo: r["status"]
        for repo, r in results.items()
        if r["status"] not in ("ok", "not-published")
    }
    unpublished = sorted(
        repo for repo, r in results.items() if r["status"] == "not-published"
    )
    lines = [
        "### 3. Every package installs: `%s`" % project,
        "",
        "%d repositories checked (%d packages); **%d package(s) cannot be installed**, %d allowlisted."
        % (
            len(checked),
            sum(r["checked"] for r in checked),
            len(new),
            len(fails) - len(new),
        ),
        "",
    ]
    if new:
        lines += ["| Package | Repositories | Missing / conflicting |", "|---|---|---|"]
        for p, v in sorted(new.items()):
            why = "; ".join(sorted(v["why"]))[:300] or "see the job log"
            lines.append(
                "| %s | %s | %s |" % (p, ", ".join(v["repos"]), why.replace("|", "\\|"))
            )
        lines.append("")
    if broken:
        lines.append(
            "**Could not check** (a failure with --strict): "
            + ", ".join(
                "%s (%s%s)"
                % (k, v, (": " + results[k]["why"]) if results[k].get("why") else "")
                for k, v in sorted(broken.items())
            )
            + "\n"
        )
    if unpublished:
        lines.append("Not published: " + ", ".join(unpublished) + "\n")
    if not checked:
        lines.append(
            "**Nothing was checked**: no repository could be checked. This is an error, not a pass.\n"
        )
    if needs:
        lines += [
            "<details><summary>Information: %d package(s) install on EL only with EPEL and CRB/PowerTools "
            "enabled (the install docs must say so)</summary>" % len(needs),
            "",
            "| Package | Repositories | Needs |",
            "|---|---|---|",
        ]
        for p, v in sorted(needs.items()):
            lines.append(
                "| %s | %s | %s |"
                % (p, ", ".join(v["repos"]), "; ".join(sorted(v["why"]))[:200])
            )
        lines += ["", "</details>", ""]
    return "\n".join(lines), new, broken


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument(
        "--project", required=True, help="OBS project, e.g. isv:percona:ppg:staging:17"
    )
    ap.add_argument("--major", default="")
    ap.add_argument(
        "--repos",
        help="comma separated; default: repos.rpm + repos.deb from the config",
    )
    ap.add_argument("--base-url", default="https://download.opensuse.org")
    ap.add_argument("--config", default=".github/package-deps-qa.yaml")
    ap.add_argument(
        "--docker", default="docker", help="container engine (docker or podman)"
    )
    ap.add_argument("--jobs", type=int, default=4, help="containers in parallel")
    ap.add_argument("--json", help="write the full result here")
    ap.add_argument(
        "--summary", help="append the Markdown report here (e.g. $GITHUB_STEP_SUMMARY)"
    )
    ap.add_argument(
        "--strict", action="store_true", help="exit 1 on failures not in the allowlist"
    )
    args = ap.parse_args(argv)
    major = (
        args.major or (re.search(r":(1[0-9])(?::|$)", args.project) or [None, ""])[1]
    )
    cfg = pdp.load_qa_config(args.config)
    section = cfg.get("installable") or {}
    images = dict(DEFAULT_IMAGES, **(section.get("images") or {}))
    repos = (
        args.repos.split(",")
        if args.repos
        else list((cfg.get("repos") or {}).get("rpm") or [])
        + list((cfg.get("repos") or {}).get("deb") or [])
    )
    unknown = [r for r in repos if r not in images]
    if unknown:
        ap.error(
            "no container image for %s; add it under installable.images"
            % ", ".join(unknown)
        )

    targets = [t for r in repos for t in targets_for(r, images[r])]
    # a SLES target without a registration code is never started
    no_code = not os.environ.get("SCC_REGCODE")
    pulled = pull_images(
        args.docker,
        [t["image"] for t in targets if not (t["register"] and no_code)],
    )
    with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        futures = {
            t["key"]: pool.submit(
                check_repo,
                t["repo"],
                repo_url(args.base_url, args.project, t["repo"]),
                t["image"],
                args.docker,
                t["register"],
            )
            for t in targets
            if not pulled.get(t["image"])
        }
        results = {k: f.result() for k, f in futures.items()}
    for t in targets:
        if pulled.get(t["image"]):
            results[t["key"]] = dict(
                empty_result("image-pull-failed", pulled[t["image"]]), repo=t["repo"]
            )
    md, new, broken = report_markdown(
        args.project,
        major,
        results,
        check_allowlist(section.get("allowed"), args.config),
    )
    print(md)
    if args.summary:
        with open(args.summary, "a") as f:
            f.write(md + "\n")
    if args.json:
        Path(args.json).write_text(
            json.dumps(results, indent=2, sort_keys=True, default=sorted)
        )
    if not any(r["status"] == "ok" for r in results.values()):
        return 2  # nothing checked is an error, in report-only mode too
    return 1 if (args.strict and (new or broken)) else 0


if __name__ == "__main__":
    sys.exit(main())

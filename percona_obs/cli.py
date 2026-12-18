import argparse
import logging
import socket
import sys

import osc.conf
import urllib3.exceptions

from .cmd_build import (
    cmd_build_dependency,
    cmd_build_propagate,
    cmd_build_status,
    cmd_build_trigger,
)
from .cmd_profile import (
    _load_profile,
    _load_profile_env_strings,
    _load_profile_filter,
    cmd_profile_create,
    cmd_profile_list,
)
from .cmd_project import (
    cmd_project_config,
    cmd_project_install,
    cmd_project_release,
    cmd_project_freeze,
    cmd_project_freeze_status,
    cmd_project_release_units,
    cmd_project_verify,
    cmd_project_versions,
)
from .cmd_qa import (
    cmd_qa_list,
    cmd_qa_retry,
    cmd_qa_run,
    cmd_qa_show,
    cmd_qa_status,
)
from .cdn_wait import cmd_qa_wait_cdn
from .cmd_sync import (
    cmd_sync,
    cmd_sync_delete,
    cmd_sync_promote,
    cmd_sync_release,
    cmd_sync_prerelease,
)
from .common import (
    _DIM,
    _col,
    github_annotation,
    logger,
    registry_env_override,
    set_default_repository_filter,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="percona-obs",
        description="Manage Percona packages on an OBS instance.",
    )
    parser.add_argument(
        "-A",
        "--apiurl",
        metavar="URL",
        help="OBS API URL (e.g. http://my-obs-instance.local:8000)",
    )
    parser.add_argument(
        "-R",
        "--rootprj",
        metavar="PROJECT",
        help="OBS root project under which all projects are deployed (e.g. home:username)",
    )
    parser.add_argument(
        "-P",
        "--profile",
        metavar="NAME",
        help="Load OBS connection settings from .profile/<NAME>.yaml "
        "(sets apiurl and rootprj; explicit -A/-R override the profile values).",
    )
    parser.add_argument(
        "-e",
        "--env",
        metavar="KEY:VALUE",
        action="append",
        default=[],
        dest="env_overrides",
        help="Define an env variable as KEY:VALUE (VALUE may be empty, e.g. KEY:). "
        "Can be repeated. Supplements or overrides the active profile's env section.",
    )
    parser.add_argument(
        "--image-fallback-rootprj",
        metavar="ROOTPRJ",
        default=None,
        dest="image_fallback_rootprj",
        help="Root project whose registry publishes an image that the current root "
        "project does not hold (qa: image references). CI sets this to the "
        "production root for PR runs; profile key 'image-fallback-rootprj'.",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        default=False,
        help="Print debug-level log messages (API calls, unchanged items) to stdout.",
    )

    subparsers = parser.add_subparsers(dest="command", metavar="<command>")
    subparsers.required = True

    sync_parser = subparsers.add_parser(
        "sync",
        help="Sync local packaging files to OBS, or delete synced projects/packages.",
    )
    sync_subparsers = sync_parser.add_subparsers(
        dest="sync_command", metavar="<subcommand>"
    )
    sync_subparsers.required = True

    sync_push_parser = sync_subparsers.add_parser(
        "push",
        help="Sync local packaging files to OBS, creating or updating projects and packages.",
    )
    sync_push_parser.add_argument(
        "project",
        nargs="?",
        default=None,
        help="Project name (colon notation, e.g. ppg:17.9) or top-level package name. "
        "If omitted, all packages and projects under root/ are synced.",
    )
    sync_push_parser.add_argument(
        "package",
        nargs="?",
        default=None,
        help="Package name to sync. If omitted, all packages and subprojects under the project are synced.",
    )
    sync_push_parser.add_argument(
        "--force",
        action="store_true",
        default=False,
        help="Force update even if OBS reports a conflict.",
    )
    sync_push_parser.add_argument(
        "-m",
        "--message",
        default="",
        metavar="MSG",
        help="Commit message recorded in the OBS source revision when files are uploaded.",
    )
    sync_push_parser.add_argument(
        "--dry-run",
        action="store_true",
        default=False,
        help="Run local services but skip all OBS write calls. "
        "Use to verify service output and the upload diff without committing to OBS.",
    )
    sync_push_parser.add_argument(
        "--no-services",
        action="store_true",
        default=False,
        help="Skip running local OBS services (mode=manual). Upload obs/ files as-is.",
    )
    sync_push_parser.add_argument(
        "--no-cache",
        action="store_true",
        default=False,
        help="Disable the service artifact cache; always run manual services (e.g. go_modules).",
    )
    sync_push_parser.add_argument(
        "--non-recursive",
        action="store_true",
        default=False,
        dest="non_recursive",
        help="Only sync packages directly under the specified project; do not descend into subprojects.",
    )
    sync_push_parser.add_argument(
        "--project-only",
        action="store_true",
        default=False,
        dest="project_only",
        help="Only sync project configuration (meta and build config); skip all package syncing.",
    )
    sync_push_parser.add_argument(
        "--no-scm-validate",
        action="store_true",
        default=False,
        dest="no_scm_validate",
        help="Skip validation of obs_scm git revisions before syncing.",
    )
    sync_push_parser.add_argument(
        "--branch-from",
        metavar="PROFILE",
        default=None,
        dest="branch_from",
        help="For packages unchanged since the given profile's last sync, create an "
        "_aggregate that reuses pre-built binaries from that profile's OBS project "
        "instead of uploading sources. Both profiles must share the same OBS instance.",
    )
    sync_push_parser.add_argument(
        "--no-dep-cascade",
        action="store_true",
        default=False,
        dest="no_dep_cascade",
        help="With --branch-from: skip dependency-triggered promotion. Only packages "
        "whose own files changed are promoted; packages that merely depend on them "
        "stay aggregated (container images included).",
    )
    sync_push_parser.add_argument(
        "--skip-unchanged",
        action="store_true",
        default=False,
        dest="skip_unchanged",
        help="Skip packages whose OBS revision comment records a sync from a git "
        "SHA with no local changes since (plain pushes only; cannot be combined "
        "with --branch-from). Skipped packages make one API call instead of "
        "running services and uploads. Packages whose _service tracks a moving "
        "branch ref are never skipped; --force disables skipping entirely.",
    )
    sync_push_parser.add_argument(
        "--report-json",
        metavar="PATH",
        default=None,
        dest="report_json",
        help="Write a JSON sync report (projects needing rebuild monitoring, "
        "promoted packages, skip count) to PATH.",
    )
    sync_push_parser.set_defaults(func=cmd_sync)

    sync_delete_parser = sync_subparsers.add_parser(
        "delete",
        help="Delete OBS projects (and sub-projects) or a single package.",
    )
    sync_delete_parser.add_argument(
        "project",
        nargs="?",
        default=None,
        help="Project name (colon notation, e.g. ppg:17.9). "
        "If omitted, the full project tree under rootprj is deleted.",
    )
    sync_delete_parser.add_argument(
        "package",
        nargs="?",
        default=None,
        help="Package name. If provided, only this package is deleted (project is required).",
    )
    sync_delete_parser.add_argument(
        "-y",
        "--yes",
        action="store_true",
        default=False,
        help="Skip the confirmation prompt.",
    )
    sync_delete_parser.add_argument(
        "--recursive",
        action="store_true",
        default=False,
        help="Delete projects even if they still contain packages.",
    )
    sync_delete_parser.add_argument(
        "--dry-run",
        action="store_true",
        default=False,
        help="Show what would be deleted without making any changes.",
    )
    sync_delete_parser.add_argument(
        "--from-obs",
        action="store_true",
        default=False,
        help="List projects to delete by querying OBS for subprojects of rootprj "
        "(or of the given project) instead of walking the local root/ tree. "
        "Useful for cleaning up OBS projects whose local definitions were already removed.",
    )
    sync_delete_parser.set_defaults(func=cmd_sync_delete)

    sync_promote_parser = sync_subparsers.add_parser(
        "promote",
        help="Replace _aggregate (branch) packages with their full local source files.",
    )
    sync_promote_parser.add_argument(
        "project",
        nargs="?",
        default=None,
        help="Project name (colon notation, e.g. ppg:17.9) or top-level package name. "
        "If omitted, all packages under root/ are targeted.",
    )
    sync_promote_parser.add_argument(
        "package",
        nargs="?",
        default=None,
        help="Package name. If omitted, all packages under the project are targeted.",
    )
    sync_promote_parser.add_argument(
        "-m",
        "--message",
        default="",
        metavar="MSG",
        help="Commit message recorded in the OBS source revision when files are uploaded.",
    )
    sync_promote_parser.add_argument(
        "--dry-run",
        action="store_true",
        default=False,
        help="Show what would be promoted without writing anything to OBS.",
    )
    sync_promote_parser.add_argument(
        "--no-services",
        action="store_true",
        default=False,
        help="Skip running local OBS services (mode=manual). Upload obs/ files as-is.",
    )
    sync_promote_parser.add_argument(
        "--no-cache",
        action="store_true",
        default=False,
        help="Disable the service artifact cache; always run manual services (e.g. go_modules).",
    )
    sync_promote_parser.set_defaults(func=cmd_sync_promote)

    sync_release_parser = sync_subparsers.add_parser(
        "release",
        help="Release packages from OBS source project to release target.",
    )
    sync_release_parser.add_argument(
        "project",
        help="Release project identifier (e.g. ppg:releases:17.9).",
    )
    sync_release_parser.add_argument(
        "--force",
        action="store_true",
        default=False,
        help="Skip source project sync validation.",
    )
    sync_release_parser.add_argument(
        "--skip-tag-check",
        action="store_true",
        default=False,
        help="Skip the git tag divergence check. "
        "Use when the release tag has not been created locally yet.",
    )
    sync_release_parser.add_argument(
        "--no-freeze",
        action="store_true",
        default=False,
        help="Skip the drain/green-check/build-freeze sequence around osc release.",
    )
    sync_release_parser.add_argument(
        "--freeze-timeout",
        type=int,
        default=3600,
        dest="freeze_timeout",
        help="Seconds to wait for the source scheduler to drain (default: 3600).",
    )
    sync_release_parser.add_argument(
        "--verify-timeout",
        type=int,
        default=600,
        dest="verify_timeout",
        help="Seconds to wait for released packages to land (default: 600; 0 disables).",
    )
    sync_release_parser.add_argument(
        "--dry-run",
        action="store_true",
        default=False,
        dest="dry_run",
        help="Validate the release (mirrors, changelog, tag, green staging) without writing to OBS.",
    )
    sync_release_parser.add_argument(
        "--from",
        metavar="OBS_PROJECT",
        default=None,
        dest="from_project",
        help="Hop 2: copy from this pre-release OBS project (full name, e.g. "
        "isv:percona:PR:pr-12:ppg:releases:18) instead of from staging; "
        "no freeze, no git divergence check.",
    )
    sync_release_parser.set_defaults(func=cmd_sync_release)

    sync_prerelease_parser = sync_subparsers.add_parser(
        "prerelease",
        help="Hop 1 of a release: copy a staging tree into this PR's pre-release project.",
    )
    sync_prerelease_parser.add_argument(
        "project", help="Release project identifier (e.g. ppg:releases:18)."
    )
    sync_prerelease_parser.add_argument(
        "--branch-from",
        required=True,
        metavar="PROFILE",
        dest="branch_from",
        help="Profile of the production instance holding the staging source.",
    )
    sync_prerelease_parser.add_argument(
        "--synced-commit",
        metavar="SHA",
        default=None,
        dest="synced_commit",
        help="Head SHA of the last successful sync-main run (default: looked up with gh).",
    )
    sync_prerelease_parser.add_argument(
        "--source-commit",
        metavar="SHA",
        default=None,
        dest="source_commit",
        help="Override the source_commit recorded in release.yaml.",
    )
    sync_prerelease_parser.add_argument(
        "--force",
        action="store_true",
        default=False,
        help="Skip the source_commit record check.",
    )
    sync_prerelease_parser.add_argument(
        "--no-freeze",
        action="store_true",
        default=False,
        help="Skip the drain/green-check/build-freeze sequence around osc release.",
    )
    sync_prerelease_parser.add_argument(
        "--freeze-timeout",
        type=int,
        default=3600,
        dest="freeze_timeout",
        help="Seconds to wait for the source scheduler to drain (default: 3600).",
    )
    sync_prerelease_parser.add_argument(
        "--verify-timeout",
        type=int,
        default=600,
        dest="verify_timeout",
        help="Seconds to wait for copied packages to land (default: 600; 0 disables).",
    )
    sync_prerelease_parser.add_argument(
        "--dry-run",
        action="store_true",
        default=False,
        dest="dry_run",
        help="Run the record check, mirror/changelog/tag checks and the green check only.",
    )
    sync_prerelease_parser.add_argument(
        "--check-slice",
        action="store_true",
        default=False,
        dest="check_slice",
        help="Only tell whether this instance's slice holds a package of the "
        "release unit: exit 0 if it does, 3 if not (the populate is then a "
        "no-op).  No OBS traffic.",
    )
    sync_prerelease_parser.set_defaults(func=cmd_sync_prerelease)

    build_parser_ = subparsers.add_parser(
        "build",
        help="Trigger OBS builds or check their status.",
    )
    build_subparsers = build_parser_.add_subparsers(
        dest="build_command", metavar="<subcommand>"
    )
    build_subparsers.required = True

    _build_project_help = (
        "Project name (colon notation, e.g. ppg:17.9) or top-level package name. "
        "If omitted, all packages under root/ are targeted."
    )
    _build_package_help = (
        "Package name. If omitted, all packages under the project are targeted."
    )

    build_trigger_parser = build_subparsers.add_parser(
        "trigger",
        help="Trigger an OBS service run for one or more packages.",
    )
    build_trigger_parser.add_argument(
        "project", nargs="?", default=None, help=_build_project_help
    )
    build_trigger_parser.add_argument(
        "package", nargs="?", default=None, help=_build_package_help
    )
    build_trigger_parser.set_defaults(func=cmd_build_trigger)

    build_status_parser = build_subparsers.add_parser(
        "status",
        help="Show build status of packages as a tree.",
    )
    build_status_parser.add_argument(
        "project", nargs="?", default=None, help=_build_project_help
    )
    build_status_parser.add_argument(
        "package", nargs="?", default=None, help=_build_package_help
    )
    build_status_parser.add_argument(
        "--repo",
        metavar="NAME",
        default=None,
        help="Filter output to a specific repository name (e.g. RockyLinux_9).",
    )
    build_status_parser.set_defaults(func=cmd_build_status)

    build_propagate_parser = build_subparsers.add_parser(
        "propagate",
        help="Trigger staged rebuilds of everything in frozen release units that "
        "depends on the given packages (late-fix recovery).",
    )
    build_propagate_parser.add_argument(
        "packages",
        nargs="+",
        metavar="<obs_project>/<package>",
        help="Changed package, with its full OBS project name "
        "(e.g. home:me:ppg:staging:18/percona-pg_tde). Can be repeated.",
    )
    build_propagate_parser.add_argument(
        "--dry-run",
        action="store_true",
        default=False,
        help="Print the seeds and the staged plan; trigger nothing.",
    )
    build_propagate_parser.set_defaults(func=cmd_build_propagate)

    build_dep_parser = build_subparsers.add_parser(
        "dependency",
        help="Show local build dependency trees derived from OBS build results.",
    )
    build_dep_parser.add_argument(
        "project",
        nargs="?",
        default=None,
        help="Restrict to packages under this project (colon notation, e.g. ppg:17.9). "
        "If omitted, all packages under root/ are included.",
    )
    build_dep_parser.set_defaults(func=cmd_build_dependency)

    qa_parser = subparsers.add_parser(
        "qa",
        help="Trigger Jenkins QA pipelines declared in project.yaml / package.yaml.",
    )
    qa_subparsers = qa_parser.add_subparsers(dest="qa_command", metavar="<subcommand>")
    qa_subparsers.required = True

    _qa_project_help = (
        "Project name (colon notation, e.g. ppg:18:containers:ubi9). "
        "QA lanes come from the project's project.yaml qa: block and from the "
        "qa: block of each direct package's package.yaml."
    )

    qa_run_parser = qa_subparsers.add_parser(
        "run",
        help="Trigger Jenkins jobs for one project's qa block (one job per matrix combo).",
    )
    qa_run_parser.add_argument("project", help=_qa_project_help)
    qa_run_parser.add_argument(
        "--wait",
        action="store_true",
        default=False,
        help="Block until every triggered build reaches a terminal state. "
        "Without --wait, the command returns once all triggers are submitted.",
    )
    qa_run_parser.add_argument(
        "--dry-run",
        action="store_true",
        default=False,
        dest="dry_run",
        help="Print the resolved Jenkins POST bodies without calling Jenkins.",
    )
    qa_run_parser.add_argument(
        "--filter",
        action="append",
        default=[],
        metavar="AXIS=VAL[,VAL...]",
        help="Restrict the matrix to the given axis values. "
        "Repeatable: multiple flags AND together; comma-separated values OR.",
    )
    qa_run_parser.add_argument(
        "--param",
        action="append",
        default=[],
        metavar="NAME=VALUE",
        help="Override a Jenkins parameter at runtime (after YAML / env-var "
        "substitution). Repeatable.",
    )
    qa_run_parser.add_argument(
        "--pipeline",
        metavar="NAME",
        default=None,
        help="Restrict execution to the pipeline entry with this name. "
        "Use when the project has multiple qa: entries to run exactly one.",
    )
    qa_run_parser.add_argument(
        "--name",
        metavar="NAME",
        default=None,
        help="Restrict execution to the qa: entry whose optional `name:` key "
        "matches. Needed when two entries share a pipeline. Combinable with "
        "--pipeline (both filters apply).",
    )
    qa_run_parser.add_argument(
        "--package",
        metavar="PKG",
        default=None,
        help="Restrict execution to the qa: block of this package's "
        "package.yaml. Without it, the project's own block and every "
        "package block are triggered. Combinable with --name/--pipeline.",
    )
    qa_run_parser.add_argument(
        "--project-only",
        dest="project_only",
        action="store_true",
        help="Restrict execution to the project's own project.yaml qa: block, "
        "ignoring package.yaml blocks. Mutually exclusive with --package.",
    )
    qa_run_parser.add_argument(
        "--report-json",
        metavar="PATH",
        default=None,
        dest="report_json",
        help="Write per-combo results (entry name, label, params, queue/build URLs, result) "
        "as JSON. Used by CI to post one commit status per combo.",
    )
    qa_run_parser.set_defaults(func=cmd_qa_run)

    qa_show_parser = qa_subparsers.add_parser(
        "show",
        help="Print a project's resolved qa matrix without triggering anything.",
    )
    qa_show_parser.add_argument("project", help=_qa_project_help)
    qa_show_parser.add_argument(
        "--json",
        action="store_true",
        default=False,
        help="Emit the matrix as a JSON array (one entry per combo) — used by "
        "the obs-pr-check workflow to drive its GitHub Actions QA matrix.",
    )
    qa_show_parser.add_argument(
        "--expected-versions",
        dest="expected_versions",
        action="store_true",
        default=False,
        help="Also compute EXPECTED_VERSIONS from the binaries OBS built "
        "(needs an OBS connection). qa run always computes them.",
    )
    qa_show_parser.set_defaults(func=cmd_qa_show)

    qa_status_parser = qa_subparsers.add_parser(
        "status",
        help="Print (and refresh) the recorded state of a previous qa run.",
    )
    qa_status_parser.add_argument(
        "--run-id",
        required=True,
        dest="run_id",
        metavar="ID",
        help="Run id reported by `qa run` (look it up with `qa list`).",
    )
    qa_status_parser.set_defaults(func=cmd_qa_status)

    qa_retry_parser = qa_subparsers.add_parser(
        "retry",
        help="Re-trigger only the non-SUCCESS combos of a previous qa run.",
    )
    qa_retry_parser.add_argument(
        "--run-id",
        required=True,
        dest="run_id",
        metavar="ID",
    )
    qa_retry_parser.add_argument(
        "--wait",
        action="store_true",
        default=False,
    )
    qa_retry_parser.add_argument(
        "--include-aborted",
        action="store_true",
        default=False,
        dest="include_aborted",
        help="Also re-trigger combos whose previous attempt result is ABORTED "
        "(by default these are assumed to have been intentionally cancelled).",
    )
    qa_retry_parser.add_argument(
        "--report-json",
        metavar="PATH",
        default=None,
        dest="report_json",
    )
    qa_retry_parser.set_defaults(func=cmd_qa_retry)

    qa_wait_cdn_parser = qa_subparsers.add_parser(
        "wait-cdn",
        help="Wait until the download CDN serves the published arch-independent "
        "binaries (_all.deb, noarch.rpm) of projects and their subprojects.",
    )
    qa_wait_cdn_parser.add_argument(
        "projects",
        nargs="+",
        metavar="project",
        help="Project name relative to rootprj (colon notation, e.g. ppg:releases:18).",
    )
    qa_wait_cdn_parser.add_argument(
        "--origin",
        default="downloadcontent.opensuse.org",
        help="Download origin host (default: %(default)s).",
    )
    qa_wait_cdn_parser.add_argument(
        "--cdn",
        default="downloadcontentcdn.opensuse.org",
        help="CDN host checked against the origin (default: %(default)s).",
    )
    qa_wait_cdn_parser.add_argument(
        "--timeout",
        type=int,
        default=180,
        metavar="MIN",
        help="Give up after this many minutes (default: %(default)s).",
    )
    qa_wait_cdn_parser.add_argument(
        "--interval",
        type=int,
        default=10,
        metavar="MIN",
        help="Minutes between checks (default: %(default)s).",
    )
    qa_wait_cdn_parser.set_defaults(func=cmd_qa_wait_cdn)

    qa_list_parser = qa_subparsers.add_parser(
        "list",
        help="List recent qa runs recorded under .percona-obs/qa/.",
    )
    qa_list_parser.add_argument(
        "--running",
        action="store_true",
        default=False,
        help="Only show runs with at least one combo that has not yet "
        "reached a terminal Jenkins result.",
    )
    qa_list_parser.set_defaults(func=cmd_qa_list)

    profile_parser = subparsers.add_parser(
        "profile",
        help="Manage connection profiles.",
    )
    profile_subparsers = profile_parser.add_subparsers(
        dest="profile_command", metavar="<subcommand>"
    )
    profile_subparsers.required = True

    profile_create_parser = profile_subparsers.add_parser(
        "create",
        help="Create or update a connection profile from -A and -R values.",
    )
    profile_create_parser.add_argument(
        "name",
        help="Profile name (saved as .profile/<name>.yaml).",
    )
    for _flag, _dest, _what in (
        ("--include-repos", "include_repos", "repository names to keep"),
        ("--exclude-repos", "exclude_repos", "repository names to drop"),
        (
            "--include-projects",
            "include_projects",
            "project names (without rootprj) to keep",
        ),
        (
            "--exclude-projects",
            "exclude_projects",
            "project names (without rootprj) to drop",
        ),
    ):
        profile_create_parser.add_argument(
            _flag,
            metavar="GLOB[,GLOB...]",
            action="append",
            default=[],
            dest=_dest,
            help=f"Slice rule: {_what} (shell globs, repeatable). Written to the profile as "
            f"{_flag[2:].replace('repos', 'repositories')}. See docs/PERCONA_OBS_TOOL.md.",
        )
    profile_create_parser.add_argument(
        "--registry",
        metavar="HOST",
        default=None,
        dest="registry",
        help="Container registry host published as ${OBS_CONTAINER_REGISTRY} to "
        "project.yaml rendering (default: registry.opensuse.org). Written to the "
        "profile as 'registry'; omitting the flag on '-P name profile create name' "
        "keeps the profile's current value.",
    )
    profile_create_parser.add_argument(
        "--narrow-repos",
        metavar="REPO[,REPO...]",
        action="append",
        default=[],
        dest="narrow_repos",
        help="Restrict the slice to these repository names (repeatable; used by the PR "
        "workflow for repo labels). Only names the profile's own include/exclude rules "
        "already accept are kept; exits 3 when none is left. Entries are matched against "
        "those rules as literal names, so a glob such as 'ssl*' survives only when the "
        "profile accepts it literally (an exclude-only profile that does not exclude it, "
        "or an include list containing the same glob).",
    )
    profile_create_parser.set_defaults(func=cmd_profile_create)

    profile_list_parser = profile_subparsers.add_parser(
        "list",
        help="List available connection profiles and their settings.",
    )
    profile_list_parser.set_defaults(func=cmd_profile_list)

    project_parser = subparsers.add_parser(
        "project",
        help="Manage local project configuration.",
    )
    project_subparsers = project_parser.add_subparsers(
        dest="project_command", metavar="<subcommand>"
    )
    project_subparsers.required = True

    project_verify_parser = project_subparsers.add_parser(
        "verify",
        help="Validate local project configuration (subproject: references, env variable usage).",
    )
    project_verify_parser.add_argument(
        "project",
        nargs="?",
        default=None,
        help="Restrict validation to this subproject (colon notation, e.g. ppg:17.9). "
        "If omitted, the entire root/ tree is validated.",
    )
    project_verify_parser.add_argument(
        "package",
        nargs="?",
        default=None,
        help="Restrict validation to this package within the project. Requires project.",
    )
    project_verify_parser.add_argument(
        "--offline",
        action="store_true",
        default=False,
        help="Do not connect to anything: skip the obs_scm revision check "
        "(git ls-remote) and the project: path check against the live OBS; "
        "run only the static checks.",
    )
    project_verify_parser.add_argument(
        "--no-scm-validate",
        action="store_true",
        default=False,
        dest="no_scm_validate",
        help="Skip the obs_scm revision check (git ls-remote) but still "
        "validate project: path entries against the live OBS (needs -P).",
    )
    project_verify_parser.set_defaults(func=cmd_project_verify)

    project_install_parser = project_subparsers.add_parser(
        "install",
        help="Show repository installation instructions for testing built packages.",
    )
    project_install_parser.add_argument(
        "project",
        nargs="?",
        default=None,
        help="Restrict output to this subproject (colon notation, e.g. ppg:17.9). "
        "If omitted, all installable projects under root/ are included.",
    )
    project_install_parser.add_argument(
        "--repo",
        metavar="NAME",
        default=None,
        help="Filter output to a specific repository name (e.g. Debian_13).",
    )
    project_install_parser.add_argument(
        "--markdown",
        action="store_true",
        default=False,
        help="Output installation instructions as Markdown with fenced code blocks.",
    )
    project_install_parser.set_defaults(func=cmd_project_install)

    project_config_parser = project_subparsers.add_parser(
        "config",
        help="Show the project meta XML and build config that would be sent to OBS, "
        "the resolved project.yaml (--resolved), or a diff against OBS (--diff).",
    )
    project_config_parser.add_argument(
        "project",
        nargs="?",
        default=None,
        help="Restrict output to this subproject and its children (colon notation, e.g. ppg:17.9). "
        "If omitted, all projects under root/ are shown.",
    )
    project_config_parser.add_argument(
        "--offline",
        action="store_true",
        default=False,
        help="Do not connect to OBS. Show only the locally-generated meta "
        "without merging OBS-managed elements (person/group/lock/link).",
    )
    project_config_mode = project_config_parser.add_mutually_exclusive_group()
    project_config_mode.add_argument(
        "--resolved",
        action="store_true",
        default=False,
        help="Print the resolved project.yaml (after inheritance and merging) as YAML "
        "instead of the meta XML and build config.",
    )
    project_config_mode.add_argument(
        "--diff",
        action="store_true",
        default=False,
        help="Show unified diffs of the rendered meta XML and build config against what "
        "OBS currently holds. Requires an OBS API URL (-P profile or --apiurl).",
    )
    project_config_parser.set_defaults(func=cmd_project_config)

    project_versions_parser = project_subparsers.add_parser(
        "versions",
        help="List all packages with their upstream version (YAML to stdout).",
    )
    project_versions_parser.add_argument(
        "project",
        nargs="?",
        default=None,
        help="Restrict to this project (colon notation, e.g. ppg:17). "
        "If omitted, all packages under root/ are listed.",
    )
    project_versions_parser.add_argument(
        "package",
        nargs="?",
        default=None,
        help="Show only this package. Requires project.",
    )
    project_versions_parser.add_argument(
        "--recursive",
        action="store_true",
        default=False,
        help="Also list packages in subprojects.",
    )
    project_versions_parser.add_argument(
        "--online",
        action="store_true",
        default=False,
        help="Query the OBS instance for the last successfully built version "
        "(includes release number, e.g. 3.5.26-6.1). Requires -P/--profile or "
        "-A/-R. For packages: replaces version. For container images: adds a "
        "version field alongside image and tag.",
    )
    project_versions_parser.add_argument(
        "--markdown",
        action="store_true",
        default=False,
        help="Output a Markdown table instead of YAML.",
    )
    project_versions_parser.set_defaults(func=cmd_project_versions)

    project_release_parser = project_subparsers.add_parser(
        "release",
        help="Cut or update a release: create/update release.yaml, CHANGELOG.md, commit, and open a PR.",
    )
    project_release_parser.add_argument(
        "project",
        help="Staging release unit to release (e.g. ppg:staging:18, ppg:staging:18:extras).",
    )
    project_release_parser.add_argument(
        "--release-name",
        metavar="NAME",
        default=None,
        dest="release_name",
        help="Release name (e.g. 17). Directory under releases/ and suffix of the OBS release project. "
        "Defaults to the last component of the source project (e.g. ppg:17 → 17)."
        " For a nested unit it renames the top directory only (releases/<name>/<unit>).",
    )
    project_release_parser.add_argument(
        "--release-id",
        metavar="ID",
        default=None,
        dest="release_id",
        help="Release ID (e.g. 17.9-1). Determines the git tag suffix. "
        "Defaults to auto-derived from OBS: [<prefix>]MAJOR.MINOR-N where N is "
        "the highest own N of that minor + 1 (prefix for nested units, e.g. "
        "extras-18.6-3; a nested unit's first release continues after the "
        "parent's shipped releases of that minor, and an explicit first id "
        "below that is refused); for units without a percona-postgresql "
        "package (e.g. ppg:staging:common) a plain counter <name>-N.",
    )
    project_release_parser.add_argument(
        "--no-cve-scan",
        action="store_true",
        default=False,
        dest="no_cve_scan",
        help="Skip the best-effort CVE scan when generating the CHANGELOG Security section.",
    )
    project_release_parser.add_argument(
        "--source-commit",
        metavar="SHA",
        default=None,
        dest="source_commit",
        help="Commit of main whose staging tree is released (default: head of the "
        "last sync-main run with successful sync jobs, via gh). Recorded in release.yaml.",
    )
    project_release_parser.add_argument(
        "--also-profile",
        metavar="NAME",
        action="append",
        default=[],
        dest="also_profiles",
        help="Additional percona-obs profile whose OBS instance also holds part of "
        "the release (repeatable); versions and image lists are merged across "
        "instances, the first wins on a clash.",
    )
    project_release_parser.add_argument(
        "--yes",
        "-y",
        action="store_true",
        default=False,
        dest="yes",
        help="Do not ask for confirmation before writing the release files.",
    )
    project_release_parser.set_defaults(func=cmd_project_release)

    project_release_units_parser = project_subparsers.add_parser(
        "release-units",
        help="Print every releasable staging unit as JSON (reads the git tree only).",
    )
    project_release_units_parser.set_defaults(func=cmd_project_release_units)

    for name, frozen, text in (
        (
            "freeze",
            True,
            "Freeze release units and the shared projects they aggregate from (rebuild=local on every repository).",
        ),
        (
            "unfreeze",
            False,
            "Unfreeze release units; a shared project is unfrozen when no other frozen unit aggregates from it.",
        ),
    ):
        freeze_parser = project_subparsers.add_parser(name, help=text)
        freeze_parser.add_argument("units", nargs="+", metavar="UNIT")
        freeze_parser.add_argument("--dry-run", action="store_true", default=False)
        freeze_parser.set_defaults(func=cmd_project_freeze, frozen=frozen)

    project_freeze_status_parser = project_subparsers.add_parser(
        "freeze-status",
        help="List release units and shared projects that are frozen or partially frozen.",
    )
    project_freeze_status_parser.add_argument(
        "--github-warning",
        action="store_true",
        default=False,
        help="Also print one ::warning:: line listing the frozen units.",
    )
    project_freeze_status_parser.set_defaults(func=cmd_project_freeze_status)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    # Resolve profile values; explicit -A / -R / -e always take precedence.
    profile: dict[str, str] = {}
    if args.profile:
        profile = _load_profile(args.profile)
        if not args.apiurl:
            args.apiurl = profile.get("apiurl")
        if not args.rootprj:
            args.rootprj = profile.get("rootprj")
        if not getattr(args, "image_fallback_rootprj", None):
            args.image_fallback_rootprj = profile.get("image-fallback-rootprj")
        # Prepend profile env so CLI -e flags (appended later) override them.
        args.env_overrides = (
            _load_profile_env_strings(args.profile) + args.env_overrides
        )
        set_default_repository_filter(_load_profile_filter(args.profile))

    # ${OBS_CONTAINER_REGISTRY}: default < profile `registry:` key < profile
    # `env:` section < explicit -e.  Prepended after the profile env above so
    # it lands *before* it in the list (parse_env_overrides is last-wins).
    # Skipped for `profile` so `profile create` never bakes this derived value
    # into the new profile's env section, where it would shadow the profile's
    # own `registry:` key on every later invocation.
    if args.command != "profile":
        args.env_overrides = [
            registry_env_override(profile.get("registry"))
        ] + args.env_overrides

    _local_only_commands = ("profile", "project")

    if args.command not in _local_only_commands and not args.rootprj:
        parser.error(
            "rootprj is required: supply -R/--rootprj or use -P/--profile <name>"
        )

    if args.verbose:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(logging.Formatter(f"  {_col(_DIM, '·')} %(message)s"))
        logger.addHandler(handler)
        logger.setLevel(logging.DEBUG)

    if args.command not in _local_only_commands:
        osc.conf.get_config(override_apiurl=args.apiurl)
        socket.setdefaulttimeout(30)

        from .http_throttle import install as _install_http_throttle

        _install_http_throttle()

    # Garbage-collect terminal qa runs older than the retention window.
    # Done at the top of every qa command so finished state files do not
    # accumulate in .percona-obs/qa/.
    if args.command == "qa":
        from .qa_state import gc_old_runs

        gc_old_runs()

    try:
        args.func(args)
    except SystemExit as e:
        if isinstance(e.code, str):
            reason = e.code.removeprefix("error: ")
            project = getattr(args, "project", None)
            if isinstance(project, str):
                reason = f"{project}: {reason}"
            github_annotation("error", reason)
        raise
    except urllib3.exceptions.MaxRetryError as e:
        host = f"{e.pool.host}:{e.pool.port}" if e.pool else args.apiurl or "OBS"
        print(f"error: cannot connect to OBS ({host}): {e.reason}", file=sys.stderr)
        sys.exit(1)
    except OSError as e:
        import errno

        if e.errno in (errno.ECONNREFUSED, errno.EHOSTUNREACH, errno.ETIMEDOUT):
            print(
                f"error: cannot connect to OBS ({args.apiurl or 'unknown'}): {e.strerror}",
                file=sys.stderr,
            )
            sys.exit(1)
        raise

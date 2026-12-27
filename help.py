#!/usr/bin/env python3
"""Interactive GitHub project helper.

Only Python's standard library is used. The helper clones a selected
repository beside its own directory and removes both directories when it exits.
Pass --test to keep them for inspection.
"""

import argparse
import atexit
import json
import os
import shutil
import signal
import subprocess
import sys
import urllib.error
import urllib.request

OWNER = "lukecoulon"
API = "https://api.github.com"
CONFIG_NAMES = ("help.json", ".help.json")
WORKSPACE = None
KEEP = False


def print_banner():
    title = "ARLU · PROJECT HUB"
    subtitle = f"GitHub helper — dépôts publics de {OWNER}"
    if sys.stdout.isatty() and "NO_COLOR" not in os.environ:
        title = f"\033[38;5;39m\033[1m{title}\033[0m"
        subtitle = f"\033[38;5;245m{subtitle}\033[0m"
    print("=" * 58)
    print(f"  {title}")
    print(f"  {subtitle}")
    print("=" * 58)


def request_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "help-github-helper"})
    with urllib.request.urlopen(req, timeout=15) as response:
        return json.load(response)


def repositories():
    """Return public repositories, with pinned repositories first when possible."""
    repos = []
    page = 1
    while True:
        try:
            batch = request_json(
                f"{API}/users/{OWNER}/repos?per_page=100&page={page}&sort=updated"
            )
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError) as exc:
            raise RuntimeError(f"Impossible de contacter GitHub : {exc}") from exc
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1

    pinned = set()
    # GitHub's public REST API does not expose pins.  The profile HTML does.
    try:
        req = urllib.request.Request(
            f"https://github.com/{OWNER}", headers={"User-Agent": "help-github-helper"}
        )
        with urllib.request.urlopen(req, timeout=15) as response:
            html = response.read().decode("utf-8", "replace")
        marker = 'data-testid="pinned-item-name"'
        pos = 0
        while True:
            pos = html.find(marker, pos)
            if pos < 0:
                break
            start = html.find(">", pos) + 1
            end = html.find("<", start)
            if start > 0 and end > start:
                pinned.add(html[start:end].strip())
            pos = end
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError):
        pass

    result = []
    for repo in repos:
        result.append(
            {
                "name": repo["name"],
                "full_name": repo["full_name"],
                "clone_url": repo["clone_url"],
                "description": repo.get("description") or "",
                "private": repo.get("private", False),
                "pinned": repo["name"] in pinned,
            }
        )
    result.sort(key=lambda item: (not item["pinned"], item["name"].lower()))
    return result


def extra_repositories(base_dir):
    """Read optional repository entries from the helper configuration."""
    for name in CONFIG_NAMES:
        path = os.path.join(base_dir, name)
        if not os.path.isfile(path):
            continue
        try:
            data = json.load(open(path, encoding="utf-8"))
            entries = data.get("repositories", data) if isinstance(data, dict) else data
            if not isinstance(entries, list):
                continue
            return [
                {"name": str(x.get("name", x.get("url", ""))),
                 "full_name": str(x.get("full_name", x.get("name", ""))),
                 "clone_url": str(x.get("clone_url", x.get("url", ""))),
                 "description": str(x.get("description", "")), "private": False,
                 "pinned": False}
                for x in entries if isinstance(x, dict) and x.get("url", x.get("clone_url"))
            ]
        except (OSError, ValueError, TypeError):
            print(f"Configuration JSON ignorée (format invalide) : {path}")
    return []


def hidden_indices(base_dir):
    """Return 1-based menu positions to hide from help.json or .help.json."""
    for name in CONFIG_NAMES:
        path = os.path.join(base_dir, name)
        if not os.path.isfile(path):
            continue
        try:
            with open(path, encoding="utf-8") as config_file:
                data = json.load(config_file)
            values = data.get("hidden", []) if isinstance(data, dict) else []
            return {int(value) for value in values if int(value) > 0}
        except (OSError, ValueError, TypeError):
            return set()
    return set()


def cleanup():
    global WORKSPACE
    if WORKSPACE and not KEEP and os.path.isdir(WORKSPACE):
        shutil.rmtree(WORKSPACE, ignore_errors=True)
    WORKSPACE = None


def cleanup_on_exit(program_dir):
    cleanup()
    if not KEEP and os.path.isdir(program_dir):
        shutil.rmtree(program_dir, ignore_errors=True)


def stop_handler(signum, _frame):
    raise KeyboardInterrupt


def choose(items):
    if not items:
        print("Aucun dépôt disponible.")
        return None
    while True:
        print("\nDépôts disponibles (q pour quitter, r pour actualiser) :")
        for i, repo in enumerate(items, 1):
            tag = " [épinglé]" if repo["pinned"] else ""
            desc = f" — {repo['description']}" if repo["description"] else ""
            print(f"  {i:>3}. {repo['name']}{tag}{desc}")
        answer = input("\nChoix : ").strip().lower()
        if answer == "q":
            return None
        if answer == "r":
            return "refresh"
        try:
            selected = items[int(answer) - 1]
            return selected if selected in items else None
        except (ValueError, IndexError):
            print("Choix invalide.")


def main():
    global WORKSPACE, KEEP
    parser = argparse.ArgumentParser(description="Choisir un dépôt GitHub à cloner temporairement.")
    parser.add_argument("--test", action="store_true", help="conserve le dépôt cloné et help/ à la fermeture")
    args = parser.parse_args()
    KEEP = args.test
    program_dir = os.path.dirname(os.path.abspath(__file__))
    atexit.register(cleanup_on_exit, program_dir)
    signal.signal(signal.SIGINT, stop_handler)
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, stop_handler)

    print_banner()
    config_dir = program_dir
    hidden = hidden_indices(config_dir)

    def load_items():
        visible = repositories()
        visible.extend(extra_repositories(config_dir))
        return [repo for index, repo in enumerate(visible, 1) if index not in hidden]

    items = load_items()
    while True:
        try:
            choice = choose(items)
            if choice == "refresh":
                items = load_items()
                continue
            if choice is None:
                return 0
            if WORKSPACE:
                cleanup()
            name = choice["name"]
            if name in ("", ".", "..") or os.path.basename(name) != name:
                print(f"Nom de dépôt invalide : {name}")
                continue
            destination = os.path.join(os.path.dirname(program_dir), name)
            if os.path.lexists(destination):
                print(f"Le dossier existe déjà : {destination}")
                continue
            WORKSPACE = destination
            print(f"\nClonage de {choice['full_name']}...")
            subprocess.run(["git", "clone", choice["clone_url"], destination], check=True)
            print(f"Dépôt disponible ici : {destination}")
            print("Appuyez sur Entrée pour revenir à la liste, ou Ctrl+C pour quitter.")
            input()
        except KeyboardInterrupt:
            print("\nFermeture.")
            return 0
        except (subprocess.CalledProcessError, FileNotFoundError) as exc:
            print(f"Échec du clonage : {exc}")


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except RuntimeError as exc:
        print(exc, file=sys.stderr)
        raise SystemExit(1)

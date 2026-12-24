"""Offline integration test. Pass a local Conflux checkout as the only argument."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

if len(sys.argv) != 2 or not (Path(sys.argv[1]) / "places/scalable/folder.svg").exists():
    sys.exit("Usage: python3 test.py /path/to/Conflux")
source = Path(sys.argv[1]).resolve()
script = Path(__file__).resolve().with_name("update-conflux")
with tempfile.TemporaryDirectory(prefix="conflux test ") as tmp:
    home = Path(tmp)
    data, config, cache = home / "data", home / "config", home / "cache"
    env = dict(HOME=tmp, PATH=os.environ["PATH"], XDG_DATA_HOME=str(data),
               XDG_CONFIG_HOME=str(config), XDG_CACHE_HOME=str(cache),
               GSETTINGS_BACKEND="memory", GIT_CONFIG_NOSYSTEM="1",
               GIT_AUTHOR_NAME="Test", GIT_COMMITTER_NAME="Test",
               GIT_AUTHOR_EMAIL="test@example.org", GIT_COMMITTER_EMAIL="test@example.org")

    def run(*args, fail=False):
        result = subprocess.run(args, env=env, text=True, capture_output=True)
        if bool(result.returncode) != fail:
            raise RuntimeError(f"{args} returned {result.returncode}\n{result.stdout}{result.stderr}")
        return result.stdout.strip()

    # Build an independent upstream for a genuine fast-forward, with no network.
    repo = home / "upstream"
    shutil.copytree(source, repo, symlinks=True, ignore=shutil.ignore_patterns(".git", "icon-theme.cache"))
    run("git", "init", "-q", "-b", "main", repo)

    def commit():
        run("git", "-C", repo, "add", "-A")
        run("git", "-C", repo, "commit", "-qm", "fixture")

    commit()
    checkout = data / "icons/Conflux"
    target = data / "icons/Conflux-Noctalia"
    run("git", "clone", "-q", repo, checkout)
    exe = home / ".local/bin/update-conflux"
    palette = cache / "noctalia/conflux-noctalia.palette"
    places = target / "places/scalable"
    first = "#8262e2\n#cebdff\n#141318\n"
    second = "#a6854c\n#c38822\n#efe8dc\n"
    for _ in range(2):
        run(sys.executable, script, "--install")
    run(exe, "--apply", fail=True)
    palette.write_text(first)
    print(run(exe, "--apply"))
    tinted = {p.name: p.read_bytes() for p in places.glob("*.svg") if not p.is_symlink()}
    for content in tinted.values():
        ET.fromstring(content)
    assert (places / "folder-pictures.svg").samefile(places / "folder-images.svg")
    assert (places / "folder-green.svg").samefile(checkout / "places/scalable/folder-green.svg")
    assert (target / "places@2x/scalable/folder.svg").samefile(places / "folder.svg")
    palette.write_text(second)
    run(exe, "--apply")
    assert all((places / name).read_bytes() != svg for name, svg in tinted.items())
    palette.write_text(first)
    run(exe, "--apply")
    assert all((places / name).read_bytes() == svg for name, svg in tinted.items())
    palette.write_text("broken")
    run(exe, "--apply", fail=True)
    assert (places / "folder.svg").read_bytes() == tinted["folder.svg"]
    palette.write_text(first)
    upstream = repo / "places/scalable"
    (upstream / "folder-test.svg").symlink_to("folder.svg")
    commit()
    run(exe)
    assert (places / "folder-test.svg").samefile(places / "folder.svg")
    assert not run("git", "-C", checkout, "status", "--porcelain")
    (upstream / "folder-test.svg").unlink()
    commit()
    run(exe)
    assert not (places / "folder-test.svg").is_symlink()
    (upstream / "folder.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg"/>')
    commit()
    run(exe, fail=True)
    assert (places / "folder.svg").read_bytes() == tinted["folder.svg"]
    run(exe, "--uninstall")
    assert checkout.exists() and not target.exists() and not exe.exists()
    assert not (config / "noctalia/conflux-noctalia.toml").exists()
    target.mkdir()
    (target / "keep").touch()
    run(sys.executable, script, "--install", fail=True)
    assert (target / "keep").exists()
    print("Passed two palettes, aliases, fast-forwards, incompatible artwork, removal and collision checks.")

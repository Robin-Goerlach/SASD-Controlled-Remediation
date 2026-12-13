"""Local H05 transport preparation (FR-02, SEC-01/03).

No connection, executable lookup, native probe or authorization. Reuse the
frozen Ansible transport builder; the temporary private files are discarded
before returning. This checks preparation, not SSH's live peer identity.
"""
import configparser
import json
from pathlib import Path
import shlex
import stat
import tempfile

from . import host_pin, inventory, remote


def require(condition):
    inventory.require(condition, "Local pinned transport contract rejected.")


def private_regular(path):
    info = path.lstat()
    require(stat.S_ISREG(info.st_mode) and stat.S_IMODE(info.st_mode) == 0o600
            and info.st_nlink == 1)


def inspect_configuration(folder, target, key, path, env):
    """Check observable security invariants, not a second transport builder."""
    config = folder / "ansible.cfg"
    known = folder / "maintenance_known_hosts"
    require(path == folder / "hosts.json")
    require(env.get("ANSIBLE_CONFIG") == str(config)
            and env.get("ANSIBLE_HOST_KEY_CHECKING") == "True")
    for item in (path, config, known):
        private_regular(item)

    expected = {"all": {"hosts": {"sasd_target": {
        "ansible_host": target["address"], "ansible_user": target["user"],
        "ansible_port": target["port"]}}}}
    require(json.loads(path.read_text(encoding="utf-8"),
                       object_pairs_hook=inventory.unique_json) == expected)
    require(known.read_bytes() == (host_pin.ALIAS + " ssh-ed25519 " + key + "\n").encode("ascii"))

    parser = configparser.ConfigParser(interpolation=None, strict=True)
    parser.read_string(config.read_text(encoding="utf-8"))
    require(parser.getboolean("defaults", "host_key_checking", fallback=False))
    args = shlex.split(parser.get("ssh_connection", "ssh_args"))
    require(args[:2] == ["-F", "/dev/null"] and len(args[2:]) % 2 == 0)
    options = {}
    for flag, value in zip(args[2::2], args[3::2]):
        name, sep, option = value.partition("=")
        name = name.lower()
        require(flag == "-o" and sep == "=" and name not in options)
        options[name] = option

    # These are critical pin/connection invariants, independent of the
    # builder's constants. Actual effective SSH behavior is a lab gate.
    required = {
        "stricthostkeychecking": "yes", "hostkeyalias": host_pin.ALIAS,
        "hostkeyalgorithms": "ssh-ed25519", "userknownhostsfile": str(known),
        "globalknownhostsfile": "/dev/null", "verifyhostkeydns": "no",
        "knownhostscommand": "none", "checkhostip": "no",
        "canonicalizehostname": "no", "proxycommand": "none", "proxyjump": "none",
        "updatehostkeys": "no", "controlmaster": "no", "controlpath": "none",
        "batchmode": "yes", "forwardagent": "no", "clearallforwardings": "yes",
        "passwordauthentication": "no", "kbdinteractiveauthentication": "no",
        "preferredauthentications": "publickey", "requesttty": "no",
        "forwardx11": "no", "identitiesonly": "no", "connecttimeout": "5",
        "connectionattempts": "1",
    }
    # Reject unexpected options too: no new proxy or trust bypass by accident.
    require(options == required)


def prepare(target, evaluated):
    """Prepare and inspect a single pinned local context, then discard it.

    Only called after controller policy eligibility. The raw key remains
    internal; neither files, key, environment nor arguments are returned.
    No fallback to ordinary known_hosts is permitted.
    """
    require(evaluated["policy_matched"] is True)
    key = evaluated.get("_host_key")
    host_pin.decode(key)
    require(evaluated.get("host_key_fingerprint") == host_pin.fingerprint(key))
    with tempfile.TemporaryDirectory(prefix="scr-transport-preview-", dir="/tmp") as work:
        folder = Path(work)
        require(stat.S_IMODE(folder.stat().st_mode) == 0o700)
        path, env = remote.prepare_ansible(folder, target, host_key=key)
        inspect_configuration(folder, target, key, path, env)

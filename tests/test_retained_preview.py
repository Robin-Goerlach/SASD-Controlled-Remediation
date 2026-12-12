"""Retained preview contracts (X02/X05, FR-04, SEC-01).

Adapted from the pinned upstream tests/test_preview.py; see the original
in docs/reference/upstream-0.36.5. Only retained CLI builders are tested,
without restoring the general tool catalog or installing entry points.
"""
import argparse
import contextlib
from contextlib import ExitStack
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from sasd_admin import (hostctl, svcctl, netctl, logctl, certctl, dbctl,
                        dnsctl, raidctl, lvmctl, verifyctl, remote, inventory)

BUILDERS = (hostctl.main, svcctl.main, netctl.main, logctl.main, certctl.main,
            dbctl.main, dnsctl.main, raidctl.main, lvmctl.main, verifyctl.main)

# The retained parsers currently have one subcommand level. Fail if that
# contract changes rather than silently omitting commands.
def leaves(parser):
    groups = [a for a in parser._actions if isinstance(a, argparse._SubParsersAction)]
    if len(groups) != 1:
        raise AssertionError("Unexpected CLI parser structure")
    for command, leaf in groups[0].choices.items():
        if any(isinstance(a, argparse._SubParsersAction) for a in leaf._actions):
            raise AssertionError("Unexpected nested CLI parser")
        yield (command,), leaf

def forbid_io():
    stack = ExitStack()
    for name in ("subprocess.Popen", "socket.getaddrinfo", "socket.create_connection",
                 "socket.socket", "shutil.which"):
        stack.enter_context(patch(name, side_effect=AssertionError("Preview I/O forbidden")))
    stack.enter_context(patch.object(remote, "run_process",
                                    side_effect=AssertionError("Preview execution forbidden")))
    return stack


# One syntactically valid fixture for every declared mandatory parameter.
# The same flag may have different meanings in different families.
VALUES = {
    "device": "/dev/nvme0", "unit": "lab.service", "name": "lab.example",
    "boot_index": "0", "package": "example", "file": "/etc/ssl/certs/test.pem",
    "minimum_days": "30", "max_hours": "24", "vm": "guest01",
    "engine": "docker", "container": "a"*64, "server": "192.0.2.53",
    "kind": "A", "port": "443", "expect_status": "200",
    "path": "/health", "expect_address": "192.0.2.1",
    "mount": "/", "min_available_bytes": "100", "binary": "nginx",
}
class RetainedPreviewTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path=Path(self.temp.name)/"hosts.yml"
        self.path.write_bytes(inventory.serialize({"hosts":{"lab01":{"ansible_host":"192.0.2.1",
            "ansible_user":"ops"}},"children":{}},
            {"off01":{"variables":{"ansible_user":"ops"},"groups":[]}}))

    def call(self,builder,*args):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            rc=builder(["-i",str(self.path),*args,"--dry-run","--format","json"])
        result=json.loads(out.getvalue())
        self.assertEqual(rc,result["exit_code"])
        self.assertEqual(result["execution_mode"],"preview")
        self.assertFalse(result["probe_invoked"])
        self.assertFalse(result["changed"])
        return result

    def test_all_declared_operations(self):
        count=0
        with forbid_io():
            for builder in BUILDERS:
                namespace,parser=builder(describe=True)
                for path,leaf in leaves(parser):
                    with self.subTest(namespace=namespace,command=path):
                        args=[*path,"lab01"]
                        for parameter in leaf._actions:
                            key=parameter.dest
                            if not parameter.required or not parameter.option_strings:
                                continue
                            value=VALUES.get(key)
                            if parameter.choices:
                                value=list(parameter.choices)[0]
                            if key=="unit" and namespace=="db":
                                value="mariadb.service"
                            if namespace=="dns" and path[0]=="reverse" and key=="name":
                                value="192.0.2.10"
                            self.assertIsNotNone(value,key)
                            args.extend([parameter.option_strings[0],str(value)])
                        result=self.call(builder,*args)
                        self.assertEqual(result["exit_code"],0,result)
                        self.assertEqual(result["status"],"planned")
                        self.assertTrue(result["data"]["local_validation_passed"])
                        self.assertIsNone(result["data"]["verification_passed"])
                        self.assertEqual(result["data"]["target_readiness"], "not_checked")
                        count+=1
        self.assertEqual(count,85)

    def test_invalid_parameters_and_disabled_host(self):
        from sasd_admin import verifyctl, diskctl, cgroupctl, dbctl, hostctl, containerctl
        for builder,args in (
            (verifyctl.main,["https","lab01","--port","0","--path","/","--expect-status","200"]),
            (verifyctl.main,["http","lab01","--port","80","--path","/../x","--expect-status","200"]),
            (dbctl.main,["ping","lab01","--engine","mariadb","--port","65536"]),
            (hostctl.main,["ping","off01"])):
            with self.subTest(builder=builder.__module__, args=args), forbid_io():
                result=self.call(builder,*args)
            self.assertEqual(result["exit_code"],3,result)
            self.assertEqual(result["status"],"error")
            self.assertEqual(result["data"],{})

if __name__=="__main__":
    unittest.main()

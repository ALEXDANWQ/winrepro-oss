import copy
import json
import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
from winrepro import __version__
from winrepro.core import Probe, MARK, run_probe, result, classify, normalize, demo, compare, scan
from winrepro.report import export, load, markdown, svg

class CoreTests(unittest.TestCase):
    def test_marker(self):
        with tempfile.TemporaryDirectory() as d:
            p = Probe("test", (sys.executable,"-I","-c",f"print('{MARK}')"), MARK)
            self.assertEqual(run_probe(p,Path(d))["state"],"pass")
    def test_wrong_marker(self):
        with tempfile.TemporaryDirectory() as d:
            p = Probe("test", (sys.executable,"-I","-c","print('wrong')"), MARK)
            self.assertEqual(run_probe(p,Path(d))["state"],"fail")
    def test_nonzero(self):
        with tempfile.TemporaryDirectory() as d:
            p = Probe("test", (sys.executable,"-I","-c","raise SystemExit(4)"))
            self.assertEqual(run_probe(p,Path(d))["exit_code"],4)
    def test_timeout(self):
        with tempfile.TemporaryDirectory() as d:
            p = Probe("test", (sys.executable,"-I","-c","import time; time.sleep(2)"))
            self.assertEqual(run_probe(p,Path(d),timeout=.1)["state"],"timeout")
    def test_missing(self):
        self.assertEqual(run_probe(Probe("x",None),Path("."))["state"],"unavailable")
    def test_divergence(self):
        self.assertEqual(classify("pass","fail"),"context_divergence")
        self.assertEqual(classify("pass","not_run"),"inconclusive")
        self.assertEqual(classify("fail","timeout"),"shared_failure")
        self.assertEqual(classify("fail","pass"),"host_only_failure")
        self.assertEqual(classify("pass","pass"),"both_pass")
    def test_privacy(self):
        x=demo(); x["secret"]="private_token"; x["probes"][0]["host"]["stdout"]="private_token"
        x["agent_version"]="C:/Users/private_token"
        self.assertNotIn("private_token",json.dumps(normalize(x)))
        self.assertNotIn("private_token",markdown(x))
        self.assertNotIn("private_token",svg(x))
    def test_duplicate_rejected(self):
        x=demo(); x["probes"][1]=copy.deepcopy(x["probes"][0])
        with self.assertRaises(ValueError): normalize(x)
    def test_unknown_state(self):
        x=demo(); x["probes"][0]["host"]["state"]="secret"
        with self.assertRaises(ValueError): normalize(x)
    def test_compare(self):
        x=demo(); y=copy.deepcopy(x); y["probes"][2]["agent"]=result("timeout",1000)
        r=compare(x,y); self.assertEqual(len(r["changes"]),1); self.assertTrue(r["changes"][0]["regression_candidate"])
    def test_release_candidate_version_survives_export_and_blocks_cross_version_compare(self):
        current = demo()
        self.assertEqual(current["tool_version"], __version__)
        with tempfile.TemporaryDirectory() as d:
            paths = export(current, d)
            self.assertEqual(load(paths[0])["tool_version"], __version__)
        older = {**current, "tool_version": "0.2.0rc1"}
        with self.assertRaisesRegex(ValueError, "incompatible snapshots"):
            compare(older, current)
        self.assertIsNone(normalize({**current, "tool_version": "/private/build"})["tool_version"])

    def test_compare_incompatible(self):
        x=demo(); y=copy.deepcopy(x); y["timeout_s"]=20
        with self.assertRaises(ValueError): compare(x,y)
    def test_export(self):
        with tempfile.TemporaryDirectory() as d:
            paths=export(demo(),d); self.assertEqual(len(paths),3)
            self.assertEqual(load(paths[0]),demo())
            with self.assertRaises(ValueError): export(demo(),d)
    def test_no_agent(self):
        s=scan(); self.assertEqual(s["agent"],"none"); self.assertTrue(all(p["agent"]["state"]=="not_run" for p in s["probes"]))
        self.assertEqual(s["probes"][0]["host"]["state"],"pass")
    def test_codex_adapter_wiring(self):
        calls=[]
        def fake_runner(probe,cwd,prefix,timeout):
            calls.append((probe.id,prefix))
            self.assertTrue((cwd / "probe.txt").is_file())
            return result("fail" if prefix else "pass", 1, 1 if prefix else 0)
        with patch("winrepro.core.platform.system",return_value="Windows"), patch("winrepro.core.executable",return_value="codex.exe"), patch("winrepro.core.codex_version",return_value="0.1.0"):
            s=scan(use_codex=True,runner=fake_runner)
        self.assertEqual(len(calls),12)
        self.assertEqual(calls[1][1],("codex.exe","sandbox","windows","--"))
        self.assertTrue(all(p["finding"]=="context_divergence" for p in s["probes"]))
    def test_invalid_kind(self):
        x=demo(); x["kind"]="marketing"
        with self.assertRaises(ValueError): normalize(x)
    def test_recomputes_finding(self):
        x=demo(); x["probes"][0]["finding"]="fabricated"
        self.assertEqual(normalize(x)["probes"][0]["finding"],"context_divergence")
    def test_invalid_timeout(self):
        with self.assertRaises(ValueError): scan(timeout=0)
    def test_agent_none_inconsistent(self):
        x=demo(); x["agent"]="none"
        with self.assertRaises(ValueError): normalize(x)
    def test_oversize(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"large.json"; p.write_bytes(b"x"*131073)
            with self.assertRaises(ValueError): load(p)

if __name__ == "__main__": unittest.main()

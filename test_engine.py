import unittest
from unittest.mock import patch
from langgraph.types import Command
import engine as m


class ResearchTests(unittest.TestCase):
    def setUp(self):
        self.graph = m.build()
        self.cfg = {"configurable": {"thread_id": "test"}}

    def start(self, mode=m.SNAP):
        return self.graph.invoke(
            dict(company="Canonical", market="Enterprise Linux", mode=mode), self.cfg
        )

    def resume(self, val):
        return self.graph.invoke(Command(resume=val), self.cfg)

    def test_gates(self):
        s = self.start()
        self.assertNotIn("profiles", s)
        self.assertEqual(list(s["ranked"])[:3], ["Red Hat", "SUSE", "Oracle"])
        draft = self.resume(list(s["ranked"])[:3])
        self.assertFalse(draft.get("approved"))
        self.assertEqual(sum(p["coverage"] for p in draft["profiles"].values()), 12)
        self.assertTrue(self.resume(True)["approved"])

    def test_duplicate(self):
        self.start()
        with self.assertRaises(ValueError):
            self.resume(["SUSE"] * 3)

    def test_cancel(self):
        self.start()
        self.resume(["Red Hat", "SUSE", "Oracle"])
        self.assertFalse(self.resume(False)["approved"])

    def test_changed_pages(self):
        with patch.object(m, "vendor_page") as page:
            page.invoke.return_value = "Content withdrawn"
            self.start(m.WEB)
            result = self.resume(["Red Hat", "SUSE", "Oracle"])
            self.assertNotIn("$799", result["report"])
            self.assertEqual(result["profiles"]["SUSE"]["coverage"], 0)

    def test_retry(self):
        f = unittest.mock.Mock(side_effect=[TimeoutError, "ok"])
        self.assertEqual(m.retry(f), "ok")
        self.assertEqual(f.call_count, 2)

    def test_open(self):
        with patch.object(m, "search") as lookup, patch.object(m, "infer") as model:
            lookup.invoke.return_value = [
                ["https://example.org", "Alpha Beta Gamma enterprise operating systems"]
            ]
            q = m.Extract(quote="enterprise operating systems", source=0)
            bad = m.Extract(quote="Imaginary new price", source=0)
            a = m.Analysis(
                position=q, features=q, price=bad, news=q, action="Check terms"
            )
            model.side_effect = [m.Names(names=["Alpha", "Beta", "Gamma"]), a, a, a]
            s = self.start(m.OPEN)
            d = self.resume(list(s["ranked"]))
            self.assertEqual(d["profiles"]["Alpha"]["coverage"], 2)
            self.assertNotIn("Imaginary", d["report"])

    def test_isolation(self):
        self.start()
        self.assertFalse(
            self.graph.get_state({"configurable": {"thread_id": "other"}}).values
        )

    def test_allowlist(self):
        with self.assertRaises(ValueError):
            m.vendor_page.invoke({"url": "https://example.org"})

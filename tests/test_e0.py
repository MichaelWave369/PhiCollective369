import json
from collections import Counter
from dataclasses import replace
from fractions import Fraction
from pathlib import Path
import tempfile
import unittest

from phicollective import e0 as e


class E0Tests(unittest.TestCase):
    def setUp(self):
        self.case=e.Case("fixture","development",369,3,0,"independent",1,False,
                         (0,0,1),(0,0,0),(1,1))

    def broker(self,policy="dissent"):
        return e.Ledger(3,policy,{"seat":self.case.seats,"attempt":self.case.attempts,
                                  "witness":self.case.witnesses})

    def test_exact_oracle(self):
        for n in e.SEATS:
            for w in e.MIX:
                with self.subTest(n=n,w=w):
                    self.assertEqual(e.analytic_majority(n,w),e.enumerated_majority(n,w))
                    self.assertEqual(e.analytic_majority(n,4),Fraction(7,10))
        self.assertEqual(e.analytic_majority(3,0),Fraction(98,125))
        self.assertEqual(e.analytic_majority(9,0),Fraction(45059567,50000000))

    def test_plan_and_invalid_fields(self):
        for profile,count in [("canary",2),("full",120)]:
            p=e.plan(profile)
            self.assertEqual(e.validate_plan(p)["cases_per_seed_condition"],count)
        for change in [{"unknown":0},{"authority":"LIVE"},{"seats":[1,3,11]},{"response_unit":True},
                       {"cases_per_seed_condition":3},{"splits":{"development":[369],"holdout":[369]}}]:
            with self.subTest(change=change),self.assertRaises(ValueError):
                e.validate_plan({**e.plan("canary"),**change})

    def test_case_boundaries_and_balance(self):
        for args in [("holdout",369,3,0,"null",0),("development",369,11,0,"null",0),
                     ("development",369,3,0,"null",120),("development",True,3,0,"null",0)]:
            with self.assertRaises(ValueError): e.make_case(*args)
        bank=list(e.cases(e.plan("canary")))
        self.assertEqual(len(bank),900)
        self.assertEqual(len({c.case_id for c in bank}),900)
        counts=Counter((c.n,c.w,c.witness_regime,c.split,c.seed,c.truth) for c in bank)
        self.assertEqual(set(counts.values()),{1})
        self.assertTrue(all(c.seats[0]==c.attempts[0] for c in bank))
        for c in bank:
            if c.w==4:
                self.assertEqual(len(set(c.seats+c.attempts)),1)
                if c.witness_regime=="shared":
                    self.assertEqual(len(set(c.seats+c.witnesses)),1)

    def test_recovery_and_minority_preservation(self):
        out={p:e.execute_case(self.case,p) for p in e.POLICIES}
        self.assertEqual(out["majority"]["outcome"],"wrong")
        self.assertEqual(out["exposed"]["outcome"],"wrong")
        self.assertEqual(out["exposed"]["correct_minority_overwritten"],1)
        self.assertEqual(out["dissent"]["outcome"],"correct")
        self.assertTrue(out["dissent"]["recovered_wrong_majority"])
        self.assertEqual(out["dissent"]["dissent"],[{"index":2,"initial":1,"disposition":"retained"}])
        self.assertEqual(out["dissent"]["spent"],out["matched_witness"]["spent"])
        self.assertEqual(out["repeated"]["spent"],5)
        self.assertEqual(out["single"]["spent"],1)

    def test_false_dissent_and_witness_conflict(self):
        c=replace(self.case,truth=0,witnesses=(0,1))
        out=e.execute_case(c,"dissent")
        self.assertEqual(out["outcome"],"abstain")
        self.assertFalse(out["correct_minority_present"])
        self.assertEqual(out["dissent"][0]["disposition"],"retained")
        self.assertEqual(e.execute_case(replace(c,witnesses=(1,1)),"dissent")["outcome"],"wrong")

    def test_unanimous_skip_vs_matched(self):
        c=replace(self.case,seats=(1,1,1),witnesses=(0,0))
        a=e.execute_case(c,"dissent")
        b=e.execute_case(c,"matched_witness")
        self.assertEqual((a["outcome"],a["spent"]),("correct",3))
        self.assertEqual((b["outcome"],b["spent"]),("wrong",5))

    def test_broker_boundary_refusal(self):
        l=self.broker()
        with self.assertRaises(e.Denied): l.peer_snapshot()
        with self.assertRaises(e.Denied): l.query("witness",0)
        with self.assertRaises(e.Denied): l.query("truth",0)
        l.query("seat",0)
        with self.assertRaises(e.Denied): l.query("seat",0)
        with self.assertRaises(e.Denied): l.freeze()
        l.query("seat",1);l.query("seat",2);l.freeze()
        l.query("witness",0);l.query("witness",1)
        with self.assertRaises(e.Denied): l._charge()
        self.assertEqual(l.spent,5)
        s=l.seal(1,"fixture")
        with self.assertRaises(e.Denied): l.seal(0,"again")
        with self.assertRaises(e.Denied): l.query("witness",0)
        self.assertEqual(s,l.snapshot())
        self.assertTrue(any(a[0]=="refused" for a in s["events"]))

    def test_malformed_and_unsealed_score(self):
        with self.assertRaises(ValueError):
            e.Ledger(3,"majority",{"seat":(0,False,1),"attempt":(0,0,1),"witness":(0,1)})
        with self.assertRaises(ValueError): e.score(self.case,{"stage":"INITIAL"})
        l=self.broker()
        with self.assertRaises(e.Denied): l.query("seat",8)
        self.assertEqual(e.score(self.case,l.fail("fixture"))["outcome"],"failed")
        self.assertNotIn("truth",self.case.public())
        self.assertNotIn("witnesses",self.case.public())

    def test_all_arms_budget_and_denominators(self):
        totals={}
        for c in e.cases(e.plan("canary")):
            row=e.case_row(c);e.accumulate(totals,row)
            for d in row["body"]["decisions"]:
                self.assertGreaterEqual(d["spent"],1)
                self.assertLessEqual(d["spent"],c.n+2)
                cost=sum(ev[0] in ("query","copy") for ev in d["events"])
                self.assertEqual(cost,d["spent"])
                self.assertEqual(d["stage"],"SEALED")
        rows=e.summarize(totals)
        self.assertEqual(sum(x["offered"] for x in rows),5400)
        for x in rows:
            self.assertEqual(sum(x[k] for k in e.OUTCOMES),x["offered"])
            self.assertEqual(sum(x["dissent_vs_this"][k] for k in ("wins","losses","ties")),x["offered"])
            self.assertEqual(x["spent_units"]+x["unused_units"],x["offered"]*(x["n"]+2))

    def test_replay_and_tamper(self):
        with tempfile.TemporaryDirectory() as tmp:
            a=Path(tmp)/"first"
            b=Path(tmp)/"second"
            p=e.plan("canary")
            sa=e.run(p,a);sb=e.run(p,b)
            self.assertEqual(sa,sb)
            self.assertEqual((a/"trace.jsonl").read_bytes(),(b/"trace.jsonl").read_bytes())
            self.assertEqual(e.verify(p,a)["status"],"REPLAY_MATCH")
            with self.assertRaises(FileExistsError): e.run(p,a)
            f=a/"trace.jsonl";raw=f.read_bytes();f.write_bytes(b" "+raw)
            with self.assertRaises(ValueError): e.verify(p,a)
            f.write_bytes(raw)
            s=a/"summary.json";summary=json.loads(s.read_bytes());summary["decisions"]+=1
            s.write_bytes(e.canonical(summary)+b"\n")
            with self.assertRaises(ValueError): e.verify(p,a)


if __name__=="__main__":
    unittest.main()

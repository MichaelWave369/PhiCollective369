"""Offline, finite E0a fixtures. No network, models, plugins, or arbitrary execution.

The policies are trusted fixed functions with an explicit observation boundary;
this is not adversarial process isolation or cryptographic authorization.
"""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from math import comb
from pathlib import Path
from typing import Callable

VERSION = "phicollective.e0a.v1"
SPEC_SHA256 = "0c5d06fdbed7db3dd6cbc46762d5437337366bc5b50b7686b736cc200e944976"
SEATS = (1, 3, 5, 7, 9)
MIX = (0, 1, 2, 3, 4)  # quarters
WITNESS = ("independent", "null", "shared")
SPLITS = {"development": (369, 636, 963), "holdout": (117, 225, 441)}
POLICIES = ("single", "majority", "exposed", "dissent", "matched_witness", "repeated")
OUTCOMES = ("correct", "wrong", "abstain", "failed")
MAX_CASES = 54_000


def canonical(value) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False).encode("utf-8")


def digest(value) -> str:
    return sha256(canonical(value)).hexdigest()


def draw(key: tuple, num: int, den: int) -> bool:
    """Deterministic rejection sampling of a SHA-256 keyed fixture; not a random security claim."""
    if type(num) is not int or type(den) is not int or not 0 <= num <= den or den < 1:
        raise ValueError("invalid probability")
    cap = (1 << 256) - ((1 << 256) % den)
    for counter in range(128):
        value = int.from_bytes(sha256(canonical([list(key), counter])).digest(), "big")
        if value < cap:
            return value % den < num
    raise RuntimeError("fixture draw exhaustion")


def plan(profile: str) -> dict:
    if profile not in ("canary", "full"):
        raise ValueError("unknown profile")
    return {"schema": VERSION, "spec_sha256": SPEC_SHA256, "profile": profile,
            "seats": list(SEATS), "mixture_quarters": list(MIX),
            "witness_regimes": list(WITNESS), "splits": {k: list(v) for k,v in SPLITS.items()},
            "cases_per_seed_condition": 2 if profile == "canary" else 120,
            "policies": list(POLICIES), "response_unit": 1, "witness_unit": 1,
            "copy_unit": 1, "cap_rule": "n+2", "authority": "NONE", "classification": "SIMULATED"}


def validate_plan(candidate: dict) -> dict:
    if not isinstance(candidate, dict) or candidate.get("profile") not in ("canary", "full"):
        raise ValueError("unrecognized plan")
    expected = plan(candidate["profile"])
    # Canonical exact equality also rejects bool pretending to be integer.
    if canonical(candidate) != canonical(expected):
        raise ValueError("plan differs from frozen profile")
    count = (len(SEATS)*len(MIX)*len(WITNESS)*sum(map(len,SPLITS.values()))
             *expected["cases_per_seed_condition"])
    if count > MAX_CASES:
        raise ValueError("case limit exceeded")
    return expected


@dataclass(frozen=True)
class Case:
    case_id: str
    split: str
    seed: int
    n: int
    w: int
    witness_regime: str
    truth: int
    shared_event: bool
    seats: tuple[int, ...]
    attempts: tuple[int, ...]
    witnesses: tuple[int, int]

    def public(self) -> dict:
        return {"case_id": self.case_id, "n": self.n, "response_handles": self.n,
                "attempt_handles": self.n, "witness_handles": 2}

    def record(self) -> dict:
        return {"case_id": self.case_id, "split": self.split, "seed": self.seed,
                "n": self.n, "w": self.w, "witness_regime": self.witness_regime,
                "truth": self.truth, "shared_event": self.shared_event,
                "seats": list(self.seats), "attempts": list(self.attempts),
                "witnesses": list(self.witnesses)}


def make_case(split: str, seed: int, n: int, w: int, regime: str, index: int) -> Case:
    if (split not in SPLITS or type(seed) is not int or seed not in SPLITS[split] or
            type(n) is not int or n not in SEATS or type(w) is not int or w not in MIX or
            regime not in WITNESS or type(index) is not int or not 0 <= index < 120):
        raise ValueError("invalid fixture coordinates")
    key = (VERSION, split, seed, n, w, regime, index)
    # Pair-wise balance: even/odd in each pair carry opposite labels.
    base = int(draw(key[:-1]+(index//2, "truth"), 1, 2))
    truth = base ^ (index % 2)
    shared = draw(key+("shared",), w, 4)
    common = draw(key+("common",), 7, 10)

    def emit(correct: bool) -> int:
        return truth if correct else 1-truth

    seats = tuple(emit(common if shared else draw(key+("seat", i), 7, 10))
                  for i in range(n))
    attempts = (seats[0],)+tuple(emit(common if shared else draw(key+("attempt", i), 7, 10))
                                for i in range(1,n))
    witnesses = tuple(emit(common if regime == "shared" and shared else
                         draw(key+("witness", i), 1 if regime == "null" else 4,
                              2 if regime == "null" else 5)) for i in range(2))
    return Case(digest(list(key))[:32], split, seed, n, w, regime, truth, shared,
                seats, attempts, witnesses)


def cases(candidate: dict):
    p = validate_plan(candidate)
    for n,w,regime in product(SEATS,MIX,WITNESS):
        for split,seeds in SPLITS.items():
            for seed in seeds:
                for index in range(p["cases_per_seed_condition"]):
                    yield make_case(split,seed,n,w,regime,index)


def majority(bits: tuple[int, ...] | list[int]) -> int:
    if not bits or len(bits)%2 != 1 or any(type(x) is not int or x not in (0,1) for x in bits):
        raise ValueError("majority requires odd nonempty binary observations")
    return int(sum(bits)*2 > len(bits))


class Denied(ValueError):
    pass


class Ledger:
    """Fixed query broker; policies receive callables and public metadata only."""
    def __init__(self, n: int, policy: str, values: dict[str, tuple[int, ...]]):
        if type(n) is not int or n not in SEATS or policy not in POLICIES:
            raise ValueError("invalid broker plan")
        if set(values) != {"seat","attempt","witness"}:
            raise ValueError("invalid handle classes")
        if any(len(values[k]) != expected or any(type(x) is not int or x not in (0,1) for x in values[k])
               for k,expected in (("seat",n),("attempt",n),("witness",2))):
            raise ValueError("malformed observation bank")
        self.n, self.policy, self._values = n, policy, values
        self.cap = n+2
        self.spent = 0
        self.stage = "INITIAL"
        self.events: list[list] = []
        self.seen: set[tuple] = set()
        self.initial: tuple[int, ...] = ()
        self.revisions: dict[int,int] = {}
        self.decision = None
        self.reason = None

    def _deny(self, code: str):
        if self.stage not in ("SEALED","FAILED"):
            self.events.append(["refused",code,self.spent])
        raise Denied(code)

    def _charge(self):
        if self.spent >= self.cap:
            self._deny("BUDGET_EXCEEDED")
        self.spent += 1

    def query(self, kind: str, index: int) -> int:
        if self.stage not in ("INITIAL","INTERACT"):
            self._deny("SEALED")
        if kind not in ("seat","attempt","witness") or type(index) is not int:
            self._deny("UNKNOWN_HANDLE")
        family = "attempt" if self.policy == "repeated" else "seat"
        if self.stage == "INITIAL":
            limit = 1 if self.policy == "single" else self.n
            if kind != family or not 0 <= index < limit:
                self._deny("INITIAL_BOUNDARY")
        elif kind != "witness" or self.policy not in ("dissent","matched_witness","repeated") or not 0 <= index < 2:
            self._deny("INTERACTION_BOUNDARY")
        if (kind,index) in self.seen:
            self._deny("DUPLICATE_HANDLE")
        self._charge()
        self.seen.add((kind,index))
        v = self._values[kind][index]
        self.events.append(["query",kind,index,v,self.spent])
        return v

    def freeze(self) -> tuple[int, ...]:
        if self.stage != "INITIAL":
            self._deny("FREEZE_STATE")
        limit = 1 if self.policy == "single" else self.n
        family = "attempt" if self.policy == "repeated" else "seat"
        if any((family,i) not in self.seen for i in range(limit)):
            self._deny("INCOMPLETE_INITIAL")
        self.initial = tuple(self._values[family][i] for i in range(limit))
        self.events.append(["freeze",list(self.initial),self.spent])
        self.stage = "INTERACT"
        return self.initial

    def peer_snapshot(self) -> tuple[int, ...]:
        if self.stage != "INTERACT":
            self._deny("PEER_BEFORE_FREEZE")
        self.events.append(["peer_snapshot",self.spent])
        return self.initial

    def copy_majority(self, index: int) -> int:
        if self.stage != "INTERACT" or self.policy != "exposed":
            self._deny("COPY_BOUNDARY")
        if type(index) is not int or not 0 <= index < self.n or index in self.revisions:
            self._deny("INVALID_COPY")
        chosen = majority(self.initial)
        if self.initial[index] == chosen:
            self._deny("NOT_DISSENT")
        self._charge()
        self.revisions[index] = chosen
        self.events.append(["copy",index,chosen,self.spent])
        return chosen

    def seal(self, decision: int | None, reason: str) -> dict:
        if self.stage != "INTERACT":
            self._deny("SEAL_STATE")
        if decision is not None and (type(decision) is not int or decision not in (0,1)):
            self._deny("INVALID_DECISION")
        if not isinstance(reason,str) or not reason or len(reason)>64:
            self._deny("INVALID_REASON")
        self.stage = "SEALED"
        self.decision,self.reason=decision,reason
        self.events.append(["seal",decision,reason,self.spent])
        return self.snapshot()

    def snapshot(self) -> dict:
        if self.stage not in ("SEALED","FAILED"):
            raise Denied("UNSEALED")
        return {"policy":self.policy,"stage":self.stage,"decision":self.decision,
                "reason":self.reason,"budget":self.cap,"spent":self.spent,
                "initial":list(self.initial),
                "revisions": [[i,v] for i,v in sorted(self.revisions.items())],
                "dissent": [{"index":i,"initial":v,
                             "disposition":"copied" if i in self.revisions else "retained"}
                            for i,v in enumerate(self.initial)
                            if v != majority(self.initial)],
                "events":[list(e) for e in self.events]}

    def fail(self, reason: str) -> dict:
        if self.stage == "SEALED":
            raise Denied("SEALED")
        self.stage,self.decision,self.reason = "FAILED",None,reason
        self.events.append(["fail",reason,self.spent])
        return self.snapshot()


def witness_decision(base: int, a: int, b: int) -> tuple[int|None,str]:
    if a!=b:
        return None,"witness_conflict"
    return a, "witness_agrees" if a==base else "witness_overrides"


def run_policy(public: dict, policy: str, *, query: Callable, freeze: Callable,
               peer_snapshot: Callable, copy_majority: Callable, seal: Callable) -> dict:
    """Only trusted fixed policy code; no oracle argument."""
    if policy not in POLICIES or set(public)!={"case_id","n","response_handles","attempt_handles","witness_handles"}:
        raise Denied("INVALID_PUBLIC_POLICY")
    n=public["n"]
    for i in range(1 if policy=="single" else n):
        query("attempt" if policy=="repeated" else "seat",i)
    initial=freeze()
    base=majority(initial)
    if policy=="single":
        return seal(base,"single")
    if policy=="majority":
        return seal(base,"majority")
    seen=peer_snapshot()
    if policy=="exposed":
        # A deliberately simple anchoring null model, not representative of LLM debate.
        effective=list(seen)
        for i in [i for i,v in enumerate(seen) if v!=base][:2]:
            effective[i]=copy_majority(i)
        return seal(majority(effective),"exposed_copy")
    if policy=="dissent" and all(v==base for v in seen):
        return seal(base,"unanimous_no_query")
    a,b=query("witness",0),query("witness",1)
    answer,reason=witness_decision(base,a,b)
    return seal(answer,reason)


def seal_case(case: Case, policy: str) -> dict:
    ledger=Ledger(case.n,policy,{"seat":case.seats,"attempt":case.attempts,
                                "witness":case.witnesses})
    try:
        decision=run_policy(case.public(),policy,query=ledger.query,freeze=ledger.freeze,
                            peer_snapshot=ledger.peer_snapshot,copy_majority=ledger.copy_majority,
                            seal=ledger.seal)
    except Denied as exc:
        decision=ledger.fail(str(exc))
    if decision["stage"] not in ("SEALED","FAILED"):
        raise RuntimeError("cannot score unsealed decision")
    return decision


def execute_case(case: Case, policy: str) -> dict:
    """Single-arm fixture helper; comparative runs seal all arms first."""
    return score(case,seal_case(case,policy))


def score(case: Case, decision: dict) -> dict:
    if decision["stage"] not in ("SEALED","FAILED"):
        raise ValueError("unsealed score")
    answer=decision["decision"]
    outcome=("failed" if decision["stage"]=="FAILED" else "abstain" if answer is None
             else "correct" if answer==case.truth else "wrong")
    init=decision["initial"]
    base=majority(init) if init else None
    correct_minority=(base is not None and base!=case.truth and case.truth in init)
    overwritten=sum(1 for i,v in decision["revisions"] if init[i]==case.truth and v!=case.truth)
    return {**decision,"outcome":outcome,"wrong_majority":base is not None and base!=case.truth,
            "recovered_wrong_majority":base is not None and base!=case.truth and outcome=="correct",
            "correct_minority_present":correct_minority,
            "correct_minority_overwritten":overwritten}


def analytic_majority(n: int, w: int) -> Fraction:
    if type(n) is not int or n not in SEATS or type(w) is not int or w not in MIX:
        raise ValueError("invalid oracle coordinates")
    p=Fraction(7,10)
    independent=sum((comb(n,k)*p**k*(1-p)**(n-k)
                     for k in range(n//2+1,n+1)),Fraction())
    return Fraction(w,4)*p+(1-Fraction(w,4))*independent


def enumerated_majority(n: int,w: int) -> Fraction:
    if n not in SEATS or w not in MIX:
        raise ValueError("invalid oracle coordinates")
    iid=Fraction()
    for correctness in product((0,1),repeat=n):
        if sum(correctness)*2>n:
            probability=Fraction(1)
            for c in correctness:
                probability*=Fraction(7 if c else 3,10)
            iid+=probability
    return (4-w)*iid/4+Fraction(w*7,40)


def exact_table() -> list:
    rows=[]
    for n,w in product(SEATS,MIX):
        formula=analytic_majority(n,w)
        independent=enumerated_majority(n,w)
        if formula!=independent:
            raise ValueError("oracle disagreement")
        rows.append({"n":n,"w_quarters":w,"majority_probability":str(formula)})
    return rows


def case_row(c: Case) -> dict:
    sealed=[seal_case(c,p) for p in POLICIES]
    body={"case":c.record(),"decisions":[score(c,d) for d in sealed]}
    return {"body":body,"sha256":digest(body)}


def summarize(totals: dict) -> list[dict]:
    rows=[]
    for key,counts in sorted(totals.items()):
        n,w,regime,split,policy=key
        offered=counts["offered"]
        if sum(counts[o] for o in OUTCOMES)!=offered:
            raise ValueError("denominator mismatch")
        correct=counts["correct"]
        answered=correct+counts["wrong"]
        rows.append({"n":n,"w_quarters":w,"witness_regime":regime,"split":split,
                     "policy":policy,"offered":offered,
                     **{o:counts[o] for o in OUTCOMES},
                     "spent_units":counts["spent_units"],
                     "unused_units":counts["unused_units"],
                     "correctness":str(Fraction(correct,offered)),
                     "coverage":str(Fraction(answered,offered)),
                     "units_per_correct":str(Fraction(counts["spent_units"],correct)) if correct else None,
                     "wrong_majority":counts["wrong_majority"],
                     "recovered_wrong_majority":counts["recovered_wrong_majority"],
                     "correct_minority_present":counts["correct_minority_present"],
                     "correct_minority_overwritten":counts["correct_minority_overwritten"],
                     "dissent_vs_this": {"wins":counts["dissent_wins"],
                                         "losses":counts["dissent_losses"],
                                         "ties":counts["dissent_ties"],
                                         "accuracy_delta":str(Fraction(counts["dissent_wins"]-counts["dissent_losses"],offered))}})
    return rows


def accumulate(totals: dict,row: dict) -> None:
    if digest(row["body"])!=row["sha256"]:
        raise ValueError("row digest mismatch")
    c=row["body"]["case"]
    decisions=row["body"]["decisions"]
    if [d["policy"] for d in decisions]!=list(POLICIES):
        raise ValueError("policy coverage mismatch")
    dissent_correct=next(d["outcome"]=="correct" for d in decisions if d["policy"]=="dissent")
    for d in decisions:
        if not 0<=d["spent"]<=d["budget"] or d["budget"]!=c["n"]+2 or d["outcome"] not in OUTCOMES:
            raise ValueError("invalid cost/outcome")
        k=(c["n"],c["w"],c["witness_regime"],c["split"],d["policy"])
        v=totals.setdefault(k,Counter())
        v["offered"]+=1
        other_correct=d["outcome"]=="correct"
        v["dissent_wins" if dissent_correct and not other_correct else
          "dissent_losses" if other_correct and not dissent_correct else "dissent_ties"]+=1
        v[d["outcome"]]+=1
        v["spent_units"]+=d["spent"]
        v["unused_units"]+=d["budget"]-d["spent"]
        for field in ("wrong_majority","recovered_wrong_majority","correct_minority_present","correct_minority_overwritten"):
            v[field]+=int(d[field])


def run(candidate: dict, output: Path) -> dict:
    p=validate_plan(candidate)
    output.mkdir(parents=False,exist_ok=False)
    totals={}
    ids=set()
    hasher=sha256()
    with (output/"trace.jsonl").open("xb") as out:
        for c in cases(p):
            if c.case_id in ids:
                raise ValueError("duplicate case")
            ids.add(c.case_id)
            row=case_row(c)
            accumulate(totals,row)
            line=canonical(row)+b"\n"
            out.write(line)
            hasher.update(line)
    summary={"schema":VERSION,"classification":"SIMULATED","authority":"NONE",
             "plan":p,"plan_sha256":digest(p),"cases":len(ids),
             "decisions":len(ids)*len(POLICIES),"trace_sha256":hasher.hexdigest(),
             "oracle":exact_table(),"strata":summarize(totals)}
    (output/"summary.json").write_bytes(canonical(summary)+b"\n")
    return summary


def verify(candidate: dict, output: Path) -> dict:
    """Reconstruct all rows and score totals; no matching by summary alone."""
    p=validate_plan(candidate)
    totals,ids={},set()
    hasher=sha256()
    with (output/"trace.jsonl").open("rb") as f:
        for c in cases(p):
            if c.case_id in ids:
                raise ValueError("duplicate case")
            ids.add(c.case_id)
            line=f.readline()
            expected=canonical(case_row(c))+b"\n"
            if line!=expected:
                raise ValueError("trace replay mismatch")
            hasher.update(line)
            accumulate(totals,json.loads(line))
        if f.read(1):
            raise ValueError("extra trace bytes")
    expected={"schema":VERSION,"classification":"SIMULATED","authority":"NONE",
              "plan":p,"plan_sha256":digest(p),"cases":len(ids),
              "decisions":len(ids)*len(POLICIES),"trace_sha256":hasher.hexdigest(),
              "oracle":exact_table(),"strata":summarize(totals)}
    if (output/"summary.json").read_bytes()!=canonical(expected)+b"\n":
        raise ValueError("summary replay mismatch")
    return {"status":"REPLAY_MATCH","cases":len(ids),"decisions":expected["decisions"],
            "trace_sha256":expected["trace_sha256"],"authority":"NONE"}


def main() -> None:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=("run","verify","oracle"))
    parser.add_argument("--profile",choices=("canary","full"),default="canary")
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    if args.action=="oracle":
        print(json.dumps(exact_table(),sort_keys=True))
        return
    if args.output is None:
        parser.error("--output is required for run/verify")
    if args.action=="run":
        result=run(plan(args.profile),args.output)
        print(json.dumps({k:result[k] for k in ("classification","authority","cases","decisions","trace_sha256")},sort_keys=True))
    else:
        print(json.dumps(verify(plan(args.profile),args.output),sort_keys=True))


if __name__=="__main__":
    main()

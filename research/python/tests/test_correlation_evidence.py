import unittest
from correlation_evidence import correlate, validate_paths
from pathlib import Path

def row(source, message, clock):
    return "AA\t0\t"+clock+"\t"+source+"\t"+message+"\n"

LOSS = "'12345': connection to SYNTH-Demo lost"
AUTH = "'12345': authorized on SYNTH-Demo through Synthetic access (ping: 1.00 ms, build 1234)"
GAP = "FXGAP symbol=SYNTH previous=2026.12.07 19:00 latest=2026.12.07 21:00 (session gap or missed observation)"
SLOW = "FXSLOW elapsed_ms=2000 count=1"
def journal():
    return row("Network",LOSS,"12:00:00.000")+row("Network",AUTH,"12:00:05.000")
def expert(msg, clock):
    return row("ForexBots (SYNTH,H1)",msg,clock)

class CorrelationTests(unittest.TestCase):
    def test_inside(self):
        r=correlate(expert(GAP,"12:00:02.000"),journal())
        self.assertEqual(r["gap"]["inside"],1)
    def test_after_boundary(self):
        r=correlate(expert(SLOW,"12:00:15.000")+expert(SLOW,"12:00:15.001"),journal())
        self.assertEqual(r["slow"]["after"],1)
        self.assertEqual(r["slow"]["no_candidate"],1)
    def test_closed_interval(self):
        r=correlate(expert(GAP,"12:00:00.000")+expert(GAP,"12:00:05.000"),journal())
        self.assertEqual(r["gap"]["inside"],2)
    def test_no_pair(self):
        r=correlate(expert(GAP,"12:00:02.000"),row("Network",LOSS,"12:00:00.000"))
        self.assertEqual(r["gap"]["no_candidate"],1)
    def test_unknown_boundary(self):
        j=row("Network",LOSS,"12:00:00.000")+row("Network","unknown","12:00:01.000")+row("Network",AUTH,"12:00:05.000")
        self.assertEqual(correlate(expert(GAP,"12:00:02.000"),j)["gap"]["no_candidate"],1)
    def test_clock_regression(self):
        r=correlate(expert(GAP,"12:00:02.000")+expert(SLOW,"11:00:00.000"),journal())
        self.assertEqual(r["gap"]["unavailable"],1)
        self.assertEqual(r["slow"]["unavailable"],1)
    def test_invalid_clock(self):
        self.assertEqual(correlate(expert(GAP,"25:00:00.000"),journal())["gap"]["unavailable"],1)
    def test_truncated(self):
        self.assertEqual(correlate(expert(GAP,"12:00:02.000"),journal().rstrip("\n"))["gap"]["unavailable"],1)
    def test_bad_envelope(self):
        self.assertEqual(correlate(expert(GAP,"12:00:02.000"),journal()+"bad\n")["gap"]["unavailable"],1)
    def test_invalid_events(self):
        r=correlate(expert(GAP.replace("21:00","18:00"),"12:00:02.000")+expert(SLOW.replace("2000","1999"),"12:00:03.000"),journal())
        self.assertEqual(sum(r["gap"].values()),0)
        self.assertEqual(sum(r["slow"].values()),0)
    def test_paths(self):
        for a,b in [("a/20261210.log","b/20261209.log"),("a/20260230.log","b/20260230.log"),("a/20261210.log","a/20261210.log")]:
            with self.assertRaises(ValueError):
                validate_paths(Path(a),Path(b))
        validate_paths(Path("a/20261210.log"),Path("b/20261210.log"))
    def test_privacy(self):
        import json
        r=correlate(expert(GAP,"12:00:02.000"),journal())
        for secret in ("SYNTH","12345","12:00","2026.12"):
            self.assertNotIn(secret,json.dumps(r))
        self.assertEqual(r["release_gate"],"INCONCLUSIVE")
        self.assertEqual(r["artifact_linkage"],"UNVERIFIED")


INIT="FX-EA observation only; orders disabled"
START_MSG="Synthetic MT5 x64 build 1234 started for Synthetic"
SUMMARY="FXTEST SUMMARY checks=16 failures=0"
def startup(clock="12:00:00.000"):
    return row("Terminal",START_MSG,clock)
def load(clock="12:00:00.000", chart="SYNTH,H1"):
    return row("Scripts","script FxCoreTests ("+chart+") loaded successfully",clock)
def summary(clock="12:00:01.000",chart="SYNTH,H1"):
    return row("FxCoreTests ("+chart+")",SUMMARY,clock)

class LifecycleCorrelationTests(unittest.TestCase):
    def test_startup_boundary(self):
        r=correlate(expert(INIT,"12:01:00.000")+expert(GAP,"12:01:00.001"),startup())
        self.assertEqual(r["correlation_schema_version"],6)
        self.assertEqual(r["init_startup"]["unique_candidate"],1)
        self.assertEqual(r["gap_startup"]["no_candidate"],1)
    def test_multiple_startups(self):
        r=correlate(expert(INIT,"12:00:03.000"),startup()+startup("12:00:02.000"))
        self.assertEqual(r["init_startup"]["ambiguous"],1)
    def test_terminal_boundary(self):
        r=correlate(expert(GAP,"12:00:03.000"),startup()+row("Terminal","unknown","12:00:02.000"))
        self.assertEqual(r["gap_startup"]["no_candidate"],1)
    def test_equal_clock(self):
        r=correlate(expert(INIT,"12:00:00.000"),startup())
        self.assertEqual(r["init_startup"]["unavailable"],1)
    def test_equal_boundary(self):
        r=correlate(expert(INIT,"12:00:01.000"),startup()+row("Terminal","stopped with 0","12:00:01.000"))
        self.assertEqual(r["init_startup"]["unavailable"],1)
    def test_script_chart(self):
        r=correlate(summary(),load()+load(chart="OTHER,H1"))
        self.assertEqual(r["summary_script_load"]["unique_candidate"],1)
        self.assertEqual(correlate(summary(chart="OTHER,H1"),load())["summary_script_load"]["no_candidate"],1)
    def test_script_ambiguity(self):
        self.assertEqual(correlate(summary(),load()+load())["summary_script_load"]["ambiguous"],1)
    def test_script_unknown_boundary(self):
        j=load()+row("Scripts","script FxCoreTests (SYNTH,H1) completed","12:00:00.500")
        self.assertEqual(correlate(summary(),j)["summary_script_load"]["no_candidate"],1)
    def test_script_terminal_boundary(self):
        j=load()+row("Terminal","shutdown with 0","12:00:00.500")
        self.assertEqual(correlate(summary(),j)["summary_script_load"]["no_candidate"],1)
    def test_invalid_pair(self):
        r=correlate(summary("25:00:00.000"),load())
        self.assertEqual(r["summary_script_load"]["unavailable"],1)
    def test_invalid_summary(self):
        r=correlate(summary().replace("failures=0","failures=17"),load())
        self.assertEqual(sum(r["summary_script_load"].values()),0)
    def test_privacy_and_legacy(self):
        import json
        r=correlate(expert(GAP,"12:00:02.000")+summary("12:00:03.000"),journal())
        self.assertEqual(r["gap"]["inside"],1)
        self.assertEqual(r["paired_intervals"],1)
        self.assertNotIn("SYNTH",json.dumps(r))
        self.assertEqual(r["release_gate"],"INCONCLUSIVE")


class LifecycleReasonTests(unittest.TestCase):
    def assert_reason(self, e, j, group, reason, outcome):
        r = correlate(e, j)
        self.assertEqual(r["lifecycle_reason_schema_version"], 1)
        self.assertEqual(r["lifecycle_reasons"][group][reason], 1)
        self.assertEqual(r[group][outcome], 1)
        self.assertEqual(sum(r["lifecycle_reasons"][group].values()), 1)

    def test_invalid_pair_precedence(self):
        self.assert_reason(summary(), load("12:00:01.000")+"bad\n",
                           "summary_script_load", "invalid_clock_pair", "unavailable")

    def test_equal_primary_precedence(self):
        j = load("12:00:01.000")+row("Scripts","script FxCoreTests (SYNTH,H1) completed","12:00:01.000")+row("Terminal","unknown","12:00:01.000")
        self.assert_reason(summary(), j, "summary_script_load", "equal_lifecycle_boundary", "unavailable")

    def test_equal_terminal_precedence(self):
        j = load("12:00:01.000")+row("Terminal","unknown","12:00:01.000")
        self.assert_reason(summary(), j, "summary_script_load", "equal_terminal_boundary", "unavailable")

    def test_equal_candidate(self):
        self.assert_reason(summary(), load("12:00:01.000"), "summary_script_load", "equal_candidate_clock", "unavailable")

    def test_multiple(self):
        self.assert_reason(summary(), load()+load(), "summary_script_load", "multiple_candidates", "ambiguous")

    def test_single_inclusive(self):
        self.assert_reason(expert(INIT,"12:01:00.000"), startup(), "init_startup", "single_candidate", "unique_candidate")

    def test_blocked(self):
        j = startup()+row("Terminal","unknown","12:00:00.500")
        self.assert_reason(expert(GAP,"12:00:01.000"), j, "gap_startup", "boundary_blocked", "no_candidate")

    def test_outside(self):
        j = startup()+row("Terminal","unknown","12:01:00.000")
        self.assert_reason(expert(INIT,"12:01:00.001"), j, "init_startup", "outside_window", "no_candidate")

    def test_future_only(self):
        self.assert_reason(summary(), load("12:00:02.000"), "summary_script_load", "no_matching_start", "no_candidate")

    def test_wrong_chart(self):
        self.assert_reason(summary(), load(chart="OTHER,H1"), "summary_script_load", "no_matching_start", "no_candidate")

    def test_conservation_privacy(self):
        import json
        r = correlate(expert(INIT,"12:00:00.000")+expert(GAP,"12:00:01.000")+summary("12:00:02.000"), startup()+load("12:00:01.000"))
        mapping = {"unavailable": ("invalid_clock_pair","equal_lifecycle_boundary","equal_terminal_boundary","equal_candidate_clock"),
                   "ambiguous": ("multiple_candidates",), "unique_candidate": ("single_candidate",),
                   "no_candidate": ("boundary_blocked","outside_window","no_matching_start")}
        for group, reasons in r["lifecycle_reasons"].items():
            self.assertEqual(len(reasons),9)
            for outcome, keys in mapping.items():
                self.assertEqual(r[group][outcome],sum(reasons[k] for k in keys))
        for secret in ("SYNTH","12:00","2026.12"):
            self.assertNotIn(secret,json.dumps(r))
        self.assertEqual(r["artifact_linkage"],"UNVERIFIED")
        self.assertEqual(r["release_gate"],"INCONCLUSIVE")


class BoundaryProvenanceTests(unittest.TestCase):
    def check(self, e, j, group, label, tie, reason):
        r = correlate(e,j)
        self.assertEqual(r["lifecycle_boundary_schema_version"],1)
        self.assertEqual(r["lifecycle_reasons"][group][reason],1)
        p = r["lifecycle_boundary_provenance"][group]
        self.assertEqual(sum(p.values()),int(label is not None))
        if label is not None:
            self.assertEqual(p[label],1)
        self.assertEqual(r["lifecycle_timestamp_ties"][group][tie],1)
        self.assertEqual(sum(r["lifecycle_timestamp_ties"][group].values()),1)

    def test_terminal_stop(self):
        self.check(expert(INIT,"12:00:02.000"),startup()+row("Terminal","stopped with 0","12:00:01.000"),"init_startup","terminal_stop","none","boundary_blocked")

    def test_terminal_shutdown(self):
        self.check(expert(GAP,"12:00:02.000"),startup()+row("Terminal","shutdown with 0","12:00:01.000"),"gap_startup","terminal_shutdown","none","boundary_blocked")

    def test_terminal_other(self):
        self.check(expert(INIT,"12:00:02.000"),startup()+row("Terminal","private synthetic message","12:00:01.000"),"init_startup","terminal_other","none","boundary_blocked")

    def test_script_removed_tie(self):
        self.check(summary(),load()+row("Scripts","script FxCoreTests (SYNTH,H1) removed","12:00:01.000"),"summary_script_load","script_removed","primary_only","equal_lifecycle_boundary")

    def test_script_other_tie(self):
        self.check(summary(),load()+row("Scripts","script FxCoreTests (SYNTH,H1) completed","12:00:01.000"),"summary_script_load","script_other","primary_only","equal_lifecycle_boundary")

    def test_terminal_start_tie(self):
        self.check(summary(),load()+startup("12:00:01.000"),"summary_script_load","terminal_start","terminal_only","equal_terminal_boundary")

    def test_latest_boundary(self):
        j=load()+row("Scripts","script FxCoreTests (SYNTH,H1) removed","12:00:00.200")+row("Terminal","shutdown with 0","12:00:00.500")
        self.check(summary(),j,"summary_script_load","terminal_shutdown","none","boundary_blocked")

    def test_mixed_types(self):
        j=load()+row("Scripts","script FxCoreTests (SYNTH,H1) removed","12:00:00.500")+row("Terminal","unknown","12:00:00.500")
        self.check(summary(),j,"summary_script_load","mixed_types","none","boundary_blocked")

    def test_duplicate_same_type(self):
        b=row("Terminal","stopped with 0","12:00:01.000")
        self.check(expert(INIT,"12:00:02.000"),startup()+b+b,"init_startup","terminal_stop","none","boundary_blocked")

    def test_multiple_tie_precedence(self):
        j=load("12:00:01.000")+row("Scripts","script FxCoreTests (SYNTH,H1) removed","12:00:01.000")+startup("12:00:01.000")
        self.check(summary(),j,"summary_script_load","script_removed","multiple_kinds","equal_lifecycle_boundary")

    def test_candidate_only(self):
        self.check(summary(),load("12:00:01.000"),"summary_script_load",None,"candidate_only","equal_candidate_clock")

    def test_invalid_pair(self):
        self.check(summary(),load("12:00:01.000")+"bad\n","summary_script_load",None,"invalid_pair","invalid_clock_pair")

    def test_other_chart_isolated(self):
        j=load()+row("Scripts","script FxCoreTests (OTHER,H1) removed","12:00:01.000")
        self.check(summary(),j,"summary_script_load",None,"none","single_candidate")

    def test_conservation_privacy(self):
        import json
        r=correlate(expert(INIT,"12:00:00.000")+expert(GAP,"12:00:02.000")+summary("12:00:03.000"),startup()+row("Terminal","PRIVATE_SYNTH","12:00:01.000")+load("12:00:02.000"))
        for group, reasons in r["lifecycle_reasons"].items():
            self.assertEqual(sum(r["lifecycle_boundary_provenance"][group].values()),sum(reasons[k] for k in ("boundary_blocked","equal_lifecycle_boundary","equal_terminal_boundary")))
            self.assertEqual(sum(r["lifecycle_timestamp_ties"][group].values()),sum(reasons.values()))
        for secret in ("SYNTH","12:00","2026.12","PRIVATE"):
            self.assertNotIn(secret,json.dumps(r))
        self.assertEqual(r["artifact_linkage"],"UNVERIFIED")
        self.assertEqual(r["release_gate"],"INCONCLUSIVE")


class UnknownBoundaryHintTests(unittest.TestCase):
    def check_hint(self, e, j, group, source, hint):
        r = correlate(e,j)
        self.assertEqual(r["correlation_schema_version"],5)
        self.assertEqual(r["lifecycle_unknown_hint_schema_version"],1)
        h = r["lifecycle_unknown_boundary_hints"][group][source]
        self.assertEqual(sum(h.values()),1)
        self.assertEqual(h[hint],1)
        self.assertEqual(r["lifecycle_boundary_provenance"][group][source],1)
        return r

    def terminal(self, message):
        return startup()+row("Terminal",message,"12:00:00.500")

    def script(self, suffix, chart="SYNTH,H1"):
        return load(chart=chart)+row("Scripts","script FxCoreTests ("+chart+") "+suffix,"12:00:01.000")

    def test_terminal_priority(self):
        self.check_hint(expert(INIT,"12:00:01.000"),self.terminal("UPDATE FAILED"),"init_startup","terminal_other","error")

    def test_terminal_categories(self):
        for msg,hint in (("restart pending","lifecycle"),("build available","update"),("profile selected","configuration"),("memory available","environment"),("unclassified","other")):
            with self.subTest(hint=hint):
                self.check_hint(expert(GAP,"12:00:01.000"),self.terminal(msg),"gap_startup","terminal_other",hint)

    def test_ascii_word_boundary(self):
        self.check_hint(expert(INIT,"12:00:01.000"),self.terminal("errorless profile2"),"init_startup","terminal_other","other")

    def test_script_categories(self):
        for msg,hint in (("error completed","error"),("unloaded by synthetic","removal"),("completed","completion"),("executed","execution"),("loading pending","load"),("unknown","other")):
            with self.subTest(hint=hint):
                self.check_hint(summary(),self.script(msg),"summary_script_load","script_other",hint)

    def test_chart_suffix_isolation(self):
        self.check_hint(summary(chart="error,H1"),self.script("completed",chart="error,H1"),"summary_script_load","script_other","completion")

    def test_other_chart_isolation(self):
        j=load()+row("Scripts","script FxCoreTests (OTHER,H1) error","12:00:01.000")
        r=correlate(summary(),j)
        self.assertEqual(sum(r["lifecycle_unknown_boundary_hints"]["summary_script_load"]["script_other"].values()),0)

    def test_latest_selected(self):
        j=startup()+row("Terminal","error","12:00:00.100")+row("Terminal","profile selected","12:00:00.500")
        self.check_hint(expert(INIT,"12:00:01.000"),j,"init_startup","terminal_other","configuration")

    def test_mixed_hints(self):
        j=self.terminal("memory")+row("Terminal","profile","12:00:00.500")
        self.check_hint(expert(INIT,"12:00:01.000"),j,"init_startup","terminal_other","mixed_hints")

    def test_duplicate_hint(self):
        j=self.terminal("memory")+row("Terminal","disk","12:00:00.500")
        self.check_hint(expert(INIT,"12:00:01.000"),j,"init_startup","terminal_other","environment")

    def test_mixed_types_excluded(self):
        j=self.terminal("memory")+row("Terminal","stopped with 0","12:00:00.500")
        r=correlate(expert(INIT,"12:00:01.000"),j)
        self.assertEqual(r["lifecycle_boundary_provenance"]["init_startup"]["mixed_types"],1)
        self.assertEqual(sum(r["lifecycle_unknown_boundary_hints"]["init_startup"]["terminal_other"].values()),0)

    def test_precedence_and_privacy(self):
        import json
        j=self.script("completed PRIVATE_SYNTH")+row("Terminal","error PRIVATE_SYNTH","12:00:01.000")
        r=self.check_hint(summary(),j,"summary_script_load","script_other","completion")
        self.assertEqual(sum(r["lifecycle_unknown_boundary_hints"]["summary_script_load"]["terminal_other"].values()),0)
        self.assertNotIn("PRIVATE_SYNTH",json.dumps(r))
        self.assertEqual(r["lifecycle_timestamp_ties"]["summary_script_load"]["multiple_kinds"],1)

    def test_invalid_pair_conservation(self):
        r=correlate(summary(),self.script("completed")+"bad\n")
        for group, sources in r["lifecycle_unknown_boundary_hints"].items():
            for source, hints in sources.items():
                self.assertEqual(sum(hints.values()),r["lifecycle_boundary_provenance"][group][source])
                self.assertEqual(sum(hints.values()),0)

    def test_recognized_excluded(self):
        r=correlate(summary(),self.script("removed"))
        self.assertEqual(r["lifecycle_boundary_provenance"]["summary_script_load"]["script_removed"],1)
        self.assertEqual(sum(r["lifecycle_unknown_boundary_hints"]["summary_script_load"]["script_other"].values()),0)


class PrivateBoundaryReviewTests(unittest.TestCase):
    def test_same_clock_dedup(self):
        from correlation_evidence import private_review
        j=startup()+row("Terminal","memory PRIVATE_SYNTH","12:00:00.500")+row("Terminal","profile","12:00:00.500")
        e=expert(INIT,"12:00:01.000")+expert(GAP,"12:00:02.000")
        r=private_review(e.encode(),j.encode())
        self.assertEqual(r["correlation"],correlate(e,j))
        self.assertEqual(r["selected_record_count"],2)
        self.assertEqual(r["selected_records"],[
            {"journal_record":2,"type":"terminal_other","hint":"environment","attributions":2},
            {"journal_record":3,"type":"terminal_other","hint":"configuration","attributions":2}])

    def test_chart_and_precedence(self):
        from correlation_evidence import private_review
        j=load()+row("Scripts","script FxCoreTests (OTHER,H1) removed later","12:00:01.000")+row("Scripts","script FxCoreTests (SYNTH,H1) removed later","12:00:01.000")+row("Terminal","error","12:00:01.000")
        r=private_review(summary().encode(),j.encode())
        self.assertEqual(r["selected_records"],[
            {"journal_record":3,"type":"script_other","hint":"removal","attributions":1}])

    def test_duplicate_physical_records(self):
        from correlation_evidence import private_review
        b=row("Terminal","memory","12:00:00.500")
        r=private_review(expert(INIT,"12:00:01.000").encode(),(startup()+b+b).encode())
        self.assertEqual([x["journal_record"] for x in r["selected_records"]],[2,3])
        self.assertEqual([x["attributions"] for x in r["selected_records"]],[1,1])

    def test_invalid_pair(self):
        from correlation_evidence import private_review
        r=private_review(summary().encode(),(load()+"bad\n").encode())
        self.assertEqual(r["selected_record_count"],0)
        self.assertEqual(r["selected_records"],[])

    def test_cap(self):
        from correlation_evidence import private_review
        j=startup()+row("Terminal","memory","12:00:00.500")*201
        r=private_review(expert(INIT,"12:00:01.000").encode(),j.encode())
        self.assertEqual(r["selected_record_count"],201)
        self.assertEqual(len(r["selected_records"]),200)
        self.assertTrue(r["selected_records_truncated"])

    def test_exact_byte_digest(self):
        import hashlib
        from correlation_evidence import private_review
        e=expert(INIT,"12:00:01.000").encode("utf-16")
        j=(startup()+row("Terminal","memory","12:00:00.500")).encode("utf-16")
        r=private_review(e,j)
        self.assertEqual(r["snapshot_sha256"],{"experts":hashlib.sha256(e).hexdigest(),"journal":hashlib.sha256(j).hexdigest()})
        self.assertEqual(r["selected_records"][0]["journal_record"],2)

    def test_no_raw_or_default_review(self):
        import json
        from correlation_evidence import private_review
        e=expert(INIT,"12:00:01.000")
        j=startup()+row("Terminal","memory PRIVATE_SYNTH","12:00:00.500")
        r=private_review(e.encode(),j.encode())
        self.assertNotIn("PRIVATE_SYNTH",json.dumps(r))
        self.assertNotIn("12:00",json.dumps(r))
        self.assertNotIn("snapshot_sha256",correlate(e,j))
        self.assertNotIn("selected_records",correlate(e,j))

    def test_recognized_and_mixed_excluded(self):
        from correlation_evidence import private_review
        j=startup()+row("Terminal","memory","12:00:00.500")+row("Terminal","stopped with 0","12:00:00.500")
        r=private_review(expert(INIT,"12:00:01.000").encode(),j.encode())
        self.assertEqual(r["selected_record_count"],0)

    def test_latest_and_outside_window(self):
        from correlation_evidence import private_review
        j=startup()+row("Terminal","error","12:00:00.100")+row("Terminal","profile","12:00:00.500")
        e=expert(INIT,"12:00:01.000")+expert(INIT,"12:01:00.001")
        r=private_review(e.encode(),j.encode())
        self.assertEqual(r["selected_records"],[
            {"journal_record":3,"type":"terminal_other","hint":"configuration","attributions":1}])


class VerifiedShapeGrammarTests(unittest.TestCase):
    """Synthetic shapes only: no private Journal messages or machine identifiers."""
    ENV = "Windows 11 build 24567, 8 x Synthetic CPU, AVX2, 8 / 16 Gb memory, 30 / 200 Gb disk, GMT+7"
    DATA = r"C:\Synthetic\MetaQuotes\Terminal\AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
    REMOVE = "script FxCoreTests (SYNTH,H1) removed (result code 0)"

    def test_environment_recognized_and_guard(self):
        r=correlate(expert(INIT,"12:00:02.000"),startup()+row("Terminal",self.ENV,"12:00:01.000"))
        self.assertEqual(r["correlation_schema_version"],6)
        self.assertEqual(r["lifecycle_boundary_provenance"]["init_startup"]["terminal_environment"],1)
        self.assertEqual(r["lifecycle_reasons"]["init_startup"]["boundary_blocked"],1)
        self.assertEqual(r["init_startup"]["no_candidate"],1)

    def test_path_recognized_and_guard(self):
        r=correlate(expert(GAP,"12:00:02.000"),startup()+row("Terminal",self.DATA,"12:00:01.000"))
        self.assertEqual(r["lifecycle_boundary_provenance"]["gap_startup"]["terminal_data_path"],1)
        self.assertEqual(r["lifecycle_reasons"]["gap_startup"]["boundary_blocked"],1)

    def test_environment_nearmiss_remains_unknown(self):
        for msg in ("Windows 11 build 24567 updated",self.ENV+" changed","Windows 11 build x, GMT+7"):
            with self.subTest(msg=msg):
                r=correlate(expert(INIT,"12:00:02.000"),startup()+row("Terminal",msg,"12:00:01.000"))
                self.assertEqual(r["lifecycle_boundary_provenance"]["init_startup"]["terminal_other"],1)

    def test_path_nearmiss_remains_unknown(self):
        for msg in (r"C:\Synthetic\MetaQuotes\Terminal\SHORT",self.DATA+"\\extra",r"D:\Other\Folder"):
            with self.subTest(msg=msg):
                r=correlate(expert(INIT,"12:00:02.000"),startup()+row("Terminal",msg,"12:00:01.000"))
                self.assertEqual(r["lifecycle_boundary_provenance"]["init_startup"]["terminal_other"],1)

    def test_script_result_zero_and_negative(self):
        for suffix in ("removed (result code 0)","removed (result code -5)","removed"):
            with self.subTest(suffix=suffix):
                j=load()+row("Scripts","script FxCoreTests (SYNTH,H1) "+suffix,"12:00:01.000")
                r=correlate(summary(),j)
                self.assertEqual(r["lifecycle_boundary_provenance"]["summary_script_load"]["script_removed"],1)
                self.assertEqual(r["lifecycle_reasons"]["summary_script_load"]["equal_lifecycle_boundary"],1)
                self.assertEqual(r["summary_script_load"]["unavailable"],1)

    def test_script_invalid_suffix_stays_unknown(self):
        for suffix in ("removed (result code 2147483648)","removed (result code -2147483649)",
                       "removed (result code 0) trailing","loaded successfully (result code 0)"):
            with self.subTest(suffix=suffix):
                j=load()+row("Scripts","script FxCoreTests (SYNTH,H1) "+suffix,"12:00:01.000")
                r=correlate(summary(),j)
                self.assertEqual(r["lifecycle_boundary_provenance"]["summary_script_load"]["script_other"],1)

    def test_private_recognized_excluded(self):
        from correlation_evidence import private_review
        j=startup()+row("Terminal",self.ENV,"12:00:00.500")+row("Terminal",self.DATA,"12:00:00.700")
        r=private_review(expert(INIT,"12:00:01.000").encode(),j.encode())
        self.assertEqual(r["selected_record_count"],0)
        self.assertEqual(r["correlation"]["init_startup"]["no_candidate"],1)

    def test_private_script_recognized_excluded(self):
        from correlation_evidence import private_review
        j=load()+row("Scripts",self.REMOVE,"12:00:01.000")
        r=private_review(summary().encode(),j.encode())
        self.assertEqual(r["selected_record_count"],0)
        self.assertEqual(r["correlation"]["summary_script_load"]["unavailable"],1)

    def test_mixed_recognized_same_clock(self):
        j=startup()+row("Terminal",self.ENV,"12:00:00.500")+row("Terminal",self.DATA,"12:00:00.500")
        r=correlate(expert(INIT,"12:00:01.000"),j)
        self.assertEqual(r["lifecycle_boundary_provenance"]["init_startup"]["mixed_types"],1)

    def test_recognized_classification_no_private_output(self):
        import json
        r=correlate(expert(INIT,"12:00:01.000"),startup()+row("Terminal",self.DATA,"12:00:00.500"))
        self.assertNotIn(self.DATA,json.dumps(r))
        self.assertEqual(r["release_gate"],"INCONCLUSIVE")

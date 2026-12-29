"""Synthetic MT5 broker-spread observation; not a historical cost model (#16)."""
import unittest
from types import SimpleNamespace as NS
from decimal import Decimal as D
from broker_spread_probe import analyze_snapshot, inspect_terminal, CostInputError


class BrokerSpreadTests(unittest.TestCase):
    def info(self):
        return NS(point=0.00001, digits=5, spread=12, account=123456,
                  broker="PRIVATE_BROKER", server="PRIVATE_SERVER")

    def tick(self):
        return NS(bid=1.1, ask=1.10012, time=2000, time_msc=2000000,
                  login=123456)

    def test_valid_snapshot_decimals_and_redaction(self):
        result=analyze_snapshot(self.info(),self.tick(),now_epoch=2040,
                                pip_size=D("0.0001"))
        self.assertEqual(result["quote_status"],"FRESH_SNAPSHOT_ONLY")
        self.assertEqual(result["spread_pips"],"1.2")
        self.assertEqual(result["spread_price"],"0.00012")
        self.assertEqual(result["metadata_spread_pips"],"1.2")
        self.assertEqual(result["historical_cost"],"UNVERIFIED")
        self.assertEqual(result["cost_authority"],"UNVERIFIED")
        self.assertFalse(result["order_authorized"])
        self.assertEqual(result["release_gate"],"INCONCLUSIVE")
        for secret in ("PRIVATE","123456","1.10012","2000"):
            self.assertNotIn(secret,str(result))

    def test_stale_tick_not_actionable(self):
        result=analyze_snapshot(self.info(),self.tick(),now_epoch=2401,
                                pip_size=D("0.0001"))
        self.assertEqual(result["quote_status"],"STALE")
        self.assertIsNone(result["spread_pips"])
        self.assertIsNone(result["spread_price"])

    def test_invalid_quote_and_units(self):
        cases=(
            (NS(**{**vars(self.tick()),"ask":1.099}),self.info(),D("0.0001")),
            (NS(**{**vars(self.tick()),"bid":0}),self.info(),D("0.0001")),
            (NS(**{**vars(self.tick()),"ask":float("nan")}),self.info(),D("0.0001")),
            (self.tick(),NS(point=0,digits=5,spread=12),D("0.0001")),
            (self.tick(),self.info(),D("0")),
            (self.tick(),self.info(),0.0001),
            (self.tick(),NS(point=0.00001,digits=5,spread=-1),D("0.0001")),
        )
        for tick,info,pip in cases:
            with self.subTest(tick=tick,info=info,pip=pip):
                with self.assertRaises(CostInputError):
                    analyze_snapshot(info,tick,now_epoch=2040,pip_size=pip)

    def test_future_tick_rejected(self):
        with self.assertRaises(CostInputError):
            analyze_snapshot(self.info(),self.tick(),now_epoch=1999,
                             pip_size=D("0.0001"))

    def test_read_only_client_calls_only(self):
        class FakeMT5:
            def __init__(self):
                self.calls=[]
            def initialize(self):
                self.calls.append("initialize")
                return True
            def symbol_info(self,symbol):
                self.calls.append("symbol_info")
                return BrokerSpreadTests().info()
            def symbol_info_tick(self,symbol):
                self.calls.append("symbol_info_tick")
                return BrokerSpreadTests().tick()
            def shutdown(self):
                self.calls.append("shutdown")
        client=FakeMT5()
        result=inspect_terminal(client,symbol="EURUSD",now_epoch=2040,
                                pip_size=D("0.0001"))
        self.assertEqual(client.calls,["initialize","symbol_info",
                                       "symbol_info_tick","shutdown"])
        self.assertEqual(result["spread_pips"],"1.2")

    def test_disconnected_client_fails_closed(self):
        class Down:
            def __init__(self):
                self.calls=[]
            def initialize(self):
                self.calls.append("initialize")
                return False
            def shutdown(self):
                self.calls.append("shutdown")
        client=Down()
        with self.assertRaises(CostInputError):
            inspect_terminal(client,symbol="EURUSD",now_epoch=2040,
                             pip_size=D("0.0001"))
        self.assertEqual(client.calls,["initialize"])

    def test_symbol_validation(self):
        class Empty:
            pass
        with self.assertRaises(CostInputError):
            inspect_terminal(Empty(),symbol="",now_epoch=2040,
                             pip_size=D("0.0001"))

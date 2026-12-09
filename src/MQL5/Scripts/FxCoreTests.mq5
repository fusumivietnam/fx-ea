#property strict
#include <Core/BarSync.mqh>
#include <Core/PerformanceMonitor.mqh>
#include <Core/TradeIntent.mqh>
#include <Core/StateManager.mqh>
#include <Risk/RiskGate.mqh>
int failures=0;
int checks=0;
void Check(const bool ok,const string name)
{
   checks++;
   if(!ok) { failures++; Print("FXTEST FAIL ",name); }
   else Print("FXTEST PASS ",name);
}
int OnStart()
{
   datetime bars[2]={7200,7200};
   bool valid[2]={true,true};
   Check(FxAlignedBar(bars,valid)==7200,"aligned");
   bars[1]=3600;
   Check(FxAlignedBar(bars,valid)==0,"delayed");
   bars[1]=7200; valid[1]=false;
   Check(FxAlignedBar(bars,valid)==0,"invalid");
   FxTradeIntent x;
   x.symbol="SYNTH"; x.strategy_id="TEST"; x.bar_time=7200;
   x.side=FX_BUY; x.entry=1.2; x.stop=1.1; x.target=1.3;
   Check(FxIntentValid(x),"buy geometry");
   x.stop=1.25;
   Check(!FxIntentValid(x),"invalid stop");
   x.side=FX_SELL; x.stop=1.3; x.target=1.1;
   Check(FxIntentValid(x),"sell geometry");
   x.strategy_id="";
   Check(!FxIntentValid(x),"missing identifier");
   Check(!FxMaySubmitOrders(),"execution disabled");
   Check(!FxStateKeyValid(""),"empty state key");
   Check(!FxStateKeyValid("contains space"),"invalid state key");
   FxPerfWindow perf;
   FxPerfReset(perf);
   Check(perf.entries==0 && perf.total_us==0,"perf reset");
   FxPerfRecord(perf,true,1999999,100,200,300,400);
   FxPerfRecord(perf,false,2000000,100,0,0,0);
   Check(perf.entries==2 && perf.completed==1 && perf.early_exit==1,"perf outcomes");
   Check(perf.overruns==1 && perf.max_us==2000000,"perf threshold");
   Check(perf.total_us==3999999 && perf.market_us==200 && perf.checkpoint_us==200 && perf.sync_us==300 && perf.logging_us==400,"perf phase totals");
   for(int i=2;i<60;i++) FxPerfRecord(perf,true,0,0,0,0,0);
   Check(FxPerfReady(perf),"perf window ready");
   FxPerfReset(perf);
   Check(!FxPerfReady(perf) && perf.entries==0 && perf.max_us==0 && perf.market_us==0,"perf window reset");
   PrintFormat("FXTEST SUMMARY checks=%d failures=%d",checks,failures);
   return failures==0 ? 0 : 1;
}

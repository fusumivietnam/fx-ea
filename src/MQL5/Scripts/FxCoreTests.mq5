#property strict
#include <Core/BarSync.mqh>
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
   PrintFormat("FXTEST SUMMARY checks=%d failures=%d",checks,failures);
   return failures==0 ? 0 : 1;
}

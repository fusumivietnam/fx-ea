#property strict
#property version "0.10"
#property description "FX-EA V0.1 observation-only prototype"
#include <Core/MarketData.mqh>
#include <Risk/RiskGate.mqh>
input string InpSymbols="";
input ENUM_TIMEFRAMES InpTimeframe=PERIOD_H1;
string g_symbols[];
datetime g_seen[];
int OnInit()
{
   if(!FxEnvironmentAllowed()) return INIT_FAILED;
   string raw=InpSymbols;
   if(StringLen(raw)==0) raw=_Symbol;
   int n=StringSplit(raw,',',g_symbols);
   if(n<1 || n>32) return INIT_PARAMETERS_INCORRECT;
   if(ArrayResize(g_seen,n)!=n) return INIT_FAILED;
   ArrayInitialize(g_seen,0);
   for(int i=0;i<n;i++)
   {
      StringTrimLeft(g_symbols[i]); StringTrimRight(g_symbols[i]);
      if(StringLen(g_symbols[i])==0 || !SymbolSelect(g_symbols[i],true)) return INIT_FAILED;
      for(int j=0;j<i;j++) if(g_symbols[j]==g_symbols[i]) return INIT_PARAMETERS_INCORRECT;
   }
   if(!EventSetTimer(2)) return INIT_FAILED;
   Print("FX-EA observation only; orders disabled");
   return INIT_SUCCEEDED;
}
void OnDeinit(const int reason){ EventKillTimer(); }
void OnTimer()
{
   if(!FxEnvironmentAllowed()) return;
   for(int i=0;i<ArraySize(g_symbols);i++)
   {
      FxSnapshot snapshot;
      if(!FxReadClosedBar(g_symbols[i],InpTimeframe,snapshot)) continue;
      if(snapshot.bar_time<=g_seen[i]) continue;
      g_seen[i]=snapshot.bar_time;
      PrintFormat("FXOBS symbol=%s bar=%s spread_points=%.2f",
         snapshot.symbol,TimeToString(snapshot.bar_time,TIME_DATE|TIME_MINUTES),snapshot.spread_points);
   }
}

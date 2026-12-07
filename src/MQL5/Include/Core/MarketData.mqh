#ifndef FX_MARKET_DATA_MQH
#define FX_MARKET_DATA_MQH
struct FxSnapshot
{
   string symbol;
   datetime bar_time;
   double close_price;
   double spread_points;
};
bool FxReadClosedBar(const string symbol,const ENUM_TIMEFRAMES tf,FxSnapshot &out)
{
   if(!MQLInfoInteger(MQL_TESTER) && !TerminalInfoInteger(TERMINAL_CONNECTED)) return false;
   MqlRates rates[1];
   MqlTick tick;
   if(CopyRates(symbol,tf,1,1,rates)!=1) return false;
   if(!SymbolIsSynchronized(symbol) || !SeriesInfoInteger(symbol,tf,SERIES_SYNCHRONIZED)) return false;
   if(!SymbolInfoTick(symbol,tick)) return false;
   double point=0;
   if(!SymbolInfoDouble(symbol,SYMBOL_POINT,point)) return false;
   if(!MathIsValidNumber(point) || !MathIsValidNumber(tick.bid) ||
      !MathIsValidNumber(tick.ask) || !MathIsValidNumber(rates[0].close)) return false;
   if(point<=0 || tick.bid<=0 || tick.ask<tick.bid || rates[0].time<=0 ||
      rates[0].close<=0 || tick.time<=0) return false;
   // Live estimated server clock advances without new quotes; tester uses simulated time.
   datetime now=MQLInfoInteger(MQL_TESTER) ? TimeCurrent() : TimeTradeServer();
   if(now<=0) return false;
   if(now<tick.time || now-tick.time>120) return false;
   out.symbol=symbol;
   out.bar_time=rates[0].time;
   out.close_price=rates[0].close;
   out.spread_points=(tick.ask-tick.bid)/point;
   return true;
}
#endif

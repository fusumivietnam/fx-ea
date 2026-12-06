#ifndef FX_POSITION_SIZING_MQH
#define FX_POSITION_SIZING_MQH
#include <Core/TradeIntent.mqh>
// Estimate account-currency loss with broker contract metadata.
// No permission to trade is granted by this calculation.
bool FxSizeForBudget(const FxTradeIntent &x,const double budget,double &volume)
{
   volume=0;
   if(!FxIntentValid(x) || !MathIsValidNumber(budget) || budget<=0) return false;
   double minv=SymbolInfoDouble(x.symbol,SYMBOL_VOLUME_MIN);
   double maxv=SymbolInfoDouble(x.symbol,SYMBOL_VOLUME_MAX);
   double step=SymbolInfoDouble(x.symbol,SYMBOL_VOLUME_STEP);
   if(minv<=0 || maxv<minv || step<=0) return false;
   ENUM_ORDER_TYPE type=x.side==FX_BUY ? ORDER_TYPE_BUY : ORDER_TYPE_SELL;
   double profit=0;
   if(!OrderCalcProfit(type,x.symbol,minv,x.entry,x.stop,profit) ||
      !MathIsValidNumber(profit) || profit>=0) return false;
   double raw=MathMin(maxv,budget*minv/(-profit));
   if(raw<minv) return false;
   double candidate=NormalizeDouble(minv+MathFloor((raw-minv)/step)*step,8);
   if(candidate<minv || candidate>maxv || candidate>raw) return false;
   if(!OrderCalcProfit(type,x.symbol,candidate,x.entry,x.stop,profit) ||
      !MathIsValidNumber(profit) || profit>=0 || -profit>budget) return false;
   volume=candidate;
   return true;
}
#endif

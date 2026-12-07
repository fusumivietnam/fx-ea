#ifndef FX_STATE_MANAGER_MQH
#define FX_STATE_MANAGER_MQH
// Terminal-local observation checkpoint, never a trade ledger.
// Tester state is deliberately isolated and not persisted.
string FxStateKey(const string scope,const string symbol,const ENUM_TIMEFRAMES tf)
{
   // Length-prefixed components avoid delimiter collisions. Reject overlong keys.
   string server=AccountInfoString(ACCOUNT_SERVER);
   long login=AccountInfoInteger(ACCOUNT_LOGIN);
   if(login<=0 || StringLen(server)==0 || StringLen(scope)==0) return "";
   return "FX2."+IntegerToString(login)+"."+IntegerToString(StringLen(server))+":"+server+
          IntegerToString(StringLen(scope))+":"+scope+
          IntegerToString(StringLen(symbol))+":"+symbol+"."+IntegerToString((int)tf);
}
bool FxStateKeyValid(const string key)
{
   if(StringLen(key)<1 || StringLen(key)>63) return false;
   for(int i=0;i<StringLen(key);i++)
   {
      ushort c=StringGetCharacter(key,i);
      if(c<33 || c>126) return false;
   }
   return true;
}
bool FxLoadCheckpoint(const string key,datetime &value)
{
   value=0;
   if(MQLInfoInteger(MQL_TESTER)) return true;
   if(!FxStateKeyValid(key)) return false;
   if(!GlobalVariableCheck(key)) return true;
   double raw=0;
   if(!GlobalVariableGet(key,raw)) return false;
   if(!MathIsValidNumber(raw) || raw<0 || raw>32535215999.0 || MathFloor(raw)!=raw)
      return false;
   value=(datetime)raw;
   return true;
}
bool FxSaveCheckpoint(const string key,const datetime value)
{
   if(MQLInfoInteger(MQL_TESTER)) return true;
   if(!FxStateKeyValid(key) || value<=0) return false;
   // Single writer per scope; concurrent writers are unsupported.
   if(GlobalVariableSet(key,(double)value)==0) return false;
   GlobalVariablesFlush();
   return true;
}
#endif

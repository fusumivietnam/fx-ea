#ifndef FX_INSTANCE_LOCK_MQH
#define FX_INSTANCE_LOCK_MQH
// Exclusive terminal-local file handle, released on deinitialization.
int FxAcquireObservationLock()
{
   if(MQLInfoInteger(MQL_TESTER)) return INVALID_HANDLE;
   return FileOpen("FXEA_observation_v1.lock",FILE_READ|FILE_WRITE|FILE_BIN);
}
void FxReleaseObservationLock(int &handle)
{
   if(handle!=INVALID_HANDLE) FileClose(handle);
   handle=INVALID_HANDLE;
}
#endif

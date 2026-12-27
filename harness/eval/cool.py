"""Less heat from the processor while the graphics card works.   import cool; cool.on()   before torch touches the card; no administrator rights, only this one program is changed.
1. waiting for the card asleep instead of spinning (CUDA blocking sync)   2. Windows runs this program at its economical processor speed (EcoQoS)"""
import ctypes as C
def eco(on=True):
    class S(C.Structure): _fields_ = [("Version", C.c_ulong), ("ControlMask", C.c_ulong), ("StateMask", C.c_ulong)]
    k = C.WinDLL("kernel32", use_last_error=True); k.GetCurrentProcess.restype = C.c_void_p; k.SetProcessInformation.argtypes = [C.c_void_p, C.c_int, C.c_void_p, C.c_ulong]; s = S(1, 1, 1 if on else 0); return bool(k.SetProcessInformation(k.GetCurrentProcess(), 4, C.byref(s), C.sizeof(s)))   # 4 = ProcessPowerThrottling, 1 = execution speed
def sleepy(): n = C.WinDLL("nvcuda.dll"); d = C.c_int(); return n.cuInit(0) == 0 and n.cuDeviceGet(C.byref(d), 0) == 0 and n.cuDevicePrimaryCtxSetFlags_v2(d, 4) == 0   # 4 = CU_CTX_SCHED_BLOCKING_SYNC
def on(): return dict(sleepy=sleepy(), eco=eco())
class Pace:
    """Short breaths between two calls of the network instead of long freezes: wait until the card is below `hot`, asking every 0.05 s (NVML, part of the driver).  The guard at 87 C stays on as the safety net."""
    def __init__(s, hot=85): s.n = C.WinDLL("nvml.dll"); s.d = C.c_void_p(); s.hot = hot; s.wait = 0.; s.k = 0; assert s.n.nvmlInit_v2() == 0 and s.n.nvmlDeviceGetHandleByIndex_v2(0, C.byref(s.d)) == 0
    def temp(s): t = C.c_uint(); assert s.n.nvmlDeviceGetTemperature(s.d, 0, C.byref(t)) == 0; return t.value
    def __call__(s):
        import time
        t = time.perf_counter()
        while s.temp() >= s.hot and time.perf_counter() - t < 60: time.sleep(.05)
        d = time.perf_counter() - t; s.wait += d; s.k += d > .04

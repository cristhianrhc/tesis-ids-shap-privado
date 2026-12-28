"""Simulación por software de las restricciones de una Raspberry Pi 5 de 4 GB (4 núcleos, 4 GB RAM).

Debe importarse ANTES de numpy/xgboost/shap para que los límites de hilos surtan efecto.
  * Hilos: OMP/MKL/OpenBLAS/numba limitados a N_NUCLEOS.
  * CPU: afinidad del proceso fijada a N_NUCLEOS núcleos lógicos de núcleos físicos distintos.
  * RAM: tope duro de memoria comprometida por proceso mediante un Job Object de Windows
    (JOB_OBJECT_LIMIT_PROCESS_MEMORY); si el proceso supera el tope, la asignación falla.
"""
import ctypes
import os
import sys
from ctypes import wintypes

N_NUCLEOS = 4
RAM_MB = 4096
# En el i7-13650HX los núcleos lógicos 0,2,4,6 pertenecen a núcleos de rendimiento físicos distintos.
NUCLEOS_LOGICOS = [0, 2, 4, 6]

for var in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS",
            "NUMBA_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[var] = str(N_NUCLEOS)


class IO_COUNTERS(ctypes.Structure):
    _fields_ = [(n, ctypes.c_ulonglong) for n in (
        "ReadOperationCount", "WriteOperationCount", "OtherOperationCount",
        "ReadTransferCount", "WriteTransferCount", "OtherTransferCount")]


class JOBOBJECT_BASIC_LIMIT_INFORMATION(ctypes.Structure):
    _fields_ = [("PerProcessUserTimeLimit", ctypes.c_int64),
                ("PerJobUserTimeLimit", ctypes.c_int64),
                ("LimitFlags", wintypes.DWORD),
                ("MinimumWorkingSetSize", ctypes.c_size_t),
                ("MaximumWorkingSetSize", ctypes.c_size_t),
                ("ActiveProcessLimit", wintypes.DWORD),
                ("Affinity", ctypes.c_size_t),
                ("PriorityClass", wintypes.DWORD),
                ("SchedulingClass", wintypes.DWORD)]


class JOBOBJECT_EXTENDED_LIMIT_INFORMATION(ctypes.Structure):
    _fields_ = [("BasicLimitInformation", JOBOBJECT_BASIC_LIMIT_INFORMATION),
                ("IoInfo", IO_COUNTERS),
                ("ProcessMemoryLimit", ctypes.c_size_t),
                ("JobMemoryLimit", ctypes.c_size_t),
                ("PeakProcessMemoryUsed", ctypes.c_size_t),
                ("PeakJobMemoryUsed", ctypes.c_size_t)]


JOB_OBJECT_LIMIT_PROCESS_MEMORY = 0x00000100
JobObjectExtendedLimitInformation = 9
_JOB = None


def aplicar(n_nucleos=N_NUCLEOS, ram_mb=RAM_MB):
    """Aplica afinidad de CPU y tope de memoria al proceso actual. Devuelve un dict descriptivo."""
    global _JOB
    import psutil
    p = psutil.Process()
    p.cpu_affinity(NUCLEOS_LOGICOS[:n_nucleos])
    info = {"nucleos_logicos": p.cpu_affinity(), "ram_limite_mb": None}
    if sys.platform == "win32":
        k32 = ctypes.WinDLL("kernel32", use_last_error=True)
        k32.CreateJobObjectW.restype = wintypes.HANDLE
        k32.GetCurrentProcess.restype = wintypes.HANDLE
        job = k32.CreateJobObjectW(None, None)
        lim = JOBOBJECT_EXTENDED_LIMIT_INFORMATION()
        lim.BasicLimitInformation.LimitFlags = JOB_OBJECT_LIMIT_PROCESS_MEMORY
        lim.ProcessMemoryLimit = ram_mb * 1024 * 1024
        ok = k32.SetInformationJobObject(wintypes.HANDLE(job), JobObjectExtendedLimitInformation,
                                         ctypes.byref(lim), ctypes.sizeof(lim))
        ok2 = k32.AssignProcessToJobObject(wintypes.HANDLE(job), wintypes.HANDLE(k32.GetCurrentProcess()))
        if not (ok and ok2):
            raise OSError(f"No se pudo aplicar el Job Object: {ctypes.get_last_error()}")
        _JOB = (k32, job)
        info["ram_limite_mb"] = ram_mb
    return info


def pico_memoria_job_mb():
    """Pico de memoria comprometida por el proceso según el Job Object (MB)."""
    if _JOB is None:
        return None
    k32, job = _JOB
    lim = JOBOBJECT_EXTENDED_LIMIT_INFORMATION()
    k32.QueryInformationJobObject(wintypes.HANDLE(job), JobObjectExtendedLimitInformation,
                                  ctypes.byref(lim), ctypes.sizeof(lim), None)
    return lim.PeakProcessMemoryUsed / 2**20

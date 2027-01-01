"""Best-effort CPU hints for our own emulation children on hybrid desktops.
Leave OS priority, affinity masks, power plans and other processes untouched.
"""
import sys, os, struct, ctypes as t

def prefer_fast_cores(process):
    if sys.platform!='win32' or os.environ.get('IDEMU_BOOST_VCPU','1')!='1':return False
    try:
        k=t.windll.kernel32
        info=k.GetSystemCpuSetInformation
        n=t.c_uint32()
        info(None,0,t.byref(n),None,0)
        if n.value<=0 or n.value>1<<20:return False
        buf=t.create_string_buffer(n.value)
        if not info(buf,len(buf),t.byref(n),None,0):return False
        ix=0;clusters={}
        while ix+20<=n.value:
            size,kind,idx,group,logical,core,cache,node,eff,flags=struct.unpack_from('<IIIH6B',buf,ix)
            if size<20:return False
            if kind==0 and not (flags&3):
                clusters.setdefault(eff,[]).append(idx)
            ix+=size
        if len(clusters)<2:return False
        ids=clusters[max(clusters)]
        if len(ids)<4:return False
        arr=(t.c_uint32*len(ids))(*ids)
        return bool(k.SetProcessDefaultCpuSets(t.c_void_p(int(process._handle)),arr,len(ids)))
    except (AttributeError,OSError,ValueError,struct.error):return False

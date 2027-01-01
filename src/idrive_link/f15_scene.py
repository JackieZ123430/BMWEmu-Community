"""Use BMW F15 camera and vehicle entries with the stock ID6 M scene.

The M resource registry has F90/F97/F98 only. For one F15 process, split
the normal BMW F15 OR into two equivalent selectors in its last two rows.
Do not change the source images or the installed coding.
"""
from pathlib import Path
from hashlib import sha256
VOL='26462aed265cdbbbb9517f910b3f70a2003da560832f641323f52cd3c1c2a365'
BMW=(382711808,159687,'82d6ce11df1a35279d99de7ddd1fb13576ff3c1bf7e8f8880036340e25cab510')
M=(501935104,14160,'cf50f93b6b0cb201260c0834ec64941a4956e389d47c1eb545c466ce6c82c78f')

def tables(image):
    def read(spec):
        start,length,digest=spec
        source.seek(start)
        raw=source.read(length)
        if sha256(raw).hexdigest()!=digest:raise ValueError('ID6 车型表版本不符')
        return raw
    with Path(image).open('rb') as source:
        bmw,original=read(BMW),read(M)
    f15=bmw[108:4789]
    if b'vehicles/F15/camera_crane' not in f15 or b'vehicles/F15/vehicle_F15' not in f15:
        raise ValueError('资源中缺少 F15 摄像机或车型')
    updated=bytearray(original)
    for offset,selector in ((4778,bmw[97:101]),(9469,bmw[104:108])):
        updated[offset+6:offset+10]=selector
        updated[offset+10:offset+4691]=f15
    if len(updated)!=len(original) or updated.count(b'vehicles/F15/camera_crane')!=2:
        raise ValueError('车型索引长度不匹配')
    return original,bytes(updated)

def attach(rt,argv,kwargs,image):
    report=getattr(rt,'most_high_report',None) or {}
    resource=report.get('vehicle_resources') or {}
    if rt.id!='better-nbt-f30' or resource.get('model')!='F15':return argv
    if resource.get('sha256')!=VOL or resource.get('size')!=1056964608:
        raise ValueError('F 系 M 车型资源未验证')
    mapped=(kwargs.get('env') or {}).get('IDEMU_KI6_SDB')
    if mapped:
        if Path(mapped).resolve()!=Path(image).resolve():raise ValueError('映射的 EVO 数据盘不匹配')
    else:
        link='loader,file='+Path(image).as_posix().replace(',',',,')+',addr='
        if sum(1 for v in argv if v.startswith(link) and int(v[len(link):],0)==0x01000000)!=1:
            raise ValueError('找不到 F15 的私有 EVO 数据盘')
    before,after=tables(image)
    extra=[]
    # Generic loader writes small words to emulated RAM after loading.
    for i in range(0,len(before),4):
        if before[i:i+4]==after[i:i+4]:continue
        data=int.from_bytes(after[i:i+4],'little')
        address=0x01000000+M[0]+i
        extra.extend(['-device',f'loader,addr=0x{address:x},data=0x{data:08x},data-len=4'])
    resource.update(vehicleScene='BMW F15',widgetScene='BMW M ID6L',variantWords=len(extra)//2,
                    variantDigest=sha256(after).hexdigest())
    return [*argv,*extra]

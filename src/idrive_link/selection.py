"""Translate the two native 'Instrument cluster' menus. Byte order is MOST.
The bit positions come from changing one option at a time in HmiMain3D.
Keep the two OEM selections and the widgets synchronized without a feedback loop.
"""
PRIMARY = {
    'magnifier':0x4000, 'show_instant':0x1000, 'show_mode':0x0800,
    'show_speed':0x0200, 'show_mdrive':0x0100, 'show_date':0x0080,
    'show_eta':0x0020, 'show_dest':0x0010, 'show_avg_speed':0x0008,
    'show_average':0x0004, 'show_range':0x0002,
}
# CIC "Information display". Measured individually on the CIC High menu.
# The unassigned bits belong to the head unit and must survive each edit.
CIC_PRIMARY = {
    'show_mdrive':0x0100,'guide':0x0400,'show_range':0x0002,
    'show_speed':0x0200,'show_dest':0x0010,'show_eta':0x0020,
    'show_average':0x0004,'show_avg_speed':0x0008,'show_sign':0x0040,'show_date':0x0080,
}
# CKombiSelection2 first dword, second word and layout (low two bits).
TRIP = {
    'show_distance':0x1,'show_range':0x4,'show_energy':0x40,
    'show_instant':0x80,'show_combined':0x100,'show_engine':0x200,
    'show_efficient':0x400,'show_eco':0x20000,
}
INDIVIDUAL = {
    'show_mode':0x1,'show_route':0x2,'show_sign_detail':0x4,
    'show_overspeed':0x8,'magnifier':0x10,'show_shift':0x20,
    'show_speed':0x80,'analog_clock':0x100,'show_shiftlamp':0x200,
    'guide':0x400,'show_sign':0x800,'show_dsc':0x1000,
}
OPTIONS = set(PRIMARY) | set(TRIP) | set(INDIVIDUAL)
LAYOUTS = ('classic','focus','data')
DEFAULTS = dict.fromkeys(OPTIONS, True)
DEFAULTS.update(analog_clock=False, layout='classic')
FIELDS = {0x702:((0,2,PRIMARY),),0xca7:((0,4,TRIP),(4,6,INDIVIDUAL))}

def put(raw,fn,change,*,cic=False):
    new = bytearray(raw)
    for a,b,fields in FIELDS[fn]:
        if cic and fn==0x702:fields=CIC_PRIMARY
        val=int.from_bytes(new[a:b],'big')
        for key,mask in fields.items():
            if key in change:
                val=(val|mask) if change[key] else (val&~mask)
        new[a:b]=val.to_bytes(b-a,'big')
    if fn==0xca7 and 'layout' in change:new[6]=LAYOUTS.index(change['layout'])
    return bytes(new)

def get(raw,fn,prior=None,*,cic=False):
    out={}
    for a,b,fields in FIELDS[fn]:
        if cic and fn==0x702:fields=CIC_PRIMARY
        val=int.from_bytes(raw[a:b],'big')
        changes=val^int.from_bytes(prior[a:b],'big') if prior else -1
        for key,mask in fields.items():
            if changes&mask:out[key]=bool(val&mask)
    if fn==0xca7 and (not prior or raw[6]!=prior[6]) and (raw[6]&3)<3:
        out['layout']=LAYOUTS[raw[6]&3]
    return out

def normalize(old,data):
    # CKombiSelection2 has three writers: the mode picker, trip computer,
    # and Individual options. A SET does not carry the other menu's values.
    # A status echo retains them and excludes the SET marker in byte 6.
    v=bytearray(data)
    v[6]=data[6]&3
    if v[6]==3:v[6]=old[6]&3
    blank_trip=data[:4]==b'\x40\0\0\0'
    blank_ind=data[4:6]==b'\x40\0'
    if data[6] in (0,1,2) and blank_ind:
        v[4:6]=old[4:6]
        if blank_trip:v[:4]=old[:4]
    elif data[6]&12:
        if blank_trip and blank_ind:
            # The last selected option in one group was unchecked.
            nt=(int.from_bytes(old[:4],'big') & sum(TRIP.values())).bit_count()
            ni=(int.from_bytes(old[4:6],'big') & sum(INDIVIDUAL.values())).bit_count()
            if nt==1 and ni!=1:v[4:6]=old[4:6]
            elif ni==1:v[:4]=old[:4]
            else:v[:6]=old[:6]
        elif blank_trip:v[:4]=old[:4]
        elif blank_ind:v[4:6]=old[4:6]
    return bytes(v)

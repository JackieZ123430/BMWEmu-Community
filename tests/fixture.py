"""Synthetic BetterCAN inputs. Do not send packets to an external CAN interface."""
import struct

def frame(size=680,tick=1,speed=117,gear=b'D',rpm=2640):
    if size not in (665,680):raise ValueError(size)
    b=bytearray(size)
    struct.pack_into('<IffcBBB',b,0,tick,speed,rpm,gear,255 if gear==b'R' else 4,3,1)
    b[16]=b[21]=b[39]=b[41]=b[49]=1
    if size==680:
        struct.pack_into('<ffff',b,52,100.,61.,93.,102.)
        struct.pack_into('<f',b,260,-84.)
        b[72]=29;b[75]=2;b[204]=1
        struct.pack_into('<II',b,488,0x38324450,1)
    else:
        struct.pack_into('<ffff',b,50,100.,61.,93.,102.)
        b[70]=29;b[73]=2;b[197]=1
        struct.pack_into('<II',b,473,0x38324450,1)
    return bytes(b)

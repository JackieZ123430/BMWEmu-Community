"""Software video source. Render only the reverse-camera aperture, never HMI controls."""
from PIL import Image, ImageDraw, ImageChops, ImageEnhance
from math import sin,cos,atan2,sqrt
import random

def aperture(cic,gen2=False,hd=False):
 if gen2 and hd:return (840,0,1920,720)
 if gen2:return (630,0,1440,540)
 return (216,0,946,480) if cic else (226,57,922,479)
def insert(raw,cic,scene,gen2=False,hd=False):
 im=Image.frombytes('RGB',(1920,720) if gen2 and hd else (1440,540) if gen2 else (1280,480),raw)
 rect=aperture(cic,gen2,hd)
 region=im.crop(rect)
 # The emulator exports the empty D7 plane as black or 0x202020. The
 # ID4 underlying wallpaper has a small amount of dither. Leave all HMI
 # highlights, warning strips and tooltips in front of the video.
 gray=region.convert('L')
 mask=gray.point([255 if (i<26 if gen2 else i in (0,32) if cic else i<14) else 0 for i in range(256)])
 w,h=gray.size
 if mask.crop((w*3//7,h//4,w*5//7,2*h//3)).histogram()[0]>.02*w*h:return raw,False
 if gen2:
  # The right RVC aperture may be black or the unfilled dark HMI layer
  # (luma 0..24) after returning from Home. Require an empty rear-view
  # area and leave warnings, foreground controls and the settings sheet intact.
  # An open sidebar extends into it. Retain the complete sidebar and labels.
  factor=4/3 if hd else 1
  px=lambda a:round(a*factor)
  if sum(im.crop(tuple(map(px,(246,120,569,414)))).convert('L').histogram()[48:])<3400*factor*factor:return raw,False
  if mask.crop((w-px(40),px(30),w-px(10),h-px(30))).histogram()[0]>h*4*factor:return raw,False
  if mask.crop((w*2//5,0,w,h)).histogram()[0]>w*h*.032:return raw,False
  probe=mask.crop((0,px(6),min(w//2,px(280)),h-px(6)))
  ext=ImageChops.invert(probe).getbbox()
  if ext and ext[3]-ext[1]>h*.58:
   ImageDraw.Draw(mask).rectangle((0,0,ext[2]-1,h),fill=0)
 # CIC also uses solid black for the text on its rectangular tooltip.
 # Retain those pixels without covering a large part of the video.
 if cic:
  box=ImageChops.invert(mask.crop((0,0,w//2,h))).getbbox()
  if box and box[3]-box[1]<80:
   ImageDraw.Draw(mask).rectangle((box[0],box[1],box[2]-1,box[3]-1),fill=0)
 im.paste(scene,rect,mask)
 return im.tobytes(),True

def render(cic,rear,mask,bri,con,zoom,gen2=False,hd=False):
 x0,y0,x1,y1=aperture(cic,gen2,hd);w=x1-x0;h=y1-y0
 S=2
 W=w*S;H=h*S
 ground=(95,104,113);wall=(156,166,174);white=(220,222,211)
 im=Image.new('RGB',(W,H),ground)
 draw=ImageDraw.Draw(im)
 # Perspective camera pitched down over the bumper, in metres. Objects
 # move as a group for a wall or individually for the four rear zones.
 close=zoom==3
 cam=.86
 f=w*(.91 if close else .465)
 tilt=1.015 if close else .48
 a=sin(tilt);b=cos(tilt)
 def view(x,z,y=0.):
  z+=.165
  v=cam-y
  d=max(.22,z*b+v*a)
  px=f*x/d;py=f*(v*b-z*a)/d
  r=(px*px+py*py)/f**2
  fac=1/(1+.061*min(r,5))
  return round(S*(w*.5+px*fac)),round(S*(h*.52+py*fac))
 def poly(points,color):
  draw.polygon([view(*p)for p in points],color)
 def line(points,color,size=2):
  draw.line([view(*p)for p in points],color,max(1,round(size*S)),joint='curve')
 def band(l,r,z,bottom,top,c):
  poly([(l,z,bottom),(r,z,bottom),(r,z,top),(l,z,top)],c)
 def ground_strip(x,z1,z2,width,c):
  poly([(x-width/2,z1),(x+width/2,z1),(x+width/2,z2),(x-width/2,z2)],c)
 # A sheltered bay, discoloured floor, wall joints and corner protectors.
 rand=random.Random(448)
 for j in range(H):
  u=j/H
  off=round(22*(u-.55)+rand.uniform(-1.8,1.8))
  draw.line((0,j,W,j),tuple(v+off for v in ground))
 for _ in range(6400):
  x=rand.randrange(W);y=rand.randrange(H)
  v=rand.randrange(67,130)
  draw.point((x,y),(v,v+7,v+13))
 for i in range(10):
  z=.26+i*.51
  line([(-5,z),(-1.8,z),(0,z),(1.8,z),(5,z)],(74,82,88),.65)
 for i in range(-6,7):ground_strip(i*1.35,.1,5.6,.009,(77,83,89))
 for x in (-4.05,-1.35,1.35,4.05):
  ground_strip(x,.01,5.4,.083,white)
  ground_strip(x-.06,.15,5.4,.009,(69,73,78))
 for x in (-2.7,0,2.7):line([(x-1.34,5.25),(x+1.34,5.25)],white,4)
 for x in range(-7,7):
  band(x,x+1,5.6,0,2.6,tuple(v+rand.randint(-6,6)for v in wall))
  line([(x,5.6,0),(x,5.6,2.6)],(122,132,138),.8)
  band(x,x+1,5.6,.54,.73,(54,100,127))
  band(x,x+1,5.6,0,.15,(69,76,83))
 for x in (-4.06,-1.35,1.35,4.06):
  band(x-.16,x+.16,4.85,0,2.1,(205,210,205))
  band(x-.15,x+.15,4.82,0,.6,(46,46,47))
  for i in range(3):band(x-.15,x+.15,4.81,.09+i*.19,.175+i*.19,(232,177,61))
 for x in (-3.36,-2.04,-.66,.66,2.04,3.36):
  band(x-.29,x+.29,4.17,.0,.108,(47,48,47))
  band(x-.19,x+.19,4.16,.023,.08,(218,170,67))
  poly([(x-.29,4.17,.108),(x+.29,4.17,.108),(x+.29,4.32,.108),(x-.29,4.32,.108)],(67,71,74))
 groups=[]
 for i,n in enumerate(rear):
  if n>=255:continue
  if groups and groups[-1][1]==i and groups[-1][2]==n:groups[-1]=(groups[-1][0],i+1,n)
  else:groups.append((i,i+1,n))
 for l,r,n in sorted(groups,key=lambda q:-q[-1]):
  left=(l-2)*.57+.018;right=(r-2)*.57-.018;z=max(.035,n/100)
  if l==0:left-=.76
  if r==4:right+=.76
  # Low concrete barrier with reflective hazard panels.
  poly([(left-.05,z-.04),(right+.06,z-.04),(right+.10,z+.18),(left-.1,z+.18)],(47,51,54))
  band(left,right,z,0,.49,(126,133,137))
  poly([(left,z,.49),(right,z,.49),(right,z+.13,.49),(left,z+.13,.49)],(193,195,191))
  band(left,right,z,.33,.43,(44,47,51))
  x=left
  while x+.09<right:
   poly([(x,z,.33),(x+.067,z,.33),(x+.114,z,.43),(x+.047,z,.43)],(246,181,56))
   x+=.146
  if mask&1:
   color=(255,62,49) if n<=30 else (255,183,28) if n<=78 else (125,225,77)
   line([(left,z,.025),(left,z,.49),(right,z,.49),(right,z,.025)],color,3.2)
 if mask&6:
  for side in (-1,1):
   for col,beg,end in [((238,63,43),.02,.33),((249,197,38),.33,.77),((71,230,105),.77,3.5)]:
    x=side*.885
    pts=[(x,beg+(end-beg)*k/20)for k in range(21)]
    line(pts,(37,50,40),4.5);line(pts,col,2.9)
    line([(x,end),(x-side*.23,end)],col,3)
   if not close:
    line([(side*(.7+.07*i),.14+i*.21)for i in range(12)],(235,56,47),2)
 if close:
  line([(0,0,.27),(0,1.4,0)],(240,174,30),1.9)
  x,y=view(0,.12,.28);rad=round(.043*f*S)
  draw.ellipse((x-rad,y-rad,x+rad,y+rad),(25,29,32),(203,205,209),3)
  draw.ellipse((x-rad//2,y-rad*2//3,x+rad//3,y),(119,127,131))
 # Vehicle bumper lip.
 for i in range(2):
  draw.ellipse((-W*.29,H*(.95+.018*i),W*1.29,H*1.72),fill=((116,124,129),(35,43,47))[i])
 im=im.resize((w,h),Image.Resampling.LANCZOS)
 if cic:
  # The two native 0..100 sliders adjust an already visible video signal.
  im=ImageEnhance.Brightness(im).enhance(.80+bri/200)
  return ImageEnhance.Contrast(im).enhance(.84+con*.006)
 if bri!=50:im=ImageEnhance.Brightness(im).enhance(max(.24,1+(bri-50)/88))
 if con!=50:im=ImageEnhance.Contrast(im).enhance(max(.24,1+(con-50)/93))
 return im

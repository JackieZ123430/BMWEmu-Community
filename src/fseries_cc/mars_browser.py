"""Web Audio output endpoint. Accept device notifications only for a pending local voice."""
import threading,collections,time,os,re
class BrowserOut:
 def __init__(self,phone=False):
    self.phone=phone
    self.lock=threading.RLock()
    self.sessions={}
    self.events=collections.deque(maxlen=64)
    self.voices={}
    self.serial=0
    self.epoch=os.urandom(6).hex()
    self.wake=None
 def readers(self):
    now=time.monotonic()
    with self.lock:
        self.sessions={k:t for k,t in self.sessions.items() if t>now}
        return bool(self.sessions)
 def control(self,param):
    if not isinstance(param,dict) or set(param)!={'op','sid','seq'}:raise ValueError('audio endpoint')
    action,sid,num=param['op'],param['sid'],param['seq']
    if not isinstance(sid,str)or not re.fullmatch('[a-f0-9]{16}',sid)or type(num)!=int or not 0<=num<=0x7fffffff:raise ValueError('audio session')
    with self.lock:
        if action=='listen':
            self.readers()
            if len(self.sessions)>=10 and sid not in self.sessions:raise ValueError('audio clients')
            self.sessions[sid]=time.monotonic()+15
        elif action=='leave':
            self.sessions.pop(sid,None)
        elif action in ('started','ended','error'):
            obj=self.voices.get(num)
            if not obj or sid not in self.sessions or sid not in obj['readers']:return
            if obj['owner'] and sid!=obj['owner']:return
            if action=='started':
                if obj['progress']!=0:return
                obj['owner']=sid
                obj['progress']=1
            else:
                if obj['progress']>=2:return
                if obj['progress']==0 and action!='error':return
                obj['progress']=2
            self.events.append((num,action))
        else:raise ValueError('audio action')
    if self.wake:self.wake()
 def add(self,idx,name,pcm,loop):
    with self.lock:
        self.serial+=1
        seq=self.serial
        self.voices[seq]=dict(name=name,id=idx,loop=loop,pcm=pcm,progress=0,owner=None,
                              readers=set(self.sessions),queued=time.monotonic())
        return seq
 def remove(self,seq):
    with self.lock:self.voices.pop(seq,None)
 def stop_loop(self,seq):
    with self.lock:
        if seq in self.voices:self.voices[seq]['loop']=False
 def poll(self):
    with self.lock:
        self.readers()
        todo=list(self.events);self.events.clear()
        now=time.monotonic()
        for seq,v in self.voices.items():
            # Link failure only. Normal playback ends exclusively on AudioBufferSourceNode.onended.
            if v['progress']>=2:continue
            lost=(not self.sessions.keys() & v['readers']) or (v['owner'] and v['owner'] not in self.sessions)
            if lost or (v['progress']==0 and now-v['queued']>10):
                v['progress']=2
                todo.append((seq,'disconnected'))
        return todo
 def report(self):
    with self.lock:
        return dict(ccWeb=1,ccSession=self.epoch,ccMobile=self.phone,
                    ccSinks=len(self.sessions),ccVoices=[
                        dict(seq=k,loop=v['loop'],frames=len(v['pcm'])//4,name=v['name'],progress=v['progress'])
                        for k,v in self.voices.items() if v['progress']<2])
 def read(self,n):
    with self.lock:
        v=self.voices.get(n)
        return v['pcm'] if v and v['progress']<2 else b''

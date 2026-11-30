import os, sys, time, threading, urllib.request, urllib.parse
import cv2, numpy as np, torch, requests

ROOT=os.path.dirname(os.path.abspath(__file__))
SEG_DIR=ROOT
sys.path.insert(0,SEG_DIR)
CAMERA_URL="http://192.168.4.1:81/stream"
MOTOR_URL="http://192.168.4.1"
CHECKPOINT=os.path.join(ROOT,"checkpoint","mobilenetv3.pth")
INTERVAL=1.5; W=320; H=240; BASE=60; MAX_STEERING=40; MIN_CONF=0.45
SOIL=0; VEGETATION=2

def extract_runs(binary):
    runs=[]; start=None
    for i,v in enumerate(binary):
        if v and start is None: start=i
        elif not v and start is not None: runs.append((start,i-1)); start=None
    if start is not None:runs.append((start,len(binary)-1))
    return runs

class AgroNav:
    def __init__(self):
        self.stop_event=threading.Event()
        self.model=None
        self.load_error=None
        try:
            from mmseg.apis import init_segmentor
            from agronav_mobilenetv3 import cfg
            cfg.device="cpu"; cfg.gpu_ids=[]
            torch.set_num_threads(2)
            if not os.path.exists(CHECKPOINT):
                raise FileNotFoundError("Place segmentation/checkpoint/mobilenetv3.pth")
            self.model=init_segmentor(cfg,CHECKPOINT,device="cpu")
        except Exception as e:
            self.load_error=str(e)
            print("AgroNav model load error:",e)

    def command(self,l,r):
        try:
            q=urllib.parse.urlencode({"left":int(max(-255,min(255,l))),"right":int(max(-255,min(255,r)))})
            requests.get(MOTOR_URL+"/drive?"+q,timeout=1)
            return True
        except Exception as e:
            print("motor request:",e);return False
    def stop(self):
        self.stop_event.set()
        try: requests.get(MOTOR_URL+"/stop",timeout=1)
        except: pass
    def frames(self):
        req=urllib.request.Request(CAMERA_URL,headers={"User-Agent":"AgriSentry"})
        with urllib.request.urlopen(req,timeout=8) as response:
            buf=bytearray()
            while not self.stop_event.is_set():
                chunk=response.read(4096)
                if not chunk: raise RuntimeError("Camera stream disconnected")
                buf.extend(chunk)
                while True:
                    s=buf.find(b'\xff\xd8'); e=buf.find(b'\xff\xd9')
                    if s>=0 and e>s:
                        jpg=bytes(buf[s:e+2]);del buf[:e+2]
                        frame=cv2.imdecode(np.frombuffer(jpg,np.uint8),cv2.IMREAD_COLOR)
                        if frame is not None: yield frame
                    else:
                        if len(buf)>2_000_000:buf.clear()
                        break
    def mask(self,frame):
        from mmseg.apis import inference_segmentor
        result=inference_segmentor(self.model,frame)
        return cv2.resize(result[0].astype(np.uint8),(W,H),interpolation=cv2.INTER_NEAREST)
    def corridor(self,mask):
        width=mask.shape[1]; mid=width//2
        bands=[.92,.84,.76,.68,.60]; centers=[];points=[];paired=0;prev=mid
        for frac in bands:
            y=int(mask.shape[0]*frac); band=mask[max(0,y-3):min(mask.shape[0],y+3),:]
            veg=np.mean(band==VEGETATION,axis=0); soil=np.mean(band==SOIL,axis=0)
            vr=extract_runs(veg>.30); left=[r for r in vr if r[1]<mid]; right=[r for r in vr if r[0]>mid]; center=None
            if left and right:
                l=max(left,key=lambda r:r[1]);r=min(right,key=lambda r:r[0]);cl=l[1];cr=r[0];cw=cr-cl
                if width*.15<cw<width*.95:
                    center=(cl+cr)/2;paired+=1;points.extend([(cl,y),(cr,y)])
            if center is None:
                sr=[r for r in extract_runs(soil>.30) if r[1]-r[0]>width*.05]
                if sr:
                    best=min(sr,key=lambda r:abs((r[0]+r[1])/2-prev));center=(best[0]+best[1])/2
            if center is not None: centers.append((center,y));prev=center;points.append((int(center),y))
        if len(centers)<3:return None,0.,points,centers
        weights=np.array([1,.85,.70,.55,.40])[:len(centers)]
        est=np.average(np.array([c[0] for c in centers]),weights=weights);offset=est-mid
        conf=(len(centers)/len(bands))*(.65+.35*paired/len(bands))
        if not any(y>=mask.shape[0]*.85 for _,y in centers):conf=0.
        return offset,float(max(0,min(1,conf))),points,centers
    def speeds(self,offset,conf):
        if conf<MIN_CONF:return 0,0
        steering=int(max(-1,min(1,offset))*MAX_STEERING)
        return max(0,min(255,BASE+steering)),max(0,min(255,BASE-steering))
    def run(self):
        self.stop_event.clear()
        if self.model is None:
            print("Navigation refused: model not loaded:",self.load_error);self.stop();return
        print("Navigation started. Wheels must be lifted for initial test.")
        try:
            requests.get(MOTOR_URL+"/camera?on=1",timeout=2)
            requests.get(MOTOR_URL+"/stop",timeout=2)
            last=0
            for frame in self.frames():
                if self.stop_event.is_set():break
                frame=cv2.resize(frame,(W,H))
                if time.time()-last>=INTERVAL:
                    last=time.time();mask=self.mask(frame);offset,conf,pts,centers=self.corridor(mask)
                    if offset is None:conf=0
                    if conf>=MIN_CONF:
                        l,r=self.speeds(offset/(W/2),conf)
                        if not self.command(l,r):self.stop()
                    else:requests.get(MOTOR_URL+"/stop",timeout=1)
                    print(f"nav conf={conf:.2f} offset={offset} centres={len(centers)}")
        except Exception as e:
            print("NAV ERROR:",e)
        finally:
            try:requests.get(MOTOR_URL+"/stop",timeout=1)
            except:pass
            self.stop_event.set()
            print("Navigation stopped.")

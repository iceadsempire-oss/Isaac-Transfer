try:
 from android.permissions import request_permissions,Permission
 request_permissions([Permission.READ_EXTERNAL_STORAGE,Permission.WRITE_EXTERNAL_STORAGE,Permission.READ_MEDIA_IMAGES,Permission.READ_MEDIA_VIDEO,Permission.READ_MEDIA_AUDIO])
except:pass
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.image import Image
from kivy.core.audio import SoundLoader
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.progressbar import ProgressBar
from kivy.uix.textinput import TextInput
from kivy.core.window import Window
from kivy.clock import Clock
from kivy.animation import Animation
import os,socket,threading,struct,time
Window.clearcolor=(1,0.97,0.9,1)
G=(0,0.75,0.45,1);B=(0.15,0.55,1,1);R=(0.95,0.35,0.35,1);D=(0.88,0.85,1,1);P=(0.55,0.3,0.95,1);O=(1,0.6,0.1,1);W=(1,1,1,1);K=(0.12,0.1,0.25,1)
def L(t,s=20,c=K,**kw):return Label(text=t,font_size=s,color=c,**kw)
def Btn(t,c,fn,s=22,**kw):
 b=Button(text=t,font_size=s,bold=True,color=W if c!=D else K,background_normal="",background_color=c,**kw);b.bind(on_press=fn);return b
class Pic(ButtonBehavior,Image):pass
def myip():
 try:
  from jnius import autoclass
  n=autoclass("java.net.NetworkInterface").getNetworkInterfaces()
  while n.hasMoreElements():
   a=n.nextElement().getInetAddresses()
   while a.hasMoreElements():
    ip=a.nextElement().getHostAddress()
    if ":" not in ip and ip!="127.0.0.1":return ip
 except:pass
 return "No WiFi"
def thumb(p):
 try:
  os.makedirs("/sdcard/IsaacThumbs",exist_ok=True);t="/sdcard/IsaacThumbs/"+os.path.basename(p)+".jpg"
  if os.path.exists(t):return t
  from jnius import autoclass
  r=autoclass("android.media.MediaMetadataRetriever")();r.setDataSource(p);bmp=r.getFrameAtTime(1000000)
  if not bmp:return None
  out=autoclass("java.io.FileOutputStream")(t);bmp.compress(autoclass("android.graphics.Bitmap$CompressFormat").JPEG,70,out);out.close();return t
 except:return None
def open_video(p):
 try:
  from jnius import autoclass
  act=autoclass("org.kivy.android.PythonActivity").mActivity
  Media=autoclass("android.provider.MediaStore$Video$Media");cr=act.getContentResolver();cur=None
  for path in [p,p.replace("/sdcard/","/storage/emulated/0/")]:
   cur=cr.query(Media.EXTERNAL_CONTENT_URI,["_id"],"_data=?",[path],None)
   if cur and cur.moveToFirst():break
   cur=None
  if not cur:
   cur=cr.query(Media.EXTERNAL_CONTENT_URI,["_id"],"_display_name=?",[os.path.basename(p)],None)
   if not(cur and cur.moveToFirst()):return "Video not in gallery index"
  uri=autoclass("android.net.Uri").withAppendedPath(Media.EXTERNAL_CONTENT_URI,str(cur.getLong(0)))
  Intent=autoclass("android.content.Intent");i=Intent(Intent.ACTION_VIEW);i.setDataAndType(uri,"video/*")
  i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);act.startActivity(i);return "Opening..."
 except Exception as e:return str(e)[:120]
def mb(p):
 try:return str(round(os.path.getsize(p)/1048576,1))+" MB"
 except:return ""
SEG={"Pictures":[("Camera","/sdcard/DCIM/Camera"),("Screenshots","/sdcard/Pictures/Screenshots"),("WhatsApp","/sdcard/Android/media/com.whatsapp/WhatsApp/Media/WhatsApp Images"),("Download","/sdcard/Download")],
"Videos":[("Camera","/sdcard/DCIM/Camera"),("WhatsApp","/sdcard/Android/media/com.whatsapp/WhatsApp/Media/WhatsApp Video"),("Movies","/sdcard/Movies"),("Download","/sdcard/Download")],
"Music":[("Music","/sdcard/Music"),("WhatsApp","/sdcard/Android/media/com.whatsapp/WhatsApp/Media/WhatsApp Audio"),("Download","/sdcard/Download")],
"Files":[("Download","/sdcard/Download"),("Documents","/sdcard/Documents")]}
EXT={"Pictures":(".jpg",".png",".jpeg"),"Videos":(".mp4",".mkv",".3gp"),"Music":(".mp3",".m4a",".wav",".opus"),"Files":(".pdf",".apk",".zip",".docx")}
class IsaacApp(App):
 def build(self):
  self.sel=[];self.cat="Pictures";self.bcast=False;self.t0=0;self.sound=None
  self.box=BoxLayout(orientation="vertical",padding=20,spacing=10);self.splash();return self.box
 def splash(self):
  self.box.clear_widgets();self.box.add_widget(L("",20,size_hint_y=0.15))
  self.box.add_widget(Btn("IT",P,lambda x:None,90,size_hint=(0.55,0.28),pos_hint={"center_x":0.5}))
  self.tl=L("Isaac Transfer",48,P,opacity=0,size_hint_y=0.15,bold=True);self.box.add_widget(self.tl)
  self.st=L("Send files fast, no internet",20,size_hint_y=0.08,opacity=0);self.box.add_widget(self.st)
  self.box.add_widget(Btn("GO >>",G,lambda x:self.home(),34,size_hint=(0.7,0.12),pos_hint={"center_x":0.5}))
  Clock.schedule_once(lambda dt:(Animation(opacity=1,duration=1).start(self.tl),Animation(opacity=1,duration=1.4).start(self.st)),0.3)
 def status(self,t):Clock.schedule_once(lambda dt:setattr(self.stat,"text",t))
 def prog(self,p,done=0):
  sp=done/1048576/(time.time()-self.t0) if done and self.t0 and time.time()>self.t0 else 0
  txt=str(int(p))+"% "+str(round(sp,1))+" MB/s"
  Clock.schedule_once(lambda dt:(setattr(self.bar,"value",p),setattr(self.pct,"text",txt)))
 def bcast_t(self):
  s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);s.setsockopt(socket.SOL_SOCKET,socket.SO_BROADCAST,1)
  ip=myip();tg=["255.255.255.255","127.0.0.1"]
  if ip.count(".")==3:tg+=[ip.rsplit(".",1)[0]+".255",ip]
  while self.bcast:
   for t in tg:
    try:s.sendto(b"ISAAC_HERE",(t,5001))
    except:pass
   time.sleep(1)
 def find_t(self):
  try:
   self.status("Searching...")
   s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1);s.bind(("",5001));s.settimeout(8)
   d,a=s.recvfrom(1024);ip=a[0] if a[0]!="127.0.0.1" else myip()
   Clock.schedule_once(lambda dt:setattr(self.ipin,"text",ip));self.status("Found: "+ip)
  except:self.status("Not found. Tap START WAITING on receiver")
 def recv_t(self):
  try:
   os.makedirs("/sdcard/Download/IsaacTransfer",exist_ok=True)
   sv=socket.socket();sv.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1);sv.bind(("0.0.0.0",5000));sv.listen(1)
   self.bcast=True;threading.Thread(target=self.bcast_t,daemon=True).start();self.status("Waiting...")
   c,a=sv.accept();self.bcast=False;self.t0=time.time()
   n=struct.unpack(">I",c.recv(4))[0];tot=struct.unpack(">Q",c.recv(8))[0];done=0
   for i in range(n):
    nl=struct.unpack(">I",c.recv(4))[0];name=c.recv(nl).decode();sz=struct.unpack(">Q",c.recv(8))[0];self.status("Receiving "+name[:25]);got=0
    with open("/sdcard/Download/IsaacTransfer/"+name,"wb") as f:
     while got<sz:
      ch=c.recv(min(65536,sz-got))
      if not ch:break
      f.write(ch);got+=len(ch);done+=len(ch);self.prog(done*100/tot,done)
   c.close();sv.close();self.prog(100,done);self.status("DONE! Download/IsaacTransfer")
  except Exception as e:self.bcast=False;self.status("Error "+str(e))
 def send_t(self,ip):
  try:
   time.sleep(1);self.t0=time.time();tot=sum(os.path.getsize(p) for p in self.sel);done=0
   s=socket.socket();s.settimeout(10);s.connect((ip,5000));s.sendall(struct.pack(">I",len(self.sel))+struct.pack(">Q",tot))
   for p in self.sel:
    nm=os.path.basename(p).encode();s.sendall(struct.pack(">I",len(nm))+nm+struct.pack(">Q",os.path.getsize(p)));self.status("Sending "+nm.decode()[:25])
    with open(p,"rb") as f:
     while True:
      ch=f.read(65536)
      if not ch:break
      s.sendall(ch);done+=len(ch)
      if ip!="127.0.0.1":self.prog(done*100/tot,done)
   s.close()
   if ip!="127.0.0.1":self.prog(100,done);self.status("DONE! Sent")
  except Exception as e:self.status("Error "+str(e))
 def home(self,x=None):
  self.stop_sound();self.box.clear_widgets();self.box.add_widget(Btn("IT",P,lambda x:None,44,size_hint=(0.3,0.14),pos_hint={"center_x":0.5}))
  self.box.add_widget(L("Isaac Transfer",42,P,bold=True));self.box.add_widget(L("Send files fast, no internet",18))
  self.box.add_widget(Btn("SEND",G,lambda x:self.segs("Pictures"),32))
  self.box.add_widget(Btn("RECEIVE",B,lambda x:self.receive(),32))
  self.box.add_widget(Btn("HISTORY",O,lambda x:self.history(),24))
 def history(self):
  self.box.clear_widgets();self.box.add_widget(L("Received Files",28,bold=True,size_hint_y=0.1))
  fol="/sdcard/Download/IsaacTransfer";gr=GridLayout(cols=1,spacing=5,size_hint_y=None);gr.bind(minimum_height=gr.setter("height"))
  for nm in (os.listdir(fol) if os.path.exists(fol) else []):
   p=fol+"/"+nm;gr.add_widget(Btn(nm[:40]+"\n"+mb(p),D,lambda x,p=p:self.preview(p,False),16,size_hint_y=None,height=80))
  sc=ScrollView();sc.add_widget(gr);self.box.add_widget(sc);self.box.add_widget(Btn("BACK",R,self.home,20,size_hint_y=0.1))
 def stop_sound(self):
  if self.sound:self.sound.stop();self.sound=None
 def preview(self,p,can_select=True):
  self.stop_sound();self.box.clear_widgets()
  self.box.add_widget(L(os.path.basename(p)[:40],20,bold=True,size_hint_y=0.07));self.box.add_widget(L(mb(p),18,size_hint_y=0.05))
  low=p.lower()
  if low.endswith((".jpg",".png",".jpeg")):self.box.add_widget(Image(source=p,allow_stretch=True,keep_ratio=True))
  elif low.endswith((".mp4",".mkv",".3gp")):
   t=thumb(p)
   if t:self.box.add_widget(Image(source=t,allow_stretch=True,keep_ratio=True))
   self.err=L("",14,R,size_hint_y=0.06);self.box.add_widget(self.err)
   self.box.add_widget(Btn("PLAY VIDEO >>",B,lambda x:setattr(self.err,"text",open_video(p)),26,size_hint_y=0.1))
  elif low.endswith((".mp3",".m4a",".wav",".opus")):
   self.box.add_widget(L("Music Preview",36,P,bold=True))
   r=BoxLayout(size_hint_y=0.1,spacing=5);r.add_widget(Btn("PLAY",G,lambda x:self.play(p),22));r.add_widget(Btn("STOP",R,lambda x:self.stop_sound(),22));self.box.add_widget(r)
  else:self.box.add_widget(L("File Preview",32,P,bold=True))
  if can_select:
   txt="UNSELECT" if p in self.sel else "SELECT THIS"
   self.box.add_widget(Btn(txt,G,lambda x:self.select_preview(p),26,size_hint_y=0.1))
   self.box.add_widget(Btn("BACK",R,lambda x:(self.stop_sound(),self.folder(self.fnm,self.fol)),20,size_hint_y=0.09))
  else:self.box.add_widget(Btn("BACK",R,lambda x:(self.stop_sound(),self.history()),20,size_hint_y=0.1))
 def play(self,p):
  self.stop_sound();self.sound=SoundLoader.load(p)
  if self.sound:self.sound.play()
 def select_preview(self,p):
  self.stop_sound()
  if p in self.sel:self.sel.remove(p)
  else:self.sel.append(p)
  self.folder(self.fnm,self.fol)
 def receive(self):
  self.box.clear_widgets();self.box.add_widget(L("Receive",36,B,bold=True,size_hint_y=0.1));self.box.add_widget(L("My IP: "+myip(),28,bold=True,size_hint_y=0.1))
  self.stat=L("Tap START WAITING",22,size_hint_y=0.08);self.box.add_widget(self.stat)
  self.pct=L("0% 0 MB/s",32,P,bold=True,size_hint_y=0.08);self.box.add_widget(self.pct)
  self.bar=ProgressBar(max=100,size_hint_y=0.05);self.box.add_widget(self.bar)
  self.box.add_widget(Btn("START WAITING",B,lambda x:threading.Thread(target=self.recv_t,daemon=True).start(),26,size_hint_y=0.12))
  self.box.add_widget(Btn("BACK",R,self.home,20,size_hint_y=0.1))
 def tabs(self):
  r=BoxLayout(size_hint_y=0.09,spacing=5)
  for n in SEG:r.add_widget(Btn(n,G if n==self.cat else D,lambda x,n=n:self.segs(n),18))
  self.box.add_widget(r)
 def segs(self,cat):
  self.cat=cat;self.box.clear_widgets();self.box.add_widget(L("Selected: "+str(len(self.sel)),24,P,bold=True,size_hint_y=0.08));self.tabs()
  for nm,p in SEG[cat]:
   cnt=len([f for f in os.listdir(p) if f.lower().endswith(EXT[cat])]) if os.path.exists(p) else 0
   self.box.add_widget(Btn(nm+" ("+str(cnt)+")",D,lambda x,nm=nm,p=p:self.folder(nm,p),24))
  r=BoxLayout(size_hint_y=0.1,spacing=5);r.add_widget(Btn("SEND ("+str(len(self.sel))+")",G,lambda x:self.send_page(),20));r.add_widget(Btn("BACK",R,self.home,20));self.box.add_widget(r)
 def folder(self,nm,fol):
  self.fol=fol;self.fnm=nm;self.off=0;self.box.clear_widgets()
  self.top=L(nm+" Selected: "+str(len(self.sel)),24,P,bold=True,size_hint_y=0.07);self.box.add_widget(self.top);self.tabs()
  r=BoxLayout(size_hint_y=0.08,spacing=5);self.sin=TextInput(hint_text="Search name...",font_size=20,multiline=False,size_hint_x=0.7);r.add_widget(self.sin)
  r.add_widget(Btn("SEARCH",O,lambda x:self.search(),18,size_hint_x=0.3));self.box.add_widget(r)
  self.gr=GridLayout(cols=1 if self.cat in("Music","Files")else 3,spacing=10,size_hint_y=None);self.gr.bind(minimum_height=self.gr.setter("height"))
  self.allf=[f for f in os.listdir(fol) if f.lower().endswith(EXT[self.cat])] if os.path.exists(fol) else [];self.files=self.allf
  sc=ScrollView();sc.add_widget(self.gr);self.box.add_widget(sc);self.more()
  r=BoxLayout(size_hint_y=0.08,spacing=5);r.add_widget(Btn("SELECT ALL",P,lambda x:self.selall(),18));r.add_widget(Btn("CLEAR",R,lambda x:self.clear(),18));self.box.add_widget(r)
  r=BoxLayout(size_hint_y=0.09,spacing=5);r.add_widget(Btn("LOAD MORE",B,lambda x:self.more(),16))
  self.sbtn=Btn("SEND ("+str(len(self.sel))+")",G,lambda x:self.send_page(),18);r.add_widget(self.sbtn)
  r.add_widget(Btn("BACK",R,lambda x:self.segs(self.cat),16));self.box.add_widget(r)
 def search(self):
  w=self.sin.text.strip().lower();self.files=[f for f in self.allf if w in f.lower()];self.gr.clear_widgets();self.off=0;self.more();self.top.text="Found: "+str(len(self.files))
 def selall(self):
  for f in self.files:
   p=self.fol+"/"+f
   if p not in self.sel:self.sel.append(p)
  self.folder(self.fnm,self.fol)
 def clear(self):self.sel=[];self.folder(self.fnm,self.fol)
 def more(self):
  for fn in self.files[self.off:self.off+12]:
   p=self.fol+"/"+fn
   if self.cat in("Music","Files"):b=Btn(fn[:40]+"\n"+mb(p),D,lambda x,p=p:self.preview(p),18,size_hint_y=None,height=100)
   else:
    t=thumb(p) if self.cat=="Videos" else p
    b=Pic(source=t,size_hint_y=None,height=180,allow_stretch=True,keep_ratio=True) if t else Btn(fn[:18],P,lambda x,p=p:self.preview(p),14,size_hint_y=None,height=180)
    b.bind(on_press=lambda x,p=p:self.preview(p))
   b.opacity=0.4 if p in self.sel else 1;self.gr.add_widget(b)
  self.off+=12
 def send_page(self):
  self

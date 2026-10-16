from pathlib import Path
import struct,json,time,ctypes as C,ctypes.wintypes as W
ROOT=Path(__file__).resolve().parents[2]
def navigate(g):
 from automation.host_paths import assert_writable_target
 run=g['RUN'];obs=g['obs'];hwnd=g['hwnd'];pid=g['initial']['pid'];K=g['K'];U=g['U'];controller=g['controller']
 h=K.OpenProcess(0x410,False,pid);assert h
 read=lambda p,n:g['read_exact'](h,p,n)
 u=lambda p:g['u32'](h,p)
 i2=lambda p:list(struct.unpack('<2i',read(p,8)))
 hero_records=g['initial']['server_type2_actor_records_by_key']['22'];assert len(hero_records)==1 and hero_records[0]['exact_name_cp1251']=='Hero'
 hero=int(hero_records[0]['pointer'],16);target=int(g['target']['pointer'],16);client=g['ptr'];owner=int(g['initial']['owner_pointer'],16)
 g['owner']=owner
 events=[];states=[]
 def save():
  assert_writable_target(run/'navigation.json').write_text(json.dumps({'method':'Normal mouse camera pan/associated actor hold; ReadProcessMemory only','events':events,'states':states},ensure_ascii=False,indent=2),encoding='utf-8')
 def state(label):
  assert U.GetForegroundWindow()==hwnd
  assert u(hero)==u(target)==0x1408e4a8 and u(hero+4)==22 and u(target+4)==1 and u(client+4)==1
  world=u(0x14088dc4);table=u(world+0x1cf4);record=u(table);assert u(record)==22
  context=u(0x14088de8);q=struct.unpack('<135I',read(hero+0x2788,0x21c));last=struct.unpack('<i',read(hero+0x5d8,4))[0]
  assert -1<=last<111
  r={'label':label,'time':time.monotonic(),'camera':i2(0x12111360+0x9590),'viewport':list(struct.unpack('<4i',read(0x12111360+0x95bc,16))),'cursor_world':i2(owner+0x588),'hit':hex(u(owner+0x418)),'hero':{'pointer':hex(hero),'pixel':i2(hero+0x18),'cell':i2(hero+0x604),'destination':i2(hero+0x60c),'action':u(hero+0x168),'route_initialized':u(hero+0x550),'route_last_index':last,'route_remaining':u(hero+0x554),'cancel5dc':u(hero+0x5dc),'interaction_target':u(hero+0x2670),'queue_read':q[128],'queue_write':q[129],'queue_current':list(q[130:134]),'route_cells':[list(x) for x in struct.iter_unpack('<2i',read(hero+0x17c,8*(last+1)))]},'target':{'pointer':hex(target),'pixel':i2(target+0x18),'cell':i2(target+0x604),'client_pointer':hex(client),'client_pixel':i2(client+0x18),'client_hit_coords':i2(client+0x3c0)},'dialogue':{'pointer':hex(context),'generation':u(context+0x2c0),'active':u(context+0x2cc),'script':hex(u(context+0x2d0)),'caller':u(context+0x2d4)}}
  states.append(r);return r
 def shot(label):return str(g['frame'](hwnd,label).relative_to(ROOT))
 try:
  r=state('navigation-start');events.append({'kind':'start','screenshot':shot('navigation-start'),'state':r});save()
  # Current world/camera fields only produce a candidate. Native ID hit is the admission gate.
  for attempt in range(30):
   r=state('pan-pre');world=r['target']['client_pixel'];cam=r['camera'];vp=r['viewport'];point=(world[0]-cam[0]+vp[0],world[1]-cam[1]+vp[1]-24)
   if 80<=point[0]<=944 and 70<=point[1]<=550:break
   x=12 if point[0]<80 else 1012 if point[0]>944 else 512
   y=12 if point[1]<70 else 612 if point[1]>550 else 300
   controller.driver._hover(hwnd,x,y,seconds=.25);controller.driver._hover(hwnd,512,300,seconds=.10)
   post=state('pan-post');events.append({'kind':'camera-only-hover','edge':[x,y],'before':r['camera'],'after':post['camera'],'screenshot':shot('pan-'+str(attempt))});save()
   if post['camera']==r['camera']:raise RuntimeError('bounded camera pan did not change current origin')
  else:raise RuntimeError('P382 candidate remains outside bounded viewport pan')
  r=state('target-in-view');world=r['target']['client_pixel'];cam=r['camera'];vp=r['viewport'];foot=(world[0]-cam[0]+vp[0],world[1]-cam[1]+vp[1]);point=None
  # Fresh current native ID pointer, not inferred appearance or a reused pixel.
  for dy in range(-64,9,8):
   for dx in range(-40,41,8):
    x,y=foot[0]+dx,foot[1]+dy
    if not(32<=x<992 and 32<=y<620):continue
    controller.driver._hover(hwnd,x,y,seconds=.07)
    if u(owner+0x418)==client:point=(x,y);break
   if point:break
  if point is None:raise RuntimeError('no current P382 associated hit in projected candidate region')
  before=g['snapshot'](hwnd,'p382-preclick',point);assert before['hit_target_client_entity_ids']==[1] and before['owner_hit_target_plus_0x418']==hex(client)
  r=state('p382-pre-down');assert r['hit']==hex(client);events.append({'kind':'P382-identity-gated-hold','point':list(point),'screenshot':shot('p382-associated-hit'),'state':r});save()
  # Reuse exact settled hold, with the same namespace identity gates as942.
  record=g['settled_click'](hwnd,*point,hold=.35,steps=0);obs['inputs'].append({'kind':'P382-identity-gated-single-click','point':list(point),'record':record});g['save']()
  deadline=time.monotonic()+45;stationary=0;last=None;opened=False
  while time.monotonic()<deadline:
   r=state('approach-after-input');save()
   if r['dialogue']['active']:
    opened=True;events.append({'kind':'native-dialogue-active','screenshot':shot('p382-dialogue-active'),'state':r});save();break
   value=(tuple(r['hero']['pixel']),r['hero']['action'],r['hero']['queue_read'],r['hero']['queue_write'])
   stationary=stationary+1 if value==last else 0;last=value
   if stationary>=12:
    events.append({'kind':'idle-without-dialogue','screenshot':shot('p382-idle-no-dialogue'),'state':r});save();break
   time.sleep(.25)
  obs['status']='P382_NATIVE_DIALOGUE_ACTIVE' if opened else 'P382_NORMAL_APPROACH_WITHOUT_DIALOGUE'
  if opened:
   time.sleep(1);g['snapshot'](hwnd,'p382-dialogue-visible',point);events.append({'kind':'final-dialogue-frame','screenshot':shot('p382-final-dialogue')});save()
  else:g['snapshot'](hwnd,'p382-final-no-dialogue',point)
  g['save']()
 finally:K.CloseHandle(h);save()

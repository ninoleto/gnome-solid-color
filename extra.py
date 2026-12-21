import os,tempfile,runpy,types,sys,cairo
from unittest.mock import Mock,patch
from pathlib import Path
with tempfile.TemporaryDirectory() as home:
 os.environ.update(HOME=home,XDG_CONFIG_HOME=home,GSETTINGS_BACKEND='memory')
 d=runpy.run_path('release/usr/bin/gnome-solid-color',run_name='test_app')
 b=d['Background']()
 s=b.settings
 def snapshot(): return [s.get_value(k).unpack() for k in d['KEYS']]
 orig=snapshot()
 for mode in ['vertical','horizontal']:
  b.apply('#102030','#F04050',mode)
  assert snapshot()[2:6]==['none','#102030','#F04050',mode]
  b.apply('#FFFFFF')
  b.apply()
  assert snapshot()==orig
 for args in [('#000000',None,'vertical'),('#000000',None,'bad'),('bad',None,'solid')]:
  try:b.apply(*args)
  except ValueError:pass
  else:raise AssertionError
  assert snapshot()==orig
 for desktop in ['ubuntu:GNOME','GNOME','GNOME-Classic:GNOME','Zorin:GNOME']:
  assert d['supported'](desktop)
 for desktop in ['KDE','XFCE','Cinnamon','','COSMIC']:
  assert not d['supported'](desktop)
 for w,h in [(334,334),(387,334),(334,371)]:
  x,y,dx,dy=d['geometry']('square',w,h)
  assert dx==dy and x>=11 and y>=11
  for i,j in [(0,0),(0,1),(1,0),(1,1)]:
   assert d['pick_point']('square',w,h,x+i*(dx-1),y+j*(dy-1),[.3,0,0])==[.3,i,1-j]
   surf=cairo.ImageSurface(cairo.FORMAT_ARGB32,w,h)
   d['gradient'](cairo.Context(surf),'square',w,h,[.3,i,j])
   data=bytes(surf.get_data())
   assert not any(data[:w*4]) and not any(data[-w*4:]) and not any(data[3::w*4]) and not any(data[w*4-1::w*4])
 for mode in ('horizontal','vertical'):
  surf=cairo.ImageSurface(cairo.FORMAT_ARGB32,100,100)
  d['preview'](cairo.Context(surf),100,100,mode,['#000000','#FFFFFF'])
  data=bytes(surf.get_data())
  assert (data[99*4]>248)==(mode=='horizontal')
  assert (data[9900*4]>248)==(mode=='vertical')
 for theme,bg in [('light','#FAFAFA'),('dark','#222222')]:
  surf=cairo.ImageSurface(cairo.FORMAT_ARGB32,668,668)
  cr=cairo.Context(surf)
  d['paint'](cr,bg)
  for i in [0,1]:
   for j in [0,1]:
    cr.save();cr.translate(i*334,j*334)
    d['gradient'](cr,'square',334,334,[.57,i,1-j]);cr.restore()
  if '--render' in sys.argv: surf.write_to_png(theme+'.png')
 Gio,GLib=d['Gio'],d['GLib']
 for code in [0,1,2,3]:
  bus=Mock()
  bus.get_unique_name.return_value=':1.101'
  bus.signal_subscribe.return_value=76
  cb=Mock()
  with patch.object(Gio,'bus_get_sync',return_value=bus):
   req=d['ScreenPick'](cb)
   req.start()
   args=bus.call.call_args[0]
   assert args[3]=='PickColor' and args[4].unpack()[1]['handle_token']==req.token
   if code==3:req.cancel()
   else:
    params=GLib.Variant('(ua{sv})',(code,{'color':GLib.Variant('(ddd)',(0.0,0.5,1.0))}))
    req.response(bus,'src',req.path,'iface','Response',params)
   cb.assert_called_once()
   assert cb.call_args[0][0]==('#0080FF' if code==0 else None)
   assert not req.timer and not req.subscription
 print('PASS: geometry, light/dark Cairo, gradient orientation, restore, wrong inputs, desktop detection, simulated portal requests')
 first=['horizontal','#123456','#ABCDEF']
 second=['vertical',*first[1:]]
 assert b.update_preset('#334455',True)
 assert b.update_preset(first,True)
 assert not b.update_preset(first,True)
 assert b.update_preset(second,True)
 b=d['Background']()
 assert b.data['gradients']==[first,second]
 with patch.object(b,'persist',side_effect=OSError):
  try:b.update_preset(first,False)
  except OSError:pass
  else:raise AssertionError
 assert b.data['gradients']==[first,second]
 assert b.update_preset(first,False)
 b=d['Background']()
 assert b.data['gradients']==[second] and '#334455' in b.data['colors']
 assert snapshot()==orig
 print('PASS: save, deduplicate, reload, edit, rollback, remove, preserve swatches and desktop')
 with patch.object(d['Gtk'],'AboutDialog') as dialog:
  d['Picker'].about(Mock())
  props=dialog.call_args.kwargs
  assert props['website']=='https://ko-fi.com/ninoleto'
  assert 'Ko-fi' in props['website_label']
  assert 'https://github.com/ninoleto' in props['authors'][0]
  assert props['version']==d['VERSION']
  dialog.return_value.run.assert_called_once()
  dialog.return_value.destroy.assert_called_once()
 print('PASS: About dialog configuration and donation URL')
 from types import MethodType
 P=d['Picker']
 b.update_preset('#DE3465',True)
 for mode in ('horizontal','vertical'):
  ui=Mock()
  for fn in ('switch','select','sync','preset','load_gradient','load_swatch','current_mode','edit','revert'):
   setattr(ui,fn,MethodType(getattr(P,fn),ui))
  ui.bg=b
  ui.busy=False
  ui.hsv=[0,0,0]
  ui.areas=ui.spins=[]
  ui.solid_colors=['#FFFFFF']*2
  ui.gradient_colors=['#000000']*2
  ui.ends=[Mock(),Mock()]
  ui.ends[0].set_active.side_effect=lambda v:setattr(ui.ends[0].get_active,'return_value',v)
  ui.tabs.set_visible_child_name.side_effect=lambda v:setattr(ui.tabs.get_visible_child_name,'return_value',v)
  ui.direction.set_active_id.side_effect=lambda v:setattr(ui.direction.get_active_id,'return_value',v)
  ui.direction.set_active_id(mode)
  ui.tabs.set_visible_child_name('gradient')
  for i,color in enumerate(['#334455','#DE3465']):
   assert color in b.data['colors']
   ui.ends[0].set_active(i==0)
   ui.switch()
   ui.load_swatch(color)
   assert ui.index==i and ui.current_mode()==mode
  expected=[mode,'#334455','#DE3465']
  assert ui.preset()==expected
  ui.tabs.set_visible_child_name('solid')
  ui.switch()
  ui.load_swatch('#008080')
  assert ui.preset()=='#008080'
  ui.applybtn.set_label.assert_called_with('Apply color')
  ui.tabs.set_visible_child_name('gradient')
  ui.switch()
  assert ui.preset()==expected and ui.index==1
  ui.applybtn.set_label.assert_called_with('Apply gradient')
  ui.edit(True)
  saved=d['Background']().data['gradients']
  assert expected in saved
  ui.load_gradient(saved[-1])
  assert ui.preset()==expected and ui.index==0
  ui.load_swatch('#252525')
  assert saved[-1]==expected
  ui.tabs.set_visible_child_name('solid')
  ui.switch()
  assert ui.preset()=='#008080'
 assert snapshot()==orig
 print('PASS: two saved swatches, both directions, independent tab drafts, save and reload, preview only')
 for fn in ('refresh_desktop','load_desktop','read_background'):
  setattr(ui,fn,MethodType(getattr(P,fn),ui))
 for mode in ('solid','horizontal','vertical'):
  b.apply('#102030','#ABCDEF',mode)
  before=snapshot()
  ui.load_desktop()
  assert ui.preset()==('#102030' if mode=='solid' else [mode,'#102030','#ABCDEF'])
  assert snapshot()==before
  ui.desktop_stack.set_visible_child_name.assert_called_with('color')
 s.set_string('picture-uri','file:///test.png')
 s.set_string('picture-options','zoom')
 s.apply()
 before=snapshot()
 draft=ui.preset()
 ui.load_desktop()
 ui.desktop_stack.set_visible_child_name.assert_called_with('image')
 ui.desktop_button.set_sensitive.assert_called_with(False)
 assert snapshot()==before and ui.preset()==draft
 print('PASS: load desktop color and both gradients without applying, wallpaper handling')

import os,tempfile,runpy,json,random
with tempfile.TemporaryDirectory() as t:
 os.environ.update(HOME=t,XDG_CONFIG_HOME=t,GSETTINGS_BACKEND='memory')
 d=runpy.run_path('release/usr/bin/gnome-solid-color',run_name='testpicker')
 bg=d['Background']
 state=d['STATE']
 state.parent.mkdir(parents=True)
 state.write_text(json.dumps({'colors':['#123456','#008080']}))
 old={'picture-uri':'file:///abc.jpg','picture-options':'zoom','picture-uri-dark':'file:///xyz.jpg'}
 bg.__init__.__globals__['legacy']=lambda k,f: ['#FFFFFF','#123456'] if f=='as' else json.dumps(old)
 b=bg()
 assert b.data['colors']==['#123456','#FFFFFF']
 assert b.data['wallpaper']==old
 s=b.settings
 s.set_string('picture-options','none');s.apply()
 b.apply('#008080');b.apply()
 assert s.get_string('picture-uri-dark')=='file:///xyz.jpg'
 s.set_string('picture-uri','file:///light.png');s.apply()
 b.apply('#000000')
 b.apply('#ABCDEF')
 assert s.get_string('primary-color')=='#ABCDEF'
 assert s.get_string('picture-options')=='none'
 b=bg()
 b.apply()
 assert b.settings.get_string('picture-uri')=='file:///light.png'
 for _ in range(50000):
  c=[random.randrange(256) for _ in range(3)]
  assert list(d['rgb'](d['hexcode'](d['to_hsv'](c))))==c
 assert d['to_hsv']((0,0,0),0.7)[0]==0.7
 import cairo
 for kind,w in [('square',310),('hue',34)]:
  surface=cairo.ImageSurface(cairo.FORMAT_ARGB32,w,310)
  d['gradient'](cairo.Context(surface),kind,w,310,[0.58,0.6,0.85])
  surface.write_to_png(kind+'.png')
 assert d['Gdk'].EventMask.BUTTON1_MOTION_MASK
 print('PASS: migration, deduplication, settings, backup/restore, color conversions, rendering')

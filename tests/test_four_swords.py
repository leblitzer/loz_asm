"""Focused 6502 CPU tests, not a complete NES emulator.
Run after build_four_swords.py with py65 installed.
"""
from pathlib import Path
import re,sys
from py65.devices.mpu6502 import MPU
root=Path(__file__).resolve().parent.parent
syms={}
for line in (root/'obj/four-swords.dbg').read_text().splitlines():
 if not line.startswith('sym\t'):continue
 a=re.search(r'name="([^"]+)"',line); v=re.search(r'val=0x([0-9A-Fa-f]+)',line)
 if a and v:syms.setdefault(a[1],int(v[1],16))
raw=(root/'bin/Z-four-swords.bin').read_bytes()
def cpu():
 c=MPU()
 c.memory[0xC000:0x10000]=raw[7*0x4000:]
 c.memory[0x8000:0xC000]=raw[5*0x4000:6*0x4000]
 ram_len=int(re.search(r'name="BANK_01_CODE",start=0x[0-9A-Fa-f]+,size=0x([0-9A-Fa-f]+)',(root/'obj/four-swords.dbg').read_text())[1],16)
 c.memory[0x6C90:0x6C90+ram_len]=raw[0x6500:0x6500+ram_len]
 return c
def call(c,name,x=0,y=0):
 c.x=x;c.y=y;c.sp=0xff;c.pc=syms[name];c.stPushWord(0x0fff)
 for i in range(100000):
  if c.pc==0x1000:
   assert c.sp==0xff
   return i
  c.step()
 raise RuntimeError(f'{name} failed to return: PC={c.pc:04x}')
def setup(c,dir,st=2,timer=8):
 m=c.memory
 m[0x70]=0x78;m[0x84]=0x80;m[0x98]=dir;m[0xAC+13]=st
 m[0x3D0+13]=timer;m[0x657]=1
 for i in range(0x200,0x300,4):m[i]=0xf8
def draw(c,dir,state=2,timer=8):
 setup(c,dir,state,timer)
 call(c,'UpdateFourWaySword',13)
 m=c.memory
 sprites=[tuple(m[i:i+4]) for i in range(0x260,0x300,4) if m[i]!=0xf8]
 return sprites
for direction in [1,2,4,8]:
 c=cpu();sprites=draw(c,direction)
 print('Facing',direction,'sprites',sprites)
 assert len(sprites)==6,(direction,sprites)
 assert c.memory[0x98]==direction and c.memory[0x98+13]==direction
 assert c.memory[0x3D0+13]==7
 # Two vertical (one each), four horizontal (two each)
 assert sum(t==0x20 for _,t,_,_ in sprites)==2
 assert sum(t in (0x82,0x84) for _,t,_,_ in sprites)==4
 for label,center in [('right',(0x78+11+8+8,0x80+3+6)),('left',(0x78-11+8-8,0x80+3+6)),('up',(0x78-1+6,0x80-10+8-8)),('down',(0x78+1+6,0x80+13+8+8)),('far',(0x20,0x30))]:
  c2=cpu();setup(c2,direction);m=c2.memory
  # The primary slot after original render is saved/restored even if an extra hits.
  m[0x70+13]=0x55;m[0x84+13]=0x66;m[0x98+13]=direction
  m[2],m[3]=center;m[0x485+1]=0x40;m[0x34F+1]=1
  m[0x70+1],m[0x84+1]=center
  call(c2,'CheckMonsterSwordCollision',1,13)
  print(' ',label,'hp',m[0x485+1],'collision',m[6], 'shove',m[0xc0+1])
  assert m[0x485+1]==(0x40 if label=='far' else 0x30)
  assert m[0xC0+1]=={'right':0x81,'left':0x82,'up':0x88,'down':0x84,'far':0}[label]
  assert (m[0x70+13],m[0x84+13],m[0x98])==(0x55,0x66,direction)
# No sword animation before extension and one timer step per frame.
for state,sprite_count in [(0,0),(1,0),(3,6),(4,6),(5,0)]:
 c=cpu();v=draw(c,1,state,2);assert len(v)==sprite_count,(state,v)
# Wing the sword through the original Bank 5 entry point, then update
# until it becomes visible. No extra object slots should be occupied.
c=cpu();setup(c,1,0,0)
call(c,'WieldSword')
assert c.memory[0xAC+13]==1
assert c.memory[0x3D0+13]==5
for _ in range(5):call(c,'UpdateFourWaySword',13)
assert c.memory[0xAC+13]==2
assert c.memory[0x3D0+13]==8
assert all(c.memory[0xAC+i]==0 for i in [14,15,16,17,18])

# Full-health sword beam: only the primary direction launches a projectile.
for direction in [1,2,4,8]:
 c=cpu();setup(c,direction,3,2)
 c.memory[0x66F]=0x22;c.memory[0x670]=0xFF
 call(c,'UpdateFourWaySword',13)
 assert c.memory[0xAC+14]==0x10
 assert c.memory[0x98+14]==direction
 assert all(c.memory[0xAC+i]==0 for i in [15,16,17,18])
print('All CPU tests passed.')

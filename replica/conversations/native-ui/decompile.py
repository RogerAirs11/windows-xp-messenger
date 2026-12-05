"""Optional archival lab only: python decompile.py EXTRACTED_CLIENTS PRIVATE_OUTPUT . No executable is started.
Requires angr 10.0.8. Outputs function-local pseudocode (which has compiler/decompiler artifacts), not Yahoo source files.
"""
from pathlib import Path as P
import sys,logging,hashlib,json,gc
import angr
logging.getLogger('angr').setLevel(logging.ERROR)
W=P(sys.argv[1]);O=P(sys.argv[2]);O.mkdir(parents=True,exist_ok=True)
spec={
 'five':('YPager.exe','3310ec40b125eef71165d6c4ca41683d66bc1544a71570f80ccaa099cd41143b',[(0x47091d,0x4709b9,'menu_append'),(0x470a30,0x470a6a,'menu_measure')]),
 'eight':('YahooMessenger.exe','d3c89262eec09c40ec03fbc2c24cd00ed0e3ad42fde89c3534f84300be2a2855',[(0x6a9cd6,0x6a9f35,'menu_append'),(0x6aa028,0x6aa17a,'menu_measure')]),
 'eleven':('YahooMessenger.exe','22a9710b84873622eb1027552f3e7cc3e054ff367010149822f476a143556335',[(0x774aaa,0x774c1c,'tab_placement'),(0x772af8,0x772b3d,'tab_close_hit_box'),(0x772b3d,0x772d9f,'tab_pointer'),(0x7735eb,0x773724,'tab_wnd_messages'),(0x775c22,0x775d3f,'select_hidden_tab')])}
r={'tool':'angr '+angr.__version__,'purpose':'UI evidence only; VAs refer to preferred image base; proprietary binaries not included','clients':{}}
for name,(file,h,regions) in spec.items():
 path=W/(name+'-named/%MAINDIR%')/file;assert hashlib.sha256(path.read_bytes()).hexdigest()==h
 p=angr.Project(str(path),auto_load_libs=False,load_debug_info=False);base=p.loader.main_object.mapped_base
 for sym in p.loader.main_object.imports.values():
  t=sym.resolvedby
  if t and not p.is_hooked(t.rebased_addr):p.hook(t.rebased_addr,angr.SIM_PROCEDURES['stubs']['ReturnUnconstrained']())
 rec=r['clients'][name]={'exe':file,'sha256':h,'preferredBase':hex(base),'functions':{}}
 for a,e,k in regions:
  cfg=p.analyses.CFGFast(regions=[(a,e)],function_starts=[a],start_at_entry=False,force_complete_scan=False,force_smart_scan=False,function_prologues=False,symbols=False,indirect_calls_always_return=True,resolve_indirect_jumps=True,normalize=True,exceptions=False,eh_frame=False)
  f=cfg.kb.functions[a];dec=p.analyses.Decompiler(f,cfg=cfg.model);assert dec.codegen and dec.codegen.text;s=dec.codegen.text;(O/(name+'-'+k+'.c')).write_text(s);rec['functions'][k]={'va':hex(a),'rva':hex(a-base),'blocks':len(f.block_addrs_set),'pseudocodeLines':len(s.splitlines()),'pseudocodeSha256':hashlib.sha256(s.encode()).hexdigest()};print(name,k,rec['functions'][k]['blocks'],'blocks',flush=True)
 del p,cfg,f,dec;gc.collect()
(O/'ui-evidence.json').write_text(json.dumps(r,indent=2))

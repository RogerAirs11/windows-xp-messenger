"""Verify the two literal display strings passed to the 11.5 picker, rather than guessing from the language file.
Usage: python page_labels.py EXTRACTED_CLIENTS [manifest.json] (pefile, capstone); x86 user-interface read-only inspection.
"""
import hashlib,json,sys,struct as S
from pathlib import Path as P
import pefile,capstone as C
D=P(sys.argv[1])/'eleven-named/%MAINDIR%';exe=D/'YahooMessenger.exe';res=D/'resources/en-US/res_msgr.dll';h=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();assert h(exe)=='22a9710b84873622eb1027552f3e7cc3e054ff367010149822f476a143556335'
pe=pefile.PE(str(exe),fast_load=True);rp=pefile.PE(str(res),fast_load=True);rp.parse_data_directories(directories=[pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_RESOURCE']]);base=pe.OPTIONAL_HEADER.ImageBase;data=lambda a,n:pe.get_data(a-base,n);cs=C.Cs(C.CS_ARCH_X86,C.CS_MODE_32);cs.detail=True
getstr=lambda a:data(a,72).decode('utf-16le',errors='replace').split('\0')[0];where=0x557357;ins=list(cs.disasm(data(where,0x20),where));assert ins[0].mnemonic=='mov' and ins[0].op_str.startswith('eax, ');literal=ins[0].operands[1].imm;assert all(i.mnemonic=='push' and i.op_str=='eax' for i in ins[1:3]);assert getstr(literal)=='' and getstr(ins[3].operands[0].imm)=='ss' and getstr(ins[5].operands[0].imm)=='SetPageText';assert ins[-1].mnemonic=='ret' and ins[-1].op_str=='8';assert all('esp' not in i.op_str and 'ebp' not in i.op_str for i in ins[:7]);assert [next(cs.disasm(data(va,5),va)).operands[0].imm for va in [0x559368,0x5594fe]]==[where,where]
rt=next(x for x in rp.DIRECTORY_ENTRY_RESOURCE.entries if x.id==6);block=0xfb90//16+1;lang=next(x for x in rt.directory.entries if x.id==block).directory.entries[0];s=lang.data.struct;raw=rp.get_data(s.OffsetToData,s.Size);off=0;names={}
for i in range(16):
 n,=S.unpack_from('<H',raw,off);v=raw[off+2:off+2+n*2].decode('utf-16le');off+=2+n*2
 if v:names[hex((block-1)*16+i)]=v
m={'client':'11.5.0.228','exe_sha256':h(exe),'resource_dll_sha256':h(res),'en_US_RT_STRING_block':block,'resourceValues':names,'uiCallers':['0x559368','0x5594fe'],'wrapperVA':hex(where),'callback':getstr(ins[5].operands[0].imm),'format':getstr(ins[3].operands[0].imm),'literalVA':hex(literal),'actualArguments':[getstr(literal),getstr(literal)],'conclusion':'The callers load localized label resources; this exact wrapper ignores its incoming pair and pushes the same UTF-16 empty literal twice. It invokes SetPageText with two empty strings. Do not paint the resource names as headings. This is a static result for this build, not an authenticated runtime capture.'};print(json.dumps(m,indent=2));
if len(sys.argv)>2:P(sys.argv[2]).write_text(json.dumps(m,indent=2)+'\n')

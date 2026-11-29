"""Bounded ZIP32 STORE review. No extraction, network or code execution."""
import hashlib
import json
import re
import struct
import zlib
from decimal import Decimal

PROFILE = "urn:omi:profile:container-archive-review:0.1.0"
MIME = b"application/vnd.openmanuscript.omi+zip"
MANIFEST = "META-INF/manifest.json"
MAX_BYTES = 16*1024*1024
MAX_MEMBER = 8*1024*1024
MAX_ENTRIES = 256

class Rejected(Exception):
    def __init__(self, code, outcome="invalid"):
        self.code, self.outcome = code, outcome

def require(condition, code, outcome="invalid"):
    if not condition:
        raise Rejected(code,outcome)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def path_name(raw):
    try:
        name = raw.decode("ascii")
    except UnicodeError:
        raise Rejected("PATH_UNSUPPORTED")
    parts = name.split("/")
    require(0 < len(name) <= 240 and len(parts)<=16,"PATH_UNSAFE")
    for p in parts:
        require(re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9._-]{0,63}",p) and not p.endswith("."),"PATH_UNSAFE")
        require(p.split(".")[0].upper() not in {"CON","PRN","AUX","NUL",*(f"COM{i}" for i in range(1,10)),*(f"LPT{i}" for i in range(1,10))},"PATH_UNSAFE")
    return name

def unpack(fmt,data,off,limit):
    require(0<=off and off+struct.calcsize(fmt)<=limit,"ZIP_TRUNCATED")
    return struct.unpack_from(fmt,data,off)

def members(data):
    n=len(data)
    require(n>=22,"ZIP_TRUNCATED")
    sig,disk,cdisk,dc,count,csize,coff,comment=unpack("<4s4H2IH",data,n-22,n)
    require(sig==b"PK\x05\x06" and disk==cdisk==comment==0 and dc==count and count!=65535 and coff+csize==n-22,"ZIP_DIRECTORY_UNSUPPORTED")
    require(0<count<=MAX_ENTRIES,"RESOURCE_LIMIT","indeterminate")
    files,folded,intervals={},set(),[]
    pos=coff
    for _ in range(count):
        sig,made,need,flags,method,mt,md,crc,compressed,size,nl,extra,cl,diskstart,internal,external,local=unpack("<4s6H3I5H2I",data,pos,n-22)
        require(sig==b"PK\x01\x02","ZIP_CENTRAL_INVALID")
        require(need<=20 and flags in (0,2048) and method==0 and extra==cl==diskstart==0 and compressed==size,"ZIP_ENTRY_UNSUPPORTED")
        mode=external>>16
        require((mode&0o170000) in (0,0o100000) and not mode&0o111 and not external&0x10,"ZIP_MEMBER_TYPE_UNSAFE")
        require(size<=MAX_MEMBER,"RESOURCE_LIMIT","indeterminate")
        end=pos+46+nl
        require(end<=n-22,"ZIP_TRUNCATED")
        raw=data[pos+46:end]
        name=path_name(raw)
        low=name.lower()
        require(low not in folded,"PATH_COLLISION")
        folded.add(low)
        pos=end
        require(unpack("<4s5H3I2H",data,local,coff)==(b"PK\x03\x04",need,flags,method,mt,md,crc,compressed,size,nl,0),"ZIP_LOCAL_CENTRAL_MISMATCH")
        start=local+30+nl
        require(start+size<=coff and data[local+30:start]==raw,"ZIP_LOCAL_CENTRAL_MISMATCH")
        # memoryview avoids copying overlapping payloads before range validation.
        intervals.append((local,start+size,name,start,crc))
    require(pos==n-22,"ZIP_DIRECTORY_UNSUPPORTED")
    prev=0
    for local,end,name,start,crc in sorted(intervals):
        require(local==prev and end>local,"ZIP_MEMBER_OVERLAP_OR_GAP")
        prev=end
        payload=data[start:end]
        require(zlib.crc32(payload)==crc,"ZIP_CRC_MISMATCH")
        files[name]=payload
    require(prev==coff,"ZIP_MEMBER_OVERLAP_OR_GAP")
    for p in folded:
        parts=p.split("/")
        require(not any("/".join(parts[:i]) in folded for i in range(1,len(parts))),"PATH_FILE_DIRECTORY_CONFLICT")
    return files

def unique_object(pairs):
    obj={}
    for k,v in pairs:
        require(k not in obj,"JSON_DUPLICATE_MEMBER")
        obj[k]=v
    return obj

def bad_constant(_):
    raise Rejected("JSON_NUMBER_INVALID")

def decode(data,cap):
    require(len(data)<=cap,"RESOURCE_LIMIT","indeterminate")
    try:
        value=json.loads(data.decode("utf-8",errors="strict"),object_pairs_hook=unique_object,parse_float=Decimal,parse_constant=bad_constant)
        stack=[(value,0)]
        while stack:
            v,depth=stack.pop()
            require(depth<=128,"RESOURCE_LIMIT","indeterminate")
            if isinstance(v,str): v.encode("utf-8",errors="strict")
            elif isinstance(v,dict):
                stack.extend((x,depth+1) for x in v.keys())
                stack.extend((x,depth+1) for x in v.values())
            elif isinstance(v,list): stack.extend((x,depth+1) for x in v)
        return value
    except RecursionError:
        raise Rejected("RESOURCE_LIMIT","indeterminate")
    except (ValueError,UnicodeError,ArithmeticError):
        raise Rejected("JSON_INVALID")

def token(x):
    return isinstance(x,str) and 0<len(x)<=256 and bool(x.strip())

def keys(x,required,optional=()):
    return isinstance(x,dict) and set(required)<=set(x)<=set(required)|set(optional)

def review(data):
    try:
        require(isinstance(data,bytes),"BYTE_INPUT_REQUIRED")
        require(len(data)<=MAX_BYTES,"RESOURCE_LIMIT","indeterminate")
        files=members(data)
        require(MANIFEST in files,"MANIFEST_MISSING")
        m=decode(files[MANIFEST],256*1024)
        require(isinstance(m,dict),"MANIFEST_INVALID")
        require(m.get("profile")==PROFILE and m.get("containerVersion")=="0.1.0","PROFILE_UNSUPPORTED","quarantine")
        require(keys(m,["profile","containerVersion","manuscriptFormatVersion","manuscriptId","entries"]) and token(m.get("manuscriptId")) and m.get("manuscriptFormatVersion") in ("0.2.0","0.3.0") and isinstance(m.get("entries"),list),"MANIFEST_INVALID")
        require(len(m["entries"])<=MAX_ENTRIES-1,"RESOURCE_LIMIT","indeterminate")
        entries,assets={},{}
        for e in m["entries"]:
            require(keys(e,["path","role","mediaType","size","sha256"],["assetId"]),"MANIFEST_ENTRY_INVALID")
            p,role=e["path"],e["role"]
            require(token(p) and p!=MANIFEST and p not in entries and p in files,"MANIFEST_PATH_MISMATCH")
            entries[p]=e
            require(token(e["mediaType"]) and isinstance(e["sha256"],str) and re.fullmatch(r"[a-f0-9]{64}",e["sha256"]) and type(e["size"]) is int and e["size"]>=0,"MANIFEST_ENTRY_INVALID")
            require(e["size"]==len(files[p]) and e["sha256"]==sha(files[p]),"PAYLOAD_INTEGRITY_MISMATCH")
            if role=="mimetype":
                require(p=="META-INF/mimetype" and e["mediaType"]=="text/plain" and files[p]==MIME,"MIMETYPE_MISMATCH")
            elif role=="manuscript":
                require(p=="manuscript/document.json" and e["mediaType"]=="application/json","DOCUMENT_ROLE_MISMATCH")
            elif role=="asset":
                aid=e.get("assetId")
                require(p.startswith("media/") and token(aid) and aid not in assets,"ASSET_BINDING_INVALID")
                assets[aid]=e
            elif role=="opaque":
                require(p.startswith("extensions/"),"OPAQUE_PATH_INVALID")
            else: raise Rejected("ROLE_UNSUPPORTED")
            require(role=="asset" or "assetId" not in e,"ASSET_BINDING_INVALID")
        require(set(entries)==set(files)-{MANIFEST},"MANIFEST_COVERAGE_MISMATCH")
        require(entries.get("META-INF/mimetype",{}).get("role")=="mimetype" and entries.get("manuscript/document.json",{}).get("role")=="manuscript","REQUIRED_PAYLOAD_MISSING")
        d=decode(files["manuscript/document.json"],2*1024*1024)
        v=m["manuscriptFormatVersion"]
        require(isinstance(d,dict) and isinstance(d.get("omi"),dict) and d["omi"].get("format")=="manuscript" and d["omi"].get("version")==v and d.get("id")==m["manuscriptId"] and d.get("schema")==f"https://openmanuscript.org/schemas/omi-manuscript-{v[:3]}.schema.json","DOCUMENT_BINDING_MISMATCH")
        require(isinstance(d.get("assets",[]),list),"ASSET_BINDING_INVALID")
        bound=set()
        for a in d.get("assets",[]):
            require(isinstance(a,dict) and token(a.get("id")) and a["id"] not in bound and a["id"] in assets and "uri" not in a,"ASSET_BINDING_INVALID")
            e=assets[a["id"]]
            bound.add(a["id"])
            require(a.get("mediaType")==e["mediaType"],"ASSET_BINDING_MISMATCH")
            if "size" in a: require(type(a["size"]) is int and a["size"]==e["size"],"ASSET_BINDING_MISMATCH")
            if "checksum" in a:
                q=a["checksum"]
                require(isinstance(q,dict) and q.get("algorithm")=="sha256" and q.get("value")==e["sha256"],"ASSET_BINDING_MISMATCH")
        require(bound==set(assets),"ASSET_BINDING_MISMATCH")
        return {"outcome":"valid-within-scope","code":"ARCHIVE_BYTE_REVIEW_PASSED","memberCount":len(files)}
    except Rejected as e:
        return {"outcome":e.outcome,"code":e.code}

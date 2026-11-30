"""Bounded style-declaration cascade for native exchange review, not a renderer."""
import importlib.util
import json
import sys
from pathlib import Path

_spec=importlib.util.spec_from_file_location("body",Path(__file__).with_name("extract-exchange-body.py"))
body=importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(body)
W,O,T,X=body.W,body.O,body.T,body.X
S="{urn:oasis:names:tc:opendocument:xmlns:style:1.0}"
FO="{urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0}"
PROFILE="urn:omi:profile:native-style-declarations:0.1.0"
MAX_STYLES,MAX_RECORDS,MAX_CHAIN=512,4096,32


def observe(data,fmt):
    base=body.extract(data,fmt)
    diag={"PARTIAL_STYLE_SCOPE","VISUAL_BIDI_NOT_ASSESSED","FONT_SELECTION_NOT_ASSESSED",
          "TABLE_AND_NUMBERING_STYLE_CASCADE_NOT_ASSESSED"}
    styles,defaults,records={},{},[]
    total=0

    def bound(value):
        nonlocal total
        total+=len(value)
        if len(value)>65536 or total>1000000:
            raise body.ReviewError("RESOURCE_LIMIT")
        return value

    def register(key,parent,props,origin):
        if not key[1]:
            diag.add("MISSING_STYLE_ID")
            return
        if key in styles:
            raise body.ReviewError("DUPLICATE_STYLE_ID")
        if len(styles)>=MAX_STYLES:
            raise body.ReviewError("RESOURCE_LIMIT")
        styles[key]=(parent,props,origin)

    def chain(key):
        found=[]
        seen=set()
        while key:
            if key in seen:
                diag.add("STYLE_INHERITANCE_CYCLE")
                return None
            if len(found)>=MAX_CHAIN:
                diag.add("STYLE_CHAIN_LIMIT")
                return None
            seen.add(key)
            if key not in styles:
                diag.add("MISSING_STYLE_REFERENCE")
                return None
            parent,props,origin=styles[key]
            found.append((origin,props))
            key=parent
        return list(reversed(found))

    def add_record(text,layers,scope):
        if len(records)>=MAX_RECORDS:
            raise body.ReviewError("RESOURCE_LIMIT")
        values={}
        sources={}
        unresolved=set()
        for origin,props in layers:
            if props is None:
                unresolved.add("style-chain")
                continue
            for key,value in props.items():
                # Word style toggles are not ordinary replacement values.
                if key.startswith("toggle:"):
                    unresolved.add(key[7:])
                    values.pop(key[7:],None)
                    sources.pop(key[7:],None)
                    continue
                values[key]=value
                sources[key]=origin
                unresolved.discard(key)
        record=dict(scope=scope,text=bound(text),declarations=values,sources=sources,
                    unresolved=sorted(unresolved))
        bound(json.dumps(record,ensure_ascii=False))
        records.append(record)

    def word_props(node,style=False):
        result={}
        if node is None:
            return result
        for prop in node:
            tag=prop.tag
            name=tag.removeprefix(W)
            val=prop.get(W+"val")
            if tag==W+"lang":
                for k in ("val","eastAsia","bidi"):
                    if prop.get(W+k) is not None:
                        result["language:"+k]=bound(prop.get(W+k))
            elif tag in {W+n for n in ("b","i","bCs","iCs","strike","dstrike","rtl","bidi")}:
                raw=val if val is not None else "true"
                if raw not in ("1","0","true","false","on","off"):
                    diag.add("UNSUPPORTED_BOOLEAN")
                    continue
                key=("toggle:" if style and name in ("b","i","bCs","iCs","strike","dstrike") else "")+name
                result[key]=raw in ("1","true","on")
            elif tag in {W+n for n in ("u","vertAlign","sz","szCs","jc")} and val is not None:
                result[name]=bound(val)
        return result

    def word_style_props(node):
        return {**word_props(node.find(W+"pPr"),True),**word_props(node.find(W+"rPr"),True)}

    def word_ref(node,path):
        n=node.find(path)
        return n.get(W+"val") if n is not None else None

    if fmt=="docx":
        parts=body.package(data,["word/document.xml"],["word/styles.xml","word/_rels/document.xml.rels"])
        root=body.xml(parts["word/document.xml"]).find(W+"body")
        # Only the canonical internal relationship is supported. An unrelated styles.xml
        # member must not silently become evidence of the active style cascade.
        relns="{http://schemas.openxmlformats.org/package/2006/relationships}"
        reltype="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles"
        rels=body.xml(parts["word/_rels/document.xml.rels"]) if "word/_rels/document.xml.rels" in parts else None
        refs=[] if rels is None else [n for n in rels if n.tag==relns+"Relationship" and n.get("Type")==reltype]
        linked=rels is not None and rels.tag==relns+"Relationships" and len(refs)==1 and refs[0].get("Target")=="styles.xml" and refs[0].get("TargetMode","Internal")=="Internal"
        if linked and "word/styles.xml" in parts:
            sr=body.xml(parts["word/styles.xml"])
            if sr.tag!=W+"styles":
                raise body.ReviewError("INVALID_STYLE_ROOT")
            defaults["doc"]=word_props(sr.find(W+"docDefaults/"+W+"rPrDefault/"+W+"rPr"))
            defaults["doc"].update(word_props(sr.find(W+"docDefaults/"+W+"pPrDefault/"+W+"pPr")))
            for st in sr.findall(W+"style"):
                family,ident=st.get(W+"type"),st.get(W+"styleId")
                if family not in ("paragraph","character"):
                    continue
                parent=word_ref(st,W+"basedOn")
                register((family,ident),(family,parent) if parent else None,word_style_props(st),"word-style:"+str(ident))
                if st.get(W+"default") in ("1","true","on"):
                    if family in defaults:
                        raise body.ReviewError("DUPLICATE_DEFAULT_STYLE")
                    defaults[family]=ident
        else:
            diag.add("WORD_STYLE_PART_NOT_RESOLVED")
        diag.add("WORD_STYLE_TOGGLES_NOT_RESOLVED")
        for p in root.iter(W+"p"):
            pid=word_ref(p,W+"pPr/"+W+"pStyle") or defaults.get("paragraph")
            pl=[("word-document-default",defaults.get("doc",{}))]
            if pid:
                pl+=chain(("paragraph",pid)) or [("unresolved",None)]
            if not linked:
                pl.append(("unresolved",None))
            # Paragraph direction/alignment is separate from the paragraph mark's rPr.
            pl.append(("word-direct-paragraph",word_props(p.find(W+"pPr"))))
            for run in p.findall(W+"r"):
                cid=word_ref(run,W+"rPr/"+W+"rStyle")
                layers=list(pl)
                if cid:
                    layers+=chain(("character",cid)) or [("unresolved",None)]
                layers.append(("word-direct-run",word_props(run.find(W+"rPr"))))
                add_record("".join(n.text or "" for n in run.findall(W+"t")),layers,"run")
        diag.add("WORD_NON_DIRECT_RUNS_NOT_ASSESSED")
    elif fmt=="odt":
        parts=body.package(data,["content.xml"],["styles.xml"])
        root=body.xml(parts["content.xml"])
        other=body.xml(parts["styles.xml"]) if "styles.xml" in parts else None
        allowed={FO+n for n in ("language","country","font-weight","font-style","text-align")}
        allowed|={S+n for n in ("language-asian","country-asian","language-complex","country-complex",
                               "font-weight-asian","font-weight-complex","font-style-asian","font-style-complex",
                               "writing-mode","text-position","text-underline-style","text-line-through-style")}
        def od_props(st):
            out={}
            for node in st:
                if node.tag in (S+"text-properties",S+"paragraph-properties"):
                    for k,v in node.attrib.items():
                        if k in allowed:
                            out[k.split("}")[-1]]=bound(v)
            return out
        for document in (other,root):
            if document is None:
                continue
            for section in (O+"styles",O+"automatic-styles"):
                group=document.find(section)
                if group is None:
                    continue
                for st in group:
                    family=st.get(S+"family")
                    if family not in ("paragraph","text"):
                        continue
                    if st.tag==S+"default-style":
                        if family in defaults:
                            raise body.ReviewError("DUPLICATE_DEFAULT_STYLE")
                        defaults[family]=od_props(st)
                    elif st.tag==S+"style":
                        ident=st.get(S+"name")
                        parent=st.get(S+"parent-style-name")
                        register((family,ident),(family,parent) if parent else None,od_props(st),"odt-style:"+str(ident))
        def walk(n,layers,depth=0):
            if depth>body.MAX_DEPTH:
                raise body.ReviewError("RESOURCE_LIMIT")
            own=list(layers)
            family="paragraph" if n.tag in (T+"p",T+"h") else "text" if n.tag==T+"span" else None
            if n.tag==T+"a" and n.get(T+"style-name"):
                diag.add("ODT_LINK_STYLE_NOT_ASSESSED")
            if family:
                if family=="paragraph":
                    own=[("odt-default-paragraph",defaults.get("paragraph",{}))]
                ident=n.get(T+"style-name")
                if ident:
                    own+=chain((family,ident)) or [("unresolved",None)]
            if n.get(X+"lang") is not None:
                own.append(("xml-language",{"xml:lang":bound(n.get(X+"lang"))}))
            if n.text:
                add_record(n.text,own,"text")
            for child in n:
                if child.tag in (T+"span",T+"a"):
                    walk(child,own,depth+1)
                else:
                    diag.add("ODT_OTHER_INLINE_CONTENT_NOT_ASSESSED")
                if child.tail:
                    add_record(child.tail,own,"text")
        main=root.find(O+"body/"+O+"text")
        for p in main.iter():
            if p.tag in (T+"p",T+"h"):
                walk(p,[])
        diag.add("ODT_ANCESTOR_AND_TABLE_STYLE_CONTEXT_NOT_ASSESSED")
    else:
        root=body.xml(data)
        def walk(n,layers,depth=0):
            if depth>body.MAX_DEPTH:
                raise body.ReviewError("RESOURCE_LIMIT")
            own=list(layers)
            p={}
            if n.get(X+"lang") is not None:
                p["xml:lang"]=bound(n.get(X+"lang"))
            if n.get("dir") is not None:
                p["direction"]=bound(n.get("dir"))
            if n.tag in ("bold","italic","underline","strike","sup","sub","monospace"):
                p["mark:"+n.tag]=True
            if p:
                own.append(("jats-element:"+n.tag,p))
            if n.text:
                add_record(n.text,own,"text")
            for child in n:
                walk(child,own,depth+1)
                if child.tail:
                    add_record(child.tail,own,"text")
        walk(root,[])
        diag.add("JATS_CSS_AND_STYLED_CONTENT_NOT_ASSESSED")
    return dict(profile=PROFILE,format=fmt,sourceDigest=base["sourceDigest"],coverage="partial",
                records=records,diagnostics=sorted(diag))


def main():
    if len(sys.argv)!=3:
        print(json.dumps({"code":"USAGE"}))
        return 2
    try:
        with Path(sys.argv[2]).open("rb") as stream:
            data=stream.read(body.MAX_BYTES+1)
        print(json.dumps(observe(data,sys.argv[1]),ensure_ascii=True))
        return 0
    except body.ReviewError as e:
        print(json.dumps({"code":str(e)}))
        return 1
    except OSError:
        print(json.dumps({"code":"INPUT_UNAVAILABLE"}))
        return 1


if __name__=="__main__":
    sys.exit(main())

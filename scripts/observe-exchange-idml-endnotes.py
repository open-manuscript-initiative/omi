"""Partial IDML endnote relationship observation; not an IDML writer."""
import hashlib
import importlib.util
import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

spec=importlib.util.spec_from_file_location("idml",Path(__file__).with_name("observe-exchange-idml.py"))
idml=importlib.util.module_from_spec(spec)
spec.loader.exec_module(idml)
body=idml.body
P=idml.P
PROFILE="urn:omi:profile:native-idml-endnote-observation:0.1.0"
MAX=256

def fail(code):
    raise body.ReviewError(code)

def parse(raw):
    # Reuse bounded XML security preflight, then retain processing instructions
    # so ACE markers and unknown inline events are not silently discarded.
    body.xml(raw)
    root=ET.fromstring(raw.decode("utf-8-sig"),parser=ET.XMLParser(target=ET.TreeBuilder(insert_pis=True,insert_comments=True)))
    if any(n.get(body.X+"base") is not None for n in root.iter()):
        fail("UNSUPPORTED_XML_BASE")
    return root

def observe(data):
    if not isinstance(data,bytes) or len(data)>body.MAX_BYTES:
        fail("RESOURCE_LIMIT")
    initial=body.package(data,["mimetype","designmap.xml"])
    if initial["mimetype"]!=idml.MIME:
        fail("INVALID_PACKAGE_TYPE")
    design=parse(initial["designmap.xml"])
    if design.tag!="Document":
        fail("INVALID_DESIGNMAP_ROOT")
    declarations=[]
    paths=set()
    for node in design:
        if node.tag not in (P+"Story",P+"Spread",P+"MasterSpread"):
            continue
        kind=node.tag[len(P):]
        path=node.get("src")
        if not idml.part_path(kind,path) or path in paths:
            fail("INVALID_OR_DUPLICATE_IDML_PART")
        paths.add(path)
        declarations.append((kind,path))
    parts=body.package(data,[p for _,p in declarations])
    ids=set()
    stories={}
    sources={}
    ranges={}
    frames=[]
    diagnostics={"PARTIAL_ENDNOTE_SCOPE","NATIVE_NUMBERING_AND_RENDERING_NOT_VERIFIED",
                 "COMPLETE_STORY_SEMANTICS_NOT_ASSESSED","NATIVE_STANDARD_VALIDATION_NOT_RUN"}
    def identity(node):
        ident=node.get("Self")
        if not ident or len(ident)>256 or ident in ids:
            fail("DUPLICATE_OR_MISSING_IDML_ID")
        ids.add(ident)
        if len(ids)>MAX*4:
            fail("RESOURCE_LIMIT")
        return ident
    def reference(node,key):
        value=node.get(key)
        if value in ("n","",None):
            return None
        if len(value)>256:
            fail("RESOURCE_LIMIT")
        return value
    def add(mapping,key,row):
        if len(mapping)>=MAX:
            fail("RESOURCE_LIMIT")
        mapping[key]=row

    def lexical(node):
        # Only selected plain ranges. ACE markers are counted separately;
        # unsupported events invalidate the lexical digest, not the relation.
        chunks=[]
        markers=[]
        complete=True
        def walk(n):
            nonlocal complete
            if n.tag==ET.ProcessingInstruction:
                tokens=(n.text or "").split()
                if len(tokens)==2 and tokens[0]=="ACE" and tokens[1].isdigit() and len(tokens[1])<=4:
                    markers.append(tokens[1])
                else:
                    complete=False
                return
            if n.tag=="Content":
                chunks.append(n.text or "")
                for c in n:
                    if c.tag!=ET.ProcessingInstruction:
                        complete=False
                    else:
                        walk(c)
                    chunks.append(c.tail or "")
                return
            if n.tag=="Br" and not len(n):
                chunks.append("\n")
                return
            if n.tag not in ("EndnoteRange","ParagraphStyleRange","CharacterStyleRange"):
                complete=False
                return
            if (n.text or "").strip():
                complete=False
            for c in n:
                if c.tag=="Properties":
                    # Properties can carry style declarations; not lexical.
                    pass
                else:
                    walk(c)
                if (c.tail or "").strip():
                    complete=False
        walk(node)
        text="".join(chunks)
        if len(text)>body.MAX_TEXT or len(markers)>MAX:
            fail("RESOURCE_LIMIT")
        return dict(textDigest="sha256:"+hashlib.sha256(text.encode()).hexdigest() if complete else None,
                    textLength=len(text) if complete else None,aceMarkers=markers,lexicalComplete=complete)

    for kind,path in declarations:
        root=parse(parts[path])
        if root.tag!=P+kind or len(root.findall(kind))!=1:
            fail("INVALID_IDML_PART_STRUCTURE")
        node=root.find(kind)
        ident=identity(node)
        if kind=="Story":
            endstory=node.get("IsEndnoteStory","false") in ("true","1")
            if node.get("IsEndnoteStory","false") not in ("true","false","0","1"):
                diagnostics.add("UNKNOWN_ENDNOTE_STORY_FLAG")
            add(stories,ident,dict(id=ident,endnoteStory=endstory))
            parents={c:p for p in node.iter() for c in p}
            for event in node.iter():
                if event.tag not in ("Endnote","EndnoteRange"):
                    continue
                key=identity(event)
                ancestors=[]
                current=parents.get(event)
                while current is not None:
                    ancestors.append(current.tag)
                    current=parents.get(current)
                if any(t in ("Footnote","Endnote","EndnoteRange") for t in ancestors):
                    diagnostics.add("NESTED_ENDNOTE_EVENT")
                if event.tag=="Endnote":
                    if endstory:
                        diagnostics.add("SOURCE_IN_ENDNOTE_STORY")
                    if not ancestors or ancestors[0]!="CharacterStyleRange":
                        diagnostics.add("UNASSESSED_SOURCE_CONTEXT")
                    add(sources,key,dict(id=key,storyId=ident,targetRangeId=reference(event,"EndnoteTextRange")))
                else:
                    if not endstory:
                        diagnostics.add("RANGE_OUTSIDE_ENDNOTE_STORY")
                    if not ancestors or ancestors[0] not in ("ParagraphStyleRange","CharacterStyleRange"):
                        diagnostics.add("UNASSESSED_RANGE_CONTEXT")
                    value=lexical(event)
                    if not value["lexicalComplete"]:
                        diagnostics.add("RANGE_LEXICAL_CONTENT_UNASSESSED")
                    add(ranges,key,dict(id=key,storyId=ident,sourceEndnoteId=reference(event,"SourceEndnote"),**value))
        else:
            for item in node.iter("EndnoteTextFrame"):
                key=identity(item)
                if len(frames)>=MAX:
                    fail("RESOURCE_LIMIT")
                frames.append(dict(id=key,spreadId=ident,storyId=reference(item,"ParentStory"),
                                   previous=reference(item,"PreviousTextFrame"),next=reference(item,"NextTextFrame")))
    linked=[]
    for key,source in sources.items():
        target=ranges.get(source["targetRangeId"])
        if target is None:
            diagnostics.add("UNRESOLVED_ENDNOTE_RANGE")
        elif target["sourceEndnoteId"]!=key:
            diagnostics.add("NONRECIPROCAL_ENDNOTE_LINK")
        elif not stories[target["storyId"]]["endnoteStory"] or stories[source["storyId"]]["endnoteStory"]:
            diagnostics.add("INVALID_ENDNOTE_STORY_ROLE")
        else:
            linked.append(dict(sourceId=key,rangeId=target["id"],sourceStoryId=source["storyId"],targetStoryId=target["storyId"]))
    for key,target in ranges.items():
        source=sources.get(target["sourceEndnoteId"])
        if source is None:
            diagnostics.add("ORPHAN_ENDNOTE_RANGE")
        elif source["targetRangeId"]!=key:
            diagnostics.add("NONRECIPROCAL_ENDNOTE_LINK")
    frame_map={f["id"]:f for f in frames}
    for f in frames:
        story=stories.get(f["storyId"])
        if story is None or not story["endnoteStory"]:
            diagnostics.add("INVALID_ENDNOTE_FRAME_STORY")
        for direction,reverse in (("next","previous"),("previous","next")):
            neighbor=f[direction]
            if neighbor is None:
                continue
            other=frame_map.get(neighbor)
            if other is None or other[reverse]!=f["id"] or other["storyId"]!=f["storyId"]:
                diagnostics.add("INCONSISTENT_ENDNOTE_FRAME_THREAD")
        visited=set()
        current=f["id"]
        while current in frame_map:
            if current in visited:
                diagnostics.add("ENDNOTE_FRAME_THREAD_CYCLE")
                break
            visited.add(current)
            current=frame_map[current]["next"]
    for s in stories.values():
        if s["endnoteStory"] and not any(f["storyId"]==s["id"] for f in frames):
            diagnostics.add("ENDNOTE_STORY_WITHOUT_OBSERVED_FRAME")
    report=dict(profile=PROFILE,outcome="indeterminate",coverage="partial",sourceDigest=idml.digest(data),
                stories=list(stories.values()),sources=list(sources.values()),ranges=list(ranges.values()),
                reciprocalLinks=linked,frames=frames,diagnostics=sorted(diagnostics))
    if len(json.dumps(report,ensure_ascii=True))>1000000:
        fail("RESOURCE_LIMIT")
    return report

def main():
    if len(sys.argv)!=2:
        print(json.dumps({"code":"USAGE"}))
        return 2
    try:
        with Path(sys.argv[1]).open("rb") as stream:
            report=observe(stream.read(body.MAX_BYTES+1))
        print(json.dumps(report,ensure_ascii=True))
        return 0
    except body.ReviewError as exc:
        print(json.dumps({"code":str(exc)}))
        return 1
    except OSError:
        print(json.dumps({"code":"INPUT_UNAVAILABLE"}))
        return 1

if __name__=="__main__":
    sys.exit(main())

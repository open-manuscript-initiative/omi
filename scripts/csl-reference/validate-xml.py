"""Parse and normalize bounded CSL XML before handing it to citeproc-js.

Do not remove markup using string replacement: that can create new tokens.
Reject declarations and processing instructions, and serialize the parsed tree.
"""
import sys
from xml.etree import ElementTree as ET

MAX_BYTES=512*1024
MAX_NODES=20000
MAX_DEPTH=128
NS="http://purl.org/net/xbiblio/csl"
Q="{"+NS+"}"
XML="{http://www.w3.org/XML/1998/namespace}"

class Invalid(Exception):
    pass

class SafeTree(ET.TreeBuilder):
    def __init__(self):
        super().__init__()
        self.depth=0
        self.count=0

    def start(self,tag,attrs):
        self.depth+=1
        self.count+=1
        if self.depth>MAX_DEPTH or self.count>MAX_NODES:
            raise Invalid("RESOURCE_LIMIT")
        if not tag.startswith(Q) or any("}" in k and not k.startswith(XML) for k in attrs):
            raise Invalid("UNSAFE_CSL_XML")
        return super().start(tag,attrs)

    def end(self,tag):
        self.depth-=1
        return super().end(tag)

    def doctype(self,*args):
        raise Invalid("UNSAFE_CSL_XML")

    def pi(self,*args):
        raise Invalid("UNSAFE_CSL_XML")

def normalize(raw,kind):
    if not raw or len(raw)>MAX_BYTES:
        raise Invalid("RESOURCE_LIMIT")
    text=raw.decode("utf-8-sig",errors="strict")
    # Conservative preflight before parsing any possible internal subset.
    if "<!DOCTYPE" in text or "<!ENTITY" in text or "<![CDATA[" in text or "\x00" in text:
        raise Invalid("UNSAFE_CSL_XML")
    root=ET.fromstring(text,parser=ET.XMLParser(target=SafeTree()))
    if kind in ("style","note-style"):
        if (root.tag!=Q+"style" or root.get("class")!=("note" if kind=="note-style" else "in-text")
                or any(n.get("rel")=="independent-parent" for n in root.iter(Q+"link"))
                or root.find(Q+"bibliography") is None):
            raise Invalid("UNSUPPORTED_CSL_STYLE")
    elif kind=="locale":
        if root.tag!=Q+"locale":
            raise Invalid("UNSUPPORTED_CSL_LOCALE")
    else:
        raise Invalid("UNSAFE_CSL_XML")
    ET.register_namespace("",NS)
    # No comments or processing instructions are serialized. Escaping is
    # performed by the XML serializer, not by an ad hoc sanitizer.
    result=ET.tostring(root,encoding="utf-8")
    if len(result)>MAX_BYTES*4:
        raise Invalid("RESOURCE_LIMIT")
    return result

def main():
    try:
        if len(sys.argv)!=2:
            raise Invalid("UNSAFE_CSL_XML")
        sys.stdout.buffer.write(normalize(sys.stdin.buffer.read(MAX_BYTES+1),sys.argv[1]))
        return 0
    except Invalid as exc:
        print(str(exc),file=sys.stderr)
    except (ET.ParseError,UnicodeError,ValueError,RecursionError):
        print("UNSAFE_CSL_XML",file=sys.stderr)
    return 1

if __name__=="__main__":
    sys.exit(main())

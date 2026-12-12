import pickle
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.TDF import TDF_Label
from OCP.collections import Sequence_TDF_Label as TDF_LabelSequence
from OCP.TDataStd import TDataStd_Name
from OCP.TopLoc import TopLoc_Location
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepTools import BRepTools
doc=TDocStd_Document(TCollection_ExtendedString("doc"))
r=STEPCAFControl_Reader(); r.SetNameMode(True)
r.ReadFile("Q1-V2-Full-Model-20211220.stp"); r.Transfer(doc)
st=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
def name(l):
    n=TDataStd_Name()
    return n.Get().ToExtString() if l.FindAttribute(TDataStd_Name.GetID_s(),n) else "?"
out=[]
def walk(l,loc,depth,path):
    ref=TDF_Label()
    if st.IsReference_s(l):
        st.GetReferredShape_s(l,ref); loc=loc.Multiplied(st.GetLocation_s(l)); nm=name(ref); l2=ref
    else: nm=name(l); l2=l
    p=path+[nm]
    ch=TDF_LabelSequence(); st.GetComponents_s(l2,ch)
    if ch.Length()==0:
        s=st.GetShape_s(l2).Moved(loc)
        b=Bnd_Box(); BRepBndLib.Add_s(s,b,False)
        bb=(0,0,0,0,0,0) if b.IsVoid() else (b.CornerMin().X(),b.CornerMin().Y(),b.CornerMin().Z(),b.CornerMax().X(),b.CornerMax().Y(),b.CornerMax().Z())
        out.append(("/".join(p),bb))
        BRepTools.Write_s(s,f"shapes/{len(out)-1}.brep")
    for i in range(1,ch.Length()+1): walk(ch.Value(i),loc,depth+1,p)
import os; os.makedirs("shapes",exist_ok=True)
fs=TDF_LabelSequence(); st.GetFreeShapes(fs)
for i in range(1,fs.Length()+1): walk(fs.Value(i),TopLoc_Location(),0,[])
pickle.dump(out,open("parts.pkl","wb"))
print(len(out))

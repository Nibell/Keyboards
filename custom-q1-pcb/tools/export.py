import pcbnew as P, json, sys
b=P.LoadBoard(sys.argv[1]); mm=P.ToMM
pads=[]
for p in b.GetPads():
    f=p.GetParentFootprint()
    bb=p.GetBoundingBox()
    pads.append(dict(ref=f.GetReference(),num=p.GetNumber(),net=p.GetNetname(),
        x=mm(p.GetPosition().x),y=mm(p.GetPosition().y),
        shape='circle' if p.GetShape(P.F_Cu)==P.PAD_SHAPE_CIRCLE else 'rect',
        bx0=mm(bb.GetX()),by0=mm(bb.GetY()),bx1=mm(bb.GetRight()),by1=mm(bb.GetBottom()),
        r=mm(min(bb.GetWidth(),bb.GetHeight()))/2,npth=p.GetAttribute()==P.PAD_ATTRIB_NPTH,
        drill=mm(p.GetDrillSize().x)))
ol=P.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(ol,False)
o=ol.Outline(0); pts=[(mm(o.CPoint(i).x),mm(o.CPoint(i).y)) for i in range(o.PointCount())]
json.dump(dict(pads=pads,outline=pts),open(sys.argv[2],'w'))
print(len(pads),len(pts))

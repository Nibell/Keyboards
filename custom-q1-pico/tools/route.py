import pcbnew as P, sys
b=P.LoadBoard(sys.argv[1])
if sys.argv[2]=='export':
    print(P.ExportSpecctraDSN(b, sys.argv[3]))
else:
    if sys.argv[2] == 'import':  # 'zones' = only add the GND pours
        print(P.ImportSpecctraSES(b, sys.argv[3]))
    def K(x, y): return P.VECTOR2I(P.FromMM(x + 200), P.FromMM(100 - y))
    def net(n): return b.FindNet(n)
    # ------------------------------------------------------------------ GND pours
    xs = [-174.5, 138]; ys = [-66, 63]
    for lay in (P.F_Cu, P.B_Cu):
        z = P.ZONE(b)
        z.SetLayer(lay); z.SetNet(net('GND'))
        z.SetLocalClearance(P.FromMM(0.3))
        z.SetMinThickness(P.FromMM(0.25))
        z.SetPadConnection(P.ZONE_CONNECTION_THERMAL)
        ol = z.Outline(); ol.NewOutline()
        for x, y in ((xs[0], ys[0]), (xs[1], ys[0]), (xs[1], ys[1]), (xs[0], ys[1])):
            ol.Append(K(x, y))
        b.Add(z)
    
    f=P.ZONE_FILLER(b); f.Fill(b.Zones())
    P.SaveBoard(sys.argv[1], b)

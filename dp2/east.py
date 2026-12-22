# idaosa majad ja krundid site2-st (kasutaja märgitud kohad), kohalikus raamis
import contextlib, io, sys, pickle, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0, '/home/user/kaagvere-moisa-peahoone-eskiis'); sys.path.insert(0, '/home/user/kaagvere-moisa-peahoone-eskiis/dp2')
import geo
with contextlib.redirect_stdout(io.StringIO()):
    import site2 as S2
    R = S2.run([(31.2, 10.0), (31.2, 10.0)], 'S + S', geo.SP + 'dp2_ss.png')
Q1, Q2, SPL = R[0][0], R[0][1], R[1]
out = {'h1': geo.L(Q1['h']), 'h2': geo.L(Q2['h']), 'W': geo.L(SPL['W']), 'E': geo.L(SPL['E']), 'line': geo.L(SPL['line']),
       'marks': [geo.L(m) for m in S2.MARKS], 'vm1': Q1['vm'], 'vm2': Q2['vm'], 'pipe1': Q1['pipe'], 'pipe2': Q2['pipe']}
pickle.dump(out, open(geo.SP + 'dp2_east.pkl', 'wb'))
for k in ('h1', 'h2', 'W', 'E'):
    g = out[k]; print(k, round(g.area, 1), [round(c, 1) for c in g.bounds])
print('vm dist', round(out['vm1'], 1), round(out['vm2'], 1), 'pipe', round(out['pipe1'], 2), round(out['pipe2'], 2))

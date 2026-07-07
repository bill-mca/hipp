import tifffile, numpy as np, cv2, os, json
f = os.path.expanduser('~/hap-frames/CAC/CAC88/CAC88_frame5083.tif')
a = tifffile.imread(f)
if a.ndim==3: a=a[...,0]
H,W = a.shape
print('frame', a.shape)

def synth_cross(arm, thick, size):
    t = np.full((size,size), 255, np.uint8)
    c = size//2
    t[c-thick:c+thick+1, c-arm:c+arm+1] = 0
    t[c-arm:c+arm+1, c-thick:c+thick+1] = 0
    return t

def find_cross(win, tpl):
    res = cv2.matchTemplate(win, tpl, cv2.TM_CCOEFF_NORMED)
    _,mv,_,ml = cv2.minMaxLoc(res)
    px,py = ml
    th,tw = tpl.shape
    return py+th//2, px+tw//2, mv

corner_tpl = synth_cross(arm=55, thick=4, size=140)
mid_tpl    = synth_cross(arm=300, thick=4, size=680)

# rough fractional guesses; half-window
guesses = {
 'corner_tl':(0.035,0.045,'c'),'corner_tr':(0.035,0.955,'c'),
 'corner_br':(0.965,0.955,'c'),'corner_bl':(0.965,0.045,'c'),
 'midside_top':(0.03,0.5,'m'),'midside_bottom':(0.975,0.5,'m'),
 'midside_left':(0.5,0.03,'m'),'midside_right':(0.5,0.965,'m'),
}
half=700
out={}
for lab,(fy,fx,kind) in guesses.items():
    cy,cx=int(fy*H),int(fx*W)
    y1,y2=max(0,cy-half),min(H,cy+half); x1,x2=max(0,cx-half),min(W,cx+half)
    win=a[y1:y2,x1:x2]
    tpl = corner_tpl if kind=='c' else mid_tpl
    ry,rx,sc = find_cross(win,tpl)
    fY,fX = y1+ry, x1+rx
    out[lab]=(fY,fX,round(sc,3),round(fY/H,5),round(fX/W,5))
    print(f'{lab:16s} y={fY:6d} x={fX:6d} score={sc:.3f}  frac=({fY/H:.5f},{fX/W:.5f})')
json.dump(out, open('workspace/hap_eval_CAC88/qc/explore/frame5083_centers.json','w'), indent=1)

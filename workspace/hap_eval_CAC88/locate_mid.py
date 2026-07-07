import tifffile, numpy as np, cv2, os, json
f = os.path.expanduser('~/hap-frames/CAC/CAC88/CAC88_frame5083.tif')
a = tifffile.imread(f); 
if a.ndim==3: a=a[...,0]
H,W=a.shape

def find_intersection(win, orient):
    """orient='h': long arm horizontal (left/right sides). 'v': long arm vertical (top/bottom).
    Dark cross on light bg. Returns (ry,rx) center in win coords."""
    inv = 255.0 - win.astype(np.float32)
    inv -= cv2.GaussianBlur(inv,(0,0),40)  # highpass to kill slow imagery gradients
    inv = np.clip(inv,0,None)
    if orient=='h':
        row = inv.sum(axis=1); ry=int(np.argmax(row))
        band = inv[max(0,ry-180):ry+180, :]
        col = band.sum(axis=0); rx=int(np.argmax(col))
    else:
        col = inv.sum(axis=0); rx=int(np.argmax(col))
        band = inv[:, max(0,rx-180):rx+180]
        row = band.sum(axis=1); ry=int(np.argmax(row))
    return ry,rx

sides = {
 'midside_top':(0.03,0.5,'v'),'midside_bottom':(0.975,0.5,'v'),
 'midside_left':(0.5,0.03,'h'),'midside_right':(0.5,0.965,'h'),
}
half=750
out=json.load(open('workspace/hap_eval_CAC88/qc/explore/frame5083_centers.json'))
r=350
for lab,(fy,fx,ori) in sides.items():
    cy,cx=int(fy*H),int(fx*W)
    y1,y2=max(0,cy-half),min(H,cy+half); x1,x2=max(0,cx-half),min(W,cx+half)
    win=a[y1:y2,x1:x2]
    ry,rx=find_intersection(win,ori)
    fY,fX=y1+ry,x1+rx
    out[lab]=[fY,fX,None,round(fY/H,5),round(fX/W,5)]
    print(f'{lab:16s} y={fY:6d} x={fX:6d} frac=({fY/H:.5f},{fX/W:.5f})')
    crop=cv2.cvtColor(a[max(0,fY-r):fY+r,max(0,fX-r):fX+r],cv2.COLOR_GRAY2BGR)
    cv2.drawMarker(crop,(fX-max(0,fX-r),fY-max(0,fY-r)),(0,0,255),cv2.MARKER_CROSS,50,2)
    cv2.imwrite(f'workspace/hap_eval_CAC88/qc/explore/det2_{lab}.png',crop)
json.dump(out,open('workspace/hap_eval_CAC88/qc/explore/frame5083_centers.json','w'),indent=1)

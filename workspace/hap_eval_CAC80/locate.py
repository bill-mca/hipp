import tifffile, numpy as np, cv2, os, json, sys
frame=sys.argv[1] if len(sys.argv)>1 else os.path.expanduser('~/hap-frames/CAC/CAC80/CAC80_frame5034.tif')
a=tifffile.imread(frame)
if a.ndim==3:a=a[...,0]
H,W=a.shape
def synth_cross(arm,thick,size):
    t=np.full((size,size),255,np.uint8); c=size//2
    t[c-thick:c+thick+1,c-arm:c+arm+1]=0; t[c-arm:c+arm+1,c-thick:c+thick+1]=0
    return t
def find_cross(win,tpl):
    r=cv2.matchTemplate(win,tpl,cv2.TM_CCOEFF_NORMED); _,mv,_,ml=cv2.minMaxLoc(r)
    return ml[1]+tpl.shape[0]//2, ml[0]+tpl.shape[1]//2, mv
def find_intersection(win,orient):
    inv=255.0-win.astype(np.float32); inv-=cv2.GaussianBlur(inv,(0,0),40); inv=np.clip(inv,0,None)
    if orient=='h':
        ry=int(np.argmax(inv.sum(1))); band=inv[max(0,ry-180):ry+180,:]; rx=int(np.argmax(band.sum(0)))
    else:
        rx=int(np.argmax(inv.sum(0))); band=inv[:,max(0,rx-180):rx+180]; ry=int(np.argmax(band.sum(1)))
    return ry,rx
ctpl=synth_cross(90,4,240)
out={}
half=750
corners={'corner_tl':(0.037,0.044),'corner_tr':(0.044,0.962),'corner_br':(0.962,0.956),'corner_bl':(0.956,0.037)}
for lab,(fy,fx) in corners.items():
    cy,cx=int(fy*H),int(fx*W); y1,x1=max(0,cy-half),max(0,cx-half)
    win=a[y1:min(H,cy+half),x1:min(W,cx+half)]
    ry,rx,sc=find_cross(win,ctpl); out[lab]=[y1+ry,x1+rx,round(float(sc),3),round((y1+ry)/H,5),round((x1+rx)/W,5)]
mids={'midside_top':(0.04,0.5,'v'),'midside_bottom':(0.96,0.5,'v'),'midside_left':(0.5,0.04,'h'),'midside_right':(0.5,0.96,'h')}
for lab,(fy,fx,ori) in mids.items():
    cy,cx=int(fy*H),int(fx*W); y1,x1=max(0,cy-half),max(0,cx-half)
    win=a[y1:min(H,cy+half),x1:min(W,cx+half)]
    ry,rx=find_intersection(win,ori); out[lab]=[y1+ry,x1+rx,None,round((y1+ry)/H,5),round((x1+rx)/W,5)]
for k,v in out.items(): print(f'{k:16s} y={v[0]:6d} x={v[1]:6d} frac=({v[3]},{v[4]})')
json.dump(out,open('workspace/hap_eval_CAC80/qc/explore/ref_centers.json','w'),indent=1)
# marker crops for verification
r=350
for lab,v in out.items():
    y,x=int(v[0]),int(v[1]); crop=cv2.cvtColor(a[max(0,y-r):y+r,max(0,x-r):x+r],cv2.COLOR_GRAY2BGR)
    cv2.drawMarker(crop,(x-max(0,x-r),y-max(0,y-r)),(0,0,255),cv2.MARKER_CROSS,50,2)
    cv2.imwrite(f'workspace/hap_eval_CAC80/qc/explore/det_{lab}.png',crop)

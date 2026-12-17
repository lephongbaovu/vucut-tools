# NÂNG CẤP HÌNH: nắng xiên cuối ngày, trời thật, mây có bóng, đất có vân, mặt nước, kính nhà phản chiếu, đèn chiều tối
TOI=os.environ.get('MOOD')=='toi'; XA=TEN in('B','G','G2','H','I4','C')
import bpy
R2=np.random.default_rng(11)
# ---- trời + nắng
for n in list(nt.nodes) if False else []: pass
W_nt=S.world.node_tree; BGN=[n for n in W_nt.nodes if n.type=='BACKGROUND'][0]
rp=[n for n in W_nt.nodes if n.type=='VALTORGB'][0].color_ramp.elements
if TOI: rp[0].color=(.80,.42,.30,1); rp[1].color=(.07,.13,.34,1); BGN.inputs[1].default_value=1.7
else: rp[0].color=(1.0,.74,.50,1); rp[1].color=(.10,.24,.56,1); BGN.inputs[1].default_value=.62
sl.animation_data_clear()
if TOI: sl.energy=.8; sl.color=(1,.50,.28); sl.angle=.03; EL=7
else: sl.energy=6.4 if not XA else 7.0; sl.color=(1,.76,.48); sl.angle=.011; EL=20 if not XA else 27
v_=C((T0+T1)/2); AZ=float(os.environ.get('AZ',-62)); NANG_.rotation_euler=(math.radians(90-EL),0,math.radians(AZ))
# ---- đất: thêm vân nổi từ chính ảnh vệ tinh, ngoài ranh giữ màu, trong ranh tươi có lớp
for m in bpy.data.materials:
    if m.name not in('m0','m1','m2','mt','mn','mc'): continue
    nt_=m.node_tree; L=nt_.links; b=nt_.nodes['Principled BSDF']; im=[n for n in nt_.nodes if n.type=='TEX_IMAGE' and n.image.name not in('mat.png','vung.png')][0]
    bw=node(nt_,'ShaderNodeRGBToBW'); L.new(im.outputs[0],bw.inputs[0]); bp=node(nt_,'ShaderNodeBump'); bp.inputs['Strength'].default_value=.55 if XA else .35; bp.inputs['Distance'].default_value={'m0':.10,'m1':.12,'m2':.2,'mt':.004,'mn':.0025,'mc':.006}[m.name]; L.new(bw.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    for h in [n for n in nt_.nodes if n.type=='HUE_SAT']:
        if abs(h.inputs['Value'].default_value-.34)<.01: h.inputs['Saturation'].default_value=.80; h.inputs['Value'].default_value=.46
        else: h.inputs['Saturation'].default_value=1.12; h.inputs['Value'].default_value=.95
# ---- mây: vài lớp mỏng chồng nhau, bóng mây đổ xuống đất
def may_(n=1024,hat=3):
    r=np.random.default_rng(hat); a=np.zeros((n,n),np.float32); w=1.; fx=np.fft.fftfreq(n)[:,None]; fy=np.fft.fftfreq(n)[None]; f=np.sqrt(fx*fx+fy*fy); f[0,0]=1; x=np.fft.ifft2(np.fft.fft2(r.normal(size=(n,n)))*f**-1.75*(f>5.5/n)).real; return ((x-x.mean())/x.std()).astype(np.float32)
if XA and not os.environ.get('KHONGMAY'):
    g_=np.linspace(-34,34,1024); GX_,GY_=np.meshgrid(g_,g_); _PB=PG.buffer(.5); XAMAY=distance(points(np.c_[GX_.ravel(),GY_.ravel()]),_PB).reshape(1024,1024); XAMAY=np.clip((XAMAY-1.2)/4.5,0,1)**1.3; RD_=min(distance(points(np.c_[GX_.ravel()[:1],GY_.ravel()[:1]]),_PB)); _rd=np.ones((1024,1024),np.float32)
    for n_ in ('q14','q29','d7','ct'): _rd=np.minimum(_rd,np.clip((distance(points(np.c_[GX_.ravel(),GY_.ravel()]),LineString(DUONG[n_])).reshape(1024,1024)-1.0)/2.5,0,1))
    XAMAY=(XAMAY*_rd).astype(np.float32); F_=np.tile(may_(),(1,1)); NL=7; bt=1.15
    for q in range(NL):
        u=q/(NL-1); th=bt+.55*abs(u-.25)**1.1*1.6; A=np.clip((F_-th)/.75,0,1)**1.1*.40; A=A*XAMAY; px_=np.ones((1024,1024,4),np.float32); px_[...,3]=A; im=bpy.data.images.new(f'may{q}',1024,1024,alpha=True,float_buffer=True); im.alpha_mode='CHANNEL_PACKED'; im.pixels.foreach_set(px_.ravel()); im.update()
        m,nt_,b=mat(f'may{q}'); L=nt_.links; t=node(nt_,'ShaderNodeTexImage',image=im,extension='REPEAT'); d=node(nt_,'ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(.95,.95,.95,1); tl=node(nt_,'ShaderNodeBsdfTranslucent'); tl.inputs[0].default_value=(.95,.93,.9,1); ad=node(nt_,'ShaderNodeMixShader'); ad.inputs[0].default_value=.5; L.new(d.outputs[0],ad.inputs[1]); L.new(tl.outputs[0],ad.inputs[2]); tp=node(nt_,'ShaderNodeBsdfTransparent'); mx=node(nt_,'ShaderNodeMixShader'); L.new(t.outputs[1],mx.inputs[0]); L.new(tp.outputs[0],mx.inputs[1]); L.new(ad.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],[x for x in nt_.nodes if x.type=='OUTPUT_MATERIAL'][0].inputs[0])
        z=3.1+u*.75; R_=34; o=obj(f'may{q}',[(-R_,-R_,z),(R_,-R_,z),(R_,R_,z),(-R_,R_,z)],[(0,1,2,3)],m,False,[(0,0),(1,0),(1,1),(0,1)]); o.location=(float(os.environ.get('MX',0)),float(os.environ.get('MY',0)),0)
# ---- sông: dải nước bóng phản chiếu trời
if XA:
    P=muot(deu([(x,-z) for x,z in SONG],.02),5); 
    for w,c in ((.05,(.03,.10,.12)),):
        T_=np.gradient(P,axis=0); T_/=np.linalg.norm(T_,axis=1)[:,None]+1e-9; N2=np.c_[-T_[:,1],T_[:,0]]; z=cao2(P[:,0],P[:,1]); z=cv2.GaussianBlur(z.astype(np.float32).reshape(-1,1),(1,31),0).ravel()+.010; k=len(P); obj('songn',np.vstack([np.c_[P+N2*w/2,z],np.c_[P-N2*w/2,z]]),[(q,k+q,k+q+1,q+1) for q in range(k-1)],pm('songn',c,.16))
# ---- khu trung tâm
if not XA:
    def vat(m): return bpy.data.materials.get(m)
    for n,(base,kinh,do_) in {'w1':((.86,.83,.77),(.035,.06,.085),.42),'w2':((.80,.62,.42),(.04,.06,.08),.36),'w3':((.30,.36,.42),(.03,.075,.12),.80),'w4':((.84,.72,.50),(.04,.06,.08),.36)}.items():
        m=vat(n); nt_=m.node_tree; L=nt_.links; b=nt_.nodes['Principled BSDF']; mx=b.inputs['Base Color'].links[0].from_node; w_s=mx.inputs[0].links[0].from_socket
        g=node(nt_,'ShaderNodeNewGeometry'); rnd=g.outputs['Random Per Island']; hs=node(nt_,'ShaderNodeHueSaturation'); hs.inputs['Color'].default_value=(*base,1); L.new(toan(nt_,'ADD',.47,toan(nt_,'MULTIPLY',rnd,.06)),hs.inputs['Hue']); L.new(toan(nt_,'ADD',.72,toan(nt_,'MULTIPLY',toan(nt_,'FRACT',toan(nt_,'MULTIPLY',rnd,7.13)),.42)),hs.inputs['Value']); L.new(hs.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(*kinh,1)
        L.new(toan(nt_,'SUBTRACT',.7,toan(nt_,'MULTIPLY',w_s,.64)),b.inputs['Roughness']); L.new(toan(nt_,'ADD',.4,toan(nt_,'MULTIPLY',w_s,.6)),b.inputs['Specular IOR Level']); L.new(toan(nt_,'MULTIPLY',w_s,.55),b.inputs['Metallic'])
        # đèn cửa sổ: mỗi ô một số ngẫu nhiên
        tc=node(nt_,'ShaderNodeTexCoord'); vm=node(nt_,'ShaderNodeVectorRotate',rotation_type='Z_AXIS'); vm.inputs['Angle'].default_value=-GX; L.new(tc.outputs['Object'],vm.inputs[0]); dv=node(nt_,'ShaderNodeVectorMath',operation='DIVIDE'); L.new(vm.outputs[0],dv.inputs[0]); dv.inputs[1].default_value=(3.4*MT,3.4*MT,3.6*MT); fl=node(nt_,'ShaderNodeVectorMath',operation='FLOOR'); L.new(dv.outputs[0],fl.inputs[0]); wn=node(nt_,'ShaderNodeTexWhiteNoise'); L.new(fl.outputs[0],wn.inputs[0]); sang_=toan(nt_,'GREATER_THAN',wn.outputs[0],.62 if TOI else .95); b.inputs['Emission Color'].default_value=(1,.60,.24,1); L.new(toan(nt_,'MULTIPLY',toan(nt_,'MULTIPLY',w_s,sang_),toan(nt_,'ADD',-.35 if TOI else .5,toan(nt_,'MULTIPLY',wn.outputs[0],1.5 if TOI else .8))),b.inputs['Emission Strength'])
    for n,c in {'ngoi':(.50,.13,.06),'ton':(.13,.20,.27),'mai':(.42,.41,.39),'nhua':(.045,.047,.052),'co':(.10,.19,.04)}.items():
        m=vat(n)
        if m: m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*c,1)
    # sân lát + thảm cỏ thay mảng màu phẳng
    for k_,m_ in SD.items():
        if k_=='cx': continue
        nt_=m_.node_tree; L=nt_.links; b=nt_.nodes['Principled BSDF']; tc=node(nt_,'ShaderNodeTexCoord'); r1=node(nt_,'ShaderNodeVectorRotate',rotation_type='Z_AXIS'); r1.inputs['Angle'].default_value=-GX; L.new(tc.outputs['Object'],r1.inputs[0])
        br=node(nt_,'ShaderNodeTexBrick'); br.inputs['Scale'].default_value=1/(14*MT); br.inputs['Color1'].default_value=(.46,.42,.36,1); br.inputs['Color2'].default_value=(.38,.35,.31,1); br.inputs['Mortar'].default_value=(.25,.23,.20,1); br.inputs['Mortar Size'].default_value=.03; L.new(r1.outputs[0],br.inputs[0])
        ns=node(nt_,'ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=1/(26*MT); L.new(r1.outputs[0],ns.inputs['Vector']); gr=toan(nt_,'GREATER_THAN',ns.outputs[0],.60 if k_=='dc' else .50); L.new(tron(nt_,gr,br.outputs[0],(.10,.19,.045)),b.inputs['Base Color'])
    # cây, cột đèn cho quảng trường và lô thương mại
    tam2=lambda s,t:np.array(w_(s,t)); CY=[]; DEN=[]; bx,by=.034,.0235; rs=.0046
    for k,i,j,c in LO:
        if k not in('hc','tm','hh','gd'): continue
        off=.0065 if j>=0 else -.0065; W_,D_=bx-rs,by-rs; cs,ct=(i+.5)*bx,(j+.5)*by+off
        for _ in range(26):
            u,v=R2.uniform(-.47,.47)*W_,R2.choice([-1,1])*R2.uniform(.37,.47)*D_
            if k=='hc' and j==-1: u,v=R2.uniform(-.46,.46)*W_,R2.uniform(-.46,.46)*D_
            p=tam2(cs+u,ct+v); CY.append((*p,hz(p)+.0010,R2.uniform(6,11)))
    for s in np.arange(-.02,.46,.0085):
        for y in(-.0062,.0062):
            p=tam2(s,y)
            if KHU2.contains(Point(*p)): DEN.append((*p,hz(p)+.0006))
    CY=np.array(CY); lo2=R2.integers(0,4,len(CY))
    for j in range(4): con=bpy.data.objects.new(f'kx{j}',CAY[j].data); COL.objects.link(con); rai(f'kxr{j}',CY[lo2==j,:3],CY[lo2==j,3]*MT*1.15,con,None)
    g=Gop(); M['cotden']=pm('cotden',(.12,.12,.13),.5); M['bongden']=emi('bongden',(1,.66,.30),26 if TOI else 2)
    for p in DEN: T=Matrix.Translation(p); g.tru(0,0,0,.00007,.0026,'cotden',6,None,T); g.hop(0,0,.0026,.00050,.00050,.00016,'bongden',T)
    g.xong('denduong')
    if TOI:
        for p in DEN[::2]: l=bpy.data.lights.new('d','POINT'); l.energy=5e-4; l.color=(1,.62,.28); l.shadow_soft_size=.0006; o=bpy.data.objects.new('d',l); o.location=(p[0],p[1],p[2]+.0024); COL.objects.link(o)
    for m in bpy.data.materials:      # nước thật hơn
        if m.name=='nuoc': b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.02,.07,.09,1); b.inputs['Roughness'].default_value=.03
for m_ in SD.values():      # sáng lô đất khi gọi tên: ánh nhẹ, không thành mảng phẳng
    b_=m_.node_tree.nodes['Principled BSDF']; c_=b_.inputs['Emission Color'].default_value; b_.inputs['Emission Color'].default_value=(c_[0]*.16+.02,c_[1]*.16+.02,c_[2]*.16+.02,1)

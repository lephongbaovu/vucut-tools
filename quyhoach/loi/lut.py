import bpy,numpy as np
S=bpy.context.scene; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; n=48
a=.18*2**(np.linspace(0,1,n)*16.5-10); im=bpy.data.images.new('l',n*n,n,float_buffer=True,alpha=False); im.colorspace_settings.name='Linear Rec.709'
p=np.ones((n,n,n,4),np.float32); p[...,0]=a[None,None,:]; p[...,1]=a[None,:,None]; p[...,2]=a[:,None,None]      # b,g,r
q=p.transpose(1,0,2,3).reshape(n,n*n,4); im.pixels.foreach_set(q.ravel()); im.update(); s=S.render.image_settings; s.file_format='PNG'; s.color_depth='16'; s.color_mode='RGB'; im.save_render('/root/phim/lut.png',scene=S)
import cv2; L=cv2.imread('/root/phim/lut.png',-1)[::-1,:,::-1].astype(np.float32)/65535; np.save('/root/phim/lut.npy',L.reshape(n,n,n,3).transpose(1,0,2,3)); print(L.shape,L.max())

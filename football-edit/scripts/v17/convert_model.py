"""pth (weights only) -> onnx, without torch and without running code from the file"""
import zipfile,pickle,sys,numpy as np,collections,onnx;from onnx import helper as h,numpy_helper as nh,TensorProto as T
def load(p):
    z=zipfile.ZipFile(p);pk=[n for n in z.namelist() if n.endswith('data.pkl')][0];root=pk[:-8]
    def rebuild(st,off,size,stride,*a):
        d=np.frombuffer(z.read(root+'data/'+st[1]),st[0]);n=int(np.prod(size)) if size else 1;return d[off:off+n].reshape(size).copy()
    class U(pickle.Unpickler):
        def find_class(s,m,n):
            if (m,n)==('collections','OrderedDict'):return collections.OrderedDict
            if n=='_rebuild_tensor_v2':return rebuild
            if m=='torch' and n in('FloatStorage','HalfStorage'):return '<f4' if n[0]=='F' else '<f2'
            raise pickle.UnpicklingError(m+'.'+n)
        def persistent_load(s,i):return (i[1],i[2])
    d=U(z.open(pk)).load();return d.get('params_ema',d.get('params',d))
S=sys.argv[1];a=load(S+'/realesr-general-x4v3.pth');b=load(S+'/realesr-general-wdn-x4v3.pth')
for dn in (0.5,):          # dn 1: strongest noise removal, 0: keeps most original texture
    w={k:(dn*a[k]+(1-dn)*b[k]).astype('f4') for k in a};ks=sorted({int(k.split('.')[1]) for k in w});N=[];I=[];x='in'
    for i in ks:
        W=w[f'body.{i}.weight']
        if W.ndim==4:I+=[nh.from_array(W,f'w{i}'),nh.from_array(w[f'body.{i}.bias'],f'b{i}')];N.append(h.make_node('Conv',[x,f'w{i}',f'b{i}'],[f'x{i}'],kernel_shape=[3,3],pads=[1]*4))
        else:I.append(nh.from_array(W.reshape(-1,1,1),f'w{i}'));N.append(h.make_node('PRelu',[x,f'w{i}'],[f'x{i}']))
        x=f'x{i}'
    I.append(nh.from_array(np.array([1,1,4,4],'f4'),'sc'));N+=[h.make_node('DepthToSpace',[x],['ps'],blocksize=4,mode='CRD'),h.make_node('Resize',['in','','sc'],['up'],mode='nearest',coordinate_transformation_mode='asymmetric',nearest_mode='floor'),h.make_node('Add',['ps','up'],['out'])]
    g=h.make_graph(N,'g',[h.make_tensor_value_info('in',T.FLOAT,[1,3,None,None])],[h.make_tensor_value_info('out',T.FLOAT,[1,3,None,None])],I);m=h.make_model(g,opset_imports=[h.make_opsetid('',17)]);m.ir_version=9;onnx.checker.check_model(m);onnx.save(m,'work/v17/m/general.onnx');print('ok',len(ks))

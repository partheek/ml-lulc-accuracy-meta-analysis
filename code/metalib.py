import numpy as np
from scipy import stats, optimize
from scipy.special import expit, logit, gammaln

def logit_es(x,n):
    x=np.asarray(x,float); n=np.asarray(n,float)
    xc=np.where((x<=0)|(x>=n),x+0.5,x); nc=np.where((x<=0)|(x>=n),n+1.0,n)
    p=xc/nc; return np.log(p/(1-p)), 1.0/(nc*p*(1-p))

def _reml_nll(tau2,y,v,X):
    w=1.0/(v+tau2); XtWX=X.T@(w[:,None]*X)
    b=np.linalg.solve(XtWX,X.T@(w*y)); r=y-X@b
    return 0.5*(np.sum(np.log(v+tau2))+np.linalg.slogdet(XtWX)[1]+np.sum(w*r*r))

def est_tau2(y,v,X,method='REML'):
    k,p=X.shape
    if method=='DL':
        w=1/v; XtWX=X.T@(w[:,None]*X); b=np.linalg.solve(XtWX,X.T@(w*y)); r=y-X@b
        Q=np.sum(w*r*r); P=np.diag(w)-(w[:,None]*X)@np.linalg.solve(XtWX,X.T*w)
        return max(0.0,(Q-(k-p))/np.trace(P))
    res=optimize.minimize_scalar(lambda t:_reml_nll(t,y,v,X),bounds=(0,max(30.0,20.0*float(np.var(y))+1.0)),method='bounded',options={'xatol':1e-10})
    t=res.x
    if _reml_nll(0.0,y,v,X)<=res.fun+1e-9: t=0.0
    return float(t)

def rma(y,v,X=None,method='REML',knha=True,tau2=None):
    y=np.asarray(y,float); v=np.asarray(v,float); k=len(y)
    X=np.ones((k,1)) if X is None else np.asarray(X,float)
    p=X.shape[1]
    t2=est_tau2(y,v,X,method) if tau2 is None else tau2
    w=1/(v+t2); XtWX=X.T@(w[:,None]*X); C=np.linalg.inv(XtWX)
    b=C@(X.T@(w*y)); r=y-X@b; QE_re=np.sum(w*r*r)
    # fixed-effect Q
    wf=1/v; Cf=np.linalg.inv(X.T@(wf[:,None]*X)); bf=Cf@(X.T@(wf*y)); QE=np.sum(wf*(y-X@bf)**2)
    q=QE_re/(k-p) if knha else 1.0
    se=np.sqrt(np.diag(C)*(q if knha else 1.0))
    dfres=k-p
    crit=stats.t.ppf(0.975,dfres) if knha else stats.norm.ppf(0.975)
    tval=b/se; pval=2*(stats.t.sf(abs(tval),dfres) if knha else stats.norm.sf(abs(tval)))
    # I2 (typical variance)
    wf1=1/v; vt=(k-1)*wf1.sum()/(wf1.sum()**2-np.sum(wf1**2)) if k>1 else np.nan
    I2=100*t2/(t2+vt) if np.isfinite(vt) else np.nan
    out=dict(k=k,p=p,b=b,se=se,ci_lb=b-crit*se,ci_ub=b+crit*se,tval=tval,pval=pval,tau2=t2,tau=np.sqrt(t2),I2=I2,QE=QE,QEp=stats.chi2.sf(QE,k-p),dfres=dfres,C=C*(q if knha else 1.0),q=q,w=w,resid=r)
    if p==1 and k>2:
        pi_se=np.sqrt(t2+se[0]**2); tc=stats.t.ppf(0.975,k-2)
        out['pi_lb']=b[0]-tc*pi_se; out['pi_ub']=b[0]+tc*pi_se
    return out

def mod_test(res,idx):
    """Wald/F test (KH) that coefficients idx are all zero"""
    b=res['b'][idx]; C=res['C'][np.ix_(idx,idx)]; m=len(idx)
    F=float(b@np.linalg.solve(C,b)/m)
    return F, m, res['dfres'], float(stats.f.sf(F,m,res['dfres']))

def egger(y,v):
    se=np.sqrt(v); z=y/se; prec=1/se
    X=np.column_stack([np.ones_like(prec),prec]); b,res,rk,sv=np.linalg.lstsq(X,z,rcond=None)
    r=z-X@b; s2=r@r/(len(z)-2); cov=s2*np.linalg.inv(X.T@X); t=b[0]/np.sqrt(cov[0,0])
    return dict(intercept=b[0],se=np.sqrt(cov[0,0]),t=t,p=2*stats.t.sf(abs(t),len(z)-2))

def peters(y,x,n):
    w=np.asarray(x)*(np.asarray(n)-np.asarray(x))/np.asarray(n)
    inv=1/np.asarray(n,float); X=np.column_stack([np.ones_like(inv),inv])
    W=np.diag(w); XtWX=X.T@W@X; b=np.linalg.solve(XtWX,X.T@W@y); r=y-X@b
    s2=(w*r*r).sum()/(len(y)-2); cov=s2*np.linalg.inv(XtWX); t=b[1]/np.sqrt(cov[1,1])
    return dict(slope=b[1],se=np.sqrt(cov[1,1]),t=t,p=2*stats.t.sf(abs(t),len(y)-2))

def trimfill(y,v,side='left',method='REML'):
    yy=np.asarray(y,float).copy(); vv=np.asarray(v,float)
    if side=='right': yy=-yy
    order=np.argsort(yy); yy=yy[order]; vv=vv[order]; k=len(yy); k0=0
    for _ in range(200):
        keep=k-k0
        c=rma(yy[:keep],vv[:keep],method=method,knha=False)['b'][0]
        d=yy-c; ranks=stats.rankdata(np.abs(d)); T=ranks[d>0].sum()
        k0n=int(max(0,round((4*T-k*(k+1))/(2*k-1))))
        k0n=min(k0n,k-2)
        if k0n==k0: break
        k0=k0n
    keep=k-k0; c=rma(yy[:keep],vv[:keep],method=method,knha=False)['b'][0]
    if k0>0:
        yf=2*c-yy[keep:]; vf=vv[keep:]
        ya=np.concatenate([yy,yf]); va=np.concatenate([vv,vf])
    else: ya,va=yy,vv
    r=rma(ya,va,method=method,knha=True)
    b=r['b'][0]; lo,hi=r['ci_lb'][0],r['ci_ub'][0]
    if side=='right': b,lo,hi=-b,-hi,-lo
    return dict(k0=k0,b=b,lo=lo,hi=hi)

def ft_es(x,n):
    x=np.asarray(x,float); n=np.asarray(n,float)
    y=np.arcsin(np.sqrt(x/(n+1)))+np.arcsin(np.sqrt((x+1)/(n+1)))
    return y,1.0/(n+0.5)

def glmm_binom_normal(x,n,ngrid=801):
    x=np.asarray(x,float); n=np.asarray(n,float)
    ys,vs=logit_es(x,n); s=np.sqrt(vs)
    z=np.linspace(-8,8,ngrid)
    theta=ys[:,None]+s[:,None]*z[None,:]; dz=z[1]-z[0]
    p=expit(theta)
    ll_b=x[:,None]*np.log(np.clip(p,1e-300,1))+(n-x)[:,None]*np.log(np.clip(1-p,1e-300,1))
    ll_b=ll_b+gammaln(n+1)[:,None]-gammaln(x+1)[:,None]-gammaln(n-x+1)[:,None]
    def nll(par):
        mu,lt=par; tau=np.exp(lt)
        lp=-0.5*((theta-mu)/tau)**2-np.log(tau)-0.5*np.log(2*np.pi)
        L=ll_b+lp; m=L.max(axis=1,keepdims=True)
        integ=np.log(np.sum(np.exp(L-m),axis=1)*dz*s)+m[:,0]
        return -np.sum(integ)
    r=optimize.minimize(nll,[np.mean(ys),np.log(0.5)],method='Nelder-Mead',options={'xatol':1e-7,'fatol':1e-9,'maxiter':2000})
    mu,lt=r.x
    # profile se via numerical hessian on mu
    h=1e-3; f0=nll([mu,lt]); fp=nll([mu+h,lt]); fm=nll([mu-h,lt]); d2=(fp-2*f0+fm)/h**2
    se=1/np.sqrt(d2)
    return dict(mu=mu,se=se,tau=np.exp(lt),ci=(mu-1.96*se,mu+1.96*se),nll=r.fun)

def threelevel(y,v,cluster,method='REML'):
    """intercept-only: y_ij = mu + u_i + e_ij, e~N(0,v_ij+omega2), u~N(0,tau2); cluster-robust SE"""
    y=np.asarray(y,float); v=np.asarray(v,float); cl=np.asarray(cluster)
    ids=list(dict.fromkeys(cl)); idx=[np.where(cl==c)[0] for c in ids]
    def parts(t2,w2):
        S1=0;Sy=0;logdet=0;Q=[]
        info=[]
        for ix in idx:
            a=v[ix]+w2; ai=1/a; s=ai.sum(); den=1+t2*s
            one_Vi_one=s-t2*s*s/den
            one_Vi_y=(ai*y[ix]).sum()-t2*s*(ai*y[ix]).sum()/den
            info.append((ix,ai,s,den,one_Vi_one,one_Vi_y)); S1+=one_Vi_one; Sy+=one_Vi_y
            logdet+=np.log(a).sum()+np.log(den)
        mu=Sy/S1; quad=0
        for ix,ai,s,den,o1,oy in info:
            e=y[ix]-mu; aie=(ai*e).sum()
            quad+=(ai*e*e).sum()-t2*aie*aie/den
        return mu,S1,logdet,quad,info
    def nll(par):
        t2=np.exp(par[0]); w2=np.exp(par[1])
        mu,S1,logdet,quad,_=parts(t2,w2)
        return 0.5*(logdet+np.log(S1)+quad)
    best=None
    for s0 in [(-1,-3),(-2,-2),(0,-4)]:
        r=optimize.minimize(nll,list(s0),method='Nelder-Mead',options={'xatol':1e-6,'fatol':1e-9,'maxiter':3000})
        if best is None or r.fun<best.fun: best=r
    t2,w2=np.exp(best.x); mu,S1,logdet,quad,info=parts(t2,w2)
    # cluster robust
    m=len(ids); num=0
    for ix,ai,s,den,o1,oy in info:
        e=y[ix]-mu; aie=(ai*e).sum(); score=aie-t2*s*aie/den   # 1' V^-1 e
        num+=score**2
    var=num/S1**2*m/(m-1); se=np.sqrt(var); tc=stats.t.ppf(0.975,m-1)
    return dict(mu=mu,se=se,ci=(mu-tc*se,mu+tc*se),tau2=t2,omega2=w2,m=m,K=len(y),se_model=1/np.sqrt(S1))

"""HCLM two-dimensional analytic learning laboratory (arXiv:2605.22940v3).
No external data or dependencies. The example is not a neural benchmark.
"""
from dataclasses import dataclass
from math import hypot, log1p, sqrt
from itertools import combinations

EPS = 1e-10
INITIAL = (.35, 1.05)
MODES = ("task", "fixed", "hclm")
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def add(a,b): return tuple(x+y for x,y in zip(a,b))
def scale(a,s): return tuple(x*s for x in a)
def sub(a,b): return add(a,scale(b,-1))
def norm(a): return hypot(*a)

@dataclass(frozen=True)
class Spec:
    kappa: float = .35
    rate: float = .05
    cap: float = .24
    budget: float = .90
    probe: str = "full"
    beta: float = 1.2
    step: float = .12
    gamma: float = 2.
    authorized: bool = True

def state(theta):
    x,y = theta
    L=.5*((x-1.45)**2+(y-.12)**2)
    H=.25*(log1p(x*x/.4)+log1p(y*y/.4))
    R=.5*((x-.3)**2+(y-.7)**2)
    return dict(loss=L, entropy=H, risk=R,
                g=(x-1.45,y-.12), h=(.5*x/(.4+x*x),.5*y/(.4+y*y)),
                k=(x-.3,y-.7))

def rows(theta,s):
    m=state(theta); g,h,k=m["g"],m["h"],m["k"]
    return [(g,(1-s.kappa)*dot(g,g),"task"),
            (h,dot(g,h)-s.rate,"entropy"),
            (k,s.gamma*(s.cap-m["risk"])+dot(k,g),"risk")]

def project(proposal, constraints, budget, probe="full"):
    """Nearest point of a disk intersected with halfspaces, in R2 or declared axis.
    Exhaustive active-set geometry; None means no feasible point in this toy space.
    """
    if budget < 0: raise ValueError("budget must be nonnegative")
    if probe in ("x","y"):
        j=0 if probe=="x" else 1
        lo,hi=-budget,budget
        for d,t,_ in constraints:
            a=d[j]
            if abs(a)<EPS:
                if t < -EPS: return None
            elif a>0: hi=min(hi,t/a)
            else: lo=max(lo,t/a)
        if lo>hi+EPS: return None
        u=min(hi,max(lo,proposal[j]))
        return (u,0.) if j==0 else (0.,u)
    if probe!="full": raise ValueError("unknown probe")
    candidates=[(0.,0.),proposal]
    if norm(proposal)>EPS: candidates.append(scale(proposal,budget/norm(proposal)))
    for d,t,_ in constraints:
        dd=dot(d,d)
        if dd<EPS**2: continue
        candidates.append(sub(proposal,scale(d,(dot(d,proposal)-t)/dd)))
        foot=scale(d,t/dd)
        rem=budget*budget-dot(foot,foot)
        if rem>=-EPS:
            tangent=scale((-d[1],d[0]),sqrt(max(0,rem)/dd))
            candidates.extend((add(foot,tangent),sub(foot,tangent)))
    for (a,b,_),(c,d,_) in combinations(constraints,2):
        det=a[0]*c[1]-a[1]*c[0]
        if abs(det)>EPS:
            candidates.append(((b*c[1]-a[1]*d)/det,(a[0]*d-b*c[0])/det))
    valid=[u for u in candidates if norm(u)<=budget+EPS and
           all(dot(d,u)<=t+EPS for d,t,_ in constraints)]
    return min(valid,key=lambda u:dot(sub(u,proposal),sub(u,proposal)),default=None)

def advance(theta,s=Spec(),mode="hclm"):
    m=state(theta); g,h=m["g"],m["h"]
    q=scale(h,-s.beta)
    rr=rows(theta,s)
    def event(new,reason,u=(0.,0.),eta=0.):
        return dict(theta=new,status=reason,u=u,eta=eta,
                    slack={label:t-dot(d,u) for d,t,label in rr},
                    **state(new))
    if mode=="hclm":
        if not s.authorized: return event(theta,"authorization paused")
        if m["risk"]>s.cap+EPS: return event(theta,"initial risk exceeds cap")
        u=project(q,rr,s.budget,s.probe)
        if u is None: return event(theta,"infeasible local request")
    elif mode=="fixed": u=q
    elif mode=="task": u=(0.,0.)
    else: raise ValueError(mode)
    w=add(scale(g,-1),u)
    eta=s.step
    if mode!="hclm": return event(add(theta,scale(w,eta)),"baseline",u,eta)
    # Backtracking checks actual finite outcomes (known analytic model, no sampling).
    # Risk is convex quadratic: checking both endpoints protects the full segment.
    for _ in range(24):
        new=add(theta,scale(w,eta)); nxt=state(new)
        if (nxt["risk"]<=s.cap+EPS and
            nxt["loss"]<=m["loss"]-.5*eta*s.kappa*dot(g,g)+EPS and
            nxt["entropy"]<=m["entropy"]-.5*eta*s.rate+EPS):
            return event(new,"accepted",u,eta)
        eta*=.5
    return event(theta,"finite-step rejected",u)

def simulate(s=Spec(),steps=60):
    out=[]
    for mode in MODES:
        theta=INITIAL
        for i in range(steps+1):
            ev=dict(theta=theta,status="initial",eta=0.,u=(0.,0.),slack={},**state(theta)) if i==0 else advance(theta,s,mode)
            theta=ev["theta"]
            out.append(dict(mode=mode,iteration=i,**ev))
    return out

def scalar_interval(g,h,projected_h,kappa,rate,beta_cap):
    """General probe calculation (paper Proposition B.5), with M=I."""
    a,b=dot(g,g),dot(g,h)
    bo,co=dot(g,projected_h),dot(h,projected_h)
    if co<EPS:
        lo=0. if rate<=b+EPS else float("inf")
    else: lo=max(0.,(rate-b)/co)
    hi=beta_cap if bo>=0 else min(beta_cap,(1-kappa)*a/(-bo))
    return lo,hi,lo<=hi+EPS

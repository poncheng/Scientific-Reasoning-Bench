import math
from collections import Counter

def agreement(human,judge,labels):
    if len(human)!=len(judge) or not human:raise ValueError("Need paired scores")
    n=len(human); observed=sum(a==b for a,b in zip(human,judge))/n
    h,j=Counter(human),Counter(judge)
    expected=sum(h[x]*j[x] for x in labels)/n**2
    return {"n":n,"exact_agreement":observed,"mae":sum(abs(a-b) for a,b in zip(human,judge))/n,"cohens_kappa":(observed-expected)/(1-expected) if not math.isclose(expected,1) else None}

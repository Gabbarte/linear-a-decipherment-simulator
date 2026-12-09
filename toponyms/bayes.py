import numpy as np
rng=np.random.default_rng(1)
s=rng.beta(259+.5,919-259+.5,200000)          # recognisable share at Knossos
for name,t,n in [('Mycenae',12,327),('Thebes',45,724),('Pylos',599,6640)]:
  lam=rng.gamma(t+.5,1/n,200000)*1349*s; x=rng.poisson(lam)
  print(name,round(float(np.median(lam)),1),np.round(np.quantile(lam,[.025,.975]),1),'P(X<=5)=',round(float((x<=5).mean()),4))

"""Numerical checks of the sharp score-preserving quadratic cone."""
import numpy as np

C = (11 + 5*np.sqrt(5))/8
A = np.sqrt(5)-1


def sensitivity(r,s,c,q,t,d):
    # c is absolute cosine; maximize signed linear change by antipodal sign.
    return (r*r+s*s+2*r*s*c + q*((1-1/d)*(r**4+s**4)
            -2*r*r*s*s*(c*c-1/d)) + t*(r*r-s*s)**2)


def main():
    rng=np.random.default_rng(5482)
    r,s,c=rng.random((3,100000))
    for d in (2,3,8,32):
        for q in (0.,.125,.25,.5):
            t=C-q*(1-1/d)
            vals=sensitivity(r,s,c,q,t,d)
            assert vals.max() <= 4+1e-12
            assert abs(sensitivity(1,A-1,1,q,t,d)-4)<1e-12
            assert sensitivity(1,A-1,1,q,t+1e-5,d)>4
        assert sensitivity(1,1,1-1e-5,.5001,0,d)>4
    print('C =',C,'a =',A)
    print('16 designs; 1,600,000 sensitivity evaluations passed')
    for d in (2,3,8,32):
        q=.5;t=C-q*(1-1/d)
        print(d, 'trace precision gain',d*t/q)

if __name__=='__main__': main()

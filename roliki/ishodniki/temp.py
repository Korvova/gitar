import math
def beat(t):
    """сколько четвертей прошло к моменту t: темп разгоняется с 88 до 172"""
    u=min(t,12.); return (88*u+(172-88)*u*u/24)/60+max(0,t-12)*172/60
def when(b):
    a,z=0.,40.
    for _ in range(50):
        m=(a+z)/2; a,z=(m,z) if beat(m)<b else (a,m)
    return a

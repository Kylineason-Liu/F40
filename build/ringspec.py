"""Limits of the built road and the high frequency texture bands."""
# 3 m common margins between the forward visibility limit and guardrail.
BUILT={'K':(-204,309),'B':(1968,2698),'P':(2790,4198)}
FILM={'K':(-90,253),'B':(2094,2600),'P':(2920,4070)}
TILES={'K':[-204,-30,212,309],
       'B':[1968,2180,2380,2590,2698],
       'P':[2790,3040,3240,3460,3620,3820,4000,4198]}
def tile_name(tag,lo):
    return f'Marks_{tag}{lo:+05d}.jpg'


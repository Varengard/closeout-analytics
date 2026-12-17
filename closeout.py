"""Pair tracking in metres. Arrays: shots x frames x (sx, sy, dx, dy)."""
import numpy as np

def gaps(x):
    """Euclidean separation at each sample."""
    a=np.asarray(x,float)
    if a.ndim!=3 or a.shape[2]<4 or a.shape[1]<2 or not np.isfinite(a[:,:,:4]).all():
        raise ValueError('Expected finite pairs over at least two frames')
    return np.linalg.norm(a[:,:,:2]-a[:,:,2:4],axis=2)

def pressure(x,reference):
    """Mean frame-wise proximity percentile relative to reference plays."""
    a,b=gaps(x),gaps(reference)
    if a.shape[1]!=b.shape[1] or not len(b):
        raise ValueError('Reference must be nonempty and time aligned')
    scores=[]
    for col,ref in zip(a.T,b.T):
        ref=np.sort(ref)
        mid=(np.searchsorted(ref,col,'left')+np.searchsorted(ref,col,'right'))/2
        scores.append(100*(1-mid/len(ref)))
    return np.mean(scores,axis=0)

def onset(x,hz=25):
    """Start of final continuous closing run in ms before release, or 0."""
    if hz<=0: raise ValueError('Invalid frequency')
    return np.cumprod(np.diff(gaps(x),axis=1)[:,::-1]<0,axis=1).sum(axis=1)*1000/hz

def nearest(table,index):
    """Rows: value, shot distance, defender distance. None if no match."""
    a=np.asarray(table,float)
    mask=a[:,0]==a[index,0]
    mask[index]=False
    ids=np.flatnonzero(mask)
    return int(ids[np.argmin(np.linalg.norm(a[ids,1:]-a[index,1:],axis=1))]) if ids.size else None

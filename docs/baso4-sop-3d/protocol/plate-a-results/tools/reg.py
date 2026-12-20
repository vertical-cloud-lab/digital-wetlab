import cv2, numpy as np
_sift = cv2.SIFT_create(nfeatures=6000)
def gray(im):
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    return cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(g)
def register(src_bgr, dst_bgr, mask_dst=None):
    """Homography mapping src pixel coords -> dst pixel coords (quarter scale)."""
    a, b = gray(src_bgr), gray(dst_bgr)
    ka, da = _sift.detectAndCompute(a, None)
    kb, db = _sift.detectAndCompute(b, mask_dst)
    m = cv2.FlannBasedMatcher(dict(algorithm=1, trees=5), dict(checks=64)).knnMatch(da, db, k=2)
    good = [p[0] for p in m if len(p) == 2 and p[0].distance < 0.75 * p[1].distance]
    A = np.float32([ka[g.queryIdx].pt for g in good]); B = np.float32([kb[g.trainIdx].pt for g in good])
    H, inl = cv2.findHomography(A, B, cv2.RANSAC, 3.0, maxIters=5000, confidence=0.999)
    return H, int(inl.sum()), len(good)

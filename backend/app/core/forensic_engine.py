import cv2
import numpy as np
from skimage.morphology import skeletonize
from skimage import measure
import math
from typing import List, Tuple, Dict

class ForensicEngine:
    def __init__(self, min_stroke_len=5, epsilon=2.0):
        self.min_stroke_len = min_stroke_len
        self.epsilon = epsilon

    def preprocess(self, image_bytes: bytes) -> np.ndarray:
        # Load image
        nparr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_GRAYSCALE)
        
        if img is None:
            raise ValueError("Invalid image format")

        # Invert if necessary (assuming signature is dark on light background)
        # We use a simple heuristic: if the average intensity is > 127, it's light background
        if np.mean(img) > 127:
            img = cv2.bitwise_not(img)

        # Adaptive thresholding
        binary = cv2.adaptiveThreshold(
            img, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
        )
        
        # Salt & Pepper noise removal
        binary = cv2.medianBlur(binary, 3)
        
        return binary

    def get_skeleton(self, binary_img: np.ndarray) -> np.ndarray:
        # Normalize to 0-1 for skimage
        skeleton = skeletonize(binary_img > 0).astype(np.uint8) * 255
        return skeleton

    def extract_strokes(self, skeleton: np.ndarray) -> List[List[Tuple[int, int]]]:
        """
        Segments the skeleton into individual strokes by identifying junctions.
        """
        # Find junctions and endpoints
        # A junction has > 2 neighbors, endpoint has 1 neighbor
        kernel = np.array([[1, 1, 1],
                           [1, 10, 1],
                           [1, 1, 1]], dtype=np.uint8)
        
        # Convolve to count neighbors
        skel_float = (skeleton > 0).astype(np.float32)
        neighbor_count = cv2.filter2D(skel_float, -1, kernel)
        
        # Values in neighbor_count:
        # 10: background
        # 11: endpoint (1 neighbor + 10 for center)
        # 12: simple path (2 neighbors + 10)
        # 13+: junction (3+ neighbors + 10)
        
        endpoints = (neighbor_count == 11)
        junctions = (neighbor_count >= 13)
        paths = skeleton.copy()
        
        # Remove junctions to split paths
        paths[junctions] = 0
        
        # Label individual components
        labels = measure.label(paths, connectivity=2)
        strokes = []
        
        for region in measure.regionprops(labels):
            if region.area >= self.min_stroke_len:
                # Extract coordinates and sort them into a path
                coords = region.coords.tolist() # List of [r, c]
                # Simple greedy sort to order points (not perfect but robust for simple segments)
                sorted_path = self._order_points(coords)
                strokes.append(sorted_path)
                
        return strokes

    def _order_points(self, points: List[List[int]]) -> List[Tuple[int, int]]:
        if not points:
            return []
        
        # Start from an endpoint if possible
        points = [tuple(p) for p in points]
        current = points[0]
        ordered = [current]
        points.remove(current)
        
        while points:
            # Find closest point
            distances = [math.sqrt((current[0]-p[0])**2 + (current[1]-p[1])**2) for p in points]
            min_idx = np.argmin(distances)
            if distances[min_idx] > 3: # Break if gap is too large
                break
            current = points[min_idx]
            ordered.append(current)
            points.pop(min_idx)
            
        return ordered
        
    def _recursive_subdivide(self, path: List[Tuple[int, int]], epsilon: float) -> List[List[Tuple[int, int]]]:
        if len(path) < 3:
            return [path]
        
        # Find the point with max distance from the line joining start and end
        start = np.array(path[0])
        end = np.array(path[-1])
        
        d_max = 0
        idx_max = 0
        
        for i in range(1, len(path) - 1):
            p = np.array(path[i])
            if np.all(start == end):
                d = np.linalg.norm(p - start)
            else:
                d = np.abs(np.cross(end-start, start-p)) / (np.linalg.norm(end-start) + 1e-7)
            
            if d > d_max:
                d_max = d
                idx_max = i
        
        if d_max > epsilon:
            # Split and recurse
            left = self._recursive_subdivide(path[:idx_max+1], epsilon)
            right = self._recursive_subdivide(path[idx_max:], epsilon)
            return left + right
        else:
            return [path]

    def compute_features(self, strokes: List[List[Tuple[int, int]]]) -> Dict:
        orientations = []
        lengths = []
        curvatures = []
        transitions = []

        for stroke in strokes:
            # Subdivide curved strokes into linear primitives
            segments = self._recursive_subdivide(stroke, self.epsilon)
            
            prev_angle = None
            for segment in segments:
                if len(segment) < 2:
                    continue
                
                # 1. Orientation
                dy = segment[-1][0] - segment[0][0]
                dx = segment[-1][1] - segment[0][1]
                angle = math.degrees(math.atan2(-dy, dx)) % 180
                orientations.append(angle)
                
                # 2. Length
                length = math.sqrt(dy**2 + dx**2)
                lengths.append(length)
                
                # 3. Curvature (Approximated for the segment's deviation from start-end)
                # Since we subdivide until error < epsilon, we can use the ratio
                # of chord length to arc length or similar. 
                # Better: Use the max deviation that caused the split.
                # For simplicity here, we represent curvature as the angle change at junctions.
                
                chord_len = math.sqrt(dy**2 + dx**2)
                # Estimate true arc length by summing pixels
                arc_len = 0
                for i in range(len(segment)-1):
                    arc_len += math.sqrt((segment[i+1][0]-segment[i][0])**2 + (segment[i+1][1]-segment[i][1])**2)
                
                # Tortuosity-based curvature approx
                curve = (arc_len / (chord_len + 1e-7)) - 1
                curvatures.append(curve)
                
                current_angle = math.atan2(-dy, dx)
                if prev_angle is not None:
                    # Directional transition between segments
                    trans = (current_angle - prev_angle + math.pi) % (2*math.pi) - math.pi
                    transitions.append(abs(trans))
                prev_angle = current_angle

        return {
            "orientations": orientations,
            "lengths": lengths,
            "curvatures": curvatures,
            "transitions": transitions
        }

    def generate_distribution_report(self, features: Dict) -> Dict:
        """
        Calculates histograms and entropy for the features.
        """
        report = {}
        for key, vals in features.items():
            if not vals:
                report[key] = {"hist": [], "bins": [], "entropy": 0}
                continue
                
            # Use fixed bins for consistency
            if key == "orientations":
                hist, bins = np.histogram(vals, bins=18, range=(0, 180), density=True)
            elif key == "lengths":
                hist, bins = np.histogram(vals, bins=20, range=(0, 200), density=True)
            else: # curvatures and transitions (0 to pi approx)
                hist, bins = np.histogram(vals, bins=20, range=(0, math.pi), density=True)
            
            # Calculate Shannon Entropy
            prob = hist / (np.sum(hist) + 1e-7)
            entropy = -np.sum(prob * np.log2(prob + 1e-7))
            
            report[key] = {
                "hist": hist.tolist(),
                "bins": bins.tolist(),
                "entropy": float(entropy)
            }
        return report

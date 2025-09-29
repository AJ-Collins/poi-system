"""
Core management logic for POI Management System.
"""
from typing import Dict, List, Optional, Tuple
from models import POI, POIType, Visitor
import math

# Epsilon for floating-point comparisons
EPSILON = 1e-9


class POIManager:
    """Main manager for POI, POI Types, and Visitors."""
    
    def __init__(self):
        self.poi_types: Dict[str, POIType] = {}
        self.pois: Dict[int, POI] = {}
        self.visitors: Dict[int, Visitor] = {}
        self._next_poi_id = 1
        self._next_visitor_id = 1
        self._used_poi_ids = set()
        self._used_visitor_ids = set()
    
    # POI Type Management
    def add_poi_type(self, name: str, attributes: Dict[str, str]) -> bool:
        """Add a new POI type."""
        if name in self.poi_types:
            return False
        self.poi_types[name] = POIType(name, attributes)
        return True
    
    def delete_poi_type(self, name: str) -> Tuple[bool, str]:
        """Delete a POI type if no POIs of that type exist."""
        if name not in self.poi_types:
            return False, "POI type does not exist"
        
        # Check if any POIs use this type
        for poi in self.pois.values():
            if poi.type == name:
                return False, "Cannot delete: POIs of this type exist"
        
        del self.poi_types[name]
        return True, "POI type deleted successfully"
    
    def get_poi_type(self, name: str) -> Optional[POIType]:
        """Get a POI type by name."""
        return self.poi_types.get(name)
    
    # POI Management
    def add_poi(self, name: str, x: int, y: int, poi_type: str, 
                attributes: Dict[str, str]) -> Tuple[bool, str, Optional[int]]:
        """Add a new POI."""
        # Validate coordinates
        if not (0 <= x <= 1000 and 0 <= y <= 1000):
            return False, "Coordinates must be within [0, 1000]", None
        
        # Validate POI type exists
        if poi_type not in self.poi_types:
            return False, f"POI type '{poi_type}' does not exist", None
        
        # Generate unique ID
        poi_id = self._next_poi_id
        self._next_poi_id += 1
        self._used_poi_ids.add(poi_id)
        
        # Create POI
        poi = POI(poi_id, name, x, y, poi_type, attributes)
        self.pois[poi_id] = poi
        
        return True, f"POI created with ID {poi_id}", poi_id
    
    def delete_poi(self, poi_id: int) -> Tuple[bool, str]:
        """Delete a POI by ID."""
        if poi_id not in self.pois:
            return False, "POI does not exist"
        
        del self.pois[poi_id]
        return True, "POI deleted successfully"
    
    def get_poi(self, poi_id: int) -> Optional[POI]:
        """Get a POI by ID."""
        return self.pois.get(poi_id)
    
    # Visitor Management
    def add_visitor(self, name: str, nationality: str) -> Tuple[bool, str, int]:
        """Add a new visitor."""
        visitor_id = self._next_visitor_id
        self._next_visitor_id += 1
        self._used_visitor_ids.add(visitor_id)
        
        visitor = Visitor(visitor_id, name, nationality)
        self.visitors[visitor_id] = visitor
        
        return True, f"Visitor created with ID {visitor_id}", visitor_id
    
    def add_visit(self, visitor_id: int, poi_id: int, date: str, 
                  rating: Optional[int] = None) -> Tuple[bool, str]:
        """Record a visit."""
        if visitor_id not in self.visitors:
            return False, "Visitor does not exist"
        
        if poi_id not in self.pois:
            return False, "POI does not exist"
        
        self.visitors[visitor_id].add_visit(poi_id, date, rating)
        return True, "Visit recorded successfully"
    
    def get_visitor(self, visitor_id: int) -> Optional[Visitor]:
        """Get a visitor by ID."""
        return self.visitors.get(visitor_id)
    
    # Query Methods - POI Queries
    def list_pois_by_type(self, poi_type: str) -> List[POI]:
        """List all POIs of a given type."""
        return [poi for poi in self.pois.values() if poi.type == poi_type]
    
    def find_closest_poi_pair(self) -> Optional[Tuple[POI, POI, float]]:
        """Find the closest pair of POIs using brute force."""
        if len(self.pois) < 2:
            return None
        
        poi_list = list(self.pois.values())
        min_dist = float('inf')
        closest_pair = None
        
        for i in range(len(poi_list)):
            for j in range(i + 1, len(poi_list)):
                dist = poi_list[i].distance_to_poi(poi_list[j])
                if dist < min_dist - EPSILON:
                    min_dist = dist
                    closest_pair = (poi_list[i], poi_list[j])
        
        return (closest_pair[0], closest_pair[1], min_dist) if closest_pair else None
    
    def count_pois_per_type(self) -> Dict[str, int]:
        """Count POIs per type."""
        counts = {}
        for poi in self.pois.values():
            counts[poi.type] = counts.get(poi.type, 0) + 1
        return counts
    
    def list_pois_within_radius(self, x: int, y: int, radius: float) -> List[POI]:
        """List all POIs within a radius of a coordinate."""
        result = []
        for poi in self.pois.values():
            dist = poi.distance_to(x, y)
            if dist <= radius + EPSILON:
                result.append(poi)
        return result
    
    def list_k_nearest_pois(self, x: int, y: int, k: int) -> List[Tuple[POI, float]]:
        """List the k nearest POIs to a coordinate."""
        # Calculate distances
        poi_distances = []
        for poi in self.pois.values():
            dist = poi.distance_to(x, y)
            poi_distances.append((poi, dist))
        
        # Sort by distance, then by ID for tie-breaking
        poi_distances.sort(key=lambda item: (item[1], item[0].id))
        
        return poi_distances[:k]
    
    # Query Methods - Visitor Queries
    def list_pois_visited_by_visitor(self, visitor_id: int) -> List[Tuple[POI, int]]:
        """List all POIs visited by a visitor with visit counts."""
        visitor = self.visitors.get(visitor_id)
        if not visitor:
            return []
        
        # Count visits per POI
        visit_counts = {}
        for visit in visitor.visits:
            visit_counts[visit.poi_id] = visit_counts.get(visit.poi_id, 0) + 1
        
        # Get POI objects
        result = []
        for poi_id, count in visit_counts.items():
            poi = self.pois.get(poi_id)
            if poi:
                result.append((poi, count))
        
        return result
    
    def count_visitors_per_poi(self) -> Dict[int, int]:
        """Count unique visitors per POI."""
        visitor_counts = {}
        
        for visitor in self.visitors.values():
            unique_pois = visitor.get_unique_poi_ids()
            for poi_id in unique_pois:
                if poi_id in self.pois:  # Only count if POI still exists
                    visitor_counts[poi_id] = visitor_counts.get(poi_id, 0) + 1
        
        return visitor_counts
    
    def count_pois_per_visitor(self) -> Dict[int, int]:
        """Count unique POIs per visitor."""
        poi_counts = {}
        
        for visitor in self.visitors.values():
            unique_pois = visitor.get_unique_poi_ids()
            # Only count POIs that still exist
            valid_pois = [pid for pid in unique_pois if pid in self.pois]
            poi_counts[visitor.id] = len(valid_pois)
        
        return poi_counts
    
    def list_top_k_visitors(self, k: int) -> List[Tuple[Visitor, int]]:
        """List top k visitors who visited the most unique POIs."""
        poi_counts = self.count_pois_per_visitor()
        
        # Sort by count (descending), then by visitor ID (ascending) for tie-breaking
        visitor_rankings = []
        for visitor_id, count in poi_counts.items():
            visitor = self.visitors.get(visitor_id)
            if visitor:
                visitor_rankings.append((visitor, count))
        
        visitor_rankings.sort(key=lambda item: (-item[1], item[0].id))
        
        return visitor_rankings[:k]
    
    def list_top_k_pois(self, k: int) -> List[Tuple[POI, int]]:
        """List top k POIs with the most unique visitors."""
        visitor_counts = self.count_visitors_per_poi()
        
        # Sort by count (descending), then by POI ID (ascending) for tie-breaking
        poi_rankings = []
        for poi_id, count in visitor_counts.items():
            poi = self.pois.get(poi_id)
            if poi:
                poi_rankings.append((poi, count))
        
        poi_rankings.sort(key=lambda item: (-item[1], item[0].id))
        
        return poi_rankings[:k]
    
    def list_coverage_fair_visitors(self, m: int, t: int) -> List[Visitor]:
        """
        List visitors who visited at least m POIs across at least t distinct POI types.
        """
        result = []
        
        for visitor in self.visitors.values():
            unique_poi_ids = visitor.get_unique_poi_ids()
            # Only count POIs that still exist
            valid_pois = [self.pois[pid] for pid in unique_poi_ids if pid in self.pois]
            
            if len(valid_pois) >= m:
                # Count distinct POI types
                poi_types = set(poi.type for poi in valid_pois)
                if len(poi_types) >= t:
                    result.append(visitor)
        
        return result
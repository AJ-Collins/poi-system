"""
Data models for the POI Management System.
"""
from typing import Dict, List, Optional, Tuple
from datetime import datetime


class POIType:
    """Represents a type of Point of Interest with its attributes."""
    
    def __init__(self, name: str, attributes: Dict[str, str]):
        self.name = name
        self.attributes = attributes 
    
    def __repr__(self):
        return f"POIType({self.name}, {self.attributes})"


class POI:
    """Represents a Point of Interest on the map."""
    
    def __init__(self, poi_id: int, name: str, x: int, y: int, poi_type: str, 
                 attributes: Dict[str, str]):
        self.id = poi_id
        self.name = name
        self.x = x
        self.y = y
        self.type = poi_type
        self.attributes = attributes
    
    def distance_to(self, x: int, y: int) -> float:
        """Calculate Euclidean distance to a coordinate."""
        return ((self.x - x) ** 2 + (self.y - y) ** 2) ** 0.5
    
    def distance_to_poi(self, other: 'POI') -> float:
        """Calculate Euclidean distance to another POI."""
        return self.distance_to(other.x, other.y)
    
    def __repr__(self):
        return f"POI(id={self.id}, name='{self.name}', pos=({self.x},{self.y}), type={self.type})"


class Visit:
    """Represents a visitor's visit to a POI."""
    
    def __init__(self, poi_id: int, date: str, rating: Optional[int] = None):
        self.poi_id = poi_id
        self.date = date
        self.rating = rating
    
    def __repr__(self):
        return f"Visit(POI={self.poi_id}, date={self.date}, rating={self.rating})"


class Visitor:
    """Represents a visitor with their visit history."""
    
    def __init__(self, visitor_id: int, name: str, nationality: str):
        self.id = visitor_id
        self.name = name
        self.nationality = nationality
        self.visits: List[Visit] = []
    
    def add_visit(self, poi_id: int, date: str, rating: Optional[int] = None):
        """Record a new visit."""
        self.visits.append(Visit(poi_id, date, rating))
    
    def get_visited_poi_ids(self) -> List[int]:
        """Get list of all POI IDs visited (with duplicates for multiple visits)."""
        return [visit.poi_id for visit in self.visits]
    
    def get_unique_poi_ids(self) -> set:
        """Get set of unique POI IDs visited."""
        return set(self.get_visited_poi_ids())
    
    def __repr__(self):
        return f"Visitor(id={self.id}, name='{self.name}', nationality={self.nationality}, visits={len(self.visits)})"
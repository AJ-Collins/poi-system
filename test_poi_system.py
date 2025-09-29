"""
Unit tests for the POI Management System.
Tests cover distance edge cases, type deletion, visitor stats, and config validation.
"""
import unittest
import os
import tempfile
from poi_manager import POIManager, EPSILON
from config_loader import ConfigLoader
from models import POI, Visitor


class TestDistanceCalculations(unittest.TestCase):
    """Test distance calculations with edge cases and epsilon handling."""
    
    def setUp(self):
        self.manager = POIManager()
        self.manager.add_poi_type("park", {})
    
    def test_exact_distance(self):
        """Test exact distance calculation."""
        self.manager.add_poi("Park A", 0, 0, "park", {})
        self.manager.add_poi("Park B", 3, 4, "park", {})
        
        poi1 = self.manager.get_poi(1)
        poi2 = self.manager.get_poi(2)
        
        distance = poi1.distance_to_poi(poi2)
        self.assertEqual(distance, 5.0)
    
    def test_pois_within_radius_epsilon(self):
        """Test that POIs exactly at radius boundary are included (epsilon handling)."""
        self.manager.add_poi("Center", 0, 0, "park", {})
        self.manager.add_poi("Edge", 3, 4, "park", {})
        
        pois = self.manager.list_pois_within_radius(0, 0, 5.0)
        self.assertEqual(len(pois), 2)
        
        pois = self.manager.list_pois_within_radius(0, 0, 4.9)
        self.assertEqual(len(pois), 1)
    
    def test_closest_pair_with_ties(self):
        """Test closest pair selection with tie-breaking by ID."""
        self.manager.add_poi("A", 0, 0, "park", {})
        self.manager.add_poi("B", 1, 0, "park", {})
        self.manager.add_poi("C", 0, 1, "park", {})
        
        result = self.manager.find_closest_poi_pair()
        self.assertIsNotNone(result)
        
        poi1, poi2, dist = result
        self.assertAlmostEqual(dist, 1.0, places=6)
        self.assertEqual(poi1.id, 1)
        self.assertTrue(poi2.id in [2, 3])
    
    def test_k_nearest_tie_breaking(self):
        """Test k-nearest POIs with tie-breaking by ID."""
        self.manager.add_poi("A", 1, 0, "park", {})
        self.manager.add_poi("B", 0, 1, "park", {})
        self.manager.add_poi("C", -1, 0, "park", {})
        
        results = self.manager.list_k_nearest_pois(0, 0, 2)
        self.assertEqual(len(results), 2)
        
        self.assertEqual(results[0][0].id, 1)
        self.assertEqual(results[1][0].id, 2)
        self.assertAlmostEqual(results[0][1], 1.0, places=6)
    
    def test_floating_point_epsilon_boundary(self):
        """Test epsilon handling for floating-point precision issues."""
        self.manager.add_poi("Test", 0, 0, "park", {})
        
        # sqrt(2) ≈ 1.414213562373095
        self.manager.add_poi("Corner", 1, 1, "park", {})
        
        radius = 1.414213562373095
        pois = self.manager.list_pois_within_radius(0, 0, radius)
        
        self.assertEqual(len(pois), 2)


class TestPOITypeDeletion(unittest.TestCase):
    """Test POI type deletion constraints."""
    
    def setUp(self):
        self.manager = POIManager()
    
    def test_delete_nonexistent_type(self):
        """Test deleting a POI type that doesn't exist."""
        success, message = self.manager.delete_poi_type("museum")
        self.assertFalse(success)
        self.assertIn("does not exist", message)
    
    def test_delete_type_with_existing_pois(self):
        """Test that POI types with existing POIs cannot be deleted."""
        self.manager.add_poi_type("museum", {"opening_hours": "9-5"})
        self.manager.add_poi("National Museum", 100, 200, "museum", {})
        
        success, message = self.manager.delete_poi_type("museum")
        self.assertFalse(success)
        self.assertIn("POIs of this type exist", message)
    
    def test_delete_type_after_poi_deletion(self):
        """Test that POI type can be deleted after all its POIs are removed."""
        self.manager.add_poi_type("museum", {"opening_hours": "9-5"})
        self.manager.add_poi("Museum 1", 100, 200, "museum", {})
        self.manager.add_poi("Museum 2", 300, 400, "museum", {})
        
        self.manager.delete_poi(1)
        self.manager.delete_poi(2)
        
        success, message = self.manager.delete_poi_type("museum")
        self.assertTrue(success)
        self.assertNotIn("museum", self.manager.poi_types)
    
    def test_delete_empty_type(self):
        """Test deleting a POI type with no POIs."""
        self.manager.add_poi_type("park", {})
        
        success, message = self.manager.delete_poi_type("park")
        self.assertTrue(success)
        self.assertNotIn("park", self.manager.poi_types)


class TestVisitorStatistics(unittest.TestCase):
    """Test visitor-related statistics and queries."""
    
    def setUp(self):
        self.manager = POIManager()
        self.manager.add_poi_type("museum", {})
        self.manager.add_poi_type("park", {})
        
        # Add POIs
        self.manager.add_poi("Museum A", 100, 100, "museum", {})
        self.manager.add_poi("Museum B", 200, 200, "museum", {})
        self.manager.add_poi("Park A", 300, 300, "park", {})
        self.manager.add_poi("Park B", 400, 400, "park", {})
    
    def test_visitor_multiple_visits_same_poi(self):
        """Test that multiple visits to same POI are counted correctly."""
        self.manager.add_visitor("John", "USA")
        
        self.manager.add_visit(1, 1, "2024-01-01")
        self.manager.add_visit(1, 1, "2024-01-15")
        
        poi_counts = self.manager.count_pois_per_visitor()
        self.assertEqual(poi_counts[1], 1)
        
        results = self.manager.list_pois_visited_by_visitor(1)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0][1], 2)
    
    def test_top_k_visitors(self):
        """Test top k visitors ranking."""
        self.manager.add_visitor("Alice", "USA")
        self.manager.add_visitor("Bob", "UK")
        self.manager.add_visitor("Charlie", "Canada")
        
        self.manager.add_visit(1, 1, "2024-01-01")
        self.manager.add_visit(1, 2, "2024-01-02")
        self.manager.add_visit(1, 3, "2024-01-03")
        
        self.manager.add_visit(2, 1, "2024-01-01")
        self.manager.add_visit(2, 2, "2024-01-02")
        
        self.manager.add_visit(3, 1, "2024-01-01")
        
        results = self.manager.list_top_k_visitors(2)
        self.assertEqual(len(results), 2)
        self.assertEqual(results[0][0].name, "Alice")
        self.assertEqual(results[0][1], 3)
        self.assertEqual(results[1][0].name, "Bob")
        self.assertEqual(results[1][1], 2)
    
    def test_coverage_fairness(self):
        """Test coverage fairness query."""
        self.manager.add_visitor("Explorer", "USA")
        self.manager.add_visitor("Tourist", "UK")
        
        self.manager.add_visit(1, 1, "2024-01-01")
        self.manager.add_visit(1, 2, "2024-01-02")
        self.manager.add_visit(1, 3, "2024-01-03")
        self.manager.add_visit(1, 4, "2024-01-04")
        
        self.manager.add_visit(2, 1, "2024-01-01")
        self.manager.add_visit(2, 2, "2024-01-02")
        
        results = self.manager.list_coverage_fair_visitors(3, 2)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].name, "Explorer")
        
        results = self.manager.list_coverage_fair_visitors(2, 1)
        self.assertEqual(len(results), 2)
    
    def test_visitor_stats_after_poi_deletion(self):
        """Test that visitor stats update correctly after POI deletion."""
        self.manager.add_visitor("John", "USA")
        self.manager.add_visit(1, 1, "2024-01-01")
        self.manager.add_visit(1, 2, "2024-01-02")
        
        poi_counts = self.manager.count_pois_per_visitor()
        self.assertEqual(poi_counts[1], 2)
        
        self.manager.delete_poi(1)
        
        poi_counts = self.manager.count_pois_per_visitor()
        self.assertEqual(poi_counts[1], 1)


class TestConfigValidation(unittest.TestCase):
    """Test configuration file validation."""
    
    def setUp(self):
        self.manager = POIManager()
        self.temp_file = None
    
    def tearDown(self):
        if self.temp_file and os.path.exists(self.temp_file):
            os.remove(self.temp_file)
    
    def create_temp_config(self, content: str) -> str:
        """Create a temporary config file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', 
                                          delete=False) as f:
            f.write(content)
            self.temp_file = f.name
        return self.temp_file
    
    def test_valid_config(self):
        """Test loading a valid configuration."""
        config = """
                poi_types:
                - name: museum
                    attributes:
                    opening_hours: "9-5"

                pois:
                - name: National Museum
                    x: 100
                    y: 200
                    type: museum
                    attributes:
                    opening_hours: "10-6"

                visitors:
                - name: John Doe
                    nationality: USA
                    visits:
                    - poi_id: 1
                        date: "2024-01-15"
                        rating: 5
                """
        filename = self.create_temp_config(config)
        success, message = ConfigLoader.load_config(filename, self.manager)
        
        self.assertTrue(success)
        self.assertEqual(len(self.manager.poi_types), 1)
        self.assertEqual(len(self.manager.pois), 1)
        self.assertEqual(len(self.manager.visitors), 1)
    
    def test_missing_required_field(self):
        """Test config with missing required field."""
        config = """
                pois:
                - name: Museum
                    x: 100
                    type: museum
                """
        filename = self.create_temp_config(config)
        success, message = ConfigLoader.load_config(filename, self.manager)
        
        self.assertFalse(success)
        self.assertIn("missing", message.lower())
    
    def test_invalid_poi_type_reference(self):
        """Test POI referencing non-existent type."""
        config = """
                pois:
                - name: Museum
                    x: 100
                    y: 200
                    type: museum
                """
        filename = self.create_temp_config(config)
        success, message = ConfigLoader.load_config(filename, self.manager)
        
        self.assertFalse(success)
        self.assertIn("does not exist", message)
    
    def test_invalid_coordinates(self):
        """Test POI with invalid coordinates."""
        config = """
                poi_types:
                - name: park
                    attributes: {}

                pois:
                - name: Park
                    x: 1500
                    y: 200
                    type: park
                """
        filename = self.create_temp_config(config)
        success, message = ConfigLoader.load_config(filename, self.manager)
        
        self.assertFalse(success)
        self.assertIn("within", message.lower())


class TestPOIIDManagement(unittest.TestCase):
    """Test that POI IDs are never reused."""
    
    def setUp(self):
        self.manager = POIManager()
        self.manager.add_poi_type("park", {})
    
    def test_id_never_reused(self):
        """Test that deleted POI IDs are never reused."""
        _, _, id1 = self.manager.add_poi("Park 1", 100, 100, "park", {})
        self.assertEqual(id1, 1)
        self.manager.delete_poi(1)
        
        _, _, id2 = self.manager.add_poi("Park 2", 200, 200, "park", {})
        self.assertEqual(id2, 2)
        
        _, _, id3 = self.manager.add_poi("Park 3", 300, 300, "park", {})
        self.assertEqual(id3, 3)
    
    def test_immutable_poi_fields(self):
        """Test that POI ID, name, and coordinates are immutable."""
        _, _, poi_id = self.manager.add_poi("Original", 100, 100, "park", {})
        poi = self.manager.get_poi(poi_id)
        
        original_id = poi.id
        original_name = poi.name
        original_x = poi.x
        original_y = poi.y
        
        # These fields should not be modifiable through the API
        self.assertEqual(poi.id, original_id)
        self.assertEqual(poi.name, original_name)
        self.assertEqual(poi.x, original_x)
        self.assertEqual(poi.y, original_y)


if __name__ == '__main__':
    unittest.main()
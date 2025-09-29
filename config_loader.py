"""
Configuration loader for POI Management System.
Loads initial data from YAML files.
"""
import yaml
from typing import Dict, List, Tuple
from poi_manager import POIManager


class ConfigLoader:
    """Loads and validates YAML configuration files."""
    
    @staticmethod
    def load_config(filename: str, manager: POIManager) -> Tuple[bool, str]:
        """
        Load configuration from a YAML file.
        
        Expected structure:
        poi_types:
          - name: "museum"
            attributes:
              opening_hours: "9-5"
              entry_fee: "10"
        
        pois:
          - name: "National Museum"
            x: 100
            y: 200
            type: "museum"
            attributes:
              opening_hours: "10-6"
        
        visitors:
          - name: "John Doe"
            nationality: "USA"
            visits:
              - poi_id: 1
                date: "2024-01-15"
                rating: 5
        """
        try:
            with open(filename, 'r') as f:
                config = yaml.safe_load(f)
            
            if not config:
                return False, "Empty configuration file"
            
            # Load POI types
            if 'poi_types' in config:
                for poi_type_data in config['poi_types']:
                    success = ConfigLoader._load_poi_type(poi_type_data, manager)
                    if not success[0]:
                        return False, f"POI Type error: {success[1]}"
            
            # Load POIs
            poi_id_map = {}  # Maps config order to actual IDs
            if 'pois' in config:
                for idx, poi_data in enumerate(config['pois']):
                    success = ConfigLoader._load_poi(poi_data, manager)
                    if not success[0]:
                        return False, f"POI error: {success[1]}"
                    poi_id_map[idx + 1] = success[2]  # Map config ID to actual ID
            
            # Load visitors
            if 'visitors' in config:
                for visitor_data in config['visitors']:
                    success = ConfigLoader._load_visitor(visitor_data, manager, poi_id_map)
                    if not success[0]:
                        return False, f"Visitor error: {success[1]}"
            
            return True, "Configuration loaded successfully"
        
        except FileNotFoundError:
            return False, f"File '{filename}' not found"
        except yaml.YAMLError as e:
            return False, f"YAML parsing error: {str(e)}"
        except Exception as e:
            return False, f"Error loading configuration: {str(e)}"
    
    @staticmethod
    def _load_poi_type(data: Dict, manager: POIManager) -> Tuple[bool, str]:
        """Load a single POI type."""
        try:
            # Validate required fields
            if 'name' not in data:
                return False, "POI type missing 'name' field"
            
            name = data['name']
            attributes = data.get('attributes', {})
            
            # Validate attributes is a dict
            if not isinstance(attributes, dict):
                return False, f"POI type '{name}' attributes must be a dictionary"
            
            # Add to manager
            success = manager.add_poi_type(name, attributes)
            if not success:
                return False, f"POI type '{name}' already exists"
            
            return True, "Success"
        
        except Exception as e:
            return False, str(e)
    
    @staticmethod
    def _load_poi(data: Dict, manager: POIManager) -> Tuple[bool, str, int]:
        """Load a single POI."""
        try:
            # Validate required fields
            required_fields = ['name', 'x', 'y', 'type']
            for field in required_fields:
                if field not in data:
                    return False, f"POI missing required field '{field}'", -1
            
            name = data['name']
            x = int(data['x'])
            y = int(data['y'])
            poi_type = data['type']
            attributes = data.get('attributes', {})
            
            # Validate attributes is a dict
            if not isinstance(attributes, dict):
                return False, f"POI '{name}' attributes must be a dictionary", -1
            
            # Add to manager
            success, message, poi_id = manager.add_poi(name, x, y, poi_type, attributes)
            if not success:
                return False, message, -1
            
            return True, "Success", poi_id
        
        except ValueError as e:
            return False, f"Invalid coordinate value: {str(e)}", -1
        except Exception as e:
            return False, str(e), -1
    
    @staticmethod
    def _load_visitor(data: Dict, manager: POIManager, 
                      poi_id_map: Dict[int, int]) -> Tuple[bool, str]:
        """Load a single visitor with visits."""
        try:
            # Validate required fields
            required_fields = ['name', 'nationality']
            for field in required_fields:
                if field not in data:
                    return False, f"Visitor missing required field '{field}'"
            
            name = data['name']
            nationality = data['nationality']
            
            # Add visitor to manager
            success, message, visitor_id = manager.add_visitor(name, nationality)
            if not success:
                return False, message
            
            # Load visits
            if 'visits' in data:
                for visit_data in data['visits']:
                    # Validate visit fields
                    if 'poi_id' not in visit_data or 'date' not in visit_data:
                        return False, f"Visit for '{name}' missing required fields"
                    
                    config_poi_id = visit_data['poi_id']
                    actual_poi_id = poi_id_map.get(config_poi_id, config_poi_id)
                    date = visit_data['date']
                    rating = visit_data.get('rating')
                    
                    # Add visit
                    visit_success, visit_message = manager.add_visit(
                        visitor_id, actual_poi_id, date, rating
                    )
                    if not visit_success:
                        return False, f"Visit error for '{name}': {visit_message}"
            
            return True, "Success"
        
        except Exception as e:
            return False, str(e)
    
    @staticmethod
    def validate_config_structure(config: Dict) -> Tuple[bool, str]:
        """Validate the overall structure of a configuration."""
        valid_top_keys = {'poi_types', 'pois', 'visitors'}
        
        for key in config.keys():
            if key not in valid_top_keys:
                return False, f"Unknown top-level key: '{key}'"
        
        return True, "Valid structure"
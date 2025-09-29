"""
Command-line interface for the POI Management System.
"""
from poi_manager import POIManager
from config_loader import ConfigLoader
import sys


class CLI:
    """Command-line interface handler."""
    
    def __init__(self):
        self.manager = POIManager()
        self.running = True
    
    def display_main_menu(self):
        """Display the main menu options."""
        print("\n" + "=" * 60)
        print("POI MANAGEMENT SYSTEM")
        print("=" * 60)
        print("1.  Load Configuration File")
        print("2.  Add POI Type")
        print("3.  Delete POI Type")
        print("4.  List POI Types")
        print("5.  Add POI")
        print("6.  Delete POI")
        print("7.  List All POIs")
        print("8.  Add Visitor")
        print("9.  Record Visit")
        print("10. List All Visitors")
        print("\n--- QUERIES ---")
        print("11. List POIs by Type")
        print("12. Find Closest POI Pair")
        print("13. Count POIs per Type")
        print("14. List POIs within Radius")
        print("15. List K Nearest POIs")
        print("16. List POIs Visited by Visitor")
        print("17. Count Visitors per POI")
        print("18. Count POIs per Visitor")
        print("19. List Top K Visitors")
        print("20. List Top K POIs")
        print("21. List Coverage Fair Visitors")
        print("\n0.  Exit")
        print("=" * 60)
    
    def run(self):
        """Main loop for the CLI."""
        print("Welcome to the POI Management System!")
        
        while self.running:
            self.display_main_menu()
            choice = input("\nEnter your choice: ").strip()
            
            if choice == "0":
                self.running = False
                print("\nThank you for using the POI Management System!")
            elif choice == "1":
                self.load_config()
            elif choice == "2":
                self.add_poi_type()
            elif choice == "3":
                self.delete_poi_type()
            elif choice == "4":
                self.list_poi_types()
            elif choice == "5":
                self.add_poi()
            elif choice == "6":
                self.delete_poi()
            elif choice == "7":
                self.list_all_pois()
            elif choice == "8":
                self.add_visitor()
            elif choice == "9":
                self.record_visit()
            elif choice == "10":
                self.list_all_visitors()
            elif choice == "11":
                self.query_pois_by_type()
            elif choice == "12":
                self.query_closest_pair()
            elif choice == "13":
                self.query_count_pois_per_type()
            elif choice == "14":
                self.query_pois_within_radius()
            elif choice == "15":
                self.query_k_nearest_pois()
            elif choice == "16":
                self.query_pois_visited_by_visitor()
            elif choice == "17":
                self.query_count_visitors_per_poi()
            elif choice == "18":
                self.query_count_pois_per_visitor()
            elif choice == "19":
                self.query_top_k_visitors()
            elif choice == "20":
                self.query_top_k_pois()
            elif choice == "21":
                self.query_coverage_fair_visitors()
            else:
                print("\nInvalid choice. Please try again.")
    
    # Configuration
    def load_config(self):
        """Load configuration from a YAML file."""
        filename = input("Enter configuration filename: ").strip()
        success, message = ConfigLoader.load_config(filename, self.manager)
        
        if success:
            print(f"\n✓ {message}")
        else:
            print(f"\n✗ Error: {message}")
    
    # POI Type Management
    def add_poi_type(self):
        """Add a new POI type."""
        print("\n--- Add POI Type ---")
        name = input("POI Type name: ").strip()
        
        print("Enter attributes (key=value, one per line, empty line to finish):")
        attributes = {}
        while True:
            line = input().strip()
            if not line:
                break
            if '=' in line:
                key, value = line.split('=', 1)
                attributes[key.strip()] = value.strip()
            else:
                print("Invalid format. Use: key=value")
        
        success = self.manager.add_poi_type(name, attributes)
        if success:
            print(f"\n✓ POI Type '{name}' added successfully")
        else:
            print(f"\n✗ POI Type '{name}' already exists")
    
    def delete_poi_type(self):
        """Delete a POI type."""
        print("\n--- Delete POI Type ---")
        name = input("POI Type name: ").strip()
        
        success, message = self.manager.delete_poi_type(name)
        if success:
            print(f"\n✓ {message}")
        else:
            print(f"\n✗ {message}")
    
    def list_poi_types(self):
        """List all POI types."""
        print("\n--- POI Types ---")
        if not self.manager.poi_types:
            print("No POI types defined.")
            return
        
        for name, poi_type in self.manager.poi_types.items():
            print(f"\n{name}:")
            for key, value in poi_type.attributes.items():
                print(f"  {key}: {value}")
    
    # POI Management
    def add_poi(self):
        """Add a new POI."""
        print("\n--- Add POI ---")
        name = input("POI name: ").strip()
        
        try:
            x = int(input("X coordinate (0-1000): ").strip())
            y = int(input("Y coordinate (0-1000): ").strip())
        except ValueError:
            print("\n✗ Invalid coordinates. Must be integers.")
            return
        
        poi_type = input("POI type: ").strip()
        
        print("Enter attributes (key=value, one per line, empty line to finish):")
        attributes = {}
        while True:
            line = input().strip()
            if not line:
                break
            if '=' in line:
                key, value = line.split('=', 1)
                attributes[key.strip()] = value.strip()
        
        success, message, poi_id = self.manager.add_poi(name, x, y, poi_type, attributes)
        if success:
            print(f"\n✓ {message}")
        else:
            print(f"\n✗ {message}")
    
    def delete_poi(self):
        """Delete a POI."""
        print("\n--- Delete POI ---")
        try:
            poi_id = int(input("POI ID: ").strip())
        except ValueError:
            print("\n✗ Invalid ID. Must be an integer.")
            return
        
        success, message = self.manager.delete_poi(poi_id)
        if success:
            print(f"\n✓ {message}")
        else:
            print(f"\n✗ {message}")
    
    def list_all_pois(self):
        """List all POIs."""
        print("\n--- All POIs ---")
        if not self.manager.pois:
            print("No POIs defined.")
            return
        
        for poi in self.manager.pois.values():
            print(f"\nID: {poi.id} | {poi.name}")
            print(f"  Location: ({poi.x}, {poi.y})")
            print(f"  Type: {poi.type}")
            if poi.attributes:
                print(f"  Attributes: {poi.attributes}")
    
    # Visitor Management
    def add_visitor(self):
        """Add a new visitor."""
        print("\n--- Add Visitor ---")
        name = input("Visitor name: ").strip()
        nationality = input("Nationality: ").strip()
        
        success, message, visitor_id = self.manager.add_visitor(name, nationality)
        print(f"\n✓ {message}")
    
    def record_visit(self):
        """Record a visit."""
        print("\n--- Record Visit ---")
        try:
            visitor_id = int(input("Visitor ID: ").strip())
            poi_id = int(input("POI ID: ").strip())
        except ValueError:
            print("\n✗ Invalid ID. Must be an integer.")
            return
        
        date = input("Visit date (YYYY-MM-DD): ").strip()
        rating_input = input("Rating (1-5, or leave empty): ").strip()
        rating = int(rating_input) if rating_input else None
        
        success, message = self.manager.add_visit(visitor_id, poi_id, date, rating)
        if success:
            print(f"\n✓ {message}")
        else:
            print(f"\n✗ {message}")
    
    def list_all_visitors(self):
        """List all visitors."""
        print("\n--- All Visitors ---")
        if not self.manager.visitors:
            print("No visitors defined.")
            return
        
        for visitor in self.manager.visitors.values():
            print(f"\nID: {visitor.id} | {visitor.name}")
            print(f"  Nationality: {visitor.nationality}")
            print(f"  Total visits: {len(visitor.visits)}")
    
    # Query Methods
    def query_pois_by_type(self):
        """Query POIs by type."""
        print("\n--- List POIs by Type ---")
        poi_type = input("POI type: ").strip()
        
        pois = self.manager.list_pois_by_type(poi_type)
        if not pois:
            print(f"\nNo POIs of type '{poi_type}' found.")
            return
        
        print(f"\nPOIs of type '{poi_type}':")
        for poi in pois:
            print(f"  ID {poi.id}: {poi.name} at ({poi.x}, {poi.y})")
    
    def query_closest_pair(self):
        """Query closest pair of POIs."""
        print("\n--- Find Closest POI Pair ---")
        
        result = self.manager.find_closest_poi_pair()
        if not result:
            print("\nNeed at least 2 POIs to find closest pair.")
            return
        
        poi1, poi2, distance = result
        print(f"\nClosest pair:")
        print(f"  POI 1: {poi1.name} (ID {poi1.id}) at ({poi1.x}, {poi1.y})")
        print(f"  POI 2: {poi2.name} (ID {poi2.id}) at ({poi2.x}, {poi2.y})")
        print(f"  Distance: {distance:.4f}")
    
    def query_count_pois_per_type(self):
        """Query count of POIs per type."""
        print("\n--- Count POIs per Type ---")
        
        counts = self.manager.count_pois_per_type()
        if not counts:
            print("\nNo POIs to count.")
            return
        
        print("\nPOI counts by type:")
        for poi_type, count in sorted(counts.items()):
            print(f"  {poi_type}: {count}")
    
    def query_pois_within_radius(self):
        """Query POIs within radius."""
        print("\n--- List POIs within Radius ---")
        try:
            x = int(input("X coordinate: ").strip())
            y = int(input("Y coordinate: ").strip())
            radius = float(input("Radius: ").strip())
        except ValueError:
            print("\n✗ Invalid input.")
            return
        
        pois = self.manager.list_pois_within_radius(x, y, radius)
        if not pois:
            print(f"\nNo POIs within radius {radius} of ({x}, {y}).")
            return
        
        print(f"\nPOIs within radius {radius} of ({x}, {y}):")
        for poi in pois:
            dist = poi.distance_to(x, y)
            print(f"  ID {poi.id}: {poi.name} at ({poi.x}, {poi.y}) - distance: {dist:.4f}")
    
    def query_k_nearest_pois(self):
        """Query k nearest POIs."""
        print("\n--- List K Nearest POIs ---")
        try:
            x = int(input("X coordinate: ").strip())
            y = int(input("Y coordinate: ").strip())
            k = int(input("K (number of POIs): ").strip())
        except ValueError:
            print("\n✗ Invalid input.")
            return
        
        results = self.manager.list_k_nearest_pois(x, y, k)
        if not results:
            print(f"\nNo POIs found.")
            return
        
        print(f"\n{len(results)} nearest POIs to ({x}, {y}):")
        for poi, dist in results:
            print(f"  ID {poi.id}: {poi.name} at ({poi.x}, {poi.y}) - distance: {dist:.4f}")
    
    def query_pois_visited_by_visitor(self):
        """Query POIs visited by a visitor."""
        print("\n--- List POIs Visited by Visitor ---")
        try:
            visitor_id = int(input("Visitor ID: ").strip())
        except ValueError:
            print("\n✗ Invalid ID.")
            return
        
        visitor = self.manager.get_visitor(visitor_id)
        if not visitor:
            print(f"\nVisitor ID {visitor_id} not found.")
            return
        
        results = self.manager.list_pois_visited_by_visitor(visitor_id)
        if not results:
            print(f"\n{visitor.name} has not visited any POIs.")
            return
        
        print(f"\nPOIs visited by {visitor.name}:")
        for poi, count in results:
            print(f"  ID {poi.id}: {poi.name} - visited {count} time(s)")
    
    def query_count_visitors_per_poi(self):
        """Query count of visitors per POI."""
        print("\n--- Count Visitors per POI ---")
        
        counts = self.manager.count_visitors_per_poi()
        if not counts:
            print("\nNo visitor data available.")
            return
        
        print("\nVisitor counts by POI:")
        for poi_id, count in sorted(counts.items()):
            poi = self.manager.get_poi(poi_id)
            if poi:
                print(f"  ID {poi_id} ({poi.name}): {count} visitor(s)")
    
    def query_count_pois_per_visitor(self):
        """Query count of POIs per visitor."""
        print("\n--- Count POIs per Visitor ---")
        
        counts = self.manager.count_pois_per_visitor()
        if not counts:
            print("\nNo visitor data available.")
            return
        
        print("\nPOI counts by visitor:")
        for visitor_id, count in sorted(counts.items()):
            visitor = self.manager.get_visitor(visitor_id)
            if visitor:
                print(f"  ID {visitor_id} ({visitor.name}): {count} POI(s)")
    
    def query_top_k_visitors(self):
        """Query top k visitors."""
        print("\n--- List Top K Visitors ---")
        try:
            k = int(input("K (number of visitors): ").strip())
        except ValueError:
            print("\n✗ Invalid input.")
            return
        
        results = self.manager.list_top_k_visitors(k)
        if not results:
            print("\nNo visitors found.")
            return
        
        print(f"\nTop {len(results)} visitors (by unique POIs visited):")
        for rank, (visitor, count) in enumerate(results, 1):
            print(f"  {rank}. {visitor.name} (ID {visitor.id}): {count} POI(s)")
    
    def query_top_k_pois(self):
        """Query top k POIs."""
        print("\n--- List Top K POIs ---")
        try:
            k = int(input("K (number of POIs): ").strip())
        except ValueError:
            print("\n✗ Invalid input.")
            return
        
        results = self.manager.list_top_k_pois(k)
        if not results:
            print("\nNo POIs found.")
            return
        
        print(f"\nTop {len(results)} POIs (by unique visitors):")
        for rank, (poi, count) in enumerate(results, 1):
            print(f"  {rank}. {poi.name} (ID {poi.id}): {count} visitor(s)")
    
    def query_coverage_fair_visitors(self):
        """Query coverage fair visitors."""
        print("\n--- List Coverage Fair Visitors ---")
        try:
            m = int(input("Minimum POIs visited (m): ").strip())
            t = int(input("Minimum distinct POI types (t): ").strip())
        except ValueError:
            print("\n✗ Invalid input.")
            return
        
        visitors = self.manager.list_coverage_fair_visitors(m, t)
        if not visitors:
            print(f"\nNo visitors found who visited at least {m} POIs across {t} types.")
            return
        
        print(f"\nVisitors who visited ≥{m} POIs across ≥{t} types:")
        for visitor in visitors:
            unique_pois = [self.manager.get_poi(pid) for pid in visitor.get_unique_poi_ids() 
                          if pid in self.manager.pois]
            types = set(poi.type for poi in unique_pois)
            print(f"  {visitor.name} (ID {visitor.id}): {len(unique_pois)} POIs, {len(types)} types")


def main():
    """Entry point for the CLI application."""
    cli = CLI()
    cli.run()


if __name__ == "__main__":
    main()
# POI Management System

A Python-based Point of Interest (POI) Management System with command-line interface for managing POI types, POIs, and visitor data on a 1000×1000 grid.

## Project Structure

```
poi-management-system/
├── models.py              # Data models (POI, POIType, Visitor, Visit)
├── poi_manager.py         # Core management logic and queries
├── config_loader.py       # YAML configuration loader
├── cli.py                 # Command-line interface
├── test_poi_system.py     # Unit tests
├── sample_config.yaml     # Sample configuration file
├── requirements.txt       # Python dependencies
└── README.md              # This file
```

## Installation

1. **Install Python 3.8 or higher**

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

## Usage

### Running the Application

```bash
python cli.py
```

### Loading Configuration

On startup, you can load an initial configuration file:

1. Select option `1` from the main menu
2. Enter the filename (e.g., `sample_config.yaml`)

### Sample Operations

The system provides a text-based menu with the following operations:

#### POI Type Management
- **Add POI Type**: Define new types (museum, park, restaurant) with custom attributes
- **Delete POI Type**: Remove types (only if no POIs of that type exist)
- **List POI Types**: View all defined types and their attributes

#### POI Management
- **Add POI**: Create new POIs with coordinates (0-1000), type, and attributes
- **Delete POI**: Remove POIs by ID
- **List All POIs**: View all POIs with details

#### Visitor Management
- **Add Visitor**: Register new visitors with name and nationality
- **Record Visit**: Log visits to POIs with date and optional rating
- **List All Visitors**: View all visitors and their visit counts

#### Queries

**POI Queries:**
- List all POIs of a given type
- Find the closest pair of POIs (Euclidean distance)
- Count POIs per type
- List POIs within a radius of coordinates
- List k nearest POIs to coordinates

**Visitor Queries:**
- List POIs visited by a specific visitor
- Count visitors per POI
- Count POIs per visitor
- List top k visitors (most POIs visited)
- List top k POIs (most visitors)
- List coverage fair visitors (≥m POIs across ≥t types)

## Data Model

### Map
- 1000 × 1000 integer coordinate grid
- Valid coordinates: (0,0) to (1000,1000)

### POI Types
- Name and custom attributes (key-value pairs)
- Examples: `museum`, `park`, `restaurant`
- Can only be deleted if no POIs of that type exist

### POIs
- **Immutable fields**: ID, name, coordinates
- **Mutable fields**: type attributes
- Unique ID (never reused, even after deletion)
- Type must reference an existing POI type

### Visitors
- Unique ID, name, nationality
- List of visits (POI ID, date, optional rating)
- No deletion functionality required

## Design Decisions

### 1. Distance Calculations
- Uses Euclidean distance: `sqrt((x2-x1)² + (y2-y1)²)`
- **Epsilon handling**: `EPSILON = 1e-9` for floating-point comparisons
- POIs at exactly radius boundary are included

### 2. Tie-Breaking Rules
- When distances are equal (within epsilon), sort by POI ID (ascending)
- Ensures deterministic results across queries

### 3. Visit Counting
- **Unique visits**: Count distinct POIs (for top visitors/POIs)
- **Multiple visits**: Same visitor can visit same POI multiple times
- Coverage fairness uses unique POIs only

### 4. ID Management
- POI and Visitor IDs are auto-incremented
- **Never reused**: Deleted IDs remain retired
- Ensures referential integrity in historical data

### 5. Config Validation
- Required fields checked for all entities
- POI type references validated
- Coordinate bounds enforced (0-1000)
- Handles missing/extra fields gracefully

## Running Tests

Execute all unit tests:

```bash
python -m unittest test_poi_system.py
```

Or run specific test classes:

```bash
python -m unittest test_poi_system.TestDistanceCalculations
python -m unittest test_poi_system.TestPOITypeDeletion
python -m unittest test_poi_system.TestVisitorStatistics
python -m unittest test_poi_system.TestConfigValidation
```

### Test Coverage

The test suite includes 6+ tests covering:

1. **Distance Edge Cases**
   - Exact distance calculations
   - Epsilon boundary handling
   - Tie-breaking in closest pair
   - K-nearest POI ranking

2. **Type Deletion**
   - Constraint enforcement (no POIs exist)
   - Deletion after POI removal
   - Non-existent type handling

3. **Visitor Statistics**
   - Multiple visits to same POI
   - Top k visitor rankings
   - Coverage fairness queries
   - Stats after POI deletion

4. **Config Validation**
   - Valid configuration loading
   - Missing required fields
   - Invalid type references
   - Coordinate validation

5. **ID Management**
   - ID never reused after deletion
   - Sequential ID assignment

## Sample Menu Flow

```
POI MANAGEMENT SYSTEM
============================================================
1.  Load Configuration File
2.  Add POI Type
...
11. List POIs by Type
12. Find Closest POI Pair
...

Enter your choice: 1
Enter configuration filename: sample_config.yaml

✓ Configuration loaded successfully

Enter your choice: 12

--- Find Closest POI Pair ---

Closest pair:
  POI 1: National History Museum (ID 1) at (150, 200)
  POI 2: Art Gallery Downtown (ID 3) at (300, 250)
  Distance: 158.1139
```

## Configuration File Format

```yaml
poi_types:
  - name: museum
    attributes:
      opening_hours: "9-5"
      entry_fee: "10 USD"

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
```

## Edge Cases and Policies

### Floating-Point Precision
- Distance comparisons use epsilon (1e-9)
- POIs within `distance ≤ radius + epsilon` are included
- Prevents floating-point errors from excluding boundary cases

### Deleted POIs
- Visitor visit history retains references to deleted POIs
- Queries filter out deleted POIs automatically
- Historical data remains intact

### Tie-Breaking
- Equal distances: sort by POI ID (ascending)
- Equal visitor counts: sort by visitor ID (ascending)
- Equal POI visitor counts: sort by POI ID (ascending)

### Multiple Visits
- Same visitor can visit same POI multiple times
- Unique POI count: counts distinct POIs
- Visit list: shows visit count per POI

## Reflection

### Design Trade-offs

**Separation of Concerns**: The project uses a modular architecture with separate files for models, management logic, configuration loading, and CLI. This improves maintainability and testability but adds complexity in imports and dependencies.

**In-Memory Storage**: All data is stored in Python dictionaries for fast access (O(1) lookups). This is efficient for small to medium datasets but doesn't scale to very large datasets or support persistence beyond config files.

**ID Management**: Never reusing IDs ensures data integrity and simplifies debugging but uses more memory over time. An alternative would be ID recycling with careful reference checking, but this adds complexity.

**Epsilon Handling**: Using a fixed epsilon (1e-9) for distance comparisons handles floating-point precision issues effectively. However, very large coordinate values might need adaptive epsilon. The current implementation is sufficient for a 1000×1000 grid.

**Visit Counting**: Supporting both unique and total visit counts adds complexity but provides richer analytics. The trade-off is increased processing for queries that need to distinguish between these counts.

**Config Validation**: Comprehensive validation catches errors early but makes the config loader more complex. This is worthwhile for production systems where invalid data could cause crashes.

# poi-system

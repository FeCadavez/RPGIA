"""
JSONL writer for processed adventure data.
"""
import json
import jsonlines
from pathlib import Path
from typing import Dict, Any, List
from datetime import datetime
import logging

from ..extractors.adventure_extractor import AdventureData

logger = logging.getLogger(__name__)


class JSONLWriter:
    """Write processed adventure data to JSONL format."""
    
    def __init__(self, output_dir: str = "adventures/processed"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True, parents=True)
        
        # Schema version for compatibility tracking
        self.schema_version = "1.0"
    
    def write_adventure(self, adventure_data: AdventureData, source_file: str) -> str:
        """
        Write a single adventure to JSONL format.
        
        Args:
            adventure_data: Processed adventure data
            source_file: Original source file path
            
        Returns:
            Path to output file
        """
        # Generate output filename
        source_path = Path(source_file)
        output_filename = f"{source_path.stem}_processed.jsonl"
        output_path = self.output_dir / output_filename
        
        # Convert to clean JSON structure
        json_data = self._adventure_to_json(adventure_data, source_file)
        
        # Write to JSONL
        with jsonlines.open(output_path, mode='w') as writer:
            writer.write(json_data)
        
        logger.info(f"Adventure written to: {output_path}")
        return str(output_path)
    
    def write_multiple_adventures(self, adventures: List[tuple], output_filename: str = None) -> str:
        """
        Write multiple adventures to a single JSONL file.
        
        Args:
            adventures: List of (AdventureData, source_file) tuples
            output_filename: Custom output filename
            
        Returns:
            Path to output file
        """
        if not output_filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"adventures_dataset_{timestamp}.jsonl"
        
        output_path = self.output_dir / output_filename
        
        with jsonlines.open(output_path, mode='w') as writer:
            for adventure_data, source_file in adventures:
                json_data = self._adventure_to_json(adventure_data, source_file)
                writer.write(json_data)
        
        logger.info(f"Dataset with {len(adventures)} adventures written to: {output_path}")
        return str(output_path)
    
    def _adventure_to_json(self, adventure_data: AdventureData, source_file: str) -> Dict[str, Any]:
        """Convert AdventureData to clean JSON structure."""
        
        # Build clean JSON structure following schema
        json_data = {
            "schema_version": self.schema_version,
            "source_file": str(Path(source_file).name),
            "processed_at": datetime.now().isoformat(),
            
            # Core adventure metadata
            "adventure": {
                "title": adventure_data.title,
                "author": adventure_data.author,
                "type": adventure_data.adventure_type,
                "setting": adventure_data.setting,
                "level_range": adventure_data.level_range,
                "summary": adventure_data.summary
            },
            
            # Characters and creatures
            "characters": {
                "npcs": self._clean_npcs(adventure_data.npcs),
                "monsters": self._clean_monsters(adventure_data.monsters)
            },
            
            # World building
            "world": {
                "locations": self._clean_locations(adventure_data.locations),
                "items": self._clean_items(adventure_data.items)
            },
            
            # Game mechanics
            "mechanics": {
                "nodes": self._clean_nodes(adventure_data.nodes),
                "choices": self._clean_choices(adventure_data.choices),
                "dc_checks": self._clean_dc_checks(adventure_data.dc_checks),
                "tables": adventure_data.tables,
                "special_rules": adventure_data.special_rules
            }
        }
        
        # Remove empty/null values recursively
        return self._remove_empty_values(json_data)
    
    def _clean_npcs(self, npcs: List[Dict]) -> List[Dict]:
        """Clean and validate NPC data."""
        cleaned = []
        for npc in npcs:
            if npc.get('name') and len(npc['name']) > 1:
                clean_npc = {
                    "name": npc['name'],
                    "description": npc.get('description'),
                    "role": npc.get('role'),
                    "attributes": npc.get('attributes', {})
                }
                # Only include if has meaningful content
                if clean_npc['description'] or clean_npc['attributes']:
                    cleaned.append(clean_npc)
        return cleaned
    
    def _clean_monsters(self, monsters: List[Dict]) -> List[Dict]:
        """Clean and validate monster data."""
        cleaned = []
        for monster in monsters:
            if monster.get('name'):
                clean_monster = {
                    "name": monster['name'],
                    "armor_class": monster.get('armor_class'),
                    "hit_points": monster.get('hit_points'),
                    "speed": monster.get('speed'),
                    "abilities": monster.get('abilities', {}),
                    "challenge_rating": monster.get('challenge_rating')
                }
                cleaned.append(clean_monster)
        return cleaned
    
    def _clean_locations(self, locations: List[Dict]) -> List[Dict]:
        """Clean and validate location data."""
        cleaned = []
        for location in locations:
            if location.get('name') and len(location['name']) > 2:
                clean_location = {
                    "name": location['name'],
                    "identifier": location.get('identifier'),
                    "description": location.get('description')
                }
                cleaned.append(clean_location)
        return cleaned
    
    def _clean_items(self, items: List[Dict]) -> List[Dict]:
        """Clean and validate item data."""
        cleaned = []
        for item in items:
            if item.get('name') and len(item['name']) > 1:
                clean_item = {
                    "name": item['name'],
                    "description": item.get('description'),
                    "damage": item.get('damage'),
                    "damage_type": item.get('damage_type'),
                    "weight": item.get('weight')
                }
                cleaned.append(clean_item)
        return cleaned
    
    def _clean_nodes(self, nodes: Dict[int, str]) -> List[Dict]:
        """Convert nodes dict to clean list format."""
        cleaned = []
        for node_id, content in nodes.items():
            if content and len(content.strip()) > 10:
                cleaned.append({
                    "id": node_id,
                    "content": content.strip()[:1000]  # Limit content length
                })
        return sorted(cleaned, key=lambda x: x['id'])
    
    def _clean_choices(self, choices: List[Dict]) -> List[Dict]:
        """Clean choice data."""
        cleaned = []
        for choice in choices:
            if choice.get('target_node'):
                clean_choice = {
                    "target_node": choice['target_node'],
                    "context": choice.get('context', '')[:200]  # Limit context
                }
                cleaned.append(clean_choice)
        return cleaned
    
    def _clean_dc_checks(self, dc_checks: List[Dict]) -> List[Dict]:
        """Clean DC check data."""
        cleaned = []
        for check in dc_checks:
            if check.get('dc') and check.get('ability'):
                clean_check = {
                    "dc": check['dc'],
                    "ability": check['ability'],
                    "skill": check.get('skill'),
                    "description": check.get('full_text', '')[:200]
                }
                cleaned.append(clean_check)
        return cleaned
    
    def _remove_empty_values(self, data: Any) -> Any:
        """Recursively remove empty values from data structure."""
        if isinstance(data, dict):
            return {
                k: self._remove_empty_values(v) 
                for k, v in data.items() 
                if v is not None and v != "" and v != [] and v != {}
            }
        elif isinstance(data, list):
            return [
                self._remove_empty_values(item) 
                for item in data 
                if item is not None and item != "" and item != {} and item != []
            ]
        else:
            return data
    
    def create_dataset_summary(self, output_dir: str = None) -> str:
        """Create a summary of the processed dataset."""
        if output_dir is None:
            output_dir = self.output_dir
        
        output_dir = Path(output_dir)
        summary_path = output_dir / "dataset_summary.json"
        
        # Find all JSONL files
        jsonl_files = list(output_dir.glob("*.jsonl"))
        
        summary = {
            "created_at": datetime.now().isoformat(),
            "schema_version": self.schema_version,
            "total_files": len(jsonl_files),
            "files": []
        }
        
        total_adventures = 0
        
        for file_path in jsonl_files:
            file_info = {
                "filename": file_path.name,
                "adventures": 0
            }
            
            try:
                with jsonlines.open(file_path, mode='r') as reader:
                    adventures = list(reader)
                    file_info["adventures"] = len(adventures)
                    total_adventures += len(adventures)
                    
                    # Sample first adventure for structure info
                    if adventures:
                        sample = adventures[0]
                        file_info["sample_structure"] = {
                            "has_npcs": bool(sample.get("characters", {}).get("npcs")),
                            "has_monsters": bool(sample.get("characters", {}).get("monsters")),
                            "has_nodes": bool(sample.get("mechanics", {}).get("nodes")),
                            "has_locations": bool(sample.get("world", {}).get("locations")),
                            "has_items": bool(sample.get("world", {}).get("items")),
                        }
                        
            except Exception as e:
                logger.error(f"Error reading {file_path}: {e}")
                file_info["error"] = str(e)
            
            summary["files"].append(file_info)
        
        summary["total_adventures"] = total_adventures
        
        # Write summary
        with open(summary_path, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Dataset summary written to: {summary_path}")
        return str(summary_path)


"""
Main pipeline for processing RPG adventure documents.
"""
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
import json

from .loaders.pdf_loader import PDFLoader
from .clean.normalizers import TextNormalizer
from .segmenters.oneshot import OneshotSegmenter
from .extractors.adventure_extractor import AdventureExtractor
from .writers.jsonl_writer import JSONLWriter

logger = logging.getLogger(__name__)


class AdventureProcessingPipeline:
    """Main pipeline for processing adventure documents into structured data."""
    
    def __init__(self, output_dir: str = "adventures/processed"):
        self.pdf_loader = PDFLoader()
        self.normalizer = TextNormalizer()
        self.segmenter = OneshotSegmenter()
        self.extractor = AdventureExtractor()
        self.writer = JSONLWriter(output_dir)
        
        # Setup logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
    
    def process_single_file(self, file_path: str, skip_on_error: bool = True) -> Optional[str]:
        """
        Process a single adventure file through the complete pipeline.
        
        Args:
            file_path: Path to the adventure file (PDF)
            skip_on_error: If True, continue on errors; if False, raise exceptions
            
        Returns:
            Path to output JSONL file, or None if failed and skip_on_error=True
        """
        try:
            logger.info(f"Processing: {file_path}")
            
            # Step 1: Load PDF
            logger.info("Step 1: Loading PDF...")
            raw_text, metadata = self.pdf_loader.load_pdf(file_path)
            
            if metadata.get('scan_detected'):
                logger.warning(f"Scan detected in {file_path} - OCR may be needed")
            
            # Step 2: Normalize text
            logger.info("Step 2: Normalizing text...")
            clean_text = self.normalizer.normalize_text(raw_text)
            
            # Step 3: Segment document
            logger.info("Step 3: Segmenting document...")
            segmented_data = self.segmenter.segment_adventure(clean_text)
            
            # Step 4: Extract structured data
            logger.info("Step 4: Extracting structured data...")
            adventure_data = self.extractor.extract_adventure_data(segmented_data)
            
            # Step 5: Write to JSONL
            logger.info("Step 5: Writing to JSONL...")
            output_path = self.writer.write_adventure(adventure_data, file_path)
            
            logger.info(f"Successfully processed {file_path} -> {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"Error processing {file_path}: {e}")
            if skip_on_error:
                return None
            else:
                raise
    
    def process_directory(self, directory_path: str, pattern: str = "*.pdf") -> Dict[str, Any]:
        """
        Process all files matching pattern in a directory.
        
        Args:
            directory_path: Directory containing adventure files
            pattern: File pattern to match (default: *.pdf)
            
        Returns:
            Processing summary
        """
        directory = Path(directory_path)
        if not directory.exists():
            raise FileNotFoundError(f"Directory not found: {directory_path}")
        
        # Find all matching files
        files = list(directory.glob(pattern))
        logger.info(f"Found {len(files)} files matching {pattern} in {directory_path}")
        
        results = {
            "total_files": len(files),
            "successful": [],
            "failed": [],
            "skipped": []
        }
        
        # Process each file
        for file_path in files:
            try:
                output_path = self.process_single_file(str(file_path), skip_on_error=True)
                if output_path:
                    results["successful"].append({
                        "input": str(file_path),
                        "output": output_path
                    })
                else:
                    results["failed"].append(str(file_path))
            except Exception as e:
                logger.error(f"Unexpected error with {file_path}: {e}")
                results["failed"].append(str(file_path))
        
        # Create consolidated dataset
        if results["successful"]:
            self._create_consolidated_dataset(results["successful"])
        
        # Create summary
        self.writer.create_dataset_summary()
        
        logger.info(f"Processing complete: {len(results['successful'])} successful, {len(results['failed'])} failed")
        return results
    
    def _create_consolidated_dataset(self, successful_files: List[Dict[str, str]]) -> str:
        """Create a single consolidated JSONL file with all adventures."""
        logger.info("Creating consolidated dataset...")
        
        all_adventures = []
        
        for file_info in successful_files:
            input_path = file_info["input"]
            output_path = file_info["output"]
            
            # Re-process to get AdventureData object
            try:
                raw_text, _ = self.pdf_loader.load_pdf(input_path)
                clean_text = self.normalizer.normalize_text(raw_text)
                segmented_data = self.segmenter.segment_adventure(clean_text)
                adventure_data = self.extractor.extract_adventure_data(segmented_data)
                
                all_adventures.append((adventure_data, input_path))
                
            except Exception as e:
                logger.error(f"Error re-processing {input_path} for consolidation: {e}")
        
        if all_adventures:
            consolidated_path = self.writer.write_multiple_adventures(
                all_adventures, 
                "consolidated_adventures.jsonl"
            )
            logger.info(f"Consolidated dataset created: {consolidated_path}")
            return consolidated_path
        
        return None
    
    def validate_output(self, jsonl_path: str) -> Dict[str, Any]:
        """
        Validate the structure and content of processed JSONL output.
        
        Args:
            jsonl_path: Path to JSONL file to validate
            
        Returns:
            Validation report
        """
        import jsonlines
        
        validation_report = {
            "file_path": jsonl_path,
            "valid": True,
            "total_entries": 0,
            "errors": [],
            "warnings": [],
            "statistics": {
                "entries_with_title": 0,
                "entries_with_npcs": 0,
                "entries_with_monsters": 0,
                "entries_with_nodes": 0,
                "entries_with_locations": 0,
                "entries_with_items": 0,
            }
        }
        
        try:
            with jsonlines.open(jsonl_path, mode='r') as reader:
                for i, entry in enumerate(reader):
                    validation_report["total_entries"] += 1
                    
                    # Validate required fields
                    if not entry.get("adventure", {}).get("title"):
                        validation_report["warnings"].append(f"Entry {i}: Missing title")
                    else:
                        validation_report["statistics"]["entries_with_title"] += 1
                    
                    # Count features
                    if entry.get("characters", {}).get("npcs"):
                        validation_report["statistics"]["entries_with_npcs"] += 1
                    
                    if entry.get("characters", {}).get("monsters"):
                        validation_report["statistics"]["entries_with_monsters"] += 1
                    
                    if entry.get("mechanics", {}).get("nodes"):
                        validation_report["statistics"]["entries_with_nodes"] += 1
                        
                    if entry.get("world", {}).get("locations"):
                        validation_report["statistics"]["entries_with_locations"] += 1
                        
                    if entry.get("world", {}).get("items"):
                        validation_report["statistics"]["entries_with_items"] += 1
                    
                    # Validate schema version
                    if not entry.get("schema_version"):
                        validation_report["warnings"].append(f"Entry {i}: Missing schema version")
                        
        except Exception as e:
            validation_report["valid"] = False
            validation_report["errors"].append(f"Failed to read JSONL: {e}")
        
        return validation_report
    
    def generate_processing_report(self, results: Dict[str, Any], output_path: str = None) -> str:
        """
        Generate a detailed processing report.
        
        Args:
            results: Results from process_directory
            output_path: Custom output path for report
            
        Returns:
            Path to generated report
        """
        if output_path is None:
            output_path = self.writer.output_dir / "processing_report.json"
        
        report = {
            "processing_summary": results,
            "timestamp": json.dumps({"created_at": "now"}),  # Will be replaced
            "pipeline_config": {
                "pdf_loader": "PDFLoader with pdfplumber + PyPDF2 fallback",
                "normalizer": "TextNormalizer with header/footer removal",
                "segmenter": "OneshotSegmenter for choice-based adventures",
                "extractor": "AdventureExtractor with ALL-CAPS NPC detection",
                "writer": "JSONLWriter with clean schema v1.0"
            }
        }
        
        # Add validation reports for successful files
        if results["successful"]:
            report["validation_reports"] = []
            for file_info in results["successful"][:5]:  # Sample first 5
                try:
                    validation = self.validate_output(file_info["output"])
                    report["validation_reports"].append(validation)
                except Exception as e:
                    logger.error(f"Error validating {file_info['output']}: {e}")
        
        # Write report
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False, default=str)
        
        logger.info(f"Processing report written to: {output_path}")
        return str(output_path)


def main():
    """Main entry point for command-line usage."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Process RPG adventure files")
    parser.add_argument("input_path", help="Input file or directory")
    parser.add_argument("--output-dir", default="adventures/processed", 
                       help="Output directory")
    parser.add_argument("--pattern", default="*.pdf", 
                       help="File pattern for directory processing")
    parser.add_argument("--validate", action="store_true",
                       help="Validate output after processing")
    
    args = parser.parse_args()
    
    # Initialize pipeline
    pipeline = AdventureProcessingPipeline(args.output_dir)
    
    input_path = Path(args.input_path)
    
    if input_path.is_file():
        # Process single file
        output_path = pipeline.process_single_file(str(input_path), skip_on_error=False)
        if output_path and args.validate:
            validation = pipeline.validate_output(output_path)
            print(f"Validation: {validation}")
    
    elif input_path.is_dir():
        # Process directory
        results = pipeline.process_directory(str(input_path), args.pattern)
        pipeline.generate_processing_report(results)
        print(f"Processed {results['total_files']} files: "
              f"{len(results['successful'])} successful, {len(results['failed'])} failed")
    
    else:
        print(f"Error: {input_path} not found")


if __name__ == "__main__":
    main()


"""
Storage utilities for saving/loading scenarios and results
"""

import json
from pathlib import Path
from typing import Optional
from datetime import datetime
from app.models import ScenarioLibrary, RiskScenario, AnalysisResults


class StorageManager:
    """Manages persistent storage of scenarios and results"""

    def __init__(self, storage_dir: str = "data"):
        """
        Initialize storage manager

        Args:
            storage_dir: Directory to store data files
        """
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(exist_ok=True)
        self.library_file = self.storage_dir / "scenario_library.json"

    def save_library(self, library: ScenarioLibrary) -> bool:
        """
        Save scenario library to JSON file

        Args:
            library: ScenarioLibrary to save

        Returns:
            True if successful
        """
        try:
            with open(self.library_file, 'w') as f:
                json.dump(library.model_dump(), f, indent=2, default=str)
            return True
        except Exception as e:
            print(f"Error saving library: {e}")
            return False

    def load_library(self) -> ScenarioLibrary:
        """
        Load scenario library from JSON file

        Returns:
            ScenarioLibrary object
        """
        if not self.library_file.exists():
            return ScenarioLibrary()

        try:
            with open(self.library_file, 'r') as f:
                data = json.load(f)
            return ScenarioLibrary(**data)
        except Exception as e:
            print(f"Error loading library: {e}")
            return ScenarioLibrary()

    def export_scenario(self, scenario: RiskScenario, filepath: str) -> bool:
        """
        Export a single scenario to JSON file

        Args:
            scenario: RiskScenario to export
            filepath: Path to save the file

        Returns:
            True if successful
        """
        try:
            with open(filepath, 'w') as f:
                json.dump(scenario.model_dump(), f, indent=2, default=str)
            return True
        except Exception as e:
            print(f"Error exporting scenario: {e}")
            return False

    def import_scenario(self, filepath: str) -> Optional[RiskScenario]:
        """
        Import a scenario from JSON file

        Args:
            filepath: Path to the scenario file

        Returns:
            RiskScenario object or None if error
        """
        try:
            with open(filepath, 'r') as f:
                data = json.load(f)
            return RiskScenario(**data)
        except Exception as e:
            print(f"Error importing scenario: {e}")
            return None

    def export_results(self, results: AnalysisResults, filepath: str) -> bool:
        """
        Export analysis results to JSON file

        Args:
            results: AnalysisResults to export
            filepath: Path to save the file

        Returns:
            True if successful
        """
        try:
            with open(filepath, 'w') as f:
                json.dump(results.model_dump(), f, indent=2, default=str)
            return True
        except Exception as e:
            print(f"Error exporting results: {e}")
            return False

    def import_results(self, filepath: str) -> Optional[AnalysisResults]:
        """
        Import analysis results from JSON file

        Args:
            filepath: Path to the results file

        Returns:
            AnalysisResults object or None if error
        """
        try:
            with open(filepath, 'r') as f:
                data = json.load(f)
            return AnalysisResults(**data)
        except Exception as e:
            print(f"Error importing results: {e}")
            return None

    def export_library(self, library: ScenarioLibrary, filepath: str) -> bool:
        """
        Export entire library to JSON file

        Args:
            library: ScenarioLibrary to export
            filepath: Path to save the file

        Returns:
            True if successful
        """
        try:
            with open(filepath, 'w') as f:
                json.dump(library.model_dump(), f, indent=2, default=str)
            return True
        except Exception as e:
            print(f"Error exporting library: {e}")
            return False

    def import_library(self, filepath: str) -> Optional[ScenarioLibrary]:
        """
        Import library from JSON file

        Args:
            filepath: Path to the library file

        Returns:
            ScenarioLibrary object or None if error
        """
        try:
            with open(filepath, 'r') as f:
                data = json.load(f)
            return ScenarioLibrary(**data)
        except Exception as e:
            print(f"Error importing library: {e}")
            return None

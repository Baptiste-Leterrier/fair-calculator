"""
Data models for FAIR risk scenarios
"""

from pydantic import BaseModel, Field, field_validator
from typing import Optional, Dict, List
from datetime import datetime
from enum import Enum


class DistributionType(str, Enum):
    """Supported distribution types"""
    BETA_PERT = "beta_pert"
    NORMAL = "normal"
    LOGNORMAL = "lognormal"
    UNIFORM = "uniform"
    TRIANGULAR = "triangular"
    EXPONENTIAL = "exponential"
    GAMMA = "gamma"
    POISSON = "poisson"
    WEIBULL = "weibull"


class Distribution(BaseModel):
    """Distribution parameters model"""
    dist_type: DistributionType = Field(default=DistributionType.BETA_PERT)
    min_val: float = Field(ge=0)
    most_likely: float = Field(ge=0)
    max_val: float = Field(ge=0)

    @field_validator('max_val')
    @classmethod
    def validate_max(cls, v, info):
        if 'min_val' in info.data and v < info.data['min_val']:
            raise ValueError('max_val must be greater than or equal to min_val')
        return v

    @field_validator('most_likely')
    @classmethod
    def validate_most_likely(cls, v, info):
        if 'min_val' in info.data and v < info.data['min_val']:
            raise ValueError('most_likely must be greater than or equal to min_val')
        if 'max_val' in info.data and v > info.data['max_val']:
            raise ValueError('most_likely must be less than or equal to max_val')
        return v


class ThreatType(str, Enum):
    """Types of threats"""
    EXTERNAL_ATTACKER = "external_attacker"
    INSIDER_THREAT = "insider_threat"
    MALWARE = "malware"
    RANSOMWARE = "ransomware"
    NATURAL_DISASTER = "natural_disaster"
    SUPPLY_CHAIN = "supply_chain"
    OTHER = "other"


class LossType(str, Enum):
    """Types of loss"""
    CONFIDENTIALITY = "confidentiality"
    AVAILABILITY = "availability"
    INTEGRITY = "integrity"


class LossForms(BaseModel):
    """Six forms of loss in FAIR"""
    productivity: Optional[Distribution] = None
    response: Optional[Distribution] = None
    replacement: Optional[Distribution] = None
    fines: Optional[Distribution] = None
    reputation: Optional[Distribution] = None
    competitive: Optional[Distribution] = None


class RiskScenario(BaseModel):
    """Complete risk scenario model"""
    # Metadata
    id: str = Field(default="")
    name: str = Field(min_length=1)
    description: str = Field(default="")
    asset: str = Field(min_length=1)
    threat_type: ThreatType
    loss_type: LossType
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

    # Analysis parameters
    time_horizon_months: int = Field(default=12, ge=1, le=120)
    iterations: int = Field(default=10000, ge=1000, le=100000)

    # Loss Event Frequency components (Option 1: use components)
    contact_frequency: Optional[Distribution] = None
    probability_of_action: Optional[Distribution] = None

    # Or direct TEF (Option 2: use direct TEF)
    tef: Optional[Distribution] = None

    # Susceptibility components (Option 1: use components)
    threat_capability: Optional[Distribution] = None  # 0-100 percentile
    resistance_strength: Optional[Distribution] = None  # 0-100 percentile

    # Or direct Susceptibility (Option 2: use direct susceptibility)
    susceptibility: Optional[Distribution] = None  # 0-1 probability

    # Loss Magnitude
    loss_forms: LossForms = Field(default_factory=LossForms)

    # Secondary Loss
    slef: Optional[Distribution] = None  # Secondary Loss Event Frequency (0-1)
    slm: Optional[Distribution] = None  # Secondary Loss Magnitude

    # Validation
    @field_validator('tef')
    @classmethod
    def validate_tef(cls, v, info):
        if v is None and (info.data.get('contact_frequency') is None or
                         info.data.get('probability_of_action') is None):
            raise ValueError('Either tef OR (contact_frequency AND probability_of_action) must be provided')
        return v

    @field_validator('susceptibility')
    @classmethod
    def validate_susceptibility(cls, v, info):
        if v is None and (info.data.get('threat_capability') is None or
                         info.data.get('resistance_strength') is None):
            raise ValueError('Either susceptibility OR (threat_capability AND resistance_strength) must be provided')
        return v

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class AnalysisResults(BaseModel):
    """Results from FAIR analysis"""
    scenario_id: str
    scenario_name: str
    timestamp: datetime = Field(default_factory=datetime.now)
    iterations: int

    # Raw samples (limited for storage)
    samples: Dict[str, List[float]] = Field(default_factory=dict)

    # Statistics for each component
    statistics: Dict[str, Dict[str, float]] = Field(default_factory=dict)

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class ScenarioLibrary(BaseModel):
    """Collection of scenarios"""
    scenarios: List[RiskScenario] = Field(default_factory=list)
    results: Dict[str, AnalysisResults] = Field(default_factory=dict)  # scenario_id -> results

    def add_scenario(self, scenario: RiskScenario):
        """Add a scenario to the library"""
        self.scenarios.append(scenario)

    def remove_scenario(self, scenario_id: str):
        """Remove a scenario from the library"""
        self.scenarios = [s for s in self.scenarios if s.id != scenario_id]
        if scenario_id in self.results:
            del self.results[scenario_id]

    def get_scenario(self, scenario_id: str) -> Optional[RiskScenario]:
        """Get a scenario by ID"""
        for scenario in self.scenarios:
            if scenario.id == scenario_id:
                return scenario
        return None

    def update_scenario(self, scenario: RiskScenario):
        """Update an existing scenario"""
        for i, s in enumerate(self.scenarios):
            if s.id == scenario.id:
                scenario.updated_at = datetime.now()
                self.scenarios[i] = scenario
                return
        raise ValueError(f"Scenario {scenario.id} not found")

    def add_results(self, results: AnalysisResults):
        """Add analysis results"""
        self.results[results.scenario_id] = results

    def get_results(self, scenario_id: str) -> Optional[AnalysisResults]:
        """Get results for a scenario"""
        return self.results.get(scenario_id)

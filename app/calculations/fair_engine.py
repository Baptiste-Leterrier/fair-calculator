"""
FAIR Framework Calculation Engine
Implements core FAIR risk quantification calculations and Monte Carlo simulation
"""

import numpy as np
from scipy import stats
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass


@dataclass
class DistributionParams:
    """Parameters for probability distributions"""
    dist_type: str  # 'beta_pert', 'normal', 'lognormal', 'uniform', 'triangular'
    min_val: float
    most_likely: float
    max_val: float


class FAIRCalculator:
    """Core FAIR calculation engine"""

    def __init__(self, iterations: int = 10000, random_seed: Optional[int] = None):
        """
        Initialize FAIR calculator

        Args:
            iterations: Number of Monte Carlo iterations
            random_seed: Random seed for reproducibility
        """
        self.iterations = iterations
        if random_seed is not None:
            np.random.seed(random_seed)

    def beta_pert_distribution(self, min_val: float, most_likely: float, max_val: float,
                               size: int, lambda_param: float = 4.0) -> np.ndarray:
        """
        Generate samples from Beta-PERT distribution

        Args:
            min_val: Minimum value
            most_likely: Most likely value (mode)
            max_val: Maximum value
            size: Number of samples
            lambda_param: Shape parameter (typically 4)

        Returns:
            Array of samples
        """
        if min_val >= max_val:
            raise ValueError("min_val must be less than max_val")
        if most_likely < min_val or most_likely > max_val:
            raise ValueError("most_likely must be between min_val and max_val")

        # Calculate PERT parameters
        mean = (min_val + lambda_param * most_likely + max_val) / (lambda_param + 2)

        if mean == most_likely:
            # Uniform distribution case
            return np.random.uniform(min_val, max_val, size)

        # Calculate alpha and beta for Beta distribution
        range_val = max_val - min_val

        if range_val == 0:
            return np.full(size, min_val)

        alpha = ((mean - min_val) * (2 * most_likely - min_val - max_val)) / \
                ((most_likely - mean) * range_val)
        beta = (alpha * (max_val - mean)) / (mean - min_val)

        # Generate Beta samples and scale
        beta_samples = np.random.beta(alpha, beta, size)
        return min_val + beta_samples * range_val

    def normal_distribution(self, min_val: float, most_likely: float, max_val: float,
                           size: int) -> np.ndarray:
        """
        Generate samples from Normal (Gaussian) distribution

        Uses 3-sigma rule: ~99.7% of values fall within min-max range

        Args:
            min_val: Minimum value (mean - 3*sigma)
            most_likely: Mean value
            max_val: Maximum value (mean + 3*sigma)
            size: Number of samples

        Returns:
            Array of samples
        """
        mean = most_likely
        std = (max_val - min_val) / 6  # 3-sigma rule
        samples = np.random.normal(mean, std, size)
        return np.clip(samples, min_val, max_val)

    def lognormal_distribution(self, min_val: float, most_likely: float, max_val: float,
                              size: int) -> np.ndarray:
        """
        Generate samples from Lognormal distribution

        Ideal for right-skewed data (low frequency, high impact events)

        Args:
            min_val: Minimum value (floor)
            most_likely: Median value
            max_val: Maximum value (ceiling)
            size: Number of samples

        Returns:
            Array of samples
        """
        if min_val <= 0:
            min_val = 0.01  # Lognormal requires positive values

        # Use most_likely as median (50th percentile)
        mu = np.log(most_likely)

        # Estimate sigma from range
        # Approximate: P95 ≈ exp(mu + 1.645*sigma)
        sigma = (np.log(max_val) - mu) / 2.5

        samples = np.random.lognormal(mu, sigma, size)
        return np.clip(samples, min_val, max_val)

    def triangular_distribution(self, min_val: float, most_likely: float, max_val: float,
                               size: int) -> np.ndarray:
        """
        Generate samples from Triangular distribution

        Simple distribution when you know min, max, and most likely value

        Args:
            min_val: Minimum value
            most_likely: Mode (peak of triangle)
            max_val: Maximum value
            size: Number of samples

        Returns:
            Array of samples
        """
        return np.random.triangular(min_val, most_likely, max_val, size)

    def uniform_distribution(self, min_val: float, max_val: float, size: int) -> np.ndarray:
        """
        Generate samples from Uniform distribution

        All values equally likely - use when you have no information about most likely value

        Args:
            min_val: Minimum value
            max_val: Maximum value
            size: Number of samples

        Returns:
            Array of samples
        """
        return np.random.uniform(min_val, max_val, size)

    def exponential_distribution(self, min_val: float, most_likely: float, max_val: float,
                                 size: int) -> np.ndarray:
        """
        Generate samples from Exponential distribution

        Models time between events (good for incident frequency)
        Most values near minimum, long tail to maximum

        Args:
            min_val: Minimum value (shift parameter)
            most_likely: Expected value above minimum
            max_val: Maximum value (ceiling)
            size: Number of samples

        Returns:
            Array of samples
        """
        # Scale parameter (mean of exponential)
        scale = most_likely - min_val if most_likely > min_val else 1.0

        samples = min_val + np.random.exponential(scale, size)
        return np.clip(samples, min_val, max_val)

    def gamma_distribution(self, min_val: float, most_likely: float, max_val: float,
                          size: int) -> np.ndarray:
        """
        Generate samples from Gamma distribution

        Flexible right-skewed distribution, good for loss magnitudes
        More control over shape than lognormal

        Args:
            min_val: Minimum value (shift parameter)
            most_likely: Mode of distribution
            max_val: Maximum value (ceiling)
            size: Number of samples

        Returns:
            Array of samples
        """
        # Estimate shape and scale parameters
        # Use method of moments approximation
        range_val = max_val - min_val
        mode_offset = most_likely - min_val

        # Shape parameter (k > 1 for unimodal)
        k = 2.0 + (mode_offset / range_val) * 3.0

        # Scale parameter
        theta = mode_offset / (k - 1) if k > 1 else mode_offset

        samples = min_val + np.random.gamma(k, theta, size)
        return np.clip(samples, min_val, max_val)

    def poisson_distribution(self, min_val: float, most_likely: float, max_val: float,
                            size: int) -> np.ndarray:
        """
        Generate samples from Poisson distribution

        Models count data (number of events in fixed time period)
        Ideal for event frequency modeling

        Args:
            min_val: Minimum count
            most_likely: Expected count (lambda parameter)
            max_val: Maximum count
            size: Number of samples

        Returns:
            Array of samples
        """
        lambda_param = most_likely
        samples = np.random.poisson(lambda_param, size).astype(float)
        return np.clip(samples, min_val, max_val)

    def weibull_distribution(self, min_val: float, most_likely: float, max_val: float,
                            size: int) -> np.ndarray:
        """
        Generate samples from Weibull distribution

        Models failure rates and time-to-event data
        Good for modeling attack success based on control strength over time

        Args:
            min_val: Minimum value (shift parameter)
            most_likely: Mode or median
            max_val: Maximum value (ceiling)
            size: Number of samples

        Returns:
            Array of samples
        """
        # Shape parameter (k)
        # k < 1: decreasing failure rate
        # k = 1: constant (exponential)
        # k > 1: increasing failure rate
        k = 2.0  # Default to increasing failure rate

        # Scale parameter from most_likely
        range_val = max_val - min_val
        mode_offset = most_likely - min_val

        # Approximate scale from mode
        scale = mode_offset / ((1 - 1/k) ** (1/k)) if k > 1 else mode_offset

        samples = min_val + scale * np.random.weibull(k, size)
        return np.clip(samples, min_val, max_val)

    def generate_distribution(self, params: DistributionParams, size: int) -> np.ndarray:
        """
        Generate samples from specified distribution

        Args:
            params: Distribution parameters
            size: Number of samples

        Returns:
            Array of samples
        """
        if params.dist_type == 'beta_pert':
            return self.beta_pert_distribution(params.min_val, params.most_likely,
                                               params.max_val, size)
        elif params.dist_type == 'normal':
            return self.normal_distribution(params.min_val, params.most_likely,
                                           params.max_val, size)
        elif params.dist_type == 'lognormal':
            return self.lognormal_distribution(params.min_val, params.most_likely,
                                              params.max_val, size)
        elif params.dist_type == 'triangular':
            return self.triangular_distribution(params.min_val, params.most_likely,
                                               params.max_val, size)
        elif params.dist_type == 'uniform':
            return self.uniform_distribution(params.min_val, params.max_val, size)
        elif params.dist_type == 'exponential':
            return self.exponential_distribution(params.min_val, params.most_likely,
                                                params.max_val, size)
        elif params.dist_type == 'gamma':
            return self.gamma_distribution(params.min_val, params.most_likely,
                                          params.max_val, size)
        elif params.dist_type == 'poisson':
            return self.poisson_distribution(params.min_val, params.most_likely,
                                            params.max_val, size)
        elif params.dist_type == 'weibull':
            return self.weibull_distribution(params.min_val, params.most_likely,
                                            params.max_val, size)
        else:
            raise ValueError(f"Unknown distribution type: {params.dist_type}")

    def calculate_susceptibility(self, threat_capability: DistributionParams,
                                resistance_strength: DistributionParams) -> np.ndarray:
        """
        Calculate Susceptibility as P(Threat Capability > Resistance Strength)

        Args:
            threat_capability: Distribution of threat capability (0-100 percentile)
            resistance_strength: Distribution of resistance strength (0-100 percentile)

        Returns:
            Array of susceptibility probabilities
        """
        tcap_samples = self.generate_distribution(threat_capability, self.iterations)
        rs_samples = self.generate_distribution(resistance_strength, self.iterations)

        # Susceptibility is probability that threat exceeds resistance
        susceptibility = (tcap_samples > rs_samples).astype(float)

        return susceptibility

    def calculate_tef(self, contact_frequency: DistributionParams,
                     probability_of_action: DistributionParams) -> np.ndarray:
        """
        Calculate Threat Event Frequency (TEF)

        TEF = Contact Frequency × Probability of Action

        Args:
            contact_frequency: Distribution of contact frequency
            probability_of_action: Distribution of probability of action (0-1)

        Returns:
            Array of TEF values
        """
        cf_samples = self.generate_distribution(contact_frequency, self.iterations)
        poa_samples = self.generate_distribution(probability_of_action, self.iterations)

        # Ensure PoA is between 0 and 1
        poa_samples = np.clip(poa_samples, 0, 1)

        tef = cf_samples * poa_samples

        return tef

    def calculate_lef(self, tef: np.ndarray, susceptibility: np.ndarray) -> np.ndarray:
        """
        Calculate Loss Event Frequency (LEF)

        LEF = TEF × Susceptibility

        Args:
            tef: Threat Event Frequency samples
            susceptibility: Susceptibility samples

        Returns:
            Array of LEF values
        """
        return tef * susceptibility

    def calculate_primary_loss(self, loss_forms: Dict[str, DistributionParams]) -> np.ndarray:
        """
        Calculate Primary Loss across all six forms

        Args:
            loss_forms: Dictionary mapping loss form names to distribution parameters
                       Keys: 'productivity', 'response', 'replacement',
                             'fines', 'reputation', 'competitive'

        Returns:
            Array of total primary loss values
        """
        total_loss = np.zeros(self.iterations)

        for form_name, params in loss_forms.items():
            if params is not None:
                samples = self.generate_distribution(params, self.iterations)
                total_loss += samples

        return total_loss

    def calculate_secondary_loss(self, primary_loss: np.ndarray,
                                 slef: DistributionParams,
                                 slm: DistributionParams) -> np.ndarray:
        """
        Calculate Secondary Loss

        Args:
            primary_loss: Primary loss samples
            slef: Secondary Loss Event Frequency (probability 0-1)
            slm: Secondary Loss Magnitude distribution

        Returns:
            Array of secondary loss values
        """
        slef_samples = self.generate_distribution(slef, self.iterations)
        slef_samples = np.clip(slef_samples, 0, 1)

        slm_samples = self.generate_distribution(slm, self.iterations)

        # Secondary loss occurs probabilistically
        occurs = np.random.random(self.iterations) < slef_samples
        secondary_loss = occurs.astype(float) * slm_samples

        return secondary_loss

    def calculate_loss_magnitude(self, primary_loss: np.ndarray,
                                secondary_loss: np.ndarray) -> np.ndarray:
        """
        Calculate total Loss Magnitude

        Args:
            primary_loss: Primary loss samples
            secondary_loss: Secondary loss samples

        Returns:
            Array of total loss magnitude values
        """
        return primary_loss + secondary_loss

    def calculate_risk(self, lef: np.ndarray, loss_magnitude: np.ndarray) -> np.ndarray:
        """
        Calculate Risk = LEF × Loss Magnitude

        Args:
            lef: Loss Event Frequency samples
            loss_magnitude: Loss Magnitude samples

        Returns:
            Array of annual loss expectancy values
        """
        return lef * loss_magnitude

    def get_statistics(self, samples: np.ndarray) -> Dict[str, float]:
        """
        Calculate statistical measures from Monte Carlo results

        Args:
            samples: Array of simulation results

        Returns:
            Dictionary of statistics
        """
        return {
            'mean': float(np.mean(samples)),
            'median': float(np.median(samples)),
            'mode': float(stats.mode(samples, keepdims=True)[0][0]) if len(samples) > 0 else 0.0,
            'std': float(np.std(samples)),
            'min': float(np.min(samples)),
            'max': float(np.max(samples)),
            'p10': float(np.percentile(samples, 10)),
            'p25': float(np.percentile(samples, 25)),
            'p75': float(np.percentile(samples, 75)),
            'p90': float(np.percentile(samples, 90)),
            'p95': float(np.percentile(samples, 95)),
            'p99': float(np.percentile(samples, 99)),
            'var_90': float(np.percentile(samples, 90)),
            'var_95': float(np.percentile(samples, 95)),
            'var_99': float(np.percentile(samples, 99)),
            'cvar_95': float(np.mean(samples[samples >= np.percentile(samples, 95)])),
            'cvar_99': float(np.mean(samples[samples >= np.percentile(samples, 99)]))
        }

    def run_full_analysis(self, scenario_params: Dict) -> Dict:
        """
        Run complete FAIR analysis for a risk scenario

        Args:
            scenario_params: Dictionary containing all scenario parameters

        Returns:
            Dictionary containing all results and statistics
        """
        results = {
            'iterations': self.iterations,
            'samples': {},
            'statistics': {}
        }

        # Calculate TEF if components provided
        if 'contact_frequency' in scenario_params and 'probability_of_action' in scenario_params:
            tef = self.calculate_tef(
                scenario_params['contact_frequency'],
                scenario_params['probability_of_action']
            )
            results['samples']['tef'] = tef.tolist()
            results['statistics']['tef'] = self.get_statistics(tef)
        else:
            # Use TEF directly
            tef = self.generate_distribution(scenario_params['tef'], self.iterations)
            results['samples']['tef'] = tef.tolist()
            results['statistics']['tef'] = self.get_statistics(tef)

        # Calculate Susceptibility if components provided
        if 'threat_capability' in scenario_params and 'resistance_strength' in scenario_params:
            susceptibility = self.calculate_susceptibility(
                scenario_params['threat_capability'],
                scenario_params['resistance_strength']
            )
            results['samples']['susceptibility'] = susceptibility.tolist()
            results['statistics']['susceptibility'] = self.get_statistics(susceptibility)
        else:
            # Use susceptibility directly
            susceptibility = self.generate_distribution(
                scenario_params['susceptibility'],
                self.iterations
            )
            susceptibility = np.clip(susceptibility, 0, 1)
            results['samples']['susceptibility'] = susceptibility.tolist()
            results['statistics']['susceptibility'] = self.get_statistics(susceptibility)

        # Calculate LEF
        lef = self.calculate_lef(tef, susceptibility)
        results['samples']['lef'] = lef.tolist()
        results['statistics']['lef'] = self.get_statistics(lef)

        # Calculate Primary Loss
        primary_loss = self.calculate_primary_loss(scenario_params.get('loss_forms', {}))
        results['samples']['primary_loss'] = primary_loss.tolist()
        results['statistics']['primary_loss'] = self.get_statistics(primary_loss)

        # Calculate Secondary Loss if parameters provided
        if 'slef' in scenario_params and 'slm' in scenario_params:
            secondary_loss = self.calculate_secondary_loss(
                primary_loss,
                scenario_params['slef'],
                scenario_params['slm']
            )
        else:
            secondary_loss = np.zeros(self.iterations)

        results['samples']['secondary_loss'] = secondary_loss.tolist()
        results['statistics']['secondary_loss'] = self.get_statistics(secondary_loss)

        # Calculate Total Loss Magnitude
        loss_magnitude = self.calculate_loss_magnitude(primary_loss, secondary_loss)
        results['samples']['loss_magnitude'] = loss_magnitude.tolist()
        results['statistics']['loss_magnitude'] = self.get_statistics(loss_magnitude)

        # Calculate Final Risk (ALE)
        ale = self.calculate_risk(lef, loss_magnitude)
        results['samples']['ale'] = ale.tolist()
        results['statistics']['ale'] = self.get_statistics(ale)

        return results

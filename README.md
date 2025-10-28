# FAIR Risk Calculator

A comprehensive web application for cyber risk quantification using the FAIR (Factor Analysis of Information Risk) framework.

## Features

- **Risk Scenario Builder**: Create and manage cyber risk scenarios with intuitive forms
- **Monte Carlo Simulation**: 10,000+ iteration simulations for accurate risk quantification
- **9 Probability Distributions**: Beta-PERT, Normal, Lognormal, Triangular, Uniform, Exponential, Gamma, Poisson, Weibull - choose the right distribution for each scenario
- **Beautiful Dashboard**: Modern web interface with interactive visualizations
- **PDF Reports**: Generate executive-ready PDF reports with key metrics and recommendations
- **Import/Export**: Save and share scenarios and results in JSON format
- **Six Forms of Loss**: Model all FAIR loss categories (productivity, response, replacement, fines, reputation, competitive)
- **Statistical Analysis**: Comprehensive metrics including VaR, CVaR, percentiles, and distributions

## Quick Start

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python run.py
```

3. Open your browser and navigate to:
```
http://localhost:5000
```

## Usage Guide

### Creating a Risk Scenario

1. Click "New Scenario" in the navigation bar
2. Fill in the basic information:
   - Scenario name and description
   - Asset at risk
   - Threat type (external attacker, insider, ransomware, etc.)
   - Loss type (confidentiality, availability, integrity)

3. Configure Threat Event Frequency (TEF):
   - Enter minimum, most likely, and maximum events per year
   - Example: 1-5-20 for occasional to frequent threats

4. Set Susceptibility:
   - Probability that threat succeeds (0-1)
   - Example: 0.05-0.15-0.30 for moderate defenses

5. Define Loss Forms:
   - Productivity loss: Revenue impact, downtime costs
   - Response costs: Incident response, forensics
   - Replacement costs: Asset restoration, recovery
   - Optionally add: fines, reputation damage, competitive loss

6. Click "Create Scenario"

### Running Analysis

1. From the dashboard, click "Analyze" on any scenario
2. Wait for Monte Carlo simulation to complete (typically 2-5 seconds)
3. Review results:
   - **Mean Annual Loss (ALE)**: Expected yearly cost
   - **Median**: 50th percentile loss
   - **VaR 95%/99%**: Maximum loss at 95%/99% confidence
   - **Loss Event Frequency**: Expected incidents per year
   - **Loss Magnitude**: Average cost per incident

4. Download PDF report for executive presentations

### Exporting and Importing

**Export Single Scenario:**
- Click "Export" on any scenario card
- JSON file downloads automatically

**Export Entire Library:**
- Click "Export Library" in navigation
- Saves all scenarios and results

**Import Scenario:**
- Use the import functionality (via API or custom implementation)
- Upload JSON file to restore scenarios

## FAIR Framework Overview

### Risk Formula

```
Risk = Loss Event Frequency (LEF) × Loss Magnitude (LM)
```

Where:
- **LEF** = Threat Event Frequency (TEF) × Susceptibility
- **Loss Magnitude** = Primary Loss + Secondary Loss

### Key Metrics Explained

- **Annual Loss Expectancy (ALE)**: Expected financial impact per year
- **Value at Risk (VaR)**: Maximum loss at specified confidence level
- **Conditional VaR (CVaR)**: Average loss in worst-case scenarios
- **Loss Event Frequency**: How often losses occur
- **Loss Magnitude**: Financial impact per loss event

## Application Structure

```
FAIR Calculator/
├── app/
│   ├── calculations/         # FAIR calculation engine
│   │   ├── fair_engine.py   # Monte Carlo simulation
│   │   └── __init__.py
│   ├── models/              # Data models
│   │   ├── scenario.py      # Scenario and results models
│   │   └── __init__.py
│   ├── static/              # Frontend assets
│   │   ├── css/
│   │   │   └── style.css
│   │   └── js/
│   │       ├── app.js
│   │       └── dashboard.js
│   ├── templates/           # HTML templates
│   │   ├── base.html
│   │   └── index.html
│   ├── utils/               # Utilities
│   │   ├── storage.py       # JSON import/export
│   │   ├── report_generator.py  # PDF reports
│   │   └── __init__.py
│   └── app.py               # Flask application
├── data/                    # Stored scenarios (auto-created)
├── requirements.txt         # Python dependencies
├── run.py                   # Application launcher
├── plan.md                  # FAIR framework documentation
└── README.md               # This file
```

## API Endpoints

- `GET /api/scenarios` - List all scenarios
- `POST /api/scenarios` - Create new scenario
- `GET /api/scenarios/<id>` - Get scenario details
- `PUT /api/scenarios/<id>` - Update scenario
- `DELETE /api/scenarios/<id>` - Delete scenario
- `POST /api/analyze/<id>` - Run FAIR analysis
- `GET /api/results/<id>` - Get analysis results
- `GET /api/export/scenario/<id>` - Export scenario JSON
- `GET /api/export/library` - Export entire library
- `GET /api/report/<id>` - Generate PDF report

## Technologies Used

- **Backend**: Flask (Python web framework)
- **Calculations**: NumPy, SciPy (Monte Carlo simulation)
- **Data Models**: Pydantic (validation)
- **Visualizations**: Plotly.js (interactive charts)
- **Reports**: ReportLab (PDF generation)
- **Frontend**: Vanilla JavaScript, CSS3

## Monte Carlo Simulation

The application supports **9 different probability distributions** to match the characteristics of your risk scenarios. The simulation:

1. Samples from input distributions (TEF, Susceptibility, Loss Forms)
2. Calculates LEF = TEF × Susceptibility
3. Calculates Loss Magnitude = Primary + Secondary Loss
4. Computes Risk = LEF × Loss Magnitude
5. Repeats 10,000 times
6. Generates statistical distribution of outcomes

### Supported Distributions

| Distribution | Best For | When to Use |
|-------------|----------|-------------|
| **Beta-PERT** ⭐ | General purpose, default | Expert three-point estimates |
| **Lognormal** | Extreme losses | Data breaches, catastrophic scenarios |
| **Poisson** | Event counts | Discrete attack frequency (1, 2, 3...) |
| **Normal** | Symmetric processes | Well-controlled, predictable costs |
| **Exponential** | Time between events | Random arrival processes |
| **Gamma** | Flexible loss magnitudes | Moderate right-skew scenarios |
| **Triangular** | Simple estimates | Quick assessments, low precision needed |
| **Uniform** | Maximum uncertainty | No mode information available |
| **Weibull** | Failure rates | Time-dependent vulnerability |

📚 **See [DISTRIBUTION_GUIDE.md](DISTRIBUTION_GUIDE.md) for comprehensive guidance on choosing the right distribution for your scenario.**

## Best Practices

1. **Start Conservative**: Use wider ranges initially, refine with data
2. **Calibrate Estimates**: Review industry benchmarks and historical data
3. **Document Assumptions**: Record reasoning in scenario descriptions
4. **Regular Updates**: Reassess quarterly as threat landscape evolves
5. **Validate Results**: Compare with actual incidents and insurance data
6. **Communicate Context**: Use PDF reports for stakeholder presentations

## Troubleshooting

**Application won't start:**
- Ensure Python 3.8+ is installed: `python --version`
- Install dependencies: `pip install -r requirements.txt`
- Check port 5000 is available

**Analysis fails:**
- Verify all required fields are filled
- Check that max values > min values
- Ensure susceptibility is between 0 and 1

**PDF generation error:**
- Ensure ReportLab is installed
- Check write permissions in /tmp directory

## Future Enhancements

- [ ] Advanced control modeling (threat capability vs resistance strength)
- [ ] Scenario comparison and prioritization
- [ ] Integration with threat intelligence feeds
- [ ] Risk aggregation across multiple scenarios
- [ ] Custom distribution types
- [ ] Sensitivity analysis (tornado diagrams)
- [ ] Historical trend tracking
- [ ] Multi-user support with authentication

## References

- [FAIR Institute](https://www.fairinstitute.org/) - Official FAIR framework documentation
- "Measuring and Managing Information Risk: A FAIR Approach" by Jack Freund & Jack Jones
- ISO/IEC 27005:2022 - Information security risk management
- NIST SP 800-30 - Guide for Conducting Risk Assessments

## License

This is a local application for risk quantification purposes. No authentication required.

## Support

For issues or questions, refer to the FAIR framework documentation in [plan.md](plan.md).

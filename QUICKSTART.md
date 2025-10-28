# Quick Start Guide

## Installation & Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Start the Application

```bash
python run.py
```

The application will start on `http://localhost:5000`

## First Steps

### Create Your First Scenario

1. **Open the Application**
   - Navigate to http://localhost:5000 in your browser

2. **Click "New Scenario"** in the top navigation

3. **Fill in Basic Information**
   - Name: "Ransomware Attack on Database"
   - Asset: "Customer Database"
   - Threat Type: "Ransomware"
   - Loss Type: "Availability"

4. **Set Threat Event Frequency**
   - Min: 1 event/year
   - Most Likely: 3 events/year
   - Max: 10 events/year

5. **Set Susceptibility** (probability attack succeeds)
   - Min: 0.05 (5%)
   - Most Likely: 0.15 (15%)
   - Max: 0.30 (30%)

6. **Define Loss Forms** (financial impact per event)
   - **Productivity**: $50k - $200k - $800k
   - **Response Costs**: $25k - $100k - $400k
   - **Replacement**: $10k - $50k - $200k

7. **Click "Create Scenario"**

### Run Analysis

1. Find your scenario in the dashboard
2. Click **"Analyze"**
3. Wait 2-5 seconds for Monte Carlo simulation
4. Review results:
   - Annual Loss Expectancy (ALE)
   - Value at Risk (VaR) percentiles
   - Risk distribution chart
   - Component breakdowns

### Generate Report

1. From the results screen, click **"Download PDF Report"**
2. Share with stakeholders and executives

## Example Scenario

An example ransomware scenario is provided in `example_scenario.json`. You can import this to see a pre-configured scenario.

## Key Concepts

### Threat Event Frequency (TEF)
How many times per year will the threat attempt to attack?
- Example: Phishing attempts = high frequency (100-500/year)
- Example: Targeted APT = low frequency (1-5/year)

### Susceptibility
What's the probability the attack succeeds?
- High security controls = low susceptibility (5-15%)
- Medium security = medium susceptibility (15-30%)
- Low security = high susceptibility (30-60%)

### Loss Magnitude
What's the financial impact when an incident occurs?
- **Productivity**: Revenue loss, employee downtime
- **Response**: Incident response team, forensics
- **Replacement**: System restoration, data recovery
- **Fines**: Regulatory penalties
- **Reputation**: Customer loss, brand damage
- **Competitive**: Market share loss, IP theft

### Annual Loss Expectancy (ALE)
Expected yearly cost = Frequency × Impact
- Example: 3 events/year × $300k/event = $900k ALE

## Tips for Accurate Analysis

1. **Use Industry Data**: Reference breach reports for realistic estimates
2. **Be Conservative**: Better to overestimate risk than underestimate
3. **Include All Loss Forms**: Don't forget secondary costs (reputation, etc.)
4. **Review Regularly**: Update scenarios quarterly
5. **Document Assumptions**: Add details in scenario description

## Common Scenarios to Model

- Ransomware attacks on critical systems
- Data breaches (customer PII exposure)
- DDoS attacks on web services
- Insider data theft
- Supply chain compromises
- Cloud service outages

## Next Steps

- Create multiple scenarios for different threats
- Compare scenarios to prioritize risks
- Use results to justify security investments
- Generate reports for board presentations
- Export scenarios for sharing with team

## Need Help?

Refer to:
- Full documentation in [README.md](README.md)
- FAIR framework details in [plan.md](plan.md)
- Example scenario: [example_scenario.json](example_scenario.json)

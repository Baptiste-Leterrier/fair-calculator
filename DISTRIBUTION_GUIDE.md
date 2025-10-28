# Probability Distributions Guide for FAIR Risk Analysis

## Overview

The FAIR Calculator supports 9 different probability distributions, each suited for different types of risk scenarios. This guide helps you choose the right distribution for your analysis.

---

## Distribution Comparison Table

| Distribution | Best For | Shape | Complexity | Data Requirements |
|-------------|----------|-------|------------|-------------------|
| **Beta-PERT** | General purpose, expert estimates | Flexible, smooth | Medium | Min, Most Likely, Max |
| **Triangular** | Simple scenarios, limited data | Linear slopes | Low | Min, Mode, Max |
| **Normal** | Symmetric, well-understood processes | Bell curve | Low | Mean, Range |
| **Lognormal** | High-impact, low-frequency events | Right-skewed | Medium | Median, Range |
| **Uniform** | Complete uncertainty | Flat (all equal) | Very Low | Min, Max only |
| **Exponential** | Time between events | Heavy right tail | Low | Mean rate |
| **Gamma** | Flexible loss magnitudes | Right-skewed | Medium | Mode, Range |
| **Poisson** | Count data (discrete events) | Discrete | Low | Average count |
| **Weibull** | Failure rates, time-to-event | Flexible | Medium | Mode/Median |

---

## Detailed Distribution Descriptions

### 1. Beta-PERT Distribution ⭐ **RECOMMENDED DEFAULT**

**What it is:** A smoothed version of the triangular distribution, derived from the Beta distribution.

**Best for:**
- General-purpose risk modeling
- Expert estimates (three-point estimates)
- Most FAIR components
- When you want smooth, realistic curves

**Shape characteristics:**
- Smooth, unimodal (single peak)
- Concentrates probability around the "most likely" value
- Natural-looking uncertainty bounds
- More realistic than triangular (no sharp corners)

**When to use:**
- **Threat Event Frequency:** When experts can estimate typical attack frequency
- **Loss Magnitude:** For most loss scenarios with clear min/likely/max
- **Susceptibility:** When estimating probability of success

**Pros:**
- ✅ Widely accepted in risk management
- ✅ Smooth, realistic shape
- ✅ Good default choice
- ✅ Easy to communicate (three-point estimate)
- ✅ Balances simplicity and accuracy

**Cons:**
- ❌ Requires understanding of "most likely" value
- ❌ Assumes unimodal distribution

**Example use case:**
```
Scenario: Ransomware attack frequency
Min: 1 attack/year
Most Likely: 3 attacks/year
Max: 12 attacks/year
→ Use Beta-PERT: Smooth distribution centered around 3
```

**Parameter interpretation:**
- `min_val`: Absolute minimum (optimistic scenario)
- `most_likely`: Mode (peak of distribution, most probable value)
- `max_val`: Absolute maximum (pessimistic scenario)

---

### 2. Triangular Distribution

**What it is:** Simple distribution with linear slopes from min to mode to max.

**Best for:**
- Quick estimates with limited data
- Teaching/demonstration purposes
- When simplicity is more important than precision

**Shape characteristics:**
- Linear increase from min to mode
- Linear decrease from mode to max
- Sharp peak at mode

**When to use:**
- **Initial assessments:** Quick first-pass analysis
- **Low-stakes scenarios:** When precision isn't critical
- **Limited expertise:** Team can't confidently estimate beyond min/mode/max

**Pros:**
- ✅ Extremely simple to understand
- ✅ Fast to estimate
- ✅ Clear visual interpretation

**Cons:**
- ❌ Unrealistic sharp corners
- ❌ Less statistically sophisticated
- ❌ May overweight mode

**Example use case:**
```
Scenario: Response costs for minor incident
Min: $5,000
Mode: $15,000
Max: $50,000
→ Use Triangular: Simple estimate, low precision needed
```

---

### 3. Normal (Gaussian) Distribution

**What it is:** Classic bell curve, symmetric around the mean.

**Best for:**
- Processes with central tendency
- Measurement errors
- Well-controlled, stable processes
- Natural phenomena

**Shape characteristics:**
- Symmetric bell shape
- Continuous
- 68-95-99.7 rule (sigma intervals)

**When to use:**
- **Response Costs:** When processes are standardized
- **Productivity Loss:** For predictable operational impacts
- **Replacement Costs:** When costs are well-established

**Pros:**
- ✅ Well-understood mathematically
- ✅ Symmetric (no bias)
- ✅ Good for stable processes

**Cons:**
- ❌ **NOT good for cyber risk:** Most cyber losses are NOT symmetric
- ❌ Assumes equal probability of over/under estimates
- ❌ Doesn't model tail risk well

**Example use case:**
```
Scenario: Incident response time (hours)
Mean: 4 hours
Range: 2-6 hours (±3 sigma)
→ Use Normal: Process is controlled and symmetric
```

⚠️ **Warning:** Normal distributions are rarely appropriate for loss magnitudes in cyber risk (losses tend to be right-skewed).

---

### 4. Lognormal Distribution ⭐ **BEST FOR EXTREME LOSSES**

**What it is:** Right-skewed distribution where log(X) is normally distributed.

**Best for:**
- **High-impact, low-frequency events**
- **Loss magnitudes** with extreme outliers
- Data breach costs
- Catastrophic scenarios

**Shape characteristics:**
- Strong right skew (long tail to the right)
- Most values clustered at lower end
- Captures "black swan" events naturally

**When to use:**
- **Reputation Damage:** Can range from minor to catastrophic
- **Fines and Judgments:** Most small, occasional massive
- **Data Breach Costs:** A few records vs. millions of records
- **Ransomware Payments:** Most moderate, some extreme

**Pros:**
- ✅ **Excellent for modeling extreme losses**
- ✅ Mathematically sound for multiplicative processes
- ✅ Captures tail risk naturally
- ✅ Realistic for cyber events

**Cons:**
- ❌ Can be hard to estimate parameters
- ❌ May overestimate tail if parameters wrong
- ❌ Requires positive values only

**Example use case:**
```
Scenario: Data breach notification costs
Median: $100,000 (most breaches)
Min: $10,000
Max: $10,000,000 (massive breach)
→ Use Lognormal: Captures rare but extreme losses
```

**When NOT to use:** Frequency data (use Poisson instead)

---

### 5. Uniform Distribution

**What it is:** All values between min and max are equally likely (flat line).

**Best for:**
- **Complete uncertainty**
- No information about most likely value
- Initial conservative estimates

**Shape characteristics:**
- Completely flat (rectangular)
- Equal probability everywhere
- No peak

**When to use:**
- **Emerging threats:** No historical data available
- **Zero-day exploits:** Unknown attack patterns
- **Worst-case planning:** Maximum uncertainty assumptions

**Pros:**
- ✅ Simplest possible distribution
- ✅ Conservative (maximum uncertainty)
- ✅ Only requires min and max

**Cons:**
- ❌ Unrealistic for most scenarios
- ❌ Wastes information (ignores "most likely")
- ❌ Produces wide confidence intervals

**Example use case:**
```
Scenario: Cost of defending against novel AI-based attack
Min: $50,000
Max: $500,000
No idea what's typical
→ Use Uniform: Pure uncertainty
```

---

### 6. Exponential Distribution

**What it is:** Models time between independent events (memoryless).

**Best for:**
- **Time between attacks**
- **Event frequency modeling**
- Constant rate processes

**Shape characteristics:**
- Starts high, decreases exponentially
- Long right tail
- Memoryless property

**When to use:**
- **Threat Event Frequency:** Modeling arrival rate of attacks
- **Time to compromise:** Expected time until breach
- **Incident intervals:** Time between security events

**Pros:**
- ✅ Theoretically sound for arrival processes
- ✅ Simple (one parameter: rate)
- ✅ Memoryless property useful for modeling

**Cons:**
- ❌ Always decreasing (mode at minimum)
- ❌ May not fit all threat patterns
- ❌ Assumes constant rate

**Example use case:**
```
Scenario: Time between phishing attempts (days)
Average interval: 15 days
→ Use Exponential: Models random arrival process
```

---

### 7. Gamma Distribution

**What it is:** Flexible, right-skewed distribution (generalization of exponential).

**Best for:**
- **Loss magnitudes** with controlled skew
- Sum of multiple exponential processes
- More flexible alternative to lognormal

**Shape characteristics:**
- Right-skewed (adjustable)
- Can be unimodal or exponential
- More shape control than lognormal

**When to use:**
- **Response Costs:** Sum of multiple cost components
- **Productivity Loss:** Aggregate of multiple downtime effects
- **Replacement Costs:** When you need right-skew but not extreme

**Pros:**
- ✅ Flexible shape parameter
- ✅ Good for sums of events
- ✅ Less extreme tail than lognormal
- ✅ Better control over skewness

**Cons:**
- ❌ More complex to parameterize
- ❌ Less familiar to stakeholders
- ❌ Requires understanding of shape parameter

**Example use case:**
```
Scenario: Total incident response cost (multiple teams)
Mode: $100,000
Range: $20,000 - $500,000
Moderate right-skew
→ Use Gamma: Controlled skew, not as extreme as lognormal
```

---

### 8. Poisson Distribution ⭐ **BEST FOR EVENT COUNTS**

**What it is:** Discrete distribution modeling count data.

**Best for:**
- **Number of events in fixed period**
- **Threat Event Frequency** (discrete counts)
- Attack attempts per month/year

**Shape characteristics:**
- Discrete (whole numbers only)
- Skewed right for low rates
- Approaches normal for high rates

**When to use:**
- **TEF (discrete):** "How many attacks per year?" (1, 2, 3...)
- **Number of breaches:** Count of incidents
- **Failed login attempts:** Discrete events

**Pros:**
- ✅ **Theoretically correct for count data**
- ✅ One parameter (mean = variance)
- ✅ Well-established for frequency
- ✅ Natural for discrete events

**Cons:**
- ❌ Only for whole numbers (0, 1, 2, 3...)
- ❌ Assumes mean = variance (may not fit all data)
- ❌ Not suitable for continuous values

**Example use case:**
```
Scenario: Number of successful phishing attacks per year
Expected: 5 attacks/year
→ Use Poisson: Discrete event count
Result: 0, 1, 2, 3... attacks (not 2.5 attacks)
```

**Key difference:** Use Poisson for "how many" (discrete), not "how often" (continuous rate).

---

### 9. Weibull Distribution

**What it is:** Flexible distribution modeling failure rates and time-to-event.

**Best for:**
- **System failure modeling**
- **Time until breach**
- Aging/wear-out processes

**Shape characteristics:**
- Flexible (increasing, decreasing, or constant hazard)
- Can model "bathtub curve" of failures
- Shape parameter controls behavior

**When to use:**
- **Control degradation:** Security controls weakening over time
- **Time to detection:** How long until breach is discovered
- **Asset lifetime:** Time until system compromise

**Pros:**
- ✅ Models time-dependent failure rates
- ✅ Flexible shape parameter
- ✅ Good for reliability analysis
- ✅ Captures aging effects

**Cons:**
- ❌ Complex to parameterize
- ❌ Requires understanding of hazard rates
- ❌ Overkill for simple scenarios

**Example use case:**
```
Scenario: Time until unpatched system is compromised
Mode: 30 days
Increasing risk over time
→ Use Weibull: Models increasing vulnerability
```

---

## Decision Tree: Which Distribution Should I Use?

### For **Threat Event Frequency (TEF)**:

```
1. Do you need discrete counts (1, 2, 3 attacks)?
   YES → Use POISSON
   NO ↓

2. Do you have min/most likely/max estimates?
   YES → Use BETA-PERT (default)
   NO ↓

3. Modeling time between events?
   YES → Use EXPONENTIAL
   NO → Use UNIFORM (pure uncertainty)
```

### For **Loss Magnitude**:

```
1. Is this a catastrophic/extreme loss scenario?
   YES → Use LOGNORMAL
   NO ↓

2. Do you have good min/mode/max estimates?
   YES → Use BETA-PERT (default)
   NO ↓

3. Is the process very well-controlled and symmetric?
   YES → Use NORMAL
   NO → Use GAMMA (moderate right-skew)
```

### For **Susceptibility**:

```
1. Do you have expert three-point estimate?
   YES → Use BETA-PERT (default)
   NO → Use UNIFORM (0 to max probability)
```

---

## Practical Recommendations by FAIR Component

| FAIR Component | Primary Choice | Alternative | Avoid |
|---------------|----------------|-------------|-------|
| **TEF** | Beta-PERT | Poisson (discrete) | Normal |
| **Susceptibility** | Beta-PERT | Uniform | Lognormal |
| **Primary Loss** | Beta-PERT / Lognormal | Gamma | Normal* |
| **Secondary Loss** | Lognormal | Beta-PERT | Triangular |
| **SLEF** | Beta-PERT | Uniform | Gamma |

*Normal is acceptable for well-controlled costs (e.g., standardized response), but not for variable losses.

---

## Common Mistakes to Avoid

❌ **Using Normal for cyber losses** - Cyber losses are almost always right-skewed
❌ **Using Lognormal for frequency** - Use Poisson or Beta-PERT instead
❌ **Using Triangular for high-stakes analysis** - Too simplistic
❌ **Using Uniform when you have estimates** - Wastes valuable information
❌ **Mixing discrete and continuous** - Use Poisson for counts, not rates

---

## Best Practices

1. **Start with Beta-PERT:** Good default for most scenarios
2. **Use Lognormal for catastrophic losses:** Data breaches, reputation damage
3. **Use Poisson for discrete event counts:** "How many attacks?"
4. **Document your choice:** Explain why you chose each distribution
5. **Validate with historical data:** If available, compare to actual events
6. **Perform sensitivity analysis:** Test how distribution choice affects results
7. **Be consistent:** Use same distribution family across similar scenarios

---

## References

- FAIR Institute - "Measuring and Managing Information Risk"
- Hubbard, Douglas - "How to Measure Anything in Cybersecurity Risk"
- NIST SP 800-30 - "Guide for Conducting Risk Assessments"
- ISO/IEC 27005:2022 - "Information Security Risk Management"

---

## Quick Reference Card

**Need help choosing? Use this:**

- **Don't know what you're doing?** → Beta-PERT
- **Extreme, catastrophic losses?** → Lognormal
- **Counting discrete events?** → Poisson
- **Complete uncertainty?** → Uniform
- **Time between events?** → Exponential
- **Need flexibility in skew?** → Gamma
- **Symmetric, controlled process?** → Normal
- **Simple, quick estimate?** → Triangular
- **Failure/reliability modeling?** → Weibull

**When in doubt:** Beta-PERT is the industry standard for FAIR analysis.

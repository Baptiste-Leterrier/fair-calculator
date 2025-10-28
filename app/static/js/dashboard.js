// Dashboard specific JavaScript

let scenarios = [];
let currentScenarioId = null;

// Load scenarios on page load
document.addEventListener('DOMContentLoaded', function() {
    loadScenarios();
});

// Load all scenarios
async function loadScenarios() {
    try {
        scenarios = await apiCall('/api/scenarios');
        updateDashboardStats();
        renderScenarios();
    } catch (error) {
        console.error('Error loading scenarios:', error);
    }
}

// Update dashboard statistics
function updateDashboardStats() {
    document.getElementById('total-scenarios').textContent = scenarios.length;

    // Count analyzed scenarios (those with results)
    const analyzed = scenarios.filter(s => s.id).length; // Simplified - would check actual results
    document.getElementById('analyzed-scenarios').textContent = analyzed;

    // Calculate total risk (placeholder)
    document.getElementById('total-risk').textContent = formatCurrency(0);
}

// Render scenarios grid
function renderScenarios() {
    const container = document.getElementById('scenarios-list');

    if (scenarios.length === 0) {
        container.innerHTML = '<p>No scenarios yet. Create your first scenario to get started.</p>';
        return;
    }

    container.innerHTML = scenarios.map(scenario => `
        <div class="scenario-card">
            <h3>${scenario.name}</h3>
            <div class="scenario-meta">
                <span><strong>Asset:</strong> ${scenario.asset}</span>
                <span><strong>Threat:</strong> ${scenario.threat_type.replace(/_/g, ' ')}</span>
                <span><strong>Loss Type:</strong> ${scenario.loss_type}</span>
            </div>
            <div class="scenario-actions">
                <button class="btn btn-primary btn-small" onclick="analyzeScenario('${scenario.id}')">
                    Analyze
                </button>
                <button class="btn btn-secondary btn-small" onclick="viewScenario('${scenario.id}')">
                    View
                </button>
                <button class="btn btn-success btn-small" onclick="exportScenario('${scenario.id}')">
                    Export
                </button>
                <button class="btn btn-danger btn-small" onclick="deleteScenario('${scenario.id}')">
                    Delete
                </button>
            </div>
        </div>
    `).join('');
}

// Create scenario from form
document.getElementById('scenario-form').addEventListener('submit', async function(e) {
    e.preventDefault();

    const formData = new FormData(e.target);

    // Build scenario object
    const scenario = {
        name: formData.get('name'),
        description: formData.get('description'),
        asset: formData.get('asset'),
        threat_type: formData.get('threat_type'),
        loss_type: formData.get('loss_type'),
        time_horizon_months: 12,
        iterations: 10000,

        // TEF
        tef: {
            dist_type: formData.get('tef_dist_type') || 'beta_pert',
            min_val: parseFloat(formData.get('tef_min')),
            most_likely: parseFloat(formData.get('tef_likely')),
            max_val: parseFloat(formData.get('tef_max'))
        },

        // Susceptibility
        susceptibility: {
            dist_type: formData.get('susc_dist_type') || 'beta_pert',
            min_val: parseFloat(formData.get('susc_min')),
            most_likely: parseFloat(formData.get('susc_likely')),
            max_val: parseFloat(formData.get('susc_max'))
        },

        // Loss forms
        loss_forms: {
            productivity: {
                dist_type: formData.get('productivity_dist_type') || 'beta_pert',
                min_val: parseFloat(formData.get('productivity_min')),
                most_likely: parseFloat(formData.get('productivity_likely')),
                max_val: parseFloat(formData.get('productivity_max'))
            },
            response: {
                dist_type: formData.get('response_dist_type') || 'beta_pert',
                min_val: parseFloat(formData.get('response_min')),
                most_likely: parseFloat(formData.get('response_likely')),
                max_val: parseFloat(formData.get('response_max'))
            },
            replacement: {
                dist_type: formData.get('replacement_dist_type') || 'beta_pert',
                min_val: parseFloat(formData.get('replacement_min')),
                most_likely: parseFloat(formData.get('replacement_likely')),
                max_val: parseFloat(formData.get('replacement_max'))
            }
        }
    };

    try {
        await apiCall('/api/scenarios', 'POST', scenario);
        closeModal();
        await loadScenarios();
        alert('Scenario created successfully!');
    } catch (error) {
        console.error('Error creating scenario:', error);
    }
});

// Analyze scenario
async function analyzeScenario(scenarioId) {
    if (!confirm('Run FAIR analysis on this scenario? This may take a few moments.')) {
        return;
    }

    try {
        // Show loading
        const resultsContent = document.getElementById('results-content');
        resultsContent.innerHTML = '<div class="spinner"></div><p style="text-align: center;">Running Monte Carlo simulation...</p>';
        document.getElementById('results-modal').style.display = 'block';

        // Run analysis
        const results = await apiCall(`/api/analyze/${scenarioId}`, 'POST');

        // Display results
        displayResults(scenarioId, results);
    } catch (error) {
        console.error('Error analyzing scenario:', error);
        document.getElementById('results-modal').style.display = 'none';
    }
}

// Display analysis results
function displayResults(scenarioId, results) {
    const scenario = scenarios.find(s => s.id === scenarioId);
    const stats = results.statistics;

    const html = `
        <div class="results-header">
            <h2>Analysis Results</h2>
            <h3>${scenario.name}</h3>
        </div>

        <div class="results-grid">
            <div class="result-card">
                <h4>Mean Annual Loss</h4>
                <div class="result-value">${formatCurrency(stats.ale.mean)}</div>
            </div>
            <div class="result-card">
                <h4>Median Annual Loss</h4>
                <div class="result-value">${formatCurrency(stats.ale.median)}</div>
            </div>
            <div class="result-card">
                <h4>VaR 95%</h4>
                <div class="result-value">${formatCurrency(stats.ale.var_95)}</div>
            </div>
            <div class="result-card">
                <h4>VaR 99%</h4>
                <div class="result-value">${formatCurrency(stats.ale.var_99)}</div>
            </div>
        </div>

        <div class="chart-container">
            <div id="ale-histogram"></div>
        </div>

        <h3>Component Statistics</h3>
        <table class="component-table">
            <thead>
                <tr>
                    <th>Component</th>
                    <th>Mean</th>
                    <th>Median</th>
                    <th>95th Percentile</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td><strong>Loss Event Frequency</strong></td>
                    <td>${formatNumber(stats.lef.mean, 2)} events/year</td>
                    <td>${formatNumber(stats.lef.median, 2)}</td>
                    <td>${formatNumber(stats.lef.p95, 2)}</td>
                </tr>
                <tr>
                    <td><strong>Loss Magnitude</strong></td>
                    <td>${formatCurrency(stats.loss_magnitude.mean)}</td>
                    <td>${formatCurrency(stats.loss_magnitude.median)}</td>
                    <td>${formatCurrency(stats.loss_magnitude.p95)}</td>
                </tr>
                <tr>
                    <td><strong>Primary Loss</strong></td>
                    <td>${formatCurrency(stats.primary_loss.mean)}</td>
                    <td>${formatCurrency(stats.primary_loss.median)}</td>
                    <td>${formatCurrency(stats.primary_loss.p95)}</td>
                </tr>
                <tr>
                    <td><strong>Secondary Loss</strong></td>
                    <td>${formatCurrency(stats.secondary_loss.mean)}</td>
                    <td>${formatCurrency(stats.secondary_loss.median)}</td>
                    <td>${formatCurrency(stats.secondary_loss.p95)}</td>
                </tr>
            </tbody>
        </table>

        <div style="margin-top: 2rem; text-align: center;">
            <button class="btn btn-primary" onclick="downloadReport('${scenarioId}')">
                Download PDF Report
            </button>
            <button class="btn btn-secondary" onclick="closeResultsModal()">
                Close
            </button>
        </div>
    `;

    document.getElementById('results-content').innerHTML = html;

    // Create histogram
    const aleData = results.samples.ale;
    const trace = {
        x: aleData,
        type: 'histogram',
        nbinsx: 50,
        marker: {
            color: '#2c5aa0'
        },
        name: 'Annual Loss'
    };

    const layout = {
        title: 'Risk Distribution (Annual Loss Expectancy)',
        xaxis: {
            title: 'Annual Loss ($)'
        },
        yaxis: {
            title: 'Frequency'
        },
        showlegend: false
    };

    Plotly.newPlot('ale-histogram', [trace], layout);
}

// View scenario details
async function viewScenario(scenarioId) {
    const scenario = scenarios.find(s => s.id === scenarioId);

    if (!scenario) {
        alert('Scenario not found');
        return;
    }

    // Build detailed view HTML
    const html = `
        <div class="scenario-details">
            <div class="details-header">
                <h2>${scenario.name}</h2>
                <div class="scenario-badges">
                    <span class="badge badge-threat">${formatBadgeText(scenario.threat_type)}</span>
                    <span class="badge badge-loss">${formatBadgeText(scenario.loss_type)}</span>
                </div>
            </div>

            ${scenario.description ? `
                <div class="details-section">
                    <h3>Description</h3>
                    <p>${scenario.description}</p>
                </div>
            ` : ''}

            <div class="details-grid">
                <div class="details-card">
                    <h4>Basic Information</h4>
                    <table class="details-table">
                        <tr>
                            <td><strong>Asset:</strong></td>
                            <td>${scenario.asset}</td>
                        </tr>
                        <tr>
                            <td><strong>Threat Type:</strong></td>
                            <td>${formatBadgeText(scenario.threat_type)}</td>
                        </tr>
                        <tr>
                            <td><strong>Loss Type:</strong></td>
                            <td>${formatBadgeText(scenario.loss_type)}</td>
                        </tr>
                        <tr>
                            <td><strong>Time Horizon:</strong></td>
                            <td>${scenario.time_horizon_months} months</td>
                        </tr>
                        <tr>
                            <td><strong>Monte Carlo Iterations:</strong></td>
                            <td>${formatNumber(scenario.iterations, 0)}</td>
                        </tr>
                        <tr>
                            <td><strong>Created:</strong></td>
                            <td>${formatDate(scenario.created_at)}</td>
                        </tr>
                        <tr>
                            <td><strong>Last Updated:</strong></td>
                            <td>${formatDate(scenario.updated_at)}</td>
                        </tr>
                    </table>
                </div>

                <div class="details-card">
                    <h4>Threat Event Frequency (TEF)</h4>
                    ${formatDistribution(scenario.tef, 'events/year')}
                    <p class="help-text">How often the threat will act against the asset</p>
                </div>

                <div class="details-card">
                    <h4>Susceptibility</h4>
                    ${formatDistribution(scenario.susceptibility, '', true)}
                    <p class="help-text">Probability that the threat succeeds</p>
                </div>
            </div>

            <div class="details-section">
                <h3>Loss Forms (Primary Loss)</h3>
                <div class="loss-forms-grid">
                    ${formatLossForms(scenario.loss_forms)}
                </div>
            </div>

            ${scenario.slef || scenario.slm ? `
                <div class="details-section">
                    <h3>Secondary Loss</h3>
                    <div class="details-grid">
                        ${scenario.slef ? `
                            <div class="details-card">
                                <h4>Secondary Loss Event Frequency</h4>
                                ${formatDistribution(scenario.slef, '', true)}
                                <p class="help-text">Probability of secondary stakeholder reactions</p>
                            </div>
                        ` : ''}
                        ${scenario.slm ? `
                            <div class="details-card">
                                <h4>Secondary Loss Magnitude</h4>
                                ${formatDistribution(scenario.slm, '$')}
                                <p class="help-text">Financial impact of secondary effects</p>
                            </div>
                        ` : ''}
                    </div>
                </div>
            ` : ''}

            <div class="details-actions">
                <button class="btn btn-primary" onclick="analyzeScenario('${scenarioId}'); closeDetailsModal();">
                    Run Analysis
                </button>
                <button class="btn btn-success" onclick="editScenario('${scenarioId}')">
                    Edit Scenario
                </button>
                <button class="btn btn-secondary" onclick="duplicateScenario('${scenarioId}')">
                    Duplicate
                </button>
                <button class="btn btn-secondary" onclick="closeDetailsModal()">
                    Close
                </button>
            </div>
        </div>
    `;

    // Show in results modal (reuse existing modal)
    document.getElementById('results-content').innerHTML = html;
    document.getElementById('results-modal').style.display = 'block';
}

// Close details modal (alias for results modal)
function closeDetailsModal() {
    closeResultsModal();
}

// Format distribution for display
function formatDistribution(dist, unit = '', isPercentage = false) {
    if (!dist) return '<p class="no-data">Not configured</p>';

    const formatter = isPercentage ?
        (v) => formatPercentage(v) :
        (v) => unit === '$' ? formatCurrency(v) : formatNumber(v, 2);

    return `
        <table class="distribution-table">
            <tr>
                <td><strong>Distribution:</strong></td>
                <td>${formatBadgeText(dist.dist_type)}</td>
            </tr>
            <tr>
                <td><strong>Minimum:</strong></td>
                <td>${formatter(dist.min_val)}${unit && unit !== '$' ? ' ' + unit : ''}</td>
            </tr>
            <tr>
                <td><strong>Most Likely:</strong></td>
                <td>${formatter(dist.most_likely)}${unit && unit !== '$' ? ' ' + unit : ''}</td>
            </tr>
            <tr>
                <td><strong>Maximum:</strong></td>
                <td>${formatter(dist.max_val)}${unit && unit !== '$' ? ' ' + unit : ''}</td>
            </tr>
        </table>
    `;
}

// Format loss forms
function formatLossForms(lossForms) {
    if (!lossForms) return '<p class="no-data">No loss forms configured</p>';

    const forms = [
        { key: 'productivity', label: 'Productivity Loss' },
        { key: 'response', label: 'Response Costs' },
        { key: 'replacement', label: 'Replacement Costs' },
        { key: 'fines', label: 'Fines & Judgments' },
        { key: 'reputation', label: 'Reputation Damage' },
        { key: 'competitive', label: 'Competitive Advantage Loss' }
    ];

    return forms.map(form => {
        const dist = lossForms[form.key];
        if (!dist) return '';

        return `
            <div class="loss-form-card">
                <h4>${form.label}</h4>
                ${formatDistribution(dist, '$')}
            </div>
        `;
    }).filter(html => html).join('') || '<p class="no-data">No loss forms configured</p>';
}

// Format badge text (replace underscores, capitalize)
function formatBadgeText(text) {
    return text.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
}

// Format date
function formatDate(dateString) {
    if (!dateString) return 'N/A';
    const date = new Date(dateString);
    return date.toLocaleString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

// Format percentage
function formatPercentage(value) {
    return (value * 100).toFixed(1) + '%';
}

// Edit scenario (placeholder for future implementation)
function editScenario(scenarioId) {
    alert('Edit functionality coming soon!\n\nFor now, you can:\n1. Duplicate the scenario\n2. Delete the original\n3. Modify the duplicate');
}

// Duplicate scenario
async function duplicateScenario(scenarioId) {
    const scenario = scenarios.find(s => s.id === scenarioId);

    if (!scenario) {
        alert('Scenario not found');
        return;
    }

    if (!confirm(`Duplicate scenario "${scenario.name}"?`)) {
        return;
    }

    try {
        // Create copy with new name
        const duplicate = JSON.parse(JSON.stringify(scenario));
        delete duplicate.id;
        duplicate.name = scenario.name + ' (Copy)';
        duplicate.created_at = new Date().toISOString();
        duplicate.updated_at = new Date().toISOString();

        await apiCall('/api/scenarios', 'POST', duplicate);
        closeDetailsModal();
        await loadScenarios();
        alert('Scenario duplicated successfully!');
    } catch (error) {
        console.error('Error duplicating scenario:', error);
    }
}

// Export scenario
async function exportScenario(scenarioId) {
    try {
        window.location.href = `/api/export/scenario/${scenarioId}`;
    } catch (error) {
        console.error('Export error:', error);
    }
}

// Delete scenario
async function deleteScenario(scenarioId) {
    const scenario = scenarios.find(s => s.id === scenarioId);

    if (!confirm(`Delete scenario "${scenario.name}"? This action cannot be undone.`)) {
        return;
    }

    try {
        await apiCall(`/api/scenarios/${scenarioId}`, 'DELETE');
        await loadScenarios();
        alert('Scenario deleted successfully!');
    } catch (error) {
        console.error('Error deleting scenario:', error);
    }
}

// Download PDF report
async function downloadReport(scenarioId) {
    try {
        window.location.href = `/api/report/${scenarioId}`;
    } catch (error) {
        console.error('Report download error:', error);
        alert('Error generating report. Make sure the scenario has been analyzed.');
    }
}

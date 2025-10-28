"""
FAIR Calculator Web Application
Main Flask application
"""

from flask import Flask, render_template, request, jsonify, send_file
from datetime import datetime
import uuid
from pathlib import Path
import plotly.graph_objects as go
import plotly.utils
import json
import numpy as np

from app.models import (
    RiskScenario, AnalysisResults, ScenarioLibrary,
    Distribution, DistributionType, ThreatType, LossType, LossForms
)
from app.calculations import FAIRCalculator, DistributionParams
from app.utils.storage import StorageManager
from app.utils.report_generator import ReportGenerator

app = Flask(__name__)
app.config['SECRET_KEY'] = 'fair-calculator-secret-key'

# Initialize components
storage = StorageManager()
report_gen = ReportGenerator()

# Load scenario library
scenario_library = storage.load_library()


def distribution_to_params(dist: Distribution) -> DistributionParams:
    """Convert Distribution model to DistributionParams"""
    return DistributionParams(
        dist_type=dist.dist_type.value,
        min_val=dist.min_val,
        most_likely=dist.most_likely,
        max_val=dist.max_val
    )


def prepare_scenario_params(scenario: RiskScenario) -> dict:
    """Prepare scenario parameters for FAIR calculator"""
    params = {}

    # TEF components
    if scenario.contact_frequency and scenario.probability_of_action:
        params['contact_frequency'] = distribution_to_params(scenario.contact_frequency)
        params['probability_of_action'] = distribution_to_params(scenario.probability_of_action)
    elif scenario.tef:
        params['tef'] = distribution_to_params(scenario.tef)

    # Susceptibility components
    if scenario.threat_capability and scenario.resistance_strength:
        params['threat_capability'] = distribution_to_params(scenario.threat_capability)
        params['resistance_strength'] = distribution_to_params(scenario.resistance_strength)
    elif scenario.susceptibility:
        params['susceptibility'] = distribution_to_params(scenario.susceptibility)

    # Loss forms
    loss_forms = {}
    if scenario.loss_forms.productivity:
        loss_forms['productivity'] = distribution_to_params(scenario.loss_forms.productivity)
    if scenario.loss_forms.response:
        loss_forms['response'] = distribution_to_params(scenario.loss_forms.response)
    if scenario.loss_forms.replacement:
        loss_forms['replacement'] = distribution_to_params(scenario.loss_forms.replacement)
    if scenario.loss_forms.fines:
        loss_forms['fines'] = distribution_to_params(scenario.loss_forms.fines)
    if scenario.loss_forms.reputation:
        loss_forms['reputation'] = distribution_to_params(scenario.loss_forms.reputation)
    if scenario.loss_forms.competitive:
        loss_forms['competitive'] = distribution_to_params(scenario.loss_forms.competitive)

    params['loss_forms'] = loss_forms

    # Secondary loss
    if scenario.slef:
        params['slef'] = distribution_to_params(scenario.slef)
    if scenario.slm:
        params['slm'] = distribution_to_params(scenario.slm)

    return params


@app.route('/')
def index():
    """Dashboard page"""
    return render_template('index.html')


@app.route('/api/scenarios', methods=['GET'])
def get_scenarios():
    """Get all scenarios"""
    scenarios_data = [s.model_dump() for s in scenario_library.scenarios]
    return jsonify(scenarios_data)


@app.route('/api/scenarios/<scenario_id>', methods=['GET'])
def get_scenario(scenario_id):
    """Get specific scenario"""
    scenario = scenario_library.get_scenario(scenario_id)
    if scenario:
        return jsonify(scenario.model_dump())
    return jsonify({'error': 'Scenario not found'}), 404


@app.route('/api/scenarios', methods=['POST'])
def create_scenario():
    """Create new scenario"""
    try:
        data = request.json
        if not data.get('id'):
            data['id'] = str(uuid.uuid4())
        data['created_at'] = datetime.now()
        data['updated_at'] = datetime.now()

        scenario = RiskScenario(**data)
        scenario_library.add_scenario(scenario)
        storage.save_library(scenario_library)

        return jsonify(scenario.model_dump()), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/scenarios/<scenario_id>', methods=['PUT'])
def update_scenario(scenario_id):
    """Update existing scenario"""
    try:
        data = request.json
        data['id'] = scenario_id
        data['updated_at'] = datetime.now()

        scenario = RiskScenario(**data)
        scenario_library.update_scenario(scenario)
        storage.save_library(scenario_library)

        return jsonify(scenario.model_dump())
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/scenarios/<scenario_id>', methods=['DELETE'])
def delete_scenario(scenario_id):
    """Delete scenario"""
    try:
        scenario_library.remove_scenario(scenario_id)
        storage.save_library(scenario_library)
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/analyze/<scenario_id>', methods=['POST'])
def analyze_scenario(scenario_id):
    """Run FAIR analysis on scenario"""
    try:
        scenario = scenario_library.get_scenario(scenario_id)
        if not scenario:
            return jsonify({'error': 'Scenario not found'}), 404

        # Prepare parameters
        params = prepare_scenario_params(scenario)

        # Run analysis
        calculator = FAIRCalculator(iterations=scenario.iterations)
        results_data = calculator.run_full_analysis(params)

        # Create results object (limit samples for storage)
        results = AnalysisResults(
            scenario_id=scenario.id,
            scenario_name=scenario.name,
            iterations=scenario.iterations,
            statistics=results_data['statistics'],
            samples={}  # Don't store all samples by default
        )

        # Store results
        scenario_library.add_results(results)
        storage.save_library(scenario_library)

        # Return full results for visualization
        return jsonify(results_data)

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/results/<scenario_id>', methods=['GET'])
def get_results(scenario_id):
    """Get analysis results for scenario"""
    results = scenario_library.get_results(scenario_id)
    if results:
        return jsonify(results.model_dump())
    return jsonify({'error': 'Results not found'}), 404


@app.route('/api/export/scenario/<scenario_id>', methods=['GET'])
def export_scenario(scenario_id):
    """Export scenario as JSON"""
    scenario = scenario_library.get_scenario(scenario_id)
    if not scenario:
        return jsonify({'error': 'Scenario not found'}), 404

    filepath = f"/tmp/scenario_{scenario_id}.json"
    if storage.export_scenario(scenario, filepath):
        return send_file(filepath, as_attachment=True,
                        download_name=f"scenario_{scenario.name}.json")
    return jsonify({'error': 'Export failed'}), 500


@app.route('/api/import/scenario', methods=['POST'])
def import_scenario():
    """Import scenario from JSON"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400

        file = request.files['file']
        filepath = f"/tmp/{file.filename}"
        file.save(filepath)

        scenario = storage.import_scenario(filepath)
        if scenario:
            # Generate new ID to avoid conflicts
            scenario.id = str(uuid.uuid4())
            scenario_library.add_scenario(scenario)
            storage.save_library(scenario_library)
            return jsonify(scenario.model_dump()), 201

        return jsonify({'error': 'Import failed'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/export/library', methods=['GET'])
def export_library():
    """Export entire library"""
    filepath = "/tmp/scenario_library.json"
    if storage.export_library(scenario_library, filepath):
        return send_file(filepath, as_attachment=True,
                        download_name="scenario_library.json")
    return jsonify({'error': 'Export failed'}), 500


@app.route('/api/report/<scenario_id>', methods=['GET'])
def generate_report(scenario_id):
    """Generate PDF report"""
    try:
        scenario = scenario_library.get_scenario(scenario_id)
        if not scenario:
            return jsonify({'error': 'Scenario not found'}), 404

        results = scenario_library.get_results(scenario_id)
        if not results:
            return jsonify({'error': 'No analysis results found. Run analysis first.'}), 404

        filepath = f"/tmp/report_{scenario_id}.pdf"
        if report_gen.generate_executive_summary(scenario, results, filepath):
            return send_file(filepath, as_attachment=True,
                           download_name=f"FAIR_Report_{scenario.name}.pdf")

        return jsonify({'error': 'Report generation failed'}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/charts/risk-distribution/<scenario_id>', methods=['GET'])
def get_risk_distribution_chart(scenario_id):
    """Get risk distribution chart data"""
    try:
        results = scenario_library.get_results(scenario_id)
        if not results:
            return jsonify({'error': 'Results not found'}), 404

        ale_samples = results.samples.get('ale', [])
        if not ale_samples:
            return jsonify({'error': 'No ALE samples available'}), 404

        # Create histogram
        fig = go.Figure()
        fig.add_trace(go.Histogram(
            x=ale_samples,
            nbinsx=50,
            name='Annual Loss',
            marker_color='#2c5aa0'
        ))

        fig.update_layout(
            title='Risk Distribution (Annual Loss Expectancy)',
            xaxis_title='Annual Loss ($)',
            yaxis_title='Frequency',
            showlegend=False,
            template='plotly_white'
        )

        return json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)

    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

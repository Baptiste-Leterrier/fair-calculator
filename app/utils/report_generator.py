"""
PDF Report Generator for FAIR Analysis
"""

from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.pdfgen import canvas
from datetime import datetime
from typing import Optional
import io
from pathlib import Path

from app.models import RiskScenario, AnalysisResults


class ReportGenerator:
    """Generate PDF reports for FAIR analysis"""

    def __init__(self):
        """Initialize report generator"""
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()

    def _setup_custom_styles(self):
        """Setup custom paragraph styles"""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1f4788'),
            spaceAfter=30,
            alignment=TA_CENTER
        ))

        # Subtitle style
        self.styles.add(ParagraphStyle(
            name='CustomSubtitle',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#2c5aa0'),
            spaceAfter=12,
            spaceBefore=12
        ))

        # Section header style
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading3'],
            fontSize=14,
            textColor=colors.HexColor('#2c5aa0'),
            spaceAfter=10,
            spaceBefore=10
        ))

    def _format_currency(self, value: float) -> str:
        """Format value as currency"""
        return f"${value:,.0f}"

    def _format_percentage(self, value: float) -> str:
        """Format value as percentage"""
        return f"{value:.2%}"

    def _format_number(self, value: float, decimals: int = 2) -> str:
        """Format number with decimals"""
        return f"{value:,.{decimals}f}"

    def generate_executive_summary(self, scenario: RiskScenario, results: AnalysisResults,
                                   filepath: str) -> bool:
        """
        Generate executive summary report

        Args:
            scenario: Risk scenario
            results: Analysis results
            filepath: Output file path

        Returns:
            True if successful
        """
        try:
            doc = SimpleDocTemplate(filepath, pagesize=letter,
                                   topMargin=0.75*inch, bottomMargin=0.75*inch)
            story = []

            # Title
            story.append(Paragraph("FAIR Risk Analysis Report", self.styles['CustomTitle']))
            story.append(Paragraph(f"<b>{scenario.name}</b>", self.styles['CustomSubtitle']))
            story.append(Spacer(1, 0.2*inch))

            # Metadata
            metadata_data = [
                ['Report Date:', datetime.now().strftime('%Y-%m-%d %H:%M')],
                ['Scenario ID:', scenario.id],
                ['Asset:', scenario.asset],
                ['Threat Type:', scenario.threat_type.value.replace('_', ' ').title()],
                ['Loss Type:', scenario.loss_type.value.title()],
                ['Analysis Period:', f'{scenario.time_horizon_months} months'],
            ]

            metadata_table = Table(metadata_data, colWidths=[2*inch, 4*inch])
            metadata_table.setStyle(TableStyle([
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#2c5aa0')),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ]))
            story.append(metadata_table)
            story.append(Spacer(1, 0.3*inch))

            # Executive Summary Section
            story.append(Paragraph("Executive Summary", self.styles['SectionHeader']))

            if scenario.description:
                story.append(Paragraph(scenario.description, self.styles['Normal']))
                story.append(Spacer(1, 0.1*inch))

            ale_stats = results.statistics.get('ale', {})
            mean_ale = ale_stats.get('mean', 0)
            var_95 = ale_stats.get('var_95', 0)
            var_99 = ale_stats.get('var_99', 0)

            summary_text = f"""
            <b>Expected Annual Loss (ALE):</b> {self._format_currency(mean_ale)}<br/>
            <br/>
            This analysis indicates that the organization can expect an average annual loss of
            {self._format_currency(mean_ale)} from this risk scenario over a {scenario.time_horizon_months}-month period.
            <br/><br/>
            <b>Risk Range:</b><br/>
            • There is a 95% probability that losses will not exceed {self._format_currency(var_95)}<br/>
            • There is a 99% probability that losses will not exceed {self._format_currency(var_99)}<br/>
            """
            story.append(Paragraph(summary_text, self.styles['Normal']))
            story.append(Spacer(1, 0.2*inch))

            # Key Metrics Table
            story.append(Paragraph("Key Risk Metrics", self.styles['SectionHeader']))

            metrics_data = [
                ['Metric', 'Value'],
                ['Mean Annual Loss', self._format_currency(ale_stats.get('mean', 0))],
                ['Median Annual Loss', self._format_currency(ale_stats.get('median', 0))],
                ['Minimum Loss', self._format_currency(ale_stats.get('min', 0))],
                ['Maximum Loss', self._format_currency(ale_stats.get('max', 0))],
                ['Standard Deviation', self._format_currency(ale_stats.get('std', 0))],
                ['', ''],
                ['90th Percentile (VaR 90)', self._format_currency(ale_stats.get('var_90', 0))],
                ['95th Percentile (VaR 95)', self._format_currency(ale_stats.get('var_95', 0))],
                ['99th Percentile (VaR 99)', self._format_currency(ale_stats.get('var_99', 0))],
                ['', ''],
                ['Conditional VaR 95%', self._format_currency(ale_stats.get('cvar_95', 0))],
                ['Conditional VaR 99%', self._format_currency(ale_stats.get('cvar_99', 0))],
            ]

            metrics_table = Table(metrics_data, colWidths=[3.5*inch, 2.5*inch])
            metrics_table.setStyle(TableStyle([
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c5aa0')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (0, -1), 'LEFT'),
                ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f0f0f0')]),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
            ]))
            story.append(metrics_table)
            story.append(Spacer(1, 0.3*inch))

            # Component Analysis
            story.append(PageBreak())
            story.append(Paragraph("Component Analysis", self.styles['SectionHeader']))

            # Loss Event Frequency
            lef_stats = results.statistics.get('lef', {})
            story.append(Paragraph("<b>Loss Event Frequency (LEF)</b>", self.styles['Normal']))
            lef_text = f"""
            Expected loss events per year: {self._format_number(lef_stats.get('mean', 0), 2)}<br/>
            Range: {self._format_number(lef_stats.get('min', 0), 2)} to
            {self._format_number(lef_stats.get('max', 0), 2)} events<br/>
            """
            story.append(Paragraph(lef_text, self.styles['Normal']))
            story.append(Spacer(1, 0.15*inch))

            # Loss Magnitude
            lm_stats = results.statistics.get('loss_magnitude', {})
            story.append(Paragraph("<b>Loss Magnitude (LM)</b>", self.styles['Normal']))
            lm_text = f"""
            Average loss per event: {self._format_currency(lm_stats.get('mean', 0))}<br/>
            Median loss per event: {self._format_currency(lm_stats.get('median', 0))}<br/>
            Range: {self._format_currency(lm_stats.get('min', 0))} to
            {self._format_currency(lm_stats.get('max', 0))}<br/>
            """
            story.append(Paragraph(lm_text, self.styles['Normal']))
            story.append(Spacer(1, 0.15*inch))

            # Primary vs Secondary Loss
            pl_stats = results.statistics.get('primary_loss', {})
            sl_stats = results.statistics.get('secondary_loss', {})

            loss_breakdown = [
                ['Loss Type', 'Mean', 'Median', '95th Percentile'],
                ['Primary Loss', self._format_currency(pl_stats.get('mean', 0)),
                 self._format_currency(pl_stats.get('median', 0)),
                 self._format_currency(pl_stats.get('p95', 0))],
                ['Secondary Loss', self._format_currency(sl_stats.get('mean', 0)),
                 self._format_currency(sl_stats.get('median', 0)),
                 self._format_currency(sl_stats.get('p95', 0))],
                ['Total Loss Magnitude', self._format_currency(lm_stats.get('mean', 0)),
                 self._format_currency(lm_stats.get('median', 0)),
                 self._format_currency(lm_stats.get('p95', 0))],
            ]

            loss_table = Table(loss_breakdown, colWidths=[2*inch, 1.5*inch, 1.5*inch, 1.5*inch])
            loss_table.setStyle(TableStyle([
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c5aa0')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (0, -1), 'LEFT'),
                ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f0f0f0')]),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
            ]))
            story.append(loss_table)
            story.append(Spacer(1, 0.3*inch))

            # Recommendations section
            story.append(Paragraph("Recommendations", self.styles['SectionHeader']))
            recommendations = f"""
            Based on this analysis, the organization should consider the following actions:
            <br/><br/>
            1. <b>Risk Treatment:</b> Evaluate whether the expected annual loss of
            {self._format_currency(mean_ale)} is within the organization's risk appetite.
            <br/><br/>
            2. <b>Control Enhancement:</b> Identify opportunities to reduce either the Loss Event
            Frequency (currently {self._format_number(lef_stats.get('mean', 0), 2)} events/year)
            or the Loss Magnitude (currently {self._format_currency(lm_stats.get('mean', 0))} per event).
            <br/><br/>
            3. <b>Risk Transfer:</b> Consider cyber insurance to cover tail risks above the 95th
            percentile ({self._format_currency(var_95)}).
            <br/><br/>
            4. <b>Monitoring:</b> Regularly reassess this risk scenario to track changes in the
            threat landscape and control effectiveness.
            """
            story.append(Paragraph(recommendations, self.styles['Normal']))

            # Footer
            story.append(Spacer(1, 0.5*inch))
            footer_text = f"""
            <i>This report was generated using the FAIR (Factor Analysis of Information Risk) framework.
            Monte Carlo simulation with {results.iterations:,} iterations was used to quantify risk.</i>
            """
            story.append(Paragraph(footer_text, self.styles['Normal']))

            # Build PDF
            doc.build(story)
            return True

        except Exception as e:
            print(f"Error generating report: {e}")
            return False

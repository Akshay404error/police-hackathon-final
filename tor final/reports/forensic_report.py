"""
KANDARI - Forensic Report Generator
Generate professional PDF and CSV reports for legal evidence
"""

import pandas as pd
from datetime import datetime
from typing import Dict, Any, List, Optional
import logging
from pathlib import Path
import json

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, Image, KeepTogether
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY

logger = logging.getLogger(__name__)


class ForensicReportGenerator:
    """
    Generate forensic reports for TOR network investigations.
    
    Produces evidence-grade PDF and CSV reports suitable for legal proceedings.
    """
    
    def __init__(self, output_dir: str = 'reports'):
        """
        Initialize report generator.
        
        Args:
            output_dir: Directory to save reports
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Setup styles
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
        
        logger.info(f"Forensic report generator initialized (output: {output_dir})")
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles."""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1f77b4'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        # Section header
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=12,
            spaceBefore=12,
            fontName='Helvetica-Bold',
            borderWidth=1,
            borderColor=colors.HexColor('#1f77b4'),
            borderPadding=5,
            backColor=colors.HexColor('#ecf0f1')
        ))
        
        # Evidence style
        self.styles.add(ParagraphStyle(
            name='Evidence',
            parent=self.styles['Normal'],
            fontSize=10,
            fontName='Courier',
            backColor=colors.HexColor('#f8f9fa'),
            borderWidth=1,
            borderColor=colors.HexColor('#dee2e6'),
            borderPadding=8,
            spaceAfter=10
        ))
        
        # Warning style
        self.styles.add(ParagraphStyle(
            name='Warning',
            parent=self.styles['Normal'],
            fontSize=9,
            textColor=colors.HexColor('#856404'),
            backColor=colors.HexColor('#fff3cd'),
            borderWidth=1,
            borderColor=colors.HexColor('#ffc107'),
            borderPadding=8,
            spaceAfter=10
        ))
    
    def generate_investigation_report(
        self,
        incident_data: Dict[str, Any],
        trace_results: Dict[str, Any],
        investigator_name: str,
        case_number: str,
        agency: str = "Law Enforcement Agency"
    ) -> str:
        """
        Generate comprehensive investigation report.
        
        Args:
            incident_data: Incident details
            trace_results: Trace analysis results
            investigator_name: Name of investigator
            case_number: Case reference number
            agency: Investigating agency name
            
        Returns:
            Path to generated PDF report
        """
        logger.info(f"Generating investigation report for case {case_number}")
        
        # Generate filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"KANDARI_Investigation_Report_{case_number}_{timestamp}.pdf"
        filepath = self.output_dir / filename
        
        # Create PDF document
        doc = SimpleDocTemplate(
            str(filepath),
            pagesize=letter,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=72
        )
        
        # Build content
        story = []
        
        # Header
        story.extend(self._build_header(agency, case_number, investigator_name))
        
        # Executive Summary
        story.extend(self._build_executive_summary(incident_data, trace_results))
        
        # Incident Details
        story.extend(self._build_incident_details(incident_data))
        
        # TOR Network Snapshot
        story.extend(self._build_network_snapshot(trace_results))
        
        # Path Analysis Results
        story.extend(self._build_path_analysis(trace_results))
        
        # ML Confidence Scores
        story.extend(self._build_ml_analysis(trace_results))
        
        # Legal Disclaimer
        story.extend(self._build_legal_disclaimer())
        
        # Footer
        story.extend(self._build_footer())
        
        # Build PDF
        doc.build(story)
        
        logger.info(f"Report generated: {filepath}")
        
        return str(filepath)
    
    def _build_header(self, agency: str, case_number: str, investigator: str) -> List:
        """Build report header."""
        elements = []
        
        # Title
        elements.append(Paragraph(
            "FORENSIC INVESTIGATION REPORT",
            self.styles['CustomTitle']
        ))
        
        elements.append(Paragraph(
            "TOR Network Path Analysis",
            self.styles['Heading3']
        ))
        
        elements.append(Spacer(1, 0.3*inch))
        
        # Case information table
        case_data = [
            ['Agency:', agency],
            ['Case Number:', case_number],
            ['Investigator:', investigator],
            ['Report Generated:', datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')],
            ['Tool:', 'KANDARI v1.0 - TOR Network Monitor & Trace']
        ]
        
        case_table = Table(case_data, colWidths=[2*inch, 4*inch])
        case_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#ecf0f1')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
            ('ALIGN', (1, 0), (1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))
        
        elements.append(case_table)
        elements.append(Spacer(1, 0.3*inch))
        
        return elements
    
    def _build_executive_summary(self, incident_data: Dict, trace_results: Dict) -> List:
        """Build executive summary section."""
        elements = []
        
        elements.append(Paragraph("EXECUTIVE SUMMARY", self.styles['SectionHeader']))
        
        summary_text = f"""
        This report documents the analysis of TOR network paths related to an incident 
        that occurred on {incident_data.get('timestamp', 'Unknown')}. The analysis identified 
        {trace_results.get('total_paths_analyzed', 0)} possible network paths through the TOR 
        network, with {trace_results.get('pattern_analysis', {}).get('high_confidence_paths', 0)} 
        paths showing high confidence scores based on multiple forensic factors including node 
        stability, bandwidth capacity, geographic distribution, and machine learning anomaly detection.
        """
        
        elements.append(Paragraph(summary_text, self.styles['BodyText']))
        elements.append(Spacer(1, 0.2*inch))
        
        # Key findings
        findings_data = [
            ['Total Paths Analyzed', str(trace_results.get('total_paths_analyzed', 0))],
            ['High Confidence Paths', str(trace_results.get('pattern_analysis', {}).get('high_confidence_paths', 0))],
            ['Medium Confidence Paths', str(trace_results.get('pattern_analysis', {}).get('medium_confidence_paths', 0))],
            ['Average Confidence Score', f"{trace_results.get('pattern_analysis', {}).get('avg_confidence_score', 0):.4f}"],
            ['Network Nodes Analyzed', str(trace_results.get('relay_data_count', 0))]
        ]
        
        findings_table = Table(findings_data, colWidths=[3*inch, 2*inch])
        findings_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1f77b4')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('TOPPADDING', (0, 1), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 8),
        ]))
        
        elements.append(findings_table)
        elements.append(Spacer(1, 0.3*inch))
        
        return elements
    
    def _build_incident_details(self, incident_data: Dict) -> List:
        """Build incident details section."""
        elements = []
        
        elements.append(Paragraph("INCIDENT DETAILS", self.styles['SectionHeader']))
        
        incident_text = f"""
        <b>Incident Timestamp:</b> {incident_data.get('timestamp', 'Unknown')}<br/>
        <b>Exit Node Identifier:</b> {incident_data.get('exit_node', 'Unknown')}<br/>
        <b>Identifier Type:</b> {incident_data.get('identifier_type', 'Unknown')}<br/>
        <b>Description:</b> {incident_data.get('description', 'No description provided')}
        """
        
        elements.append(Paragraph(incident_text, self.styles['Evidence']))
        elements.append(Spacer(1, 0.2*inch))
        
        return elements
    
    def _build_network_snapshot(self, trace_results: Dict) -> List:
        """Build network snapshot section."""
        elements = []
        
        elements.append(Paragraph("TOR NETWORK SNAPSHOT", self.styles['SectionHeader']))
        
        snapshot_text = f"""
        The analysis was conducted using a snapshot of the TOR network containing 
        {trace_results.get('relay_data_count', 0)} active relay nodes. This snapshot 
        represents the state of the network at the time of the incident and was used 
        to identify probable network paths.
        """
        
        elements.append(Paragraph(snapshot_text, self.styles['BodyText']))
        elements.append(Spacer(1, 0.2*inch))
        
        return elements
    
    def _build_path_analysis(self, trace_results: Dict) -> List:
        """Build path analysis section."""
        elements = []
        
        elements.append(Paragraph("PROBABLE PATH ANALYSIS", self.styles['SectionHeader']))
        
        intro_text = """
        The following paths represent the most probable routes through the TOR network 
        based on multi-factor analysis including node stability, bandwidth capacity, 
        geographic diversity, flag quality, and machine learning confidence scores.
        """
        
        elements.append(Paragraph(intro_text, self.styles['BodyText']))
        elements.append(Spacer(1, 0.2*inch))
        
        # Top paths table
        top_paths = trace_results.get('top_paths', [])[:10]
        
        for i, path in enumerate(top_paths, 1):
            elements.append(Paragraph(
                f"Path #{i} - Confidence Score: {path['confidence_score']:.4f}",
                self.styles['Heading4']
            ))
            
            # Path details table
            path_data = [
                ['Node Role', 'Nickname', 'Country', 'Bandwidth', 'Uptime'],
                [
                    'Guard',
                    path['guard_node']['nickname'],
                    path['guard_node']['country'],
                    f"{path['guard_node']['bandwidth']:,} bytes/s",
                    f"{path['guard_node']['uptime'] / 3600:.1f} hours"
                ],
                [
                    'Middle',
                    path['middle_node']['nickname'],
                    path['middle_node']['country'],
                    f"{path['middle_node']['bandwidth']:,} bytes/s",
                    f"{path['middle_node']['uptime'] / 3600:.1f} hours"
                ],
                [
                    'Exit',
                    'Known Exit Node',
                    '-',
                    '-',
                    '-'
                ]
            ]
            
            path_table = Table(path_data, colWidths=[1*inch, 1.5*inch, 1*inch, 1.5*inch, 1*inch])
            path_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
                ('TOPPADDING', (0, 1), (-1, -1), 6),
                ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
            ]))
            
            elements.append(path_table)
            
            # Score breakdown
            breakdown = path['score_breakdown']
            score_text = f"""
            <b>Score Breakdown:</b> Stability: {breakdown['stability_score']:.3f} | 
            Bandwidth: {breakdown['bandwidth_score']:.3f} | 
            Geography: {breakdown['geographic_diversity']:.3f} | 
            Flags: {breakdown['flag_quality']:.3f} | 
            ML Confidence: {breakdown['ml_confidence']:.3f}
            """
            
            elements.append(Paragraph(score_text, self.styles['Normal']))
            elements.append(Spacer(1, 0.15*inch))
        
        return elements
    
    def _build_ml_analysis(self, trace_results: Dict) -> List:
        """Build ML analysis section."""
        elements = []
        
        elements.append(PageBreak())
        elements.append(Paragraph("MACHINE LEARNING ANALYSIS", self.styles['SectionHeader']))
        
        ml_text = """
        Machine learning models were used to assess the anomaly scores of network nodes. 
        These scores indicate unusual behavior patterns that may be relevant to the investigation. 
        The ML confidence scores are incorporated into the overall path ranking algorithm.
        """
        
        elements.append(Paragraph(ml_text, self.styles['BodyText']))
        elements.append(Spacer(1, 0.2*inch))
        
        # ML methodology
        method_text = """
        <b>Methodology:</b> An autoencoder neural network trained on historical TOR network 
        data was used to detect anomalous relay behavior. Nodes with higher anomaly scores 
        exhibit patterns that deviate from normal network behavior.
        """
        
        elements.append(Paragraph(method_text, self.styles['Normal']))
        elements.append(Spacer(1, 0.2*inch))
        
        return elements
    
    def _build_legal_disclaimer(self) -> List:
        """Build legal disclaimer section."""
        elements = []
        
        elements.append(PageBreak())
        elements.append(Paragraph("LEGAL DISCLAIMER", self.styles['SectionHeader']))
        
        disclaimer_text = """
        <b>IMPORTANT NOTICE:</b><br/><br/>
        
        This report is generated by KANDARI (TOR Network Monitor & Trace), an investigative 
        tool designed for authorized law enforcement use. The analysis presented in this report 
        is based on network topology analysis and does NOT involve deanonymization of TOR users.<br/><br/>
        
        <b>Limitations:</b><br/>
        • This analysis identifies PROBABLE network paths based on available data<br/>
        • Confidence scores are statistical estimates, not certainties<br/>
        • TOR network paths cannot be definitively determined without cooperation from relay operators<br/>
        • This tool analyzes network patterns, not user identities<br/><br/>
        
        <b>Evidence Handling:</b><br/>
        • This report should be treated as investigative intelligence<br/>
        • Additional corroborating evidence is required for legal proceedings<br/>
        • Chain of custody must be maintained for all related digital evidence<br/><br/>
        
        <b>Privacy Notice:</b><br/>
        This analysis respects the privacy protections provided by the TOR network and does not 
        attempt to compromise user anonymity. All analysis is conducted on publicly available 
        network metadata only.
        """
        
        elements.append(Paragraph(disclaimer_text, self.styles['Warning']))
        elements.append(Spacer(1, 0.2*inch))
        
        return elements
    
    def _build_footer(self) -> List:
        """Build report footer."""
        elements = []
        
        footer_text = f"""
        <para alignment="center">
        <b>END OF REPORT</b><br/>
        Generated by KANDARI v1.0<br/>
        Report Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}<br/>
        <i>This document is confidential and intended for authorized law enforcement use only.</i>
        </para>
        """
        
        elements.append(Spacer(1, 0.3*inch))
        elements.append(Paragraph(footer_text, self.styles['Normal']))
        
        return elements
    
    def export_paths_to_csv(
        self,
        trace_results: Dict[str, Any],
        case_number: str
    ) -> str:
        """
        Export path analysis to CSV format.
        
        Args:
            trace_results: Trace analysis results
            case_number: Case reference number
            
        Returns:
            Path to generated CSV file
        """
        logger.info(f"Exporting paths to CSV for case {case_number}")
        
        # Generate filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"KANDARI_Paths_{case_number}_{timestamp}.csv"
        filepath = self.output_dir / filename
        
        # Extract path data
        paths = trace_results.get('top_paths', [])
        
        rows = []
        for i, path in enumerate(paths, 1):
            row = {
                'Rank': i,
                'Confidence_Score': path['confidence_score'],
                'Guard_Nickname': path['guard_node']['nickname'],
                'Guard_Fingerprint': path['guard_node']['fingerprint'],
                'Guard_Country': path['guard_node']['country'],
                'Guard_Bandwidth': path['guard_node']['bandwidth'],
                'Guard_Uptime': path['guard_node']['uptime'],
                'Middle_Nickname': path['middle_node']['nickname'],
                'Middle_Fingerprint': path['middle_node']['fingerprint'],
                'Middle_Country': path['middle_node']['country'],
                'Middle_Bandwidth': path['middle_node']['bandwidth'],
                'Middle_Uptime': path['middle_node']['uptime'],
                'Exit_Fingerprint': path['exit_node']['fingerprint'],
                'Path_String': path['path_string'],
                'Stability_Score': path['score_breakdown']['stability_score'],
                'Bandwidth_Score': path['score_breakdown']['bandwidth_score'],
                'Geographic_Diversity': path['score_breakdown']['geographic_diversity'],
                'Flag_Quality': path['score_breakdown']['flag_quality'],
                'ML_Confidence': path['score_breakdown']['ml_confidence'],
                'Selection_Probability': path['score_breakdown']['selection_probability']
            }
            rows.append(row)
        
        # Create DataFrame and export
        df = pd.DataFrame(rows)
        df.to_csv(filepath, index=False)
        
        logger.info(f"CSV exported: {filepath}")
        
        return str(filepath)
    
    def export_to_txt(
        self,
        incident_data: Dict[str, Any],
        trace_results: Dict[str, Any],
        investigator_name: str,
        case_number: str,
        agency: str = "Law Enforcement Agency"
    ) -> str:
        """
        Export investigation report to plain text format.
        
        Args:
            incident_data: Incident details
            trace_results: Trace analysis results
            investigator_name: Name of investigator
            case_number: Case reference number
            agency: Investigating agency name
            
        Returns:
            Path to generated TXT file
        """
        logger.info(f"Exporting to TXT for case {case_number}")
        
        # Generate filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"KANDARI_Report_{case_number}_{timestamp}.txt"
        filepath = self.output_dir / filename
        
        # Build text content
        lines = []
        lines.append("=" * 80)
        lines.append("FORENSIC INVESTIGATION REPORT")
        lines.append("TOR Network Path Analysis")
        lines.append("=" * 80)
        lines.append("")
        lines.append(f"Agency: {agency}")
        lines.append(f"Case Number: {case_number}")
        lines.append(f"Investigator: {investigator_name}")
        lines.append(f"Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}")
        lines.append(f"Tool: KANDARI v1.0 - TOR Network Monitor & Trace")
        lines.append("")
        lines.append("=" * 80)
        lines.append("EXECUTIVE SUMMARY")
        lines.append("=" * 80)
        lines.append("")
        lines.append(f"Incident Timestamp: {incident_data.get('timestamp', 'Unknown')}")
        lines.append(f"Total Paths Analyzed: {trace_results.get('total_paths_analyzed', 0)}")
        lines.append(f"High Confidence Paths: {trace_results.get('pattern_analysis', {}).get('high_confidence_paths', 0)}")
        lines.append(f"Average Confidence: {trace_results.get('pattern_analysis', {}).get('avg_confidence_score', 0):.4f}")
        lines.append("")
        lines.append("=" * 80)
        lines.append("INCIDENT DETAILS")
        lines.append("=" * 80)
        lines.append("")
        lines.append(f"Timestamp: {incident_data.get('timestamp', 'Unknown')}")
        lines.append(f"Exit Node: {incident_data.get('exit_node', 'Unknown')}")
        lines.append(f"Identifier Type: {incident_data.get('identifier_type', 'Unknown')}")
        lines.append(f"Description: {incident_data.get('description', 'No description')}")
        lines.append("")
        lines.append("=" * 80)
        lines.append("TOP PROBABLE PATHS")
        lines.append("=" * 80)
        lines.append("")
        
        # Top paths
        for i, path in enumerate(trace_results.get('top_paths', [])[:10], 1):
            lines.append(f"Path #{i} - Confidence: {path['confidence_score']:.4f}")
            lines.append("-" * 80)
            lines.append(f"  Guard Node:")
            lines.append(f"    Nickname: {path['guard_node']['nickname']}")
            lines.append(f"    Country: {path['guard_node']['country']}")
            lines.append(f"    Bandwidth: {path['guard_node']['bandwidth']:,} bytes/s")
            lines.append(f"  Middle Node:")
            lines.append(f"    Nickname: {path['middle_node']['nickname']}")
            lines.append(f"    Country: {path['middle_node']['country']}")
            lines.append(f"    Bandwidth: {path['middle_node']['bandwidth']:,} bytes/s")
            lines.append(f"  Score Breakdown:")
            breakdown = path['score_breakdown']
            lines.append(f"    Stability: {breakdown['stability_score']:.3f}")
            lines.append(f"    Bandwidth: {breakdown['bandwidth_score']:.3f}")
            lines.append(f"    Geography: {breakdown['geographic_diversity']:.3f}")
            lines.append(f"    ML Confidence: {breakdown['ml_confidence']:.3f}")
            lines.append("")
        
        lines.append("=" * 80)
        lines.append("LEGAL DISCLAIMER")
        lines.append("=" * 80)
        lines.append("")
        lines.append("This analysis identifies PROBABLE network paths based on available data.")
        lines.append("Confidence scores are statistical estimates, not certainties.")
        lines.append("This tool analyzes network patterns, not user identities.")
        lines.append("")
        lines.append("=" * 80)
        lines.append("END OF REPORT")
        lines.append("=" * 80)
        
        # Write to file
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))
        
        logger.info(f"TXT exported: {filepath}")
        return str(filepath)
    
    def export_to_markdown(
        self,
        incident_data: Dict[str, Any],
        trace_results: Dict[str, Any],
        investigator_name: str,
        case_number: str,
        agency: str = "Law Enforcement Agency"
    ) -> str:
        """
        Export investigation report to Markdown format.
        
        Args:
            incident_data: Incident details
            trace_results: Trace analysis results
            investigator_name: Name of investigator
            case_number: Case reference number
            agency: Investigating agency name
            
        Returns:
            Path to generated MD file
        """
        logger.info(f"Exporting to Markdown for case {case_number}")
        
        # Generate filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"KANDARI_Report_{case_number}_{timestamp}.md"
        filepath = self.output_dir / filename
        
        # Build markdown content
        md = []
        md.append("# FORENSIC INVESTIGATION REPORT")
        md.append("## TOR Network Path Analysis")
        md.append("")
        md.append("---")
        md.append("")
        md.append("### Case Information")
        md.append("")
        md.append(f"- **Agency:** {agency}")
        md.append(f"- **Case Number:** {case_number}")
        md.append(f"- **Investigator:** {investigator_name}")
        md.append(f"- **Report Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}")
        md.append(f"- **Tool:** KANDARI v1.0 - TOR Network Monitor & Trace")
        md.append("")
        md.append("---")
        md.append("")
        md.append("## Executive Summary")
        md.append("")
        md.append(f"This report documents the analysis of TOR network paths related to an incident ")
        md.append(f"that occurred on **{incident_data.get('timestamp', 'Unknown')}**. The analysis identified ")
        md.append(f"**{trace_results.get('total_paths_analyzed', 0)}** possible network paths through the TOR ")
        md.append(f"network, with **{trace_results.get('pattern_analysis', {}).get('high_confidence_paths', 0)}** ")
        md.append(f"paths showing high confidence scores.")
        md.append("")
        md.append("### Key Findings")
        md.append("")
        md.append("| Metric | Value |")
        md.append("|--------|-------|")
        md.append(f"| Total Paths Analyzed | {trace_results.get('total_paths_analyzed', 0)} |")
        md.append(f"| High Confidence Paths | {trace_results.get('pattern_analysis', {}).get('high_confidence_paths', 0)} |")
        md.append(f"| Medium Confidence Paths | {trace_results.get('pattern_analysis', {}).get('medium_confidence_paths', 0)} |")
        md.append(f"| Average Confidence Score | {trace_results.get('pattern_analysis', {}).get('avg_confidence_score', 0):.4f} |")
        md.append(f"| Network Nodes Analyzed | {trace_results.get('relay_data_count', 0)} |")
        md.append("")
        md.append("---")
        md.append("")
        md.append("## Incident Details")
        md.append("")
        md.append(f"- **Incident Timestamp:** {incident_data.get('timestamp', 'Unknown')}")
        md.append(f"- **Exit Node Identifier:** `{incident_data.get('exit_node', 'Unknown')}`")
        md.append(f"- **Identifier Type:** {incident_data.get('identifier_type', 'Unknown')}")
        md.append(f"- **Description:** {incident_data.get('description', 'No description provided')}")
        md.append("")
        md.append("---")
        md.append("")
        md.append("## Top Probable Paths")
        md.append("")
        
        # Top paths
        for i, path in enumerate(trace_results.get('top_paths', [])[:10], 1):
            md.append(f"### Path #{i} - Confidence: {path['confidence_score']:.4f}")
            md.append("")
            md.append("**Guard Node:**")
            md.append(f"- Nickname: {path['guard_node']['nickname']}")
            md.append(f"- Country: {path['guard_node']['country']}")
            md.append(f"- Bandwidth: {path['guard_node']['bandwidth']:,} bytes/s")
            md.append(f"- Uptime: {path['guard_node']['uptime'] / 3600:.1f} hours")
            md.append("")
            md.append("**Middle Node:**")
            md.append(f"- Nickname: {path['middle_node']['nickname']}")
            md.append(f"- Country: {path['middle_node']['country']}")
            md.append(f"- Bandwidth: {path['middle_node']['bandwidth']:,} bytes/s")
            md.append(f"- Uptime: {path['middle_node']['uptime'] / 3600:.1f} hours")
            md.append("")
            md.append("**Score Breakdown:**")
            breakdown = path['score_breakdown']
            md.append("")
            md.append("| Factor | Score |")
            md.append("|--------|-------|")
            md.append(f"| Stability | {breakdown['stability_score']:.3f} |")
            md.append(f"| Bandwidth | {breakdown['bandwidth_score']:.3f} |")
            md.append(f"| Geographic Diversity | {breakdown['geographic_diversity']:.3f} |")
            md.append(f"| Flag Quality | {breakdown['flag_quality']:.3f} |")
            md.append(f"| ML Confidence | {breakdown['ml_confidence']:.3f} |")
            md.append(f"| Selection Probability | {breakdown['selection_probability']:.3f} |")
            md.append("")
        
        md.append("---")
        md.append("")
        md.append("## Legal Disclaimer")
        md.append("")
        md.append("> **IMPORTANT NOTICE**")
        md.append(">")
        md.append("> This analysis identifies PROBABLE network paths based on available data.")
        md.append("> Confidence scores are statistical estimates, not certainties.")
        md.append("> This tool analyzes network patterns, not user identities.")
        md.append("> This report should be treated as investigative intelligence.")
        md.append("")
        md.append("---")
        md.append("")
        md.append("**END OF REPORT**")
        md.append("")
        md.append(f"*Generated by KANDARI v1.0 on {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}*")
        
        # Write to file
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write('\n'.join(md))
        
        logger.info(f"Markdown exported: {filepath}")
        return str(filepath)
    
    def export_to_json(
        self,
        incident_data: Dict[str, Any],
        trace_results: Dict[str, Any],
        investigator_name: str,
        case_number: str,
        agency: str = "Law Enforcement Agency"
    ) -> str:
        """
        Export investigation report to JSON format.
        
        Args:
            incident_data: Incident details
            trace_results: Trace analysis results
            investigator_name: Name of investigator
            case_number: Case reference number
            agency: Investigating agency name
            
        Returns:
            Path to generated JSON file
        """
        logger.info(f"Exporting to JSON for case {case_number}")
        
        # Generate filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"KANDARI_Report_{case_number}_{timestamp}.json"
        filepath = self.output_dir / filename
        
        # Build JSON structure
        report_data = {
            "report_metadata": {
                "report_type": "FORENSIC_INVESTIGATION_REPORT",
                "tool": "KANDARI v1.0 - TOR Network Monitor & Trace",
                "generated_at": datetime.now().isoformat(),
                "agency": agency,
                "case_number": case_number,
                "investigator": investigator_name
            },
            "incident_details": {
                "timestamp": incident_data.get('timestamp', 'Unknown'),
                "exit_node_identifier": incident_data.get('exit_node', 'Unknown'),
                "identifier_type": incident_data.get('identifier_type', 'Unknown'),
                "description": incident_data.get('description', 'No description provided')
            },
            "analysis_summary": {
                "total_paths_analyzed": trace_results.get('total_paths_analyzed', 0),
                "relay_data_count": trace_results.get('relay_data_count', 0),
                "exit_node_fingerprint": trace_results.get('exit_node_fingerprint', ''),
                "pattern_analysis": trace_results.get('pattern_analysis', {})
            },
            "top_paths": trace_results.get('top_paths', []),
            "legal_disclaimer": {
                "notice": "This analysis identifies PROBABLE network paths based on available data.",
                "limitations": [
                    "Confidence scores are statistical estimates, not certainties",
                    "TOR network paths cannot be definitively determined without cooperation from relay operators",
                    "This tool analyzes network patterns, not user identities"
                ],
                "evidence_handling": [
                    "This report should be treated as investigative intelligence",
                    "Additional corroborating evidence is required for legal proceedings",
                    "Chain of custody must be maintained for all related digital evidence"
                ]
            }
        }
        
        # Write to file
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"JSON exported: {filepath}")
        return str(filepath)
    
    def export_to_docx(
        self,
        incident_data: Dict[str, Any],
        trace_results: Dict[str, Any],
        investigator_name: str,
        case_number: str,
        agency: str = "Law Enforcement Agency"
    ) -> str:
        """
        Export investigation report to DOCX format.
        
        Args:
            incident_data: Incident details
            trace_results: Trace analysis results
            investigator_name: Name of investigator
            case_number: Case reference number
            agency: Investigating agency name
            
        Returns:
            Path to generated DOCX file
        """
        try:
            from docx import Document
            from docx.shared import Inches, Pt, RGBColor
            from docx.enum.text import WD_ALIGN_PARAGRAPH
        except ImportError:
            logger.warning("python-docx not installed. Install with: pip install python-docx")
            # Fallback to markdown
            return self.export_to_markdown(incident_data, trace_results, investigator_name, case_number, agency)
        
        logger.info(f"Exporting to DOCX for case {case_number}")
        
        # Generate filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"KANDARI_Report_{case_number}_{timestamp}.docx"
        filepath = self.output_dir / filename
        
        # Create document
        doc = Document()
        
        # Title
        title = doc.add_heading('FORENSIC INVESTIGATION REPORT', 0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        subtitle = doc.add_heading('TOR Network Path Analysis', level=2)
        subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Case information
        doc.add_heading('Case Information', level=1)
        table = doc.add_table(rows=5, cols=2)
        table.style = 'Light Grid Accent 1'
        
        table.rows[0].cells[0].text = 'Agency:'
        table.rows[0].cells[1].text = agency
        table.rows[1].cells[0].text = 'Case Number:'
        table.rows[1].cells[1].text = case_number
        table.rows[2].cells[0].text = 'Investigator:'
        table.rows[2].cells[1].text = investigator_name
        table.rows[3].cells[0].text = 'Report Generated:'
        table.rows[3].cells[1].text = datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')
        table.rows[4].cells[0].text = 'Tool:'
        table.rows[4].cells[1].text = 'KANDARI v1.0 - TOR Network Monitor & Trace'
        
        # Executive Summary
        doc.add_page_break()
        doc.add_heading('Executive Summary', level=1)
        
        summary_text = f"""This report documents the analysis of TOR network paths related to an incident 
that occurred on {incident_data.get('timestamp', 'Unknown')}. The analysis identified 
{trace_results.get('total_paths_analyzed', 0)} possible network paths through the TOR 
network, with {trace_results.get('pattern_analysis', {}).get('high_confidence_paths', 0)} 
paths showing high confidence scores based on multiple forensic factors."""
        
        doc.add_paragraph(summary_text)
        
        # Key findings table
        doc.add_heading('Key Findings', level=2)
        findings_table = doc.add_table(rows=6, cols=2)
        findings_table.style = 'Light Shading Accent 1'
        
        findings_table.rows[0].cells[0].text = 'Total Paths Analyzed'
        findings_table.rows[0].cells[1].text = str(trace_results.get('total_paths_analyzed', 0))
        findings_table.rows[1].cells[0].text = 'High Confidence Paths'
        findings_table.rows[1].cells[1].text = str(trace_results.get('pattern_analysis', {}).get('high_confidence_paths', 0))
        findings_table.rows[2].cells[0].text = 'Medium Confidence Paths'
        findings_table.rows[2].cells[1].text = str(trace_results.get('pattern_analysis', {}).get('medium_confidence_paths', 0))
        findings_table.rows[3].cells[0].text = 'Average Confidence Score'
        findings_table.rows[3].cells[1].text = f"{trace_results.get('pattern_analysis', {}).get('avg_confidence_score', 0):.4f}"
        findings_table.rows[4].cells[0].text = 'Network Nodes Analyzed'
        findings_table.rows[4].cells[1].text = str(trace_results.get('relay_data_count', 0))
        findings_table.rows[5].cells[0].text = 'Exit Node Fingerprint'
        findings_table.rows[5].cells[1].text = trace_results.get('exit_node_fingerprint', 'Unknown')
        
        # Incident Details
        doc.add_page_break()
        doc.add_heading('Incident Details', level=1)
        
        doc.add_paragraph(f"Incident Timestamp: {incident_data.get('timestamp', 'Unknown')}")
        doc.add_paragraph(f"Exit Node Identifier: {incident_data.get('exit_node', 'Unknown')}")
        doc.add_paragraph(f"Identifier Type: {incident_data.get('identifier_type', 'Unknown')}")
        doc.add_paragraph(f"Description: {incident_data.get('description', 'No description provided')}")
        
        # Top Paths
        doc.add_page_break()
        doc.add_heading('Top Probable Paths', level=1)
        
        for i, path in enumerate(trace_results.get('top_paths', [])[:10], 1):
            doc.add_heading(f"Path #{i} - Confidence: {path['confidence_score']:.4f}", level=2)
            
            # Path table
            path_table = doc.add_table(rows=4, cols=5)
            path_table.style = 'Light List Accent 1'
            
            # Header
            path_table.rows[0].cells[0].text = 'Node Role'
            path_table.rows[0].cells[1].text = 'Nickname'
            path_table.rows[0].cells[2].text = 'Country'
            path_table.rows[0].cells[3].text = 'Bandwidth'
            path_table.rows[0].cells[4].text = 'Uptime'
            
            # Guard
            path_table.rows[1].cells[0].text = 'Guard'
            path_table.rows[1].cells[1].text = path['guard_node']['nickname']
            path_table.rows[1].cells[2].text = path['guard_node']['country']
            path_table.rows[1].cells[3].text = f"{path['guard_node']['bandwidth']:,} bytes/s"
            path_table.rows[1].cells[4].text = f"{path['guard_node']['uptime'] / 3600:.1f} hours"
            
            # Middle
            path_table.rows[2].cells[0].text = 'Middle'
            path_table.rows[2].cells[1].text = path['middle_node']['nickname']
            path_table.rows[2].cells[2].text = path['middle_node']['country']
            path_table.rows[2].cells[3].text = f"{path['middle_node']['bandwidth']:,} bytes/s"
            path_table.rows[2].cells[4].text = f"{path['middle_node']['uptime'] / 3600:.1f} hours"
            
            # Exit
            path_table.rows[3].cells[0].text = 'Exit'
            path_table.rows[3].cells[1].text = 'Known Exit Node'
            path_table.rows[3].cells[2].text = '-'
            path_table.rows[3].cells[3].text = '-'
            path_table.rows[3].cells[4].text = '-'
            
            # Score breakdown
            breakdown = path['score_breakdown']
            score_text = f"""Score Breakdown: Stability: {breakdown['stability_score']:.3f} | 
Bandwidth: {breakdown['bandwidth_score']:.3f} | Geography: {breakdown['geographic_diversity']:.3f} | 
Flags: {breakdown['flag_quality']:.3f} | ML Confidence: {breakdown['ml_confidence']:.3f}"""
            doc.add_paragraph(score_text)
        
        # Legal Disclaimer
        doc.add_page_break()
        doc.add_heading('Legal Disclaimer', level=1)
        
        disclaimer = doc.add_paragraph()
        disclaimer.add_run('IMPORTANT NOTICE\n\n').bold = True
        disclaimer.add_run(
            'This analysis identifies PROBABLE network paths based on available data. '
            'Confidence scores are statistical estimates, not certainties. '
            'This tool analyzes network patterns, not user identities. '
            'This report should be treated as investigative intelligence.'
        )
        
        # Footer
        doc.add_page_break()
        footer = doc.add_paragraph('END OF REPORT')
        footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
        footer.runs[0].bold = True
        
        footer_text = doc.add_paragraph(f'Generated by KANDARI v1.0 on {datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC")}')
        footer_text.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Save document
        doc.save(str(filepath))
        
        logger.info(f"DOCX exported: {filepath}")
        return str(filepath)

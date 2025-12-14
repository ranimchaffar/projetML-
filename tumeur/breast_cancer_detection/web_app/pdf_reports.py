"""
Génération de rapports PDF personnalisés
Utilise reportlab pour créer des rapports PDF
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from datetime import datetime
from typing import Dict, List
import io
import os

class PDFReportGenerator:
    """Générateur de rapports PDF"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Configurer les styles personnalisés"""
        # Style titre
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#2196F3'),
            spaceAfter=30,
            alignment=TA_CENTER
        ))
        
        # Style sous-titre
        self.styles.add(ParagraphStyle(
            name='CustomSubtitle',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#666666'),
            spaceAfter=20
        ))
        
        # Style section
        self.styles.add(ParagraphStyle(
            name='Section',
            parent=self.styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#333333'),
            spaceAfter=15,
            spaceBefore=20
        ))
    
    def generate_patient_report(self, patient_data: Dict, risk_assessment: Dict,
                                recommendations: List[Dict], output_path: str = None) -> bytes:
        """
        Générer un rapport PDF complet pour un patient
        
        Args:
            patient_data: Données du patient
            risk_assessment: Évaluation des risques
            recommendations: Liste des recommandations
            output_path: Chemin de sortie (optionnel, sinon retourne bytes)
        
        Returns:
            Bytes du PDF ou None si output_path fourni
        """
        buffer = io.BytesIO() if not output_path else None
        doc = SimpleDocTemplate(
            output_path or buffer,
            pagesize=A4,
            rightMargin=2*cm,
            leftMargin=2*cm,
            topMargin=2*cm,
            bottomMargin=2*cm
        )
        
        story = []
        
        # En-tête
        story.append(Paragraph("Rapport de Prévention Personnalisé", self.styles['CustomTitle']))
        story.append(Paragraph(f"Généré le {datetime.now().strftime('%d/%m/%Y à %H:%M')}", 
                              self.styles['Normal']))
        story.append(Spacer(1, 1*cm))
        
        # Informations patient
        story.append(Paragraph("Informations Patient", self.styles['Section']))
        patient_info = [
            ['Nom:', patient_data.get('first_name', '') + ' ' + patient_data.get('last_name', '')],
            ['Date de naissance:', f"Âge: {patient_data.get('age', 'N/A')} ans"],
            ['Date du rapport:', datetime.now().strftime('%d/%m/%Y')]
        ]
        patient_table = Table(patient_info, colWidths=[4*cm, 10*cm])
        patient_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f5f5f5')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey)
        ]))
        story.append(patient_table)
        story.append(Spacer(1, 0.5*cm))
        
        # Score de risque
        story.append(Paragraph("Évaluation du Risque", self.styles['Section']))
        risk_score = risk_assessment.get('risk_score', 0)
        risk_level = risk_assessment.get('risk_level', 'N/A')
        
        # Couleur selon le niveau
        risk_color = colors.HexColor('#4CAF50')  # Vert par défaut
        if risk_level == 'Élevé':
            risk_color = colors.HexColor('#f44336')
        elif risk_level == 'Moyen':
            risk_color = colors.HexColor('#FF9800')
        
        risk_info = [
            ['Score de Risque:', f"{risk_score:.1f}/100"],
            ['Niveau de Risque:', risk_level],
            ['Pourcentile:', f"{risk_assessment.get('risk_percentage', 0):.1f}%"]
        ]
        risk_table = Table(risk_info, colWidths=[4*cm, 10*cm])
        risk_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f5f5f5')),
            ('TEXTCOLOR', (1, 1), (1, 1), risk_color),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('FONTSIZE', (1, 1), (1, 1), 12),
            ('FONTNAME', (1, 1), (1, 1), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey)
        ]))
        story.append(risk_table)
        story.append(Spacer(1, 0.5*cm))
        
        # Facteurs de risque principaux
        if risk_assessment.get('top_risks'):
            story.append(Paragraph("Principaux Facteurs de Risque", self.styles['Section']))
            top_risks_data = [['Facteur', 'Contribution (%)', 'Modifiable']]
            for risk in risk_assessment['top_risks'][:5]:
                top_risks_data.append([
                    risk['factor'],
                    f"{risk['contribution']:.2f}",
                    'Oui' if risk['modifiable'] else 'Non'
                ])
            
            risks_table = Table(top_risks_data, colWidths=[6*cm, 4*cm, 4*cm])
            risks_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2196F3')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 11),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey)
            ]))
            story.append(risks_table)
            story.append(Spacer(1, 0.5*cm))
        
        # Recommandations
        story.append(PageBreak())
        story.append(Paragraph("Recommandations Personnalisées", self.styles['Section']))
        
        for i, rec in enumerate(recommendations[:10], 1):  # Top 10
            priority_color = colors.HexColor('#f44336') if rec.get('priority') == 'high' else colors.HexColor('#FF9800')
            
            rec_text = f"""
            <b>{i}. {rec.get('title', 'Recommandation')}</b><br/>
            <i>Priorité: {rec.get('priority', 'medium').upper()}</i><br/>
            {rec.get('description', '')}<br/>
            <b>Action:</b> {rec.get('action', '')}<br/>
            <b>Impact:</b> {rec.get('impact', '')}
            """
            
            story.append(Paragraph(rec_text, self.styles['Normal']))
            story.append(Spacer(1, 0.3*cm))
        
        # Avertissement
        story.append(Spacer(1, 1*cm))
        warning_text = """
        <b>⚠️ Avertissement Important:</b><br/>
        Ce rapport est un outil d'aide à la décision et ne remplace pas une consultation médicale professionnelle. 
        Consultez toujours votre médecin pour interpréter ces résultats et établir un plan de suivi adapté.
        """
        story.append(Paragraph(warning_text, self.styles['Normal']))
        
        # Pied de page
        story.append(Spacer(1, 1*cm))
        footer_text = f"Rapport généré par OncoAssistant Pro - {datetime.now().strftime('%d/%m/%Y %H:%M')}"
        story.append(Paragraph(footer_text, self.styles['Normal']))
        
        # Générer le PDF
        doc.build(story)
        
        if buffer:
            buffer.seek(0)
            return buffer.getvalue()
        return None
    
    def generate_screening_report(self, screening_data: Dict, output_path: str = None) -> bytes:
        """Générer un rapport de dépistage"""
        buffer = io.BytesIO() if not output_path else None
        doc = SimpleDocTemplate(
            output_path or buffer,
            pagesize=A4
        )
        
        story = []
        story.append(Paragraph("Rapport de Dépistage", self.styles['CustomTitle']))
        # ... (implémentation similaire)
        
        doc.build(story)
        
        if buffer:
            return buffer.getvalue()
        return None

# Instance globale
pdf_generator = PDFReportGenerator()



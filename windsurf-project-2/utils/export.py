"""
Report Export Module

Generates PDF and CSV reports of search results.
"""

import os
import csv
import logging
from datetime import datetime
from typing import List, Dict, Optional
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image as RLImage, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from PIL import Image

logger = logging.getLogger(__name__)


class ReportExporter:
    """
    Exports search results and reports in various formats.
    """
    
    def __init__(self, output_dir: str = 'reports/'):
        """
        Initialize the exporter.
        
        Args:
            output_dir: Directory for output files
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        logger.info(f"ReportExporter initialized: output_dir={output_dir}")
    
    def export_to_csv(self, results: List[Dict], filename: Optional[str] = None) -> str:
        """
        Export results to CSV file.
        
        Args:
            results: List of result dictionaries
            filename: Output filename (auto-generated if None)
            
        Returns:
            Path to the generated CSV file
        """
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'search_results_{timestamp}.csv'
        
        filepath = os.path.join(self.output_dir, filename)
        
        try:
            with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
                if not results:
                    csvfile.write('No results found\n')
                    logger.info(f"Empty CSV exported: {filepath}")
                    return filepath
                
                # Get all keys from first result
                fieldnames = list(results[0].keys())
                
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                
                for result in results:
                    writer.writerow(result)
            
            logger.info(f"CSV exported successfully: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Failed to export CSV: {e}")
            raise
    
    def export_to_pdf(self, results: List[Dict], query_info: Optional[Dict] = None,
                     filename: Optional[str] = None, include_thumbnails: bool = True) -> str:
        """
        Export results to PDF report.
        
        Args:
            results: List of result dictionaries
            query_info: Information about the query
            filename: Output filename (auto-generated if None)
            include_thumbnails: Whether to include image thumbnails
            
        Returns:
            Path to the generated PDF file
        """
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'search_report_{timestamp}.pdf'
        
        filepath = os.path.join(self.output_dir, filename)
        
        try:
            # Create PDF document
            doc = SimpleDocTemplate(filepath, pagesize=letter)
            story = []
            styles = getSampleStyleSheet()
            
            # Custom styles
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                textColor=colors.HexColor('#1a1a1a'),
                spaceAfter=30,
                alignment=TA_CENTER
            )
            
            heading_style = ParagraphStyle(
                'CustomHeading',
                parent=styles['Heading2'],
                fontSize=14,
                textColor=colors.HexColor('#333333'),
                spaceAfter=12
            )
            
            # Title
            title = Paragraph("Image Fingerprinting Search Report", title_style)
            story.append(title)
            story.append(Spacer(1, 0.2*inch))
            
            # Report metadata
            metadata_data = [
                ['Report Generated:', datetime.now().strftime('%Y-%m-%d %H:%M:%S')],
                ['Total Results:', str(len(results))],
            ]
            
            if query_info:
                if 'query_image' in query_info:
                    metadata_data.append(['Query Image:', query_info['query_image']])
                if 'threshold' in query_info:
                    metadata_data.append(['Threshold:', str(query_info['threshold'])])
                if 'match_count' in query_info:
                    metadata_data.append(['Matches Found:', str(query_info['match_count'])])
            
            metadata_table = Table(metadata_data, colWidths=[2*inch, 4*inch])
            metadata_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f0f0f0')),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey)
            ]))
            
            story.append(metadata_table)
            story.append(Spacer(1, 0.3*inch))
            
            # Results section
            if results:
                heading = Paragraph("Search Results", heading_style)
                story.append(heading)
                story.append(Spacer(1, 0.1*inch))
                
                for idx, result in enumerate(results, 1):
                    # Result header
                    result_title = Paragraph(f"<b>Result #{idx}</b>", styles['Heading3'])
                    story.append(result_title)
                    
                    # Result details
                    result_data = []
                    
                    if 'filename' in result:
                        result_data.append(['Filename:', result['filename']])
                    if 'filepath' in result:
                        result_data.append(['Path:', result['filepath']])
                    if 'similarity_score' in result:
                        result_data.append(['Similarity Score:', f"{result['similarity_score']:.2f}"])
                    if 'similarity_percentage' in result:
                        result_data.append(['Similarity:', f"{result['similarity_percentage']}%"])
                    if 'match_quality' in result:
                        result_data.append(['Match Quality:', result['match_quality']])
                    if 'file_size' in result:
                        size_mb = result['file_size'] / (1024 * 1024)
                        result_data.append(['File Size:', f"{size_mb:.2f} MB"])
                    if 'width' in result and 'height' in result:
                        result_data.append(['Dimensions:', f"{result['width']} x {result['height']}"])
                    if 'created_at' in result:
                        result_data.append(['Added:', result['created_at']])
                    
                    result_table = Table(result_data, colWidths=[1.5*inch, 4.5*inch])
                    result_table.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f9f9f9')),
                        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                        ('FONTSIZE', (0, 0), (-1, -1), 9),
                        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
                    ]))
                    
                    story.append(result_table)
                    
                    # Add thumbnail if requested and available
                    if include_thumbnails and 'filepath' in result:
                        try:
                            if os.path.exists(result['filepath']):
                                img = Image.open(result['filepath'])
                                img.thumbnail((200, 200))
                                
                                # Save temporary thumbnail
                                temp_thumb = os.path.join(self.output_dir, f'temp_thumb_{idx}.jpg')
                                img.save(temp_thumb, 'JPEG')
                                
                                # Add to PDF
                                rl_img = RLImage(temp_thumb, width=2*inch, height=2*inch)
                                story.append(Spacer(1, 0.1*inch))
                                story.append(rl_img)
                                
                                # Clean up temp file
                                if os.path.exists(temp_thumb):
                                    os.remove(temp_thumb)
                        except Exception as e:
                            logger.warning(f"Failed to add thumbnail for result {idx}: {e}")
                    
                    story.append(Spacer(1, 0.2*inch))
                    
                    # Page break after every 3 results
                    if idx % 3 == 0 and idx < len(results):
                        story.append(PageBreak())
            
            else:
                no_results = Paragraph("No results found.", styles['Normal'])
                story.append(no_results)
            
            # Footer
            story.append(Spacer(1, 0.5*inch))
            footer = Paragraph(
                "<i>Generated by Image Fingerprinting for Cybercrime Investigation</i>",
                ParagraphStyle('Footer', parent=styles['Normal'], fontSize=8,
                             textColor=colors.grey, alignment=TA_CENTER)
            )
            story.append(footer)
            
            # Build PDF
            doc.build(story)
            
            logger.info(f"PDF exported successfully: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Failed to export PDF: {e}")
            raise
    
    def export_audit_log(self, logs: List[Dict], filename: Optional[str] = None) -> str:
        """
        Export audit logs to CSV.
        
        Args:
            logs: List of audit log dictionaries
            filename: Output filename (auto-generated if None)
            
        Returns:
            Path to the generated CSV file
        """
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'audit_log_{timestamp}.csv'
        
        return self.export_to_csv(logs, filename)

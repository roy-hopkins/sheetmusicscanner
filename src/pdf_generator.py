"""
PDF generation module for sheet music scanner.
Combines multiple scanned pages into a single PDF document.
"""
import os
from typing import List
from PIL import Image
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from datetime import datetime


class PDFGenerator:
    """Generates PDF documents from scanned sheet music pages."""
    
    def __init__(self, output_dir: str = "scanned_sheets"):
        """
        Initialize PDF generator.
        
        Args:
            output_dir: Directory to save generated PDFs
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def create_pdf(self, 
                   image_paths: List[str],
                   output_filename: Optional[str] = None,
                   output_path: Optional[str] = None,
                   quality: int = 95) -> str:
        """
        Create a PDF from a list of image files.
        
        Args:
            image_paths: List of paths to image files
            output_filename: Name for the output PDF (auto-generated if None, ignored if output_path is provided)
            output_path: Full path for the output PDF (takes precedence over output_filename)
            quality: JPEG quality for image compression (0-100)
            
        Returns:
            Path to the generated PDF file
        """
        if not image_paths:
            raise ValueError("No images provided for PDF generation")
        
        # Use output_path if provided, otherwise construct from filename
        if output_path is not None:
            # Ensure .pdf extension
            if not output_path.lower().endswith('.pdf'):
                output_path += '.pdf'
        else:
            # Generate output filename if not provided
            if output_filename is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                output_filename = f"sheet_music_{timestamp}.pdf"
            
            # Ensure .pdf extension
            if not output_filename.lower().endswith('.pdf'):
                output_filename += '.pdf'
            
            output_path = os.path.join(self.output_dir, output_filename)
        
        # Use PIL to convert images to PDF
        images = []
        for image_path in image_paths:
            img = Image.open(image_path)
            
            # Convert to RGB if necessary
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            images.append(img)
        
        if images:
            # Save first image and append the rest
            images[0].save(
                output_path,
                save_all=True,
                append_images=images[1:],
                quality=quality,
                optimize=True
            )
        
        return output_path
    
    def create_pdf_reportlab(self,
                            image_paths: List[str],
                            output_filename: Optional[str] = None,
                            page_size: tuple = A4) -> str:
        """
        Create a PDF using ReportLab (alternative method with more control).
        
        Args:
            image_paths: List of paths to image files
            output_filename: Name for the output PDF (auto-generated if None)
            page_size: Page size tuple (default: A4)
            
        Returns:
            Path to the generated PDF file
        """
        if not image_paths:
            raise ValueError("No images provided for PDF generation")
        
        # Generate output filename if not provided
        if output_filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"sheet_music_{timestamp}.pdf"
        
        # Ensure .pdf extension
        if not output_filename.lower().endswith('.pdf'):
            output_filename += '.pdf'
        
        output_path = os.path.join(self.output_dir, output_filename)
        
        # Create PDF canvas
        c = canvas.Canvas(output_path, pagesize=page_size)
        page_width, page_height = page_size
        
        for image_path in image_paths:
            # Open image to get dimensions
            img = Image.open(image_path)
            img_width, img_height = img.size
            
            # Calculate scaling to fit page while maintaining aspect ratio
            width_scale = page_width / img_width
            height_scale = page_height / img_height
            scale = min(width_scale, height_scale)
            
            # Calculate centered position
            scaled_width = img_width * scale
            scaled_height = img_height * scale
            x = (page_width - scaled_width) / 2
            y = (page_height - scaled_height) / 2
            
            # Draw image on canvas
            c.drawImage(image_path, x, y, width=scaled_width, height=scaled_height,
                       preserveAspectRatio=True)
            
            # Add new page for next image (except for the last one)
            if image_path != image_paths[-1]:
                c.showPage()
        
        # Save PDF
        c.save()
        
        return output_path
    
    def merge_pdfs(self, pdf_paths: List[str], output_filename: str) -> str:
        """
        Merge multiple PDF files into one.
        
        Args:
            pdf_paths: List of paths to PDF files to merge
            output_filename: Name for the merged PDF
            
        Returns:
            Path to the merged PDF file
        """
        # Note: This requires PyPDF2 or similar library
        # For now, this is a placeholder for future implementation
        raise NotImplementedError("PDF merging requires additional dependencies (PyPDF2)")
    
    def add_metadata(self, pdf_path: str, title: str = None, author: str = None):
        """
        Add metadata to a PDF file.
        
        Args:
            pdf_path: Path to the PDF file
            title: Title metadata
            author: Author metadata
        """
        # Note: This requires PyPDF2 or similar library
        # For now, this is a placeholder for future implementation
        raise NotImplementedError("PDF metadata editing requires additional dependencies (PyPDF2)")


# Import statement fix
from typing import Optional

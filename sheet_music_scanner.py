"""
Main application for sheet music scanner.
Provides a graphical user interface for scanning sheet music.
"""
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
import cv2
import json
import os
from PIL import Image, ImageTk
import numpy as np

from webcam_capture import WebcamCapture
from image_processor import ImageProcessor
from page_manager import PageManager
from pdf_generator import PDFGenerator
from text_extractor import TextExtractor, TESSERACT_AVAILABLE


class SheetMusicScannerApp:
    """Main application class for the sheet music scanner."""
    
    def __init__(self, root):
        """Initialize the application."""
        self.root = root
        self.root.title("Sheet Music Scanner")
        self.root.geometry("1400x900")
        
        # Load configuration
        self.config = self.load_config()
        
        # Initialize components
        self.camera = WebcamCapture(
            camera_index=self.config.get("camera_index", 0),
            width=self.config["camera_resolution"]["width"],
            height=self.config["camera_resolution"]["height"]
        )
        
        edge_config = self.config.get("edge_detection", {})
        self.processor = ImageProcessor(
            canny_threshold1=edge_config.get("canny_threshold1", 50),
            canny_threshold2=edge_config.get("canny_threshold2", 150),
            min_contour_area=edge_config.get("min_contour_area", 50000),
            epsilon_factor=edge_config.get("epsilon_factor", 0.02)
        )
        
        output_config = self.config.get("output", {})
        self.page_manager = PageManager(
            output_dir=output_config.get("default_output_dir", "scanned_sheets")
        )
        
        self.pdf_generator = PDFGenerator(
            output_dir=output_config.get("default_output_dir", "scanned_sheets")
        )
        
        # Initialize text extractor if available
        self.text_extractor = None
        if TESSERACT_AVAILABLE:
            try:
                ocr_config = self.config.get("ocr", {})
                tesseract_path = ocr_config.get("tesseract_path", "")
                if tesseract_path:
                    self.text_extractor = TextExtractor(tesseract_path=tesseract_path)
                else:
                    self.text_extractor = TextExtractor()
                
                if not self.text_extractor.is_tesseract_installed():
                    self.text_extractor = None
            except Exception:
                self.text_extractor = None
        
        # State variables
        self.is_scanning = False
        self.current_frame = None
        self.preview_mode = True
        
        # Create UI
        self.create_ui()
        
        # Bind keyboard shortcuts
        self.root.bind('<space>', lambda e: self.capture_page())
        self.root.bind('<Escape>', lambda e: self.toggle_scanning())
        self.root.bind('<Control-s>', lambda e: self.save_pdf())
        self.root.bind('<Delete>', lambda e: self.delete_selected_page())
        
        # Protocol handler for window close
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def load_config(self):
        """Load configuration from config.json."""
        config_path = "config.json"
        if os.path.exists(config_path):
            with open(config_path, 'r') as f:
                return json.load(f)
        return self.get_default_config()
    
    def get_default_config(self):
        """Return default configuration."""
        return {
            "camera_index": 0,
            "camera_resolution": {"width": 1920, "height": 1080},
            "edge_detection": {
                "canny_threshold1": 50,
                "canny_threshold2": 150,
                "min_contour_area": 50000,
                "epsilon_factor": 0.02
            },
            "image_processing": {
                "target_width": 2480,
                "target_height": 3508,
                "apply_adaptive_threshold": False,
                "enhance_contrast": True
            },
            "output": {
                "default_output_dir": "scanned_sheets",
                "image_format": "jpg",
                "pdf_quality": 95
            }
        }
    
    def create_ui(self):
        """Create the user interface."""
        # Main container
        main_container = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        main_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Left panel - Camera preview
        left_panel = ttk.Frame(main_container)
        main_container.add(left_panel, weight=3)
        
        # Camera preview label
        self.preview_label = ttk.Label(left_panel, text="Camera Preview", background="black")
        self.preview_label.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Control buttons
        control_frame = ttk.Frame(left_panel)
        control_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.scan_button = ttk.Button(control_frame, text="Start Scanning", 
                                      command=self.toggle_scanning)
        self.scan_button.pack(side=tk.LEFT, padx=2)
        
        ttk.Button(control_frame, text="Capture Page (Space)", 
                  command=self.capture_page).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(control_frame, text="Save PDF (Ctrl+S)", 
                  command=self.save_pdf).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(control_frame, text="Clear All", 
                  command=self.clear_all_pages).pack(side=tk.LEFT, padx=2)
        
        # Status label
        self.status_label = ttk.Label(left_panel, text="Ready", relief=tk.SUNKEN)
        self.status_label.pack(fill=tk.X, padx=5, pady=2)
        
        # Right panel - Page list
        right_panel = ttk.Frame(main_container)
        main_container.add(right_panel, weight=1)
        
        # Page list header
        ttk.Label(right_panel, text="Captured Pages", 
                 font=("Arial", 12, "bold")).pack(pady=5)
        
        # Page count label
        self.page_count_label = ttk.Label(right_panel, text="Pages: 0")
        self.page_count_label.pack(pady=2)
        
        # Page listbox with scrollbar
        list_frame = ttk.Frame(right_panel)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.page_listbox = tk.Listbox(list_frame, yscrollcommand=scrollbar.set)
        self.page_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.page_listbox.yview)
        
        # Page management buttons
        page_btn_frame = ttk.Frame(right_panel)
        page_btn_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(page_btn_frame, text="Delete (Del)", 
                  command=self.delete_selected_page).pack(fill=tk.X, pady=2)
        
        ttk.Button(page_btn_frame, text="Move Up", 
                  command=self.move_page_up).pack(fill=tk.X, pady=2)
        
        ttk.Button(page_btn_frame, text="Move Down", 
                  command=self.move_page_down).pack(fill=tk.X, pady=2)
        
        ttk.Button(page_btn_frame, text="Preview Page", 
                  command=self.preview_selected_page).pack(fill=tk.X, pady=2)
        
        # Separator
        ttk.Separator(page_btn_frame, orient='horizontal').pack(fill=tk.X, pady=5)
        
        # OCR button
        if self.text_extractor:
            ttk.Button(page_btn_frame, text="Extract Text from First Page", 
                      command=self.extract_text_from_first_page).pack(fill=tk.X, pady=2)
        else:
            ocr_label = ttk.Label(page_btn_frame, text="OCR not available\n(Install Tesseract)", 
                                 foreground="gray", font=("Arial", 8))
            ocr_label.pack(fill=tk.X, pady=2)
    
    def toggle_scanning(self):
        """Start or stop scanning mode."""
        if not self.is_scanning:
            # Start scanning
            if not self.camera.start():
                messagebox.showerror("Error", "Could not start camera")
                return
            
            self.is_scanning = True
            self.scan_button.config(text="Stop Scanning (Esc)")
            self.status_label.config(text="Scanning... Press Space to capture")
            
            # Start preview using after() method instead of thread
            self.update_preview()
        else:
            # Stop scanning
            self.is_scanning = False
            self.camera.release()
            self.scan_button.config(text="Start Scanning")
            self.status_label.config(text="Scanning stopped")
    
    def update_preview(self):
        """Update camera preview in real-time."""
        if not self.is_scanning:
            return
        
        ret, frame = self.camera.read_frame()
        
        if ret and frame is not None:
            self.current_frame = frame.copy()
            
            # Add edge detection overlay
            display_frame = self.processor.draw_preview_overlay(frame)
            
            # Resize for display
            display_height = 720
            aspect = frame.shape[1] / frame.shape[0]
            display_width = int(display_height * aspect)
            display_frame = cv2.resize(display_frame, (display_width, display_height))
            
            # Convert to PhotoImage
            display_frame = cv2.cvtColor(display_frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(display_frame)
            imgtk = ImageTk.PhotoImage(image=img)
            
            # Update label - keep reference to prevent garbage collection
            self.preview_label.imgtk = imgtk
            self.preview_label.configure(image=imgtk)
        
        # Schedule next update (30 FPS = ~33ms delay)
        if self.is_scanning:
            self.root.after(33, self.update_preview)
    
    def capture_page(self):
        """Capture and process the current frame."""
        if not self.is_scanning or self.current_frame is None:
            messagebox.showwarning("Warning", "Please start scanning first")
            return
        
        self.status_label.config(text="Processing page...")
        
        # Process the image
        img_config = self.config.get("image_processing", {})
        success, processed, visualization = self.processor.process_image(
            self.current_frame,
            target_width=img_config.get("target_width", 2480),
            target_height=img_config.get("target_height", 3508),
            apply_adaptive_threshold=img_config.get("apply_adaptive_threshold", False),
            enhance_contrast=img_config.get("enhance_contrast", True)
        )
        
        if success and processed is not None:
            # Add to page manager
            output_config = self.config.get("output", {})
            self.page_manager.add_page(processed, 
                                      image_format=output_config.get("image_format", "jpg"))
            
            # Update UI
            self.update_page_list()
            self.status_label.config(text=f"Page captured! Total: {self.page_manager.get_page_count()}")
        else:
            messagebox.showerror("Error", "Could not detect page edges. Please adjust positioning.")
            self.status_label.config(text="Failed to capture page")
    
    def update_page_list(self):
        """Update the page list display."""
        self.page_listbox.delete(0, tk.END)
        for i in range(self.page_manager.get_page_count()):
            self.page_listbox.insert(tk.END, f"Page {i + 1}")
        self.page_count_label.config(text=f"Pages: {self.page_manager.get_page_count()}")
    
    def delete_selected_page(self):
        """Delete the selected page."""
        selection = self.page_listbox.curselection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a page to delete")
            return
        
        index = selection[0]
        if messagebox.askyesno("Confirm", f"Delete Page {index + 1}?"):
            self.page_manager.remove_page(index)
            self.update_page_list()
            self.status_label.config(text=f"Page {index + 1} deleted")
    
    def move_page_up(self):
        """Move selected page up in the list."""
        selection = self.page_listbox.curselection()
        if not selection:
            return
        
        index = selection[0]
        if index > 0:
            self.page_manager.move_page(index, index - 1)
            self.update_page_list()
            self.page_listbox.selection_set(index - 1)
    
    def move_page_down(self):
        """Move selected page down in the list."""
        selection = self.page_listbox.curselection()
        if not selection:
            return
        
        index = selection[0]
        if index < self.page_manager.get_page_count() - 1:
            self.page_manager.move_page(index, index + 1)
            self.update_page_list()
            self.page_listbox.selection_set(index + 1)
    
    def preview_selected_page(self):
        """Preview the selected page in a new window."""
        selection = self.page_listbox.curselection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a page to preview")
            return
        
        index = selection[0]
        image = self.page_manager.get_page(index)
        
        if image is not None:
            # Create preview window
            preview_window = tk.Toplevel(self.root)
            preview_window.title(f"Page {index + 1} Preview")
            
            # Resize for display
            max_height = 800
            aspect = image.shape[1] / image.shape[0]
            display_height = min(max_height, image.shape[0])
            display_width = int(display_height * aspect)
            display_image = cv2.resize(image, (display_width, display_height))
            
            # Convert and display
            display_image = cv2.cvtColor(display_image, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(display_image)
            imgtk = ImageTk.PhotoImage(image=img)
            
            label = ttk.Label(preview_window, image=imgtk)
            label.image = imgtk
            label.pack()
    
    def clear_all_pages(self):
        """Clear all captured pages."""
        if self.page_manager.get_page_count() == 0:
            return
        
        if messagebox.askyesno("Confirm", "Clear all pages?"):
            self.page_manager.clear_all()
            self.update_page_list()
            self.status_label.config(text="All pages cleared")
    
    def save_pdf(self):
        """Save all pages as a PDF."""
        if self.page_manager.get_page_count() == 0:
            messagebox.showwarning("Warning", "No pages to save")
            return
        
        # Ask for filename
        filename = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
            title="Save PDF as"
        )
        
        if not filename:
            return
        
        try:
            self.status_label.config(text="Generating PDF...")
            self.root.update()
            
            # Get page paths
            page_paths = self.page_manager.get_page_paths()
            
            # Generate PDF
            output_config = self.config.get("output", {})
            pdf_path = self.pdf_generator.create_pdf(
                page_paths,
                output_path=filename,  # Pass the full path selected by user
                quality=output_config.get("pdf_quality", 95)
            )
            
            self.status_label.config(text=f"PDF saved: {pdf_path}")
            messagebox.showinfo("Success", f"PDF saved successfully!\n{pdf_path}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to create PDF: {str(e)}")
            self.status_label.config(text="PDF generation failed")
    
    def extract_text_from_first_page(self):
        """Extract and display text from the first captured page using OCR."""
        if self.page_manager.get_page_count() == 0:
            messagebox.showwarning("Warning", "No pages captured yet")
            return
        
        if not self.text_extractor:
            messagebox.showerror("Error", "OCR is not available. Please install Tesseract OCR.")
            return
        
        # Get the first page
        first_page = self.page_manager.get_page(0)
        if first_page is None:
            messagebox.showerror("Error", "Could not load first page")
            return
        
        # Validate that the image is not empty
        if first_page.size == 0:
            messagebox.showerror("Error", "First page image is empty")
            return
        
        print(f"DEBUG: First page shape: {first_page.shape}")  # Debug output
        
        # Ask user for preprocessing mode
        mode_window = tk.Toplevel(self.root)
        mode_window.title("OCR Settings")
        mode_window.geometry("450x350")
        mode_window.transient(self.root)
        mode_window.grab_set()
        
        ttk.Label(mode_window, text="OCR Extraction Settings", 
                 font=("Arial", 11, "bold")).pack(pady=10)
        
        # Extraction region
        ttk.Label(mode_window, text="Extraction Region:", 
                 font=("Arial", 9, "bold")).pack(anchor=tk.W, padx=20, pady=(5, 2))
        
        extract_metadata = tk.BooleanVar(value=True)
        ttk.Checkbutton(mode_window, text="Extract metadata only (above first staff) - Recommended", 
                       variable=extract_metadata).pack(anchor=tk.W, padx=40)
        
        ttk.Label(mode_window, text="Unchecking will attempt OCR on entire page (slower, more errors)",
                 font=("Arial", 8), foreground="gray").pack(anchor=tk.W, padx=60)
        
        # Preprocessing mode
        ttk.Label(mode_window, text="\nPreprocessing Mode:", 
                 font=("Arial", 9, "bold")).pack(anchor=tk.W, padx=20, pady=(10, 2))
        
        ttk.Label(mode_window, text="Light: Minimal processing (recommended for clean scans)\n"
                               "Medium: Moderate enhancement (most sheet music)\n"
                               "Heavy: Aggressive processing (poor quality scans)\n"
                               "None: No preprocessing",
                 justify=tk.LEFT, font=("Arial", 8)).pack(padx=40, pady=5)
        
        selected_mode = tk.StringVar(value="light")
        
        ttk.Radiobutton(mode_window, text="Light (Recommended)", 
                       variable=selected_mode, value="light").pack(anchor=tk.W, padx=40)
        ttk.Radiobutton(mode_window, text="Medium", 
                       variable=selected_mode, value="medium").pack(anchor=tk.W, padx=40)
        ttk.Radiobutton(mode_window, text="Heavy", 
                       variable=selected_mode, value="heavy").pack(anchor=tk.W, padx=40)
        ttk.Radiobutton(mode_window, text="None", 
                       variable=selected_mode, value="none").pack(anchor=tk.W, padx=40)
        
        result = {"mode": None, "metadata_only": True}
        
        def on_ok():
            result["mode"] = selected_mode.get()
            result["metadata_only"] = extract_metadata.get()
            mode_window.destroy()
        
        def on_cancel():
            mode_window.destroy()
        
        btn_frame = ttk.Frame(mode_window)
        btn_frame.pack(pady=10)
        ttk.Button(btn_frame, text="OK", command=on_ok).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Cancel", command=on_cancel).pack(side=tk.LEFT, padx=5)
        
        mode_window.wait_window()
        
        if result["mode"] is None:
            return
        
        # Create a progress window
        progress_window = tk.Toplevel(self.root)
        progress_window.title("Extracting Text...")
        progress_window.geometry("300x100")
        ttk.Label(progress_window, text="Processing image with OCR...\nThis may take a moment.", 
                 justify=tk.CENTER).pack(expand=True)
        progress_window.update()
        
        try:
            # Extract text with selected preprocessing
            extracted_text = self.text_extractor.extract_text(
                first_page, 
                preprocess=result["mode"],
                metadata_only=result["metadata_only"]
            )
            
            # Close progress window
            progress_window.destroy()
            
            # Create text display window
            text_window = tk.Toplevel(self.root)
            text_window.title("Extracted Text from First Page")
            text_window.geometry("600x500")
            
            # Create text widget with scrollbar
            text_frame = ttk.Frame(text_window)
            text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            
            scrollbar = ttk.Scrollbar(text_frame)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            
            text_widget = tk.Text(text_frame, wrap=tk.WORD, yscrollcommand=scrollbar.set,
                                 font=("Courier New", 10))
            text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scrollbar.config(command=text_widget.yview)
            
            # Insert extracted text
            if extracted_text:
                text_widget.insert(1.0, extracted_text)
                region_text = "Metadata Region Only" if result["metadata_only"] else "Full Page"
                text_widget.insert(1.0, f"--- Region: {region_text} | Preprocessing: {result['mode'].upper()} ---\n\n")
            else:
                text_widget.insert(1.0, "No text was detected in the image.\n\n"
                                      "Tips:\n"
                                      "- Try a different preprocessing mode\n"
                                      "- Ensure the image has clear, readable text\n"
                                      "- Check that the scan quality is good\n"
                                      "- OCR works best with printed text, not musical notation")
            
            text_widget.config(state=tk.DISABLED)  # Make read-only
            
            # Add buttons
            button_frame = ttk.Frame(text_window)
            button_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
            
            def show_preprocessed_image():
                """Show what the preprocessed image looks like."""
                # Get the metadata region if that's what was used
                if result["metadata_only"]:
                    processing_image, crop_y = self.text_extractor.extract_metadata_region(first_page)
                else:
                    processing_image = first_page
                    crop_y = None
                
                preprocessed = self.text_extractor.preprocess_for_ocr(processing_image, mode=result["mode"])
                
                # Create a visualization showing where the crop line is on the original
                if result["metadata_only"] and crop_y:
                    # Show both the full image with crop line and the extracted region
                    vis_full = first_page.copy()
                    cv2.line(vis_full, (0, crop_y), (vis_full.shape[1], crop_y), (0, 255, 0), 3)
                    cv2.putText(vis_full, "OCR Extraction Region (above green line)", 
                               (10, crop_y - 10), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                    
                    # Create preview window with two images
                    preview_window = tk.Toplevel(text_window)
                    preview_window.title(f"OCR Region Preview")
                    
                    # Top: Show full image with crop line
                    frame1 = ttk.Frame(preview_window)
                    frame1.pack(padx=10, pady=10)
                    ttk.Label(frame1, text="Full Page (green line shows extraction boundary)", 
                             font=("Arial", 10, "bold")).pack()
                    
                    # Resize full image for display
                    max_height = 400
                    h, w = vis_full.shape[:2]
                    aspect = w / h
                    display_height = min(max_height, h)
                    display_width = int(display_height * aspect)
                    display_full = cv2.resize(vis_full, (display_width, display_height))
                    display_full = cv2.cvtColor(display_full, cv2.COLOR_BGR2RGB)
                    
                    img_full = Image.fromarray(display_full)
                    imgtk_full = ImageTk.PhotoImage(image=img_full)
                    label_full = ttk.Label(frame1, image=imgtk_full)
                    label_full.image = imgtk_full
                    label_full.pack()
                    
                    # Bottom: Show preprocessed extraction region
                    frame2 = ttk.Frame(preview_window)
                    frame2.pack(padx=10, pady=10)
                    ttk.Label(frame2, text=f"Preprocessed Extraction Region ({result['mode']} mode)", 
                             font=("Arial", 10, "bold")).pack()
                else:
                    # Create preview window
                    preview_window = tk.Toplevel(text_window)
                    preview_window.title(f"Preprocessed Image ({result['mode']} mode)")
                    frame2 = preview_window
                
                # Show preprocessed image
                max_height = 400
                if len(preprocessed.shape) == 2:
                    h, w = preprocessed.shape
                else:
                    h, w = preprocessed.shape[:2]
                aspect = w / h
                display_height = min(max_height, h)
                display_width = int(display_height * aspect)
                display_image = cv2.resize(preprocessed, (display_width, display_height))
                
                # Convert to RGB for display
                if len(display_image.shape) == 2:
                    display_image = cv2.cvtColor(display_image, cv2.COLOR_GRAY2RGB)
                else:
                    display_image = cv2.cvtColor(display_image, cv2.COLOR_BGR2RGB)
                
                img = Image.fromarray(display_image)
                imgtk = ImageTk.PhotoImage(image=img)
                
                label = ttk.Label(frame2, image=imgtk)
                label.image = imgtk
                label.pack()
            
            def copy_to_clipboard():
                self.root.clipboard_clear()
                self.root.clipboard_append(extracted_text)
                messagebox.showinfo("Copied", "Text copied to clipboard!")
            
            ttk.Button(button_frame, text="View Preprocessed Image", 
                      command=show_preprocessed_image).pack(side=tk.LEFT, padx=5)
            
            ttk.Button(button_frame, text="Copy to Clipboard", 
                      command=copy_to_clipboard).pack(side=tk.LEFT, padx=5)
            
            def save_to_file():
                filename = filedialog.asksaveasfilename(
                    defaultextension=".txt",
                    filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
                    title="Save extracted text"
                )
                if filename:
                    with open(filename, 'w', encoding='utf-8') as f:
                        f.write(extracted_text)
                    messagebox.showinfo("Saved", f"Text saved to {filename}")
            
            ttk.Button(button_frame, text="Save to File", 
                      command=save_to_file).pack(side=tk.LEFT, padx=5)
            
            ttk.Button(button_frame, text="Close", 
                      command=text_window.destroy).pack(side=tk.RIGHT, padx=5)
            
        except Exception as e:
            progress_window.destroy()
            messagebox.showerror("Error", f"Failed to extract text: {str(e)}")
    
    def on_closing(self):
        """Handle application closing."""
        if self.is_scanning:
            self.camera.release()
        
        # Clean up temporary files
        if messagebox.askyesno("Cleanup", "Delete temporary image files?"):
            self.page_manager.cleanup_temp()
        
        self.root.destroy()


def main():
    """Main entry point for the application."""
    root = tk.Tk()
    app = SheetMusicScannerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

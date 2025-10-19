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

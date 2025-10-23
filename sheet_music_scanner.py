"""
Main application for sheet music scanner.
Provides a graphical user interface for scanning sheet music.
"""
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
import cv2
import json
import os
import gc
from PIL import Image, ImageTk
import numpy as np

# Try to import tkinterdnd2 for drag and drop support
try:
    from tkinterdnd2 import DND_FILES, TkinterDnD
    TKINTERDND_AVAILABLE = True
except ImportError:
    TKINTERDND_AVAILABLE = False
    TkinterDnD = None

from src.webcam_capture import WebcamCapture
from src.image_processor import ImageProcessor
from src.page_manager import PageManager
from src.pdf_generator import PDFGenerator
from src.text_extractor import TextExtractor, TESSERACT_AVAILABLE
from src.llm_metadata_extractor import LLMMetadataExtractor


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
        try:
            ocr_config = self.config.get("ocr", {})
            ocr_engine = ocr_config.get("ocr_engine", "tesseract").lower()
            tesseract_path = ocr_config.get("tesseract_path", "")
            
            self.text_extractor = TextExtractor(
                tesseract_path=tesseract_path if tesseract_path else None,
                ocr_engine=ocr_engine
            )
        except Exception as e:
            print(f"OCR initialization warning: {e}")
            self.text_extractor = None
        
        # Initialize LLM metadata extractor
        self.llm_extractor = LLMMetadataExtractor()
        
        # Track current metadata from LLM extraction
        self.current_metadata = {
            "title": "",
            "composer": "",
            "arranger": "",
            "instrument": "",
            "style": ""
        }
        
        # Track metadata for catalog
        self.catalog_metadata = []
        
        # State variables
        self.is_scanning = False
        self.current_frame = None
        self.preview_mode = True
        self.dropped_file_mode = False  # Track if using dropped file instead of camera
        self.dropped_file_frame = None  # Store frame from dropped file
        self._preview_after_id = None  # Track scheduled update_preview calls
        
        # Edge detection state - only update when frame changes significantly
        self.detected_corners = None
        self.last_detection_frame = None
        self.edge_detection_threshold = 50.0  # Mean pixel difference threshold (lower = more sensitive)
        self.dragging_corner = None  # Index of corner being dragged
        self.corner_radius = 15  # Radius for corner hit detection
        self._last_movement_time = 0  # Track when last significant movement occurred
        self._movement_settle_delay = 2.0  # Wait 2 seconds after movement stops before detecting edges
        
        # Memory management - periodic garbage collection
        self._frame_count = 0
        self._gc_interval = 150  # Run garbage collection every 150 frames (~5 seconds at 30 FPS) - more aggressive
        
        # Window resize handling - pause preview updates during resize
        self._resize_pause_until = 0  # Timestamp when resize pause ends
        self._last_window_size = (0, 0)
        
        # Create UI
        self.create_ui()
        
        # Bind keyboard shortcuts
        self.root.bind('<Control-p>', lambda e: self.capture_page())
        self.root.bind('<Control-t>', lambda e: self.toggle_scanning())
        self.root.bind('<Control-s>', lambda e: self.save_and_clear_pdf())
        self.root.bind('<Control-d>', lambda e: self.delete_selected_page())
        
        # Bind window resize event to pause preview updates
        self.root.bind('<Configure>', self._on_window_resize)
        
        # Protocol handler for window close
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Auto-start scanning after UI is fully settled (500ms delay to prevent flickering)
        self.root.after(500, self.start_scanning)
    
    def load_config(self):
        """Load configuration from config.json."""
        config_path = "config.json"
        if os.path.exists(config_path):
            with open(config_path, 'r') as f:
                return json.load(f)
        return self.get_default_config()
    
    def save_config(self):
        """Save current configuration to config.json."""
        config_path = "config.json"
        try:
            with open(config_path, 'w') as f:
                json.dump(self.config, f, indent=4)
        except Exception as e:
            messagebox.showerror("Error", f"Could not save configuration: {str(e)}")
    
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
                "pdf_quality": 95,
                "base_folder": os.path.join(os.path.expanduser("~"), "Documents", "SheetMusic"),
                "catalog_dir": os.path.join(os.path.expanduser("~"), "Documents", "SheetMusic")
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
        
        # Top section - Camera preview
        camera_frame = ttk.LabelFrame(left_panel, text="📷 Live Camera Feed", padding=5)
        camera_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=(5, 2))
        
        self.preview_label = ttk.Label(camera_frame, text="Camera Preview", background="black")
        self.preview_label.pack(fill=tk.BOTH, expand=True)
        
        # Enable drag and drop
        self._setup_drag_and_drop()
        
        # Bind mouse events for corner dragging
        self.preview_label.bind("<Button-1>", self.on_preview_click)
        self.preview_label.bind("<B1-Motion>", self.on_preview_drag)
        self.preview_label.bind("<ButtonRelease-1>", self.on_preview_release)
        
        # Bottom section - Page gallery (horizontal scrollable filmstrip)
        # Height adjusted to show complete thumbnails with labels without pushing buttons off screen
        gallery_frame = ttk.LabelFrame(left_panel, text="📄 Page Gallery (PDF Preview)", padding=5, height=240)
        gallery_frame.pack(fill=tk.X, expand=False, padx=5, pady=(2, 3))
        gallery_frame.pack_propagate(False)  # Prevent frame from shrinking to fit content
        
        # Create canvas with horizontal scrollbar for gallery
        self.gallery_canvas = tk.Canvas(gallery_frame, background="gray", highlightthickness=0)
        gallery_scrollbar = ttk.Scrollbar(gallery_frame, orient=tk.HORIZONTAL, command=self.gallery_canvas.xview)
        self.gallery_canvas.configure(xscrollcommand=gallery_scrollbar.set)
        
        gallery_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        self.gallery_canvas.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        
        # Create a frame inside the canvas to hold the page thumbnails
        self.gallery_frame_inner = ttk.Frame(self.gallery_canvas)
        self.gallery_canvas_window = self.gallery_canvas.create_window((0, 0), window=self.gallery_frame_inner, anchor=tk.NW)
        
        # Bind canvas resize to update scroll region
        self.gallery_frame_inner.bind("<Configure>", self._on_gallery_configure)
        self.gallery_canvas.bind("<Configure>", self._on_gallery_canvas_configure)
        
        # Store references to thumbnail images to prevent garbage collection
        self.gallery_thumbnails = []
        
        # Control buttons (with internal padding for better text visibility)
        control_frame = ttk.Frame(left_panel, padding=(5, 8, 5, 8))
        control_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # Removed "Start Scanning" button - scanning starts automatically
        
        ttk.Button(control_frame, text="Capture Page (Ctrl+P)", 
                  command=self.capture_page, padding=(5, 3)).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(control_frame, text="Save and Clear (Ctrl+S)", 
                  command=self.save_and_clear_pdf, padding=(5, 3)).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(control_frame, text="Save", 
                  command=self.save_pdf, padding=(5, 3)).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(control_frame, text="Detect Edges", 
                  command=self.force_edge_detection, padding=(5, 3)).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(control_frame, text="Clear All", 
                  command=self.clear_all_pages, padding=(5, 3)).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(control_frame, text="Image Settings", 
                  command=self.show_image_settings, padding=(5, 3)).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(control_frame, text="OCR Settings", 
                  command=self.show_ocr_settings, padding=(5, 3)).pack(side=tk.LEFT, padx=2)
        
        # Status label (minimal padding to keep everything visible)
        self.status_label = ttk.Label(left_panel, text="Ready", relief=tk.SUNKEN)
        self.status_label.pack(fill=tk.X, padx=5, pady=(2, 5))
        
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
        
        # Bind double-click to open preview
        self.page_listbox.bind("<Double-Button-1>", lambda e: self.preview_selected_page())
        
        # Page management buttons
        page_btn_frame = ttk.Frame(right_panel)
        page_btn_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(page_btn_frame, text="Delete (Ctrl-D)", 
                  command=self.delete_selected_page).pack(fill=tk.X, pady=2)
        
        ttk.Button(page_btn_frame, text="Move Up", 
                  command=self.move_page_up).pack(fill=tk.X, pady=2)
        
        ttk.Button(page_btn_frame, text="Move Down", 
                  command=self.move_page_down).pack(fill=tk.X, pady=2)
        
        ttk.Button(page_btn_frame, text="Preview Page", 
                  command=self.preview_selected_page).pack(fill=tk.X, pady=2)
        
        # Separator
        ttk.Separator(page_btn_frame, orient='horizontal').pack(fill=tk.X, pady=5)
        
        # Metadata section
        metadata_label = ttk.Label(page_btn_frame, text="📋 Sheet Music Metadata", 
                                   font=("Arial", 10, "bold"))
        metadata_label.pack(fill=tk.X, pady=(10, 5))
        
        # Create metadata entry fields
        metadata_frame = ttk.Frame(page_btn_frame)
        metadata_frame.pack(fill=tk.X, pady=5)
        
        # Title
        ttk.Label(metadata_frame, text="Title:", font=("Arial", 8)).grid(row=0, column=0, sticky=tk.W, pady=2)
        self.title_var = tk.StringVar(value="")
        self.title_entry = ttk.Entry(metadata_frame, textvariable=self.title_var, width=25)
        self.title_entry.grid(row=0, column=1, sticky=tk.EW, pady=2, padx=(5, 0))
        
        # Composer
        ttk.Label(metadata_frame, text="Composer:", font=("Arial", 8)).grid(row=1, column=0, sticky=tk.W, pady=2)
        self.composer_var = tk.StringVar(value="")
        self.composer_entry = ttk.Entry(metadata_frame, textvariable=self.composer_var, width=25)
        self.composer_entry.grid(row=1, column=1, sticky=tk.EW, pady=2, padx=(5, 0))
        
        # Arranger
        ttk.Label(metadata_frame, text="Arranger:", font=("Arial", 8)).grid(row=2, column=0, sticky=tk.W, pady=2)
        self.arranger_var = tk.StringVar(value="")
        self.arranger_entry = ttk.Entry(metadata_frame, textvariable=self.arranger_var, width=25)
        self.arranger_entry.grid(row=2, column=1, sticky=tk.EW, pady=2, padx=(5, 0))
        
        # Instrument
        ttk.Label(metadata_frame, text="Instrument:", font=("Arial", 8)).grid(row=3, column=0, sticky=tk.W, pady=2)
        self.instrument_var = tk.StringVar(value="")
        self.instrument_entry = ttk.Entry(metadata_frame, textvariable=self.instrument_var, width=25)
        self.instrument_entry.grid(row=3, column=1, sticky=tk.EW, pady=2, padx=(5, 0))
        
        # Style
        ttk.Label(metadata_frame, text="Style:", font=("Arial", 8)).grid(row=4, column=0, sticky=tk.W, pady=2)
        self.style_var = tk.StringVar(value="")
        self.style_entry = ttk.Entry(metadata_frame, textvariable=self.style_var, width=25)
        self.style_entry.grid(row=4, column=1, sticky=tk.EW, pady=2, padx=(5, 0))
        
        metadata_frame.columnconfigure(1, weight=1)
        
        # Base folder configuration
        base_folder_frame = ttk.Frame(page_btn_frame)
        base_folder_frame.pack(fill=tk.X, pady=(10, 2))
        
        ttk.Label(base_folder_frame, text="📁 PDF Folder:", 
                 font=("Arial", 9, "bold")).pack(side=tk.LEFT, padx=(0, 5))
        
        self.base_folder_var = tk.StringVar(
            value=self.config.get("output", {}).get("base_folder", 
                   os.path.join(os.path.expanduser("~"), "Documents", "SheetMusic"))
        )
        
        base_folder_entry = ttk.Entry(base_folder_frame, textvariable=self.base_folder_var, 
                                      state="readonly", width=20)
        base_folder_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        ttk.Button(base_folder_frame, text="Browse...", 
                  command=self._browse_base_folder, width=10).pack(side=tk.LEFT)
        
        # Catalog directory configuration
        catalog_folder_frame = ttk.Frame(page_btn_frame)
        catalog_folder_frame.pack(fill=tk.X, pady=(2, 5))
        
        ttk.Label(catalog_folder_frame, text="📊 Catalog Folder:", 
                 font=("Arial", 9, "bold")).pack(side=tk.LEFT, padx=(0, 5))
        
        self.catalog_folder_var = tk.StringVar(
            value=self.config.get("output", {}).get("catalog_dir", 
                   os.path.join(os.path.expanduser("~"), "Documents", "SheetMusic"))
        )
        
        catalog_folder_entry = ttk.Entry(catalog_folder_frame, textvariable=self.catalog_folder_var, 
                                        state="readonly", width=20)
        catalog_folder_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        ttk.Button(catalog_folder_frame, text="Browse...", 
                  command=self._browse_catalog_folder, width=10).pack(side=tk.LEFT)
        
        # Status indicator for metadata extraction
        self.metadata_status_label = ttk.Label(page_btn_frame, text="", 
                                               font=("Arial", 7), foreground="gray")
        self.metadata_status_label.pack(fill=tk.X, pady=2)
        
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
    
    def _on_window_resize(self, event):
        """Handle window resize events by pausing preview updates."""
        import time
        # Only handle resize events for the main window
        if event.widget == self.root:
            current_size = (event.width, event.height)
            # Only pause if size actually changed (not just move events)
            if current_size != self._last_window_size:
                self._last_window_size = current_size
                # Only set pause if we're not already paused (prevents extending the pause)
                if time.time() >= self._resize_pause_until:
                    # Pause preview updates for 1 second from NOW
                    self._resize_pause_until = time.time() + 1.0
    
    def toggle_scanning(self):
        """Stop scanning mode (called by Ctrl+T key)."""
        if self.is_scanning:
            # Cancel any pending preview updates
            if self._preview_after_id is not None:
                self.root.after_cancel(self._preview_after_id)
                self._preview_after_id = None
            
            # Stop scanning
            self.is_scanning = False
            self.camera.release()
            self.status_label.config(text="Scanning stopped - close window to exit")
    
    def _setup_drag_and_drop(self):
        """Setup drag and drop functionality for the preview label."""
        if not TKINTERDND_AVAILABLE:
            # Drag and drop not available - add a label hint
            return
        
        # Register the preview label for drag and drop
        self.preview_label.drop_target_register(DND_FILES)
        self.preview_label.dnd_bind('<<Drop>>', self._on_drop)
    
    def _on_drop(self, event):
        """Handle file drop on preview label."""
        if event.data:
            # Extract file path - tkinterdnd2 returns data with curly braces around paths with spaces
            file_path = event.data
            
            # Debug: print the raw event data
            print(f"Raw event.data: '{event.data}'")
            
            # tkinterdnd2 wraps paths with spaces in curly braces
            # For multiple files, they're separated by spaces outside the braces
            if file_path.startswith('{'):
                # Path has spaces and is wrapped in braces
                # Extract everything between the first { and matching }
                end_brace = file_path.find('}')
                if end_brace != -1:
                    file_path = file_path[1:end_brace]
            else:
                # Path without spaces - take first word if multiple files
                if ' ' in file_path:
                    file_path = file_path.split()[0]
            
            # Debug: print the file path and extension
            print(f"Processed file path: '{file_path}'")
            
            # Check if it's a supported file type
            ext = os.path.splitext(file_path)[1].lower()
            print(f"Extension: '{ext}'")
            
            if ext in ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif']:
                self._load_image_file(file_path)
            elif ext == '.pdf':
                self._load_pdf_file(file_path)
            else:
                messagebox.showwarning("Unsupported File", 
                                     f"File type '{ext}' is not supported.\n"
                                     "Supported: JPG, PNG, BMP, TIFF, PDF")
                messagebox.showwarning("Unsupported File", 
                                     f"File type '{ext}' is not supported.\n"
                                     "Supported: JPG, PNG, BMP, TIFF, PDF")
    
    def _load_image_file(self, file_path):
        """Load an image file and use it as the current frame."""
        try:
            # Cancel any pending preview updates
            if self._preview_after_id is not None:
                self.root.after_cancel(self._preview_after_id)
                self._preview_after_id = None
            
            # Read image using OpenCV
            frame = cv2.imread(file_path)
            
            if frame is None:
                messagebox.showerror("Error", f"Could not load image: {file_path}")
                return
            
            # Stop camera if running
            if self.is_scanning and self.camera:
                self.camera.release()
            
            # Clean up old dropped file frame
            if self.dropped_file_frame is not None:
                del self.dropped_file_frame
            
            # Store the frame
            self.dropped_file_frame = frame
            self.dropped_file_mode = True
            self.is_scanning = True  # Enable preview updates
            
            # Force edge detection on the new frame
            self.last_detection_frame = None
            self.detected_corners = None
            
            self.status_label.config(text=f"Loaded: {os.path.basename(file_path)} - Press Space to capture")
            
            # Trigger an immediate preview update
            self.update_preview()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load image:\n{str(e)}")
    
    def _load_pdf_file(self, file_path):
        """Load first page of a PDF file and use it as the current frame."""
        try:
            # Cancel any pending preview updates
            if self._preview_after_id is not None:
                self.root.after_cancel(self._preview_after_id)
                self._preview_after_id = None
            
            # Import pdf2image for converting PDF to image
            try:
                from pdf2image import convert_from_path
            except ImportError:
                messagebox.showerror("Missing Dependency", 
                                   "pdf2image library is required to load PDF files.\n"
                                   "Install it with: pip install pdf2image\n"
                                   "You also need to install Poppler for Windows.")
                return
            
            # Convert first page of PDF to image
            images = convert_from_path(file_path, first_page=1, last_page=1, dpi=200)
            
            if not images:
                messagebox.showerror("Error", "Could not extract image from PDF")
                return
            
            # Convert PIL image to OpenCV format
            pil_image = images[0]
            frame = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
            
            # Stop camera if running
            if self.is_scanning and self.camera:
                self.camera.release()
            
            # Clean up old dropped file frame
            if self.dropped_file_frame is not None:
                del self.dropped_file_frame
            
            # Store the frame
            self.dropped_file_frame = frame
            self.dropped_file_mode = True
            self.is_scanning = True  # Enable preview updates
            
            # Force edge detection on the new frame
            self.last_detection_frame = None
            self.detected_corners = None
            
            self.status_label.config(text=f"Loaded PDF: {os.path.basename(file_path)} - Press Space to capture")
            
            # Trigger an immediate preview update
            self.update_preview()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load PDF:\n{str(e)}")
    
    def force_edge_detection(self):
        """Force edge detection to update on current frame."""
        # Clean up old detection frame to free memory
        if self.last_detection_frame is not None:
            del self.last_detection_frame
        self.last_detection_frame = None
        self.detected_corners = None
        
        # If in dropped file mode, clear it to return to camera
        if self.dropped_file_mode:
            self.dropped_file_mode = False
            if self.dropped_file_frame is not None:
                del self.dropped_file_frame
                self.dropped_file_frame = None
            # Restart camera
            if not self.camera.start():
                messagebox.showerror("Error", "Could not restart camera")
            self.status_label.config(text="Returned to camera - Edge detection refreshed")
        else:
            self.status_label.config(text="Edge detection refreshed")
    
    def frame_changed_significantly(self, frame):
        """
        Check if the current frame differs significantly from the last detection frame.
        
        Args:
            frame: Current camera frame
            
        Returns:
            bool: True if frame changed significantly
        """
        if self.last_detection_frame is None:
            return True
        
        # Convert current frame to grayscale and downsample
        gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        h, w = gray_frame.shape
        small_gray = cv2.resize(gray_frame, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
        
        # Check size compatibility (should match since we control both)
        if small_gray.shape != self.last_detection_frame.shape:
            return True
        
        # Calculate mean absolute difference
        diff = cv2.absdiff(small_gray, self.last_detection_frame)
        mean_diff = np.mean(diff)
        
        # Clean up temporary arrays to prevent memory buildup
        del diff
        del small_gray
        del gray_frame
        
        return mean_diff > self.edge_detection_threshold
    
    def on_preview_click(self, event):
        """Handle mouse click on preview - check if clicking on a corner."""
        if self.detected_corners is None:
            return
        
        # Get click position in preview coordinates
        click_x = event.x
        click_y = event.y
        
        # Get scaling factor from frame to preview
        if not hasattr(self.preview_label, 'imgtk') or self.preview_label.imgtk is None:
            return
        
        preview_width = self.preview_label.imgtk.width()
        preview_height = self.preview_label.imgtk.height()
        
        if self.current_frame is None:
            return
        
        frame_height, frame_width = self.current_frame.shape[:2]
        
        scale_x = frame_width / preview_width
        scale_y = frame_height / preview_height
        
        # Check if click is near any corner
        scaled_radius = self.corner_radius * max(scale_x, scale_y)
        
        for i, corner in enumerate(self.detected_corners):
            # Convert corner to preview coordinates
            corner_preview_x = corner[0] / scale_x
            corner_preview_y = corner[1] / scale_y
            
            # Check distance
            dist = np.sqrt((click_x - corner_preview_x)**2 + (click_y - corner_preview_y)**2)
            
            if dist < self.corner_radius:
                self.dragging_corner = i
                return
    
    def on_preview_drag(self, event):
        """Handle mouse drag - move the corner being dragged."""
        if self.dragging_corner is None or self.detected_corners is None:
            return
        
        # Get drag position
        drag_x = event.x
        drag_y = event.y
        
        # Get scaling factor
        if not hasattr(self.preview_label, 'imgtk') or self.preview_label.imgtk is None:
            return
        
        preview_width = self.preview_label.imgtk.width()
        preview_height = self.preview_label.imgtk.height()
        
        if self.current_frame is None:
            return
        
        frame_height, frame_width = self.current_frame.shape[:2]
        
        scale_x = frame_width / preview_width
        scale_y = frame_height / preview_height
        
        # Convert to frame coordinates
        frame_x = drag_x * scale_x
        frame_y = drag_y * scale_y
        
        # Clamp to frame bounds
        frame_x = max(0, min(frame_width - 1, frame_x))
        frame_y = max(0, min(frame_height - 1, frame_y))
        
        # Update corner position
        self.detected_corners[self.dragging_corner] = np.array([frame_x, frame_y], dtype=np.float32)
    
    def on_preview_release(self, event):
        """Handle mouse release - stop dragging."""
        self.dragging_corner = None
    
    def draw_cached_overlay(self, image: np.ndarray) -> np.ndarray:
        """
        Draw preview overlay using cached corner detection.
        
        Args:
            image: Input image
            
        Returns:
            Image with overlay
        """
        # Create overlay - reuse input array when possible to reduce allocations
        overlay = image.copy()
        
        if self.detected_corners is not None:
            # Draw detected page outline in green
            corners_int = self.detected_corners.astype(np.int32).reshape(-1, 1, 2)
            cv2.drawContours(overlay, [corners_int], -1, (0, 255, 0), 3)
            
            # Draw corners as circles - highlight dragging corner differently
            for i, corner in enumerate(self.detected_corners):
                corner_int = tuple(corner.astype(int))
                if i == self.dragging_corner:
                    # Dragging corner - larger, yellow
                    cv2.circle(overlay, corner_int, 12, (0, 255, 255), -1)
                else:
                    # Normal corner - red
                    cv2.circle(overlay, corner_int, 8, (0, 0, 255), -1)
            
            # Check if landscape and add rotation indicator
            is_landscape_page = self.processor.is_landscape(self.detected_corners)
            if is_landscape_page:
                # Add rotation indicator text
                cv2.putText(overlay, "Page Detected (LANDSCAPE - will auto-rotate)", 
                           (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.4, (0, 255, 0), 3)
                
                # Draw rotation arrow indicator
                rect = self.processor.order_points(self.detected_corners.astype(np.float32))
                center_x = int(np.mean(rect[:, 0]))
                center_y = int(np.mean(rect[:, 1]))
                
                # Draw circular arrow to indicate rotation
                cv2.ellipse(overlay, (center_x, center_y), (40, 40), 0, 0, 270, (255, 255, 0), 3)
                # Draw arrowhead
                arrow_tip = (center_x, center_y - 40)
                cv2.arrowedLine(overlay, (center_x - 10, center_y - 35), arrow_tip, (255, 255, 0), 3, tipLength=0.5)
            else:
                # Add "Page Detected" text
                cv2.putText(overlay, "Page Detected (PORTRAIT)", 
                           (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.4, (0, 255, 0), 3)
            
            # Add instruction for corner adjustment
            cv2.putText(overlay, "Drag corners to adjust", 
                       (10, 100), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2)
        else:
            # No page detected
            cv2.putText(overlay, "No page detected - Adjust positioning or click 'Detect Edges'", 
                       (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.4, (0, 0, 255), 3)
        
        return overlay
    
    def start_scanning(self):
        """Start scanning mode automatically."""
        if not self.is_scanning:
            # Start scanning
            if not self.camera.start():
                messagebox.showerror("Error", "Could not start camera")
                return
            
            self.is_scanning = True
            self.status_label.config(text="Ready - Press Space to capture")
            
            # Start preview using after() method instead of thread
            self.update_preview()
    
    def update_preview(self):
        """Update camera preview in real-time."""
        import time
        if not self.is_scanning:
            return
        
        # Check if we're in a resize pause period
        if time.time() < self._resize_pause_until:
            # Clear the preview image to allow panes to resize
            self.preview_label.configure(image='')
            self.preview_label.imgtk = None
            # Skip this frame, but schedule next update - DON'T DUPLICATE SCHEDULING!
            self._preview_after_id = self.root.after(33, self.update_preview)
            return  # CRITICAL: return here to prevent double scheduling at end
        
        # Get frame from either dropped file or camera
        if self.dropped_file_mode and self.dropped_file_frame is not None:
            # Use dropped file frame
            frame = self.dropped_file_frame
            ret = True
        else:
            # Use camera frame
            ret, frame = self.camera.read_frame()
        
        if ret and frame is not None:
            # Don't copy the entire frame - just reference it
            self.current_frame = frame
            
            # Check if frame has changed significantly (only if we have a reference frame)
            if self.last_detection_frame is not None:
                frame_changed = self.frame_changed_significantly(frame)
                
                if frame_changed:
                    # Movement detected - clear corners and reset timer
                    self._last_movement_time = time.time()
                    if self.detected_corners is not None:
                        self.detected_corners = None
            
            # Check if enough time has passed since last movement to settle
            time_since_movement = time.time() - self._last_movement_time
            
            # Only detect edges if frame has been stable for the settle delay period
            if time_since_movement >= self._movement_settle_delay:
                # Frame has settled - detect edges if we don't have them
                if self.detected_corners is None:
                    success, corners = self.processor.detect_edges(frame)
                    if success and corners is not None:
                        self.detected_corners = corners
                        
                        # Store reference frame of successfully detected page
                        # This allows us to detect when it changes to a different page
                        gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                        h, w = gray_frame.shape
                        small_gray = cv2.resize(gray_frame, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
                        
                        if self.last_detection_frame is not None:
                            del self.last_detection_frame
                        
                        self.last_detection_frame = small_gray
                        del gray_frame
            
            # Draw overlay using cached corners
            display_frame = self.draw_cached_overlay(frame)
            
            # Get available space from the camera_frame container (not the label which grows)
            container_width = self.preview_label.master.winfo_width()
            container_height = self.preview_label.master.winfo_height()
            
            # Subtract padding to get actual available space
            available_width = container_width - 20  # Account for padding
            available_height = container_height - 40  # Account for padding and title
            
            # Only resize if container has been rendered (width > 1)
            if available_width > 1 and available_height > 1:
                # Calculate scaling to fit within available space while maintaining aspect ratio
                frame_height, frame_width = display_frame.shape[:2]
                aspect = frame_width / frame_height
                
                # Scale to fit within available dimensions
                if available_width / available_height > aspect:
                    # Height is the limiting factor
                    display_height = available_height
                    display_width = int(display_height * aspect)
                else:
                    # Width is the limiting factor
                    display_width = available_width
                    display_height = int(display_width / aspect)
                
                # Ensure minimum size to avoid errors
                display_width = max(100, display_width)
                display_height = max(100, display_height)
                
                display_frame = cv2.resize(display_frame, (display_width, display_height))
            
            # Convert to PhotoImage
            display_frame_rgb = cv2.cvtColor(display_frame, cv2.COLOR_BGR2RGB)
            # Delete the BGR display frame immediately after conversion
            del display_frame
            
            img = Image.fromarray(display_frame_rgb)
            # Delete the numpy array immediately after PIL Image creation
            del display_frame_rgb
            
            imgtk = ImageTk.PhotoImage(image=img)
            
            # Clean up old image references to prevent memory leak
            if hasattr(self.preview_label, 'imgtk') and self.preview_label.imgtk is not None:
                old_imgtk = self.preview_label.imgtk
                # Clear the reference first
                self.preview_label.imgtk = None
                # Delete the old PhotoImage object
                try:
                    del old_imgtk
                except:
                    pass
            
            # Update label - keep reference to prevent garbage collection
            self.preview_label.imgtk = imgtk
            self.preview_label.configure(image=imgtk)
            
            # Explicitly delete the PIL image to free memory
            del img
        
        # Periodic garbage collection to prevent memory buildup
        self._frame_count += 1
        if self._frame_count >= self._gc_interval:
            self._frame_count = 0
            # Force garbage collection to free accumulated memory
            gc.collect()
        
        # Schedule next update (30 FPS = ~33ms delay)
        if self.is_scanning:
            self._preview_after_id = self.root.after(33, self.update_preview)
    
    def capture_page(self):
        """Capture and process the current frame."""
        if not self.is_scanning or self.current_frame is None:
            messagebox.showwarning("Warning", "Please start scanning first")
            return
        
        # Check if we have detected corners
        if self.detected_corners is None:
            messagebox.showwarning("Warning", "No page detected. Please adjust positioning or click 'Detect Edges'")
            return
        
        # Create processing dialog
        progress_window = tk.Toplevel(self.root)
        progress_window.title("Processing...")
        progress_window.geometry("400x150")
        progress_window.transient(self.root)
        progress_window.grab_set()
        
        # Center the window
        progress_window.update_idletasks()
        x = (progress_window.winfo_screenwidth() // 2) - (400 // 2)
        y = (progress_window.winfo_screenheight() // 2) - (150 // 2)
        progress_window.geometry(f"400x150+{x}+{y}")
        
        # Create content
        frame = ttk.Frame(progress_window, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Message label
        message_label = ttk.Label(frame, text="⏳ Processing page...", 
                                 font=("Arial", 12, "bold"), justify=tk.CENTER)
        message_label.pack(pady=(10, 5))
        
        # Details label
        detail_label = ttk.Label(frame, text="Enhancing image...", 
                                font=("Arial", 9), justify=tk.CENTER)
        detail_label.pack(pady=(0, 10))
        
        # Progress bar (determinate mode)
        progress_bar = ttk.Progressbar(frame, mode='determinate', length=300, maximum=100)
        progress_bar.pack(pady=10)
        progress_bar['value'] = 10
        
        # Force update to show the dialog
        progress_window.update()
        self.status_label.config(text="Processing page...")
        
        try:
            # Update progress - edge detection
            detail_label.config(text="Detecting edges...")
            progress_bar['value'] = 20
            progress_window.update()
            
            # Make a copy of the current frame for processing (camera buffer gets reused)
            frame_copy = self.current_frame.copy()
            
            # Update progress - image processing
            detail_label.config(text="Processing image...")
            progress_bar['value'] = 40
            progress_window.update()
            
            # Process the image using cached corners
            img_config = self.config.get("image_processing", {})
            success, processed, visualization = self.processor.process_image_with_corners(
                frame_copy,
                self.detected_corners,
                target_width=img_config.get("target_width", 2480),
                target_height=img_config.get("target_height", 3508),
                apply_adaptive_threshold=img_config.get("apply_adaptive_threshold", False),
                enhance_contrast=img_config.get("enhance_contrast", True),
                contrast_method=img_config.get("contrast_method", "clahe"),
                denoise_strength=img_config.get("denoise_strength", 5),
                contrast_clip_limit=img_config.get("contrast_clip_limit", 2.0),
                white_balance=img_config.get("white_balance_auto", True),
                whiten_background=img_config.get("whiten_background", 0),
                brightness_adjustment=img_config.get("brightness_adjustment", 0),
                sharpness=img_config.get("sharpness", 0),
                convert_to_monochrome=img_config.get("convert_to_monochrome", False),
                monochrome_threshold=img_config.get("monochrome_threshold", 200)
            )
            
            # Clean up frame copy
            del frame_copy
            
            if success and processed is not None:
                # Update progress - saving
                detail_label.config(text="Saving page...")
                progress_bar['value'] = 80
                progress_window.update()
                
                # Add to page manager
                output_config = self.config.get("output", {})
                self.page_manager.add_page(processed, 
                                          image_format=output_config.get("image_format", "jpg"))
                
                # Update progress - updating UI
                detail_label.config(text="Updating display...")
                progress_bar['value'] = 90
                progress_window.update()
                
                # Update UI
                self.update_page_list()
                self.update_page_gallery()  # Update the preview panel
                self.status_label.config(text=f"Page captured! Total: {self.page_manager.get_page_count()}")
                
                # Complete
                progress_bar['value'] = 100
                progress_window.update()
                
                # Check if this is the first page for metadata extraction
                is_first_page = self.page_manager.get_page_count() == 1
                
                # Close processing dialog
                progress_window.destroy()
                
                # If this is the first page, automatically extract metadata
                if is_first_page:
                    self.root.after(100, self.auto_extract_metadata)
            else:
                # Close processing dialog
                progress_window.destroy()
                messagebox.showerror("Error", "Could not detect page edges. Please adjust positioning.")
                self.status_label.config(text="Failed to capture page")
        except Exception as e:
            # Close processing dialog on error
            progress_window.destroy()
            messagebox.showerror("Error", f"Error processing page: {str(e)}")
            self.status_label.config(text="Error processing page")
    
    def update_page_list(self):
        """Update the page list display."""
        self.page_listbox.delete(0, tk.END)
        for i in range(self.page_manager.get_page_count()):
            self.page_listbox.insert(tk.END, f"Page {i + 1}")
        self.page_count_label.config(text=f"Pages: {self.page_manager.get_page_count()}")
    
    def _on_gallery_configure(self, event):
        """Update scroll region when gallery frame size changes."""
        self.gallery_canvas.configure(scrollregion=self.gallery_canvas.bbox("all"))
    
    def _on_gallery_canvas_configure(self, event):
        """Update the inner frame width when canvas is resized."""
        # Make the inner frame fill the canvas width if it's smaller
        canvas_width = event.width
        self.gallery_canvas.itemconfig(self.gallery_canvas_window, width=canvas_width)
    
    def update_page_gallery(self):
        """Update the gallery with thumbnails of all captured pages."""
        # Clear existing thumbnails
        for widget in self.gallery_frame_inner.winfo_children():
            widget.destroy()
        self.gallery_thumbnails = []
        
        page_count = self.page_manager.get_page_count()
        
        if page_count == 0:
            # No pages captured yet
            no_pages_label = ttk.Label(self.gallery_frame_inner, text="No pages captured yet", 
                                       font=("Arial", 10), foreground="white", background="gray")
            no_pages_label.pack(pady=20)
            return
        
        try:
            # Get the height available for thumbnails (canvas height minus some padding)
            self.gallery_canvas.update_idletasks()
            canvas_height = max(self.gallery_canvas.winfo_height() - 40, 100)
            
            # Create thumbnails for each page
            for i in range(page_count):
                page = self.page_manager.get_page(i)
                if page is None:
                    continue
                
                # Create a frame for each thumbnail
                thumb_frame = ttk.Frame(self.gallery_frame_inner, relief=tk.RAISED, borderwidth=2)
                thumb_frame.pack(side=tk.LEFT, padx=5, pady=5)
                
                # Calculate thumbnail size to fit height
                img_height, img_width = page.shape[:2]
                scale = canvas_height / img_height
                thumb_width = int(img_width * scale)
                thumb_height = int(canvas_height)
                
                # Resize the image
                resized = cv2.resize(page, (thumb_width, thumb_height), interpolation=cv2.INTER_AREA)
                
                # Convert BGR to RGB
                rgb_image = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
                
                # Convert to PIL Image and then to PhotoImage
                pil_image = Image.fromarray(rgb_image)
                photo = ImageTk.PhotoImage(pil_image)
                
                # Create label with image
                img_label = ttk.Label(thumb_frame, image=photo, background="black")
                img_label.pack()
                
                # Keep reference to prevent garbage collection
                self.gallery_thumbnails.append(photo)
                
                # Add page number label below thumbnail
                page_num_label = ttk.Label(thumb_frame, text=f"Page {i + 1}", 
                                          font=("Arial", 8, "bold"), anchor=tk.CENTER)
                page_num_label.pack()
                
                # Make thumbnail clickable to select in listbox
                def make_click_handler(page_index):
                    return lambda e: self._on_thumbnail_click(page_index)
                
                def make_double_click_handler(page_index):
                    return lambda e: self._on_thumbnail_double_click(page_index)
                
                # Single click to select
                img_label.bind("<Button-1>", make_click_handler(i))
                thumb_frame.bind("<Button-1>", make_click_handler(i))
                page_num_label.bind("<Button-1>", make_click_handler(i))
                
                # Double click to open preview
                img_label.bind("<Double-Button-1>", make_double_click_handler(i))
                thumb_frame.bind("<Double-Button-1>", make_double_click_handler(i))
                page_num_label.bind("<Double-Button-1>", make_double_click_handler(i))
            
            # Update scroll region
            self.gallery_frame_inner.update_idletasks()
            self.gallery_canvas.configure(scrollregion=self.gallery_canvas.bbox("all"))
            
            # Auto-scroll to the end (latest page)
            self.gallery_canvas.xview_moveto(1.0)
            
        except Exception as e:
            print(f"Error updating page gallery: {e}")
            error_label = ttk.Label(self.gallery_frame_inner, text="Error loading gallery", 
                                   font=("Arial", 10), foreground="red")
            error_label.pack(pady=20)
    
    def _on_thumbnail_click(self, page_index):
        """Handle click on a thumbnail to select that page in the listbox."""
        self.page_listbox.selection_clear(0, tk.END)
        self.page_listbox.selection_set(page_index)
        self.page_listbox.see(page_index)
    
    def _on_thumbnail_double_click(self, page_index):
        """Handle double-click on a thumbnail to preview that page."""
        # First select the page
        self._on_thumbnail_click(page_index)
        # Then open the preview
        self.preview_selected_page()
    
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
            self.update_page_gallery()  # Update preview after deletion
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
            self.update_page_gallery()  # Update preview after reordering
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
            self.update_page_gallery()  # Update preview after reordering
            self.page_listbox.selection_set(index + 1)
    
    def preview_selected_page(self):
        """Preview the selected page in a new window with zoom and pan."""
        selection = self.page_listbox.curselection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a page to preview")
            return
        
        index = selection[0]
        image = self.page_manager.get_page(index)
        
        if image is not None:
            # Create preview window
            preview_window = tk.Toplevel(self.root)
            preview_window.title(f"Page {index + 1} Preview - Scroll to Zoom, Drag to Pan")
            
            # Calculate window size: full screen height, same aspect ratio as image
            screen_height = preview_window.winfo_screenheight()
            window_height = screen_height - 80  # Leave room for taskbar
            
            img_height, img_width = image.shape[:2]
            img_aspect = img_width / img_height
            window_width = int(window_height * img_aspect)
            
            # Position window centered horizontally
            screen_width = preview_window.winfo_screenwidth()
            x_position = max(0, (screen_width - window_width) // 2)
            
            preview_window.geometry(f"{window_width}x{window_height}+{x_position}+0")
            
            # Create a frame for the canvas and scrollbars
            frame = ttk.Frame(preview_window)
            frame.pack(fill=tk.BOTH, expand=True)
            
            # Create canvas with scrollbars
            canvas = tk.Canvas(frame, bg='gray')
            h_scrollbar = ttk.Scrollbar(frame, orient=tk.HORIZONTAL, command=canvas.xview)
            v_scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=canvas.yview)
            canvas.configure(xscrollcommand=h_scrollbar.set, yscrollcommand=v_scrollbar.set)
            
            # Pack scrollbars and canvas
            h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
            v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            
            # Store zoom and pan state (initialize with 1.0, will be updated after window is ready)
            preview_state = {
                'image': image,
                'zoom': 1.0,
                'min_zoom': 0.1,
                'max_zoom': 5.0,
                'canvas': canvas,
                'canvas_image': None,
                'photo': None,
                'drag_start_x': 0,
                'drag_start_y': 0,
                'dragging': False
            }
            
            def update_image():
                """Update the displayed image based on current zoom."""
                img = preview_state['image']
                zoom = preview_state['zoom']
                
                # Calculate new size
                new_width = int(img.shape[1] * zoom)
                new_height = int(img.shape[0] * zoom)
                
                # Resize image
                if zoom != 1.0:
                    resized = cv2.resize(img, (new_width, new_height), 
                                       interpolation=cv2.INTER_LINEAR if zoom > 1 else cv2.INTER_AREA)
                else:
                    resized = img
                
                # Convert to PhotoImage
                rgb_image = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
                pil_image = Image.fromarray(rgb_image)
                photo = ImageTk.PhotoImage(pil_image)
                
                # Update canvas
                canvas = preview_state['canvas']
                if preview_state['canvas_image'] is None:
                    preview_state['canvas_image'] = canvas.create_image(0, 0, anchor=tk.NW, image=photo)
                else:
                    canvas.itemconfig(preview_state['canvas_image'], image=photo)
                
                # Keep reference to prevent garbage collection
                preview_state['photo'] = photo
                
                # Update scroll region
                canvas.configure(scrollregion=(0, 0, new_width, new_height))
                
                # Update title with zoom level
                preview_window.title(f"Page {index + 1} Preview - Zoom: {zoom:.1f}x (Scroll to Zoom, Drag to Pan)")
                
                # Clean up temporary images
                del resized
                del rgb_image
                del pil_image
            
            def on_mouse_wheel(event):
                """Handle mouse wheel for zooming."""
                # Get mouse position relative to canvas
                canvas_x = canvas.canvasx(event.x)
                canvas_y = canvas.canvasy(event.y)
                
                # Calculate zoom factor
                old_zoom = preview_state['zoom']
                if event.delta > 0:
                    preview_state['zoom'] = min(preview_state['zoom'] * 1.2, preview_state['max_zoom'])
                else:
                    preview_state['zoom'] = max(preview_state['zoom'] / 1.2, preview_state['min_zoom'])
                
                # Update image
                update_image()
                
                # Adjust scroll position to zoom towards mouse cursor
                zoom_factor = preview_state['zoom'] / old_zoom
                new_x = canvas_x * zoom_factor
                new_y = canvas_y * zoom_factor
                
                # Update scroll position
                canvas.xview_moveto((new_x - event.x) / (preview_state['image'].shape[1] * preview_state['zoom']))
                canvas.yview_moveto((new_y - event.y) / (preview_state['image'].shape[0] * preview_state['zoom']))
            
            def on_mouse_press(event):
                """Start dragging."""
                canvas.scan_mark(event.x, event.y)
                preview_state['dragging'] = True
                canvas.configure(cursor="fleur")
            
            def on_mouse_drag(event):
                """Handle dragging to pan."""
                if preview_state['dragging']:
                    canvas.scan_dragto(event.x, event.y, gain=1)
            
            def on_mouse_release(event):
                """Stop dragging."""
                preview_state['dragging'] = False
                canvas.configure(cursor="")
            
            def on_double_click(event):
                """Reset zoom to fit entire image."""
                # Recalculate zoom to fit
                canvas.update_idletasks()
                canvas_width = canvas.winfo_width()
                canvas_height = canvas.winfo_height()
                
                # Safety check for canvas size
                if canvas_width <= 1 or canvas_height <= 1:
                    return
                
                img = preview_state['image']
                zoom_to_fit_width = (canvas_width - 20) / img.shape[1]
                zoom_to_fit_height = (canvas_height - 20) / img.shape[0]
                calculated_zoom = min(zoom_to_fit_width, zoom_to_fit_height)
                
                # Ensure zoom is valid
                preview_state['zoom'] = max(0.1, calculated_zoom)
                
                update_image()
                
                # Center the image
                canvas.update_idletasks()
                canvas.xview_moveto(0)
                canvas.yview_moveto(0)
            
            # Bind events
            canvas.bind("<MouseWheel>", on_mouse_wheel)
            canvas.bind("<Button-1>", on_mouse_press)
            canvas.bind("<B1-Motion>", on_mouse_drag)
            canvas.bind("<ButtonRelease-1>", on_mouse_release)
            canvas.bind("<Double-Button-1>", on_double_click)
            
            # Add instruction label at the bottom
            instruction_frame = ttk.Frame(preview_window)
            instruction_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=5, pady=5)
            
            ttk.Label(instruction_frame, text="🔍 Scroll to Zoom  •  Drag to Pan  •  Double-Click to Reset", 
                     font=("Arial", 9)).pack()
            
            def initial_setup():
                """Set up initial zoom after window is fully rendered."""
                # Wait for canvas to be properly sized
                canvas.update_idletasks()
                canvas_width = canvas.winfo_width()
                canvas_height = canvas.winfo_height()
                
                # If canvas still not sized properly, retry later
                if canvas_width <= 1 or canvas_height <= 1:
                    preview_window.after(50, initial_setup)
                    return
                
                # Calculate zoom to fit entire image
                img = preview_state['image']
                zoom_to_fit_width = (canvas_width - 20) / img.shape[1]
                zoom_to_fit_height = (canvas_height - 20) / img.shape[0]
                calculated_zoom = min(zoom_to_fit_width, zoom_to_fit_height)
                
                # Ensure zoom is valid (positive and not too small)
                preview_state['zoom'] = max(0.1, calculated_zoom)
                
                # Display the image
                update_image()
                
                # Center the view (start at top-left since image fits in window)
                canvas.update_idletasks()
                canvas.xview_moveto(0)
                canvas.yview_moveto(0)
            
            # Delay initial setup until window is fully rendered
            preview_window.after(100, initial_setup)
    
    def clear_all_pages(self):
        """Clear all captured pages."""
        if self.page_manager.get_page_count() == 0:
            return
        
        if messagebox.askyesno("Confirm", "Clear all pages?"):
            # Clear thumbnails first to free memory
            self.gallery_thumbnails.clear()
            
            # Clear page data
            self.page_manager.clear_all()
            self.update_page_list()
            self.update_page_gallery()  # Update preview after clearing all
            
            # Force garbage collection after clearing large amounts of data
            gc.collect()
            
            self.status_label.config(text="All pages cleared")
    
    def show_image_settings(self):
        """Show dialog to adjust image processing settings."""
        dialog = tk.Toplevel(self.root)
        dialog.title("Image Processing Settings")
        dialog.geometry("550x750")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Get current settings
        img_config = self.config.get("image_processing", {})
        
        # Create variables for all settings
        denoise_var = tk.IntVar(value=img_config.get("denoise_strength", 5))
        contrast_var = tk.DoubleVar(value=img_config.get("contrast_clip_limit", 2.0))
        contrast_method_var = tk.StringVar(value=img_config.get("contrast_method", "clahe"))
        white_balance_var = tk.BooleanVar(value=img_config.get("white_balance_auto", True))
        whiten_background_var = tk.IntVar(value=img_config.get("whiten_background", 0))
        brightness_var = tk.IntVar(value=img_config.get("brightness_adjustment", 0))
        sharpness_var = tk.IntVar(value=img_config.get("sharpness", 0))
        enhance_contrast_var = tk.BooleanVar(value=img_config.get("enhance_contrast", True))
        monochrome_var = tk.BooleanVar(value=img_config.get("convert_to_monochrome", False))
        monochrome_threshold_var = tk.IntVar(value=img_config.get("monochrome_threshold", 200))
        
        # Main frame with padding
        main_frame = ttk.Frame(dialog, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        ttk.Label(main_frame, text="Adjust Image Processing Settings", 
                 font=("Arial", 12, "bold")).pack(pady=(0, 10))
        
        # Settings frame
        settings_frame = ttk.Frame(main_frame)
        settings_frame.pack(fill=tk.BOTH, expand=True)
        
        row = 0
        
        # Denoise strength
        ttk.Label(settings_frame, text="Denoise Strength (0-20):").grid(row=row, column=0, sticky=tk.W, pady=5)
        denoise_scale = ttk.Scale(settings_frame, from_=0, to=20, variable=denoise_var, orient=tk.HORIZONTAL)
        denoise_scale.grid(row=row, column=1, sticky=tk.EW, pady=5, padx=5)
        denoise_label = ttk.Label(settings_frame, text=str(denoise_var.get()))
        denoise_label.grid(row=row, column=2, sticky=tk.W, pady=5)
        denoise_var.trace_add("write", lambda *args: denoise_label.config(text=str(int(denoise_var.get()))))
        row += 1
        
        # Contrast enhancement
        contrast_check = ttk.Checkbutton(settings_frame, text="Enable Contrast Enhancement", 
                                         variable=enhance_contrast_var)
        contrast_check.grid(row=row, column=0, columnspan=3, sticky=tk.W, pady=5)
        row += 1
        
        # Contrast method
        ttk.Label(settings_frame, text="Contrast Method:").grid(row=row, column=0, sticky=tk.W, pady=5)
        contrast_method_combo = ttk.Combobox(settings_frame, textvariable=contrast_method_var, 
                                             values=["simple", "clahe", "histogram"], state="readonly", width=15)
        contrast_method_combo.grid(row=row, column=1, sticky=tk.W, pady=5, padx=5)
        ttk.Label(settings_frame, text="", width=5).grid(row=row, column=2)  # Spacer
        row += 1
        
        # Contrast clip limit
        ttk.Label(settings_frame, text="Contrast Clip Limit (1.0-4.0):").grid(row=row, column=0, sticky=tk.W, pady=5)
        contrast_scale = ttk.Scale(settings_frame, from_=1.0, to=4.0, variable=contrast_var, orient=tk.HORIZONTAL)
        contrast_scale.grid(row=row, column=1, sticky=tk.EW, pady=5, padx=5)
        contrast_label = ttk.Label(settings_frame, text=f"{contrast_var.get():.1f}")
        contrast_label.grid(row=row, column=2, sticky=tk.W, pady=5)
        contrast_var.trace_add("write", lambda *args: contrast_label.config(text=f"{contrast_var.get():.1f}"))
        row += 1
        
        # White balance
        white_balance_check = ttk.Checkbutton(settings_frame, text="Auto White Balance", 
                                              variable=white_balance_var)
        white_balance_check.grid(row=row, column=0, columnspan=3, sticky=tk.W, pady=5)
        row += 1
        
        # Background whitening
        ttk.Label(settings_frame, text="Background Whitening (0-100):").grid(row=row, column=0, sticky=tk.W, pady=5)
        whiten_scale = ttk.Scale(settings_frame, from_=0, to=100, variable=whiten_background_var, orient=tk.HORIZONTAL)
        whiten_scale.grid(row=row, column=1, sticky=tk.EW, pady=5, padx=5)
        whiten_label = ttk.Label(settings_frame, text=str(whiten_background_var.get()))
        whiten_label.grid(row=row, column=2, sticky=tk.W, pady=5)
        whiten_background_var.trace_add("write", lambda *args: whiten_label.config(text=str(int(whiten_background_var.get()))))
        row += 1
        
        # Brightness adjustment
        ttk.Label(settings_frame, text="Brightness Adjustment (-100 to +100):").grid(row=row, column=0, sticky=tk.W, pady=5)
        brightness_scale = ttk.Scale(settings_frame, from_=-100, to=100, variable=brightness_var, orient=tk.HORIZONTAL)
        brightness_scale.grid(row=row, column=1, sticky=tk.EW, pady=5, padx=5)
        brightness_label = ttk.Label(settings_frame, text=str(brightness_var.get()))
        brightness_label.grid(row=row, column=2, sticky=tk.W, pady=5)
        brightness_var.trace_add("write", lambda *args: brightness_label.config(text=str(int(brightness_var.get()))))
        row += 1
        
        # Sharpness
        ttk.Label(settings_frame, text="Sharpness (0-10):").grid(row=row, column=0, sticky=tk.W, pady=5)
        sharpness_scale = ttk.Scale(settings_frame, from_=0, to=10, variable=sharpness_var, orient=tk.HORIZONTAL)
        sharpness_scale.grid(row=row, column=1, sticky=tk.EW, pady=5, padx=5)
        sharpness_label = ttk.Label(settings_frame, text=str(sharpness_var.get()))
        sharpness_label.grid(row=row, column=2, sticky=tk.W, pady=5)
        sharpness_var.trace_add("write", lambda *args: sharpness_label.config(text=str(int(sharpness_var.get()))))
        row += 1
        
        # Separator
        ttk.Separator(settings_frame, orient='horizontal').grid(row=row, column=0, columnspan=3, sticky=tk.EW, pady=10)
        row += 1
        
        # Monochrome conversion
        monochrome_check = ttk.Checkbutton(settings_frame, text="Convert to Monochrome (Pure B&W)", 
                                           variable=monochrome_var)
        monochrome_check.grid(row=row, column=0, columnspan=3, sticky=tk.W, pady=5)
        row += 1
        
        # Monochrome threshold
        ttk.Label(settings_frame, text="Monochrome Threshold (0-255):").grid(row=row, column=0, sticky=tk.W, pady=5)
        threshold_scale = ttk.Scale(settings_frame, from_=0, to=255, variable=monochrome_threshold_var, orient=tk.HORIZONTAL)
        threshold_scale.grid(row=row, column=1, sticky=tk.EW, pady=5, padx=5)
        threshold_label = ttk.Label(settings_frame, text=str(monochrome_threshold_var.get()))
        threshold_label.grid(row=row, column=2, sticky=tk.W, pady=5)
        monochrome_threshold_var.trace_add("write", lambda *args: threshold_label.config(text=str(int(monochrome_threshold_var.get()))))
        row += 1
        
        # Configure column weights
        settings_frame.columnconfigure(1, weight=1)
        
        # Help text
        help_frame = ttk.LabelFrame(main_frame, text="Tips", padding="5")
        help_frame.pack(fill=tk.X, pady=10)
        
        help_text = (
            "• Denoise: Reduces image noise (higher = more smoothing)\n"
            "• Contrast Methods:\n"
            "  - Simple: Global linear scaling (best for uniform lighting)\n"
            "  - CLAHE: Adaptive local contrast (best for varied lighting)\n"
            "  - Histogram: Global histogram equalization (strongest effect)\n"
            "• White Balance: Corrects color temperature for neutral colors\n"
            "• Background Whitening: Removes brown/yellow tint from paper\n"
            "  (increases as you move slider right - makes backgrounds whiter)\n"
            "• Brightness: Makes image lighter (positive) or darker (negative)\n"
            "• Sharpness: Enhances edges and details\n"
            "• Monochrome: Converts to pure black & white (ideal for sheet music)\n"
            "  - Lower threshold = more black, Higher threshold = more white"
        )
        ttk.Label(help_frame, text=help_text, justify=tk.LEFT).pack()
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        def apply_settings():
            """Apply the settings and save to config."""
            if "image_processing" not in self.config:
                self.config["image_processing"] = {}
            
            self.config["image_processing"]["denoise_strength"] = int(denoise_var.get())
            self.config["image_processing"]["contrast_clip_limit"] = float(contrast_var.get())
            self.config["image_processing"]["white_balance_auto"] = white_balance_var.get()
            self.config["image_processing"]["whiten_background"] = int(whiten_background_var.get())
            self.config["image_processing"]["brightness_adjustment"] = int(brightness_var.get())
            self.config["image_processing"]["sharpness"] = int(sharpness_var.get())
            self.config["image_processing"]["enhance_contrast"] = enhance_contrast_var.get()
            self.config["image_processing"]["contrast_method"] = contrast_method_var.get()
            self.config["image_processing"]["convert_to_monochrome"] = monochrome_var.get()
            self.config["image_processing"]["monochrome_threshold"] = int(monochrome_threshold_var.get())
            
            # Save config
            self.save_config()
            
            messagebox.showinfo("Success", "Image processing settings updated!")
            dialog.destroy()
        
        def reset_defaults():
            """Reset to default values."""
            denoise_var.set(5)
            contrast_var.set(2.0)
            white_balance_var.set(True)
            whiten_background_var.set(0)
            brightness_var.set(0)
            sharpness_var.set(0)
            enhance_contrast_var.set(True)
            contrast_method_var.set("clahe")
            monochrome_var.set(False)
            monochrome_threshold_var.set(200)
        
        ttk.Button(button_frame, text="Apply", command=apply_settings).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Reset Defaults", command=reset_defaults).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancel", command=dialog.destroy).pack(side=tk.LEFT, padx=5)
        
        # Center the dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_width() // 2)
        y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")
    
    def show_ocr_settings(self):
        """Show dialog to configure OCR engine settings."""
        dialog = tk.Toplevel(self.root)
        dialog.title("OCR Settings")
        dialog.geometry("600x550")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Get current OCR settings
        ocr_config = self.config.get("ocr", {})
        current_engine = ocr_config.get("ocr_engine", "tesseract").lower()
        tesseract_path = ocr_config.get("tesseract_path", "")
        
        # Main frame with padding
        main_frame = ttk.Frame(dialog, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        ttk.Label(main_frame, text="OCR Engine Settings", 
                 font=("Arial", 12, "bold")).pack(pady=(0, 10))
        
        # Description
        desc_frame = ttk.LabelFrame(main_frame, text="About OCR Engines", padding="10")
        desc_frame.pack(fill=tk.X, pady=(0, 10))
        
        desc_text = (
            "Choose the OCR engine to use for text extraction from sheet music.\n"
            "Different engines have different accuracy levels and requirements."
        )
        ttk.Label(desc_frame, text=desc_text, justify=tk.LEFT, wraplength=550).pack()
        
        # Engine selection frame
        engine_frame = ttk.LabelFrame(main_frame, text="Select OCR Engine", padding="10")
        engine_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Create variable for engine selection
        engine_var = tk.StringVar(value=current_engine)
        
        # Tesseract option
        tesseract_radio = ttk.Radiobutton(
            engine_frame, 
            text="Tesseract OCR (Local)", 
            variable=engine_var, 
            value="tesseract"
        )
        tesseract_radio.pack(anchor=tk.W, pady=5)
        
        tesseract_info = (
            "• Free and open-source OCR engine\n"
            "• Runs locally on your computer\n"
            "• Good for basic text extraction\n"
            "• Requires Tesseract installation"
        )
        ttk.Label(engine_frame, text=tesseract_info, justify=tk.LEFT, 
                 foreground="gray").pack(anchor=tk.W, padx=20, pady=(0, 10))
        
        # EasyOCR option
        easyocr_radio = ttk.Radiobutton(
            engine_frame, 
            text="EasyOCR (Deep Learning)", 
            variable=engine_var, 
            value="easyocr"
        )
        easyocr_radio.pack(anchor=tk.W, pady=5)
        
        easyocr_info = (
            "• Deep learning-based OCR (more accurate)\n"
            "• Runs locally on your computer\n"
            "• Better for decorative fonts in sheet music\n"
            "• Requires: pip install easyocr\n"
            "• Downloads models on first use (~100MB)"
        )
        ttk.Label(engine_frame, text=easyocr_info, justify=tk.LEFT, 
                 foreground="gray").pack(anchor=tk.W, padx=20, pady=(0, 10))
        
        # Azure option
        azure_radio = ttk.Radiobutton(
            engine_frame, 
            text="Azure AI Vision (Cloud)", 
            variable=engine_var, 
            value="azure"
        )
        azure_radio.pack(anchor=tk.W, pady=5)
        
        azure_info = (
            "• Microsoft Azure cloud-based OCR (most accurate)\n"
            "• Best accuracy for complex fonts\n"
            "• Requires Azure subscription and API keys\n"
            "• Requires: pip install azure-ai-vision\n"
            "• Set environment variables:\n"
            "  - AZURE_VISION_ENDPOINT\n"
            "  - AZURE_VISION_KEY"
        )
        ttk.Label(engine_frame, text=azure_info, justify=tk.LEFT, 
                 foreground="gray").pack(anchor=tk.W, padx=20, pady=(0, 10))
        
        # Tesseract path configuration (only for Tesseract)
        tesseract_frame = ttk.LabelFrame(main_frame, text="Tesseract Path (Optional)", padding="10")
        tesseract_frame.pack(fill=tk.X, pady=(0, 10))
        
        path_var = tk.StringVar(value=tesseract_path)
        
        ttk.Label(tesseract_frame, text="Custom Tesseract executable path:").pack(anchor=tk.W, pady=(0, 5))
        
        path_entry_frame = ttk.Frame(tesseract_frame)
        path_entry_frame.pack(fill=tk.X)
        
        path_entry = ttk.Entry(path_entry_frame, textvariable=path_var)
        path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        def browse_tesseract():
            filename = filedialog.askopenfilename(
                title="Select Tesseract executable",
                filetypes=[("Executable files", "*.exe"), ("All files", "*.*")]
            )
            if filename:
                path_var.set(filename)
        
        ttk.Button(path_entry_frame, text="Browse...", command=browse_tesseract).pack(side=tk.LEFT)
        
        ttk.Label(tesseract_frame, text="Leave empty to use system default", 
                 foreground="gray", font=("Arial", 9)).pack(anchor=tk.W, pady=(5, 0))
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        def apply_settings():
            """Apply the OCR settings and reinitialize text extractor."""
            if "ocr" not in self.config:
                self.config["ocr"] = {}
            
            self.config["ocr"]["ocr_engine"] = engine_var.get()
            self.config["ocr"]["tesseract_path"] = path_var.get()
            
            # Save config
            self.save_config()
            
            # Reinitialize text extractor with new settings
            try:
                tesseract_path_value = path_var.get() if path_var.get() else None
                self.text_extractor = TextExtractor(
                    tesseract_path=tesseract_path_value,
                    ocr_engine=engine_var.get()
                )
                messagebox.showinfo("Success", 
                    f"OCR settings updated! Now using {engine_var.get().upper()} engine.\n\n"
                    "Note: Make sure the required libraries are installed:\n"
                    "- Tesseract: Download from GitHub\n"
                    "- EasyOCR: pip install easyocr\n"
                    "- Azure: pip install azure-ai-vision")
            except Exception as e:
                messagebox.showerror("Error", 
                    f"Failed to initialize OCR engine: {str(e)}\n\n"
                    "Please make sure the required libraries are installed.")
            
            dialog.destroy()
        
        def test_ocr():
            """Test the selected OCR engine."""
            try:
                test_extractor = TextExtractor(
                    tesseract_path=path_var.get() if path_var.get() else None,
                    ocr_engine=engine_var.get()
                )
                messagebox.showinfo("Success", 
                    f"{engine_var.get().upper()} OCR engine is available and working!")
            except Exception as e:
                messagebox.showerror("Error", 
                    f"Failed to initialize {engine_var.get().upper()} OCR engine:\n\n{str(e)}\n\n"
                    "Please check installation requirements.")
        
        ttk.Button(button_frame, text="Apply", command=apply_settings).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Test", command=test_ocr).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancel", command=dialog.destroy).pack(side=tk.LEFT, padx=5)
        
        # Center the dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_width() // 2)
        y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")
    
    def _browse_base_folder(self):
        """Browse for base folder to save PDFs."""
        current_folder = self.base_folder_var.get()
        new_folder = filedialog.askdirectory(
            title="Select Base Folder for PDFs",
            initialdir=current_folder if os.path.exists(current_folder) else os.path.expanduser("~")
        )
        
        if new_folder:
            self.base_folder_var.set(new_folder)
            # Update config
            if "output" not in self.config:
                self.config["output"] = {}
            self.config["output"]["base_folder"] = new_folder
            # Save to config file
            try:
                with open("config.json", 'w') as f:
                    json.dump(self.config, f, indent=4)
            except Exception as e:
                print(f"Warning: Could not save config: {e}")
    
    def _browse_catalog_folder(self):
        """Browse for catalog folder to save catalog.md and catalog.csv."""
        current_folder = self.catalog_folder_var.get()
        new_folder = filedialog.askdirectory(
            title="Select Catalog Folder",
            initialdir=current_folder if os.path.exists(current_folder) else os.path.expanduser("~")
        )
        
        if new_folder:
            self.catalog_folder_var.set(new_folder)
            # Update config
            if "output" not in self.config:
                self.config["output"] = {}
            self.config["output"]["catalog_dir"] = new_folder
            # Save to config file
            try:
                with open("config.json", 'w') as f:
                    json.dump(self.config, f, indent=4)
            except Exception as e:
                print(f"Warning: Could not save config: {e}")
    
    def _handle_existing_file(self, filepath):
        """Handle case where file already exists.
        
        Returns:
            str: The final path to use (may be modified), or None if cancelled
        """
        if not os.path.exists(filepath):
            return filepath
        
        # File exists - show dialog with options
        dialog = tk.Toplevel(self.root)
        dialog.title("File Already Exists")
        dialog.geometry("450x180")
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.resizable(False, False)
        
        # Center the dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_width() // 2)
        y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")
        
        # Result variable
        result = {"action": None, "path": None}
        
        # Message
        filename = os.path.basename(filepath)
        ttk.Label(dialog, text=f"File already exists:", 
                 font=("Arial", 10, "bold")).pack(pady=(15, 5))
        ttk.Label(dialog, text=filename, 
                 font=("Arial", 9)).pack(pady=(0, 15))
        ttk.Label(dialog, text="What would you like to do?").pack(pady=(0, 10))
        
        # Button frame
        button_frame = ttk.Frame(dialog)
        button_frame.pack(pady=10)
        
        def on_replace():
            result["action"] = "replace"
            result["path"] = filepath
            dialog.destroy()
        
        def on_make_unique():
            result["action"] = "unique"
            # Generate unique filename
            base_path = os.path.dirname(filepath)
            filename_no_ext = os.path.splitext(os.path.basename(filepath))[0]
            ext = os.path.splitext(filepath)[1]
            
            counter = 1
            while True:
                new_path = os.path.join(base_path, f"{filename_no_ext} ({counter}){ext}")
                if not os.path.exists(new_path):
                    result["path"] = new_path
                    break
                counter += 1
            
            dialog.destroy()
        
        def on_cancel():
            result["action"] = "cancel"
            result["path"] = None
            dialog.destroy()
        
        ttk.Button(button_frame, text="Replace Existing File", 
                  command=on_replace, width=20).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Make Unique (add number)", 
                  command=on_make_unique, width=22).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancel", 
                  command=on_cancel, width=12).pack(side=tk.LEFT, padx=5)
        
        # Wait for dialog to close
        dialog.wait_window()
        
        return result["path"]
    
    def _show_timed_notification(self, title, message, duration=2000):
        """Show a notification that automatically closes after a duration.
        
        Args:
            title: Title of the notification
            message: Message to display
            duration: Duration in milliseconds before auto-close (default 2000ms = 2 seconds)
        """
        # Create notification window
        notification = tk.Toplevel(self.root)
        notification.title(title)
        notification.geometry("400x150")
        notification.transient(self.root)
        notification.resizable(False, False)
        
        # Remove window decorations for a cleaner look (optional)
        # notification.overrideredirect(True)
        
        # Center the notification
        notification.update_idletasks()
        x = (notification.winfo_screenwidth() // 2) - (notification.winfo_width() // 2)
        y = (notification.winfo_screenheight() // 2) - (notification.winfo_height() // 2)
        notification.geometry(f"+{x}+{y}")
        
        # Create content frame with some styling
        frame = ttk.Frame(notification, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Title label
        title_label = ttk.Label(frame, text=title, 
                               font=("Arial", 12, "bold"), 
                               justify=tk.CENTER)
        title_label.pack(pady=(10, 5))
        
        # Message label
        message_label = ttk.Label(frame, text=message, 
                                 font=("Arial", 10), 
                                 justify=tk.CENTER)
        message_label.pack(pady=(5, 10))
        
        # Auto-close after duration
        notification.after(duration, notification.destroy)
        
        # Optional: Allow clicking anywhere to close immediately
        notification.bind("<Button-1>", lambda e: notification.destroy())
        frame.bind("<Button-1>", lambda e: notification.destroy())
        title_label.bind("<Button-1>", lambda e: notification.destroy())
        message_label.bind("<Button-1>", lambda e: notification.destroy())
    
    def save_pdf(self):
        """Save all pages as a PDF using metadata from UI fields."""
        if self.page_manager.get_page_count() == 0:
            messagebox.showwarning("Warning", "No pages to save")
            return
        
        # Get metadata from UI fields (user may have edited them)
        metadata = {
            "title": self.title_var.get().strip() or "Unknown",
            "composer": self.composer_var.get().strip() or "Unknown",
            "arranger": self.arranger_var.get().strip() or "Unknown",
            "instrument": self.instrument_var.get().strip() or "Unknown",
            "style": self.style_var.get().strip() or "Unknown"
        }
        
        # Generate filename from metadata (Title - Instrument.pdf)
        filename = self._generate_filename_from_metadata(metadata)
        
        # Get base folder and create subfolder based on title
        base_folder = self.base_folder_var.get()
        
        # Sanitize title for folder name (remove invalid characters)
        title_folder = metadata["title"]
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            title_folder = title_folder.replace(char, '_')
        
        # Create the full path: base_folder/Title/Title - Instrument.pdf
        output_folder = os.path.join(base_folder, title_folder)
        
        # Create the folder if it doesn't exist
        try:
            os.makedirs(output_folder, exist_ok=True)
        except Exception as e:
            messagebox.showerror("Error", f"Could not create folder:\n{output_folder}\n\n{str(e)}")
            return
        
        # Full path to PDF file
        full_path = os.path.join(output_folder, filename)
        
        # Handle existing file (ask user what to do)
        full_path = self._handle_existing_file(full_path)
        if full_path is None:
            # User cancelled
            self.status_label.config(text="Save cancelled")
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
                output_path=full_path,
                quality=output_config.get("pdf_quality", 95)
            )
            
            # Store metadata and update catalog
            self._update_catalog(metadata)
            
            self.status_label.config(text=f"PDF saved: {pdf_path}")
            messagebox.showinfo("Success", f"PDF saved successfully!\n{pdf_path}\n\nCatalog updated.")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to create PDF: {str(e)}")
            self.status_label.config(text="PDF generation failed")
    
    def save_and_clear_pdf(self):
        """Save all pages as a PDF (without confirmation) and clear all pages."""
        if self.page_manager.get_page_count() == 0:
            messagebox.showwarning("Warning", "No pages to save")
            return
        
        # Get metadata from UI fields (user may have edited them)
        metadata = {
            "title": self.title_var.get().strip() or "Unknown",
            "composer": self.composer_var.get().strip() or "Unknown",
            "arranger": self.arranger_var.get().strip() or "Unknown",
            "instrument": self.instrument_var.get().strip() or "Unknown",
            "style": self.style_var.get().strip() or "Unknown"
        }
        
        # Generate filename from metadata (Title - Instrument.pdf)
        filename = self._generate_filename_from_metadata(metadata)
        
        # Get base folder and create subfolder based on title
        base_folder = self.base_folder_var.get()
        
        # Sanitize title for folder name (remove invalid characters)
        title_folder = metadata["title"]
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            title_folder = title_folder.replace(char, '_')
        
        # Create the full path: base_folder/Title/Title - Instrument.pdf
        output_folder = os.path.join(base_folder, title_folder)
        
        # Create the folder if it doesn't exist
        try:
            os.makedirs(output_folder, exist_ok=True)
        except Exception as e:
            messagebox.showerror("Error", f"Could not create folder:\n{output_folder}\n\n{str(e)}")
            return
        
        # Full path to PDF file
        full_path = os.path.join(output_folder, filename)
        
        # Handle existing file (ask user what to do)
        full_path = self._handle_existing_file(full_path)
        if full_path is None:
            # User cancelled
            self.status_label.config(text="Save cancelled")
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
                output_path=full_path,
                quality=output_config.get("pdf_quality", 95)
            )
            
            # Store metadata and update catalog
            print(f"DEBUG: Updating catalog with metadata: {metadata}")
            self._update_catalog(metadata)
            print(f"DEBUG: Catalog update completed")
            
            # Clear all pages automatically (no confirmation)
            self.page_manager.clear_all()
            self.update_page_list()
            self.update_page_gallery()
            
            self.status_label.config(text=f"PDF saved: {pdf_path}")
            
            # Show timed notification (auto-closes after 2 seconds)
            self._show_timed_notification(
                title="✅ Success",
                message=f"PDF saved.\n\n{os.path.basename(pdf_path)}\n\nReady to scan next piece.",
                duration=2000  # 2 seconds
            )
            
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
    
    def auto_extract_metadata(self):
        """
        Automatically extract metadata from the first page using OCR + LLM.
        Called automatically when the first page is captured.
        """
        if not self.text_extractor:
            self.metadata_status_label.config(text="⚠️ OCR not available")
            return
        
        # Create processing dialog for metadata extraction
        progress_window = tk.Toplevel(self.root)
        progress_window.title("Extracting Metadata...")
        progress_window.geometry("450x180")
        progress_window.transient(self.root)
        progress_window.grab_set()
        
        # Center the window
        progress_window.update_idletasks()
        x = (progress_window.winfo_screenwidth() // 2) - (450 // 2)
        y = (progress_window.winfo_screenheight() // 2) - (180 // 2)
        progress_window.geometry(f"450x180+{x}+{y}")
        
        # Create content
        frame = ttk.Frame(progress_window, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Icon and message
        message_label = ttk.Label(frame, text="🤖 Extracting Metadata with AI...", 
                                 font=("Arial", 12, "bold"), justify=tk.CENTER)
        message_label.pack(pady=(10, 5))
        
        # Details label
        detail_label = ttk.Label(frame, text="Running OCR and analyzing with LLM...\nThis may take 5-10 seconds.", 
                                font=("Arial", 9), justify=tk.CENTER, foreground="gray")
        detail_label.pack(pady=(0, 10))
        
        # Progress bar (determinate mode)
        progress_bar = ttk.Progressbar(frame, mode='determinate', length=350, maximum=100)
        progress_bar.pack(pady=10)
        progress_bar['value'] = 10
        
        # Force update to show the dialog
        progress_window.update()
        
        try:
            self.metadata_status_label.config(text="🤖 Extracting metadata...")
            self.status_label.config(text="Extracting metadata with AI...")
            self.root.update()
            
            # Update progress - loading page
            detail_label.config(text="Loading first page...")
            progress_bar['value'] = 15
            progress_window.update()
            
            # Get first page
            first_page = self.page_manager.get_page(0)
            if first_page is None:
                progress_window.destroy()
                self.metadata_status_label.config(text="⚠️ Could not load page")
                return
            
            print(f"DEBUG: First page shape: {first_page.shape}")
            
            # Update progress message - OCR starting
            detail_label.config(text="Running OCR on first page...\n(This may take a few seconds)")
            progress_bar['value'] = 25
            progress_window.update()
            
            # Extract text using the same method as "Extract text from first page" feature
            # This uses intelligent metadata region detection (above first staff line)
            # with light preprocessing for optimal OCR results
            ocr_text = self.text_extractor.extract_text(
                first_page,
                preprocess='light',      # Light preprocessing for clean scans
                metadata_only=True       # Extract metadata region only (above first staff)
            )
            
            # Update progress - OCR complete
            detail_label.config(text="OCR complete. Analyzing with LLM...")
            progress_bar['value'] = 60
            progress_window.update()
            
            print(f"DEBUG: Extracted OCR text ({len(ocr_text)} chars):")
            if len(ocr_text) > 500:
                print(f"{ocr_text[:500]}...")  # First 500 chars
            else:
                print(ocr_text)  # Print all if short
            
            # Update progress message
            detail_label.config(text="Analyzing text with LLM (5-10 seconds)...")
            progress_bar['value'] = 70
            progress_window.update()
            
            # Use LLM to extract structured metadata
            metadata = self.llm_extractor.extract_metadata(ocr_text)
            
            # Update progress - complete
            detail_label.config(text="Metadata extraction complete!")
            progress_bar['value'] = 100
            progress_window.update()
            
            # Brief delay to show completion
            self.root.after(300, lambda: None)
            progress_window.update()
            
            # Close the progress window
            progress_window.destroy()
            
            # Update UI fields with extracted metadata
            self.title_var.set(metadata.get('title', ''))
            self.composer_var.set(metadata.get('composer', ''))
            self.arranger_var.set(metadata.get('arranger', ''))
            self.instrument_var.set(metadata.get('instrument', ''))
            self.style_var.set(metadata.get('style', ''))
            
            # Update status
            confidence = metadata.get('confidence', 'low')
            confidence_emoji = {"high": "✅", "medium": "⚠️", "low": "❓"}.get(confidence, "❓")
            self.metadata_status_label.config(
                text=f"{confidence_emoji} Confidence: {confidence.upper()}"
            )
            
            # Print to console for transparency
            print(f"\n🤖 AI Metadata Extraction:")
            print(f"  Title: {metadata['title']}")
            print(f"  Composer: {metadata['composer']}")
            print(f"  Arranger: {metadata['arranger']}")
            print(f"  Instrument: {metadata['instrument']}")
            print(f"  Style: {metadata['style']}")
            print(f"  Confidence: {metadata['confidence']}")
            
            self.status_label.config(text="Metadata extracted - review and edit if needed")
            
        except Exception as e:
            # Close progress window on error
            if 'progress_window' in locals() and progress_window.winfo_exists():
                progress_window.destroy()
            print(f"Metadata extraction failed: {e}")
            self.metadata_status_label.config(text="❌ Extraction failed")
            self.status_label.config(text="Ready")
    
    def _generate_filename_from_metadata(self, metadata: dict) -> str:
        """
        Generate a clean filename from metadata.
        
        Args:
            metadata: Metadata dictionary with title, instrument, etc.
            
        Returns:
            Suggested filename in "Title - Instrument.pdf" format
        """
        title = metadata.get("title", "Unknown")
        instrument = metadata.get("instrument", "")
        
        # Build filename
        if title != "Unknown" and instrument and instrument != "Unknown":
            filename = f"{title} - {instrument}"
        elif title != "Unknown":
            filename = title
        elif instrument and instrument != "Unknown":
            filename = f"Untitled - {instrument}"
        else:
            filename = "sheet_music"
        
        # Clean filename: remove invalid characters
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            filename = filename.replace(char, "")
        
        # Limit length
        max_length = 200
        if len(filename) > max_length:
            filename = filename[:max_length].strip()
        
        # Add extension
        return f"{filename}.pdf"
    
    def _update_catalog(self, metadata: dict):
        """
        Update the catalog file with new metadata.
        Uses a row-per-piece format with a comma-separated Parts column.
        
        Args:
            metadata: Metadata dictionary from LLM extraction
        """
        try:
            # Get catalog directory from UI variable (not from config file)
            catalog_dir = self.catalog_folder_var.get()
            
            # Fallback if not set
            if not catalog_dir:
                output_config = self.config.get("output", {})
                catalog_dir = output_config.get("catalog_dir")
                if not catalog_dir:
                    catalog_dir = output_config.get("default_output_dir", "scanned_sheets")
            
            print(f"DEBUG: Catalog directory: {catalog_dir}")
            
            # Ensure output directory exists
            os.makedirs(catalog_dir, exist_ok=True)
            
            # Extract metadata
            title = metadata.get("title", "Unknown")
            composer = metadata.get("composer", "")
            arranger = metadata.get("arranger", "")
            style = metadata.get("style", "")
            instrument = metadata.get("instrument", "")
            
            # Update Markdown catalog
            md_catalog_path = os.path.join(catalog_dir, "catalog.md")
            self._update_markdown_catalog(md_catalog_path, title, composer, arranger, style, instrument)
            
            # Update CSV catalog
            csv_catalog_path = os.path.join(catalog_dir, "catalog.csv")
            self._update_csv_catalog(csv_catalog_path, title, composer, arranger, style, instrument)
            
            print(f"✅ Catalog updated: {md_catalog_path}")
            
        except Exception as e:
            print(f"❌ ERROR: Failed to update catalog: {e}")
            import traceback
            traceback.print_exc()
            # Re-raise to make sure error is visible
            raise
    
    def _update_markdown_catalog(self, filepath, title, composer, arranger, style, instrument):
        """Update markdown catalog with row-per-piece format and Parts column."""
        # Read existing catalog if it exists
        catalog_data = {}
        
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            # Parse existing catalog (skip header and separator lines)
            for line in lines:
                if line.strip() and not line.startswith('#') and not line.startswith('|---') and line.startswith('|'):
                    parts = [p.strip() for p in line.split('|')[1:-1]]  # Remove empty first/last elements
                    if len(parts) >= 5 and parts[0] != "Title":  # Skip header row
                        row_title = parts[0]
                        catalog_data[row_title] = {
                            "composer": parts[1],
                            "arranger": parts[2],
                            "style": parts[3],
                            "parts": parts[4]
                        }
        
        # Update or add entry for this title
        if title not in catalog_data:
            catalog_data[title] = {
                "composer": composer,
                "arranger": arranger,
                "style": style,
                "parts": instrument if instrument else ""
            }
        else:
            # Add instrument to existing parts list if not already present
            existing_parts = catalog_data[title]["parts"]
            if instrument and instrument not in existing_parts:
                if existing_parts:
                    catalog_data[title]["parts"] = f"{existing_parts}, {instrument}"
                else:
                    catalog_data[title]["parts"] = instrument
        
        # Write updated catalog
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write("# Sheet Music Catalog\n\n")
            
            # Header row
            f.write("| Title | Composer | Arranger | Style | Parts |\n")
            f.write("|-------|----------|----------|-------|-------|\n")
            
            # Data rows (sorted by title)
            for title_key in sorted(catalog_data.keys()):
                entry = catalog_data[title_key]
                row = f"| {title_key} | {entry['composer']} | {entry['arranger']} | {entry['style']} | {entry['parts']} |"
                f.write(row + "\n")
        
        print(f"DEBUG: Updated markdown catalog at {filepath}")
    
    def _update_csv_catalog(self, filepath, title, composer, arranger, style, instrument):
        """Update CSV catalog with row-per-piece format and Parts column."""
        import csv
        
        # Read existing catalog if it exists
        catalog_data = {}
        
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8', newline='') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    row_title = row.get("Title", "")
                    if row_title:
                        catalog_data[row_title] = {
                            "Composer": row.get("Composer", ""),
                            "Arranger": row.get("Arranger", ""),
                            "Style": row.get("Style", ""),
                            "Parts": row.get("Parts", "")
                        }
        
        # Update or add entry for this title
        if title not in catalog_data:
            catalog_data[title] = {
                "Composer": composer,
                "Arranger": arranger,
                "Style": style,
                "Parts": instrument if instrument else ""
            }
        else:
            # Add instrument to existing parts list if not already present
            existing_parts = catalog_data[title]["Parts"]
            if instrument and instrument not in existing_parts:
                if existing_parts:
                    catalog_data[title]["Parts"] = f"{existing_parts}, {instrument}"
                else:
                    catalog_data[title]["Parts"] = instrument
        
        # Write updated catalog
        with open(filepath, 'w', encoding='utf-8', newline='') as f:
            fieldnames = ["Title", "Composer", "Arranger", "Style", "Parts"]
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            
            writer.writeheader()
            
            # Data rows (sorted by title)
            for title_key in sorted(catalog_data.keys()):
                entry = catalog_data[title_key]
                row = {
                    "Title": title_key,
                    "Composer": entry["Composer"],
                    "Arranger": entry["Arranger"],
                    "Style": entry["Style"],
                    "Parts": entry["Parts"]
                }
                writer.writerow(row)
        
        print(f"DEBUG: Updated CSV catalog at {filepath}")
    
    def on_closing(self):
        """Handle application closing."""
        if self.is_scanning:
            self.camera.release()
        
        # Clean up image references to free memory
        if hasattr(self, 'preview_label') and hasattr(self.preview_label, 'imgtk'):
            self.preview_label.imgtk = None
        
        if hasattr(self, 'last_detection_frame') and self.last_detection_frame is not None:
            del self.last_detection_frame
            self.last_detection_frame = None
        
        if hasattr(self, 'current_frame') and self.current_frame is not None:
            del self.current_frame
            self.current_frame = None
        
        # Clear gallery thumbnails
        if hasattr(self, 'gallery_thumbnails'):
            self.gallery_thumbnails.clear()
        
        # Clean up temporary files
        self.page_manager.cleanup_temp()
        
        self.root.destroy()


def main():
    """Main entry point for the application."""
    # Use TkinterDnD.Tk if available for drag-and-drop support
    if TKINTERDND_AVAILABLE:
        root = TkinterDnD.Tk()
    else:
        root = tk.Tk()
    
    app = SheetMusicScannerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

import tkinter as tk
from tkinter import filedialog, ttk
from PIL import Image, ImageTk
import cv2
import numpy as np
import time
from skimage.metrics import peak_signal_noise_ratio as psnr
from skimage.metrics import structural_similarity as ssim

class ImageResizeApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Image Resize Comparison")
        self.root.geometry("700x600")
        
        self.original_image = None
        self.scale_factor = tk.DoubleVar(value=1.5)
        self.photo_refs = []  # Keep references to prevent garbage collection
        
        self.setup_ui()
        
    def setup_ui(self):
        # Controls
        control_frame = tk.Frame(self.root, pady=10)
        control_frame.pack(fill=tk.X, padx=20)
        
        tk.Button(control_frame, text="Select Image", command=self.load_image, 
                 width=12).pack(side=tk.LEFT, padx=5)
        
        tk.Label(control_frame, text="Scale:").pack(side=tk.LEFT, padx=5)
        tk.Entry(control_frame, textvariable=self.scale_factor, 
                width=8).pack(side=tk.LEFT, padx=5)
        
        tk.Button(control_frame, text="Resize & Compare", command=self.resize_image, 
                 width=15).pack(side=tk.LEFT, padx=5)
        
        # Results area with scrollbar
        canvas_frame = tk.Frame(self.root)
        canvas_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        scrollbar = ttk.Scrollbar(canvas_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.canvas = tk.Canvas(canvas_frame, yscrollcommand=scrollbar.set)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.canvas.yview)
        
        self.results_frame = tk.Frame(self.canvas)
        self.canvas.create_window((0, 0), window=self.results_frame, anchor="nw")
        self.results_frame.bind("<Configure>", 
                               lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        
        # Initial message
        tk.Label(self.results_frame, text="Select an image to begin", 
                fg="gray", pady=50).pack()
        
    def load_image(self):
        path = filedialog.askopenfilename(
            filetypes=[("Images", "*.jpg *.jpeg *.png *.bmp *.tif")])
        
        if path:
            self.original_image = cv2.imread(path)
            self.original_image = cv2.cvtColor(self.original_image, cv2.COLOR_BGR2RGB)
            
            # Clear and show original
            for widget in self.results_frame.winfo_children():
                widget.destroy()
            
            h, w = self.original_image.shape[:2]
            tk.Label(self.results_frame, 
                    text=f"Image loaded: {w}x{h} pixels", 
                    font=("Arial", 10, "bold")).pack(pady=10)
    
    def resize_image(self):
        if self.original_image is None:
            return
        
        # Clear previous results
        for widget in self.results_frame.winfo_children():
            widget.destroy()
        
        scale = self.scale_factor.get()
        new_size = (int(self.original_image.shape[1] * scale),
                   int(self.original_image.shape[0] * scale))
        
        methods = [
            ("Nearest", cv2.INTER_NEAREST),
            ("Bilinear", cv2.INTER_LINEAR),
            ("Bicubic", cv2.INTER_CUBIC),
            ("Lanczos", cv2.INTER_LANCZOS4)
        ]
        
        if scale <= 1:
            methods.append(("Area", cv2.INTER_AREA))
        
        # Header
        tk.Label(self.results_frame, text="Results", 
                font=("Arial", 12, "bold")).pack(pady=10)
        
        # Process each method
        for name, method in methods:
            # Warm-up
            cv2.resize(self.original_image, new_size, interpolation=method)
            
            # Benchmark (10 iterations)
            times, psnr_vals, ssim_vals = [], [], []
            
            for _ in range(10):
                start = time.perf_counter()
                resized = cv2.resize(self.original_image, new_size, interpolation=method)
                times.append((time.perf_counter() - start) * 1000)
                
                # Quality metrics
                back = cv2.resize(resized, 
                                (self.original_image.shape[1], self.original_image.shape[0]),
                                interpolation=method)
                
                psnr_vals.append(psnr(self.original_image, back))
                ssim_vals.append(ssim(self.original_image, back, channel_axis=2))
            
            # Display result
            self.add_result(name, resized, np.mean(times), 
                          np.mean(psnr_vals), np.mean(ssim_vals))
    
    def add_result(self, name, image, time_ms, psnr_val, ssim_val):
        frame = tk.Frame(self.results_frame, relief=tk.RIDGE, bd=1)
        frame.pack(fill=tk.X, pady=5, padx=10)
        
        # Method name
        tk.Label(frame, text=name, font=("Arial", 10, "bold"), 
                width=12, anchor="w").pack(side=tk.LEFT, padx=10)
        
        # Metrics
        metrics = f"Time: {time_ms:.2f}ms  |  PSNR: {psnr_val:.2f}dB  |  SSIM: {ssim_val:.4f}"
        tk.Label(frame, text=metrics, fg="gray").pack(side=tk.LEFT, padx=10)
        
        # View button
        tk.Button(frame, text="View", 
                 command=lambda: self.show_image(image, name),
                 width=8).pack(side=tk.RIGHT, padx=10, pady=5)
    
    def show_image(self, image, name):
        window = tk.Toplevel(self.root)
        window.title(name)
        
        tk.Label(window, text=name, font=("Arial", 12, "bold")).pack(pady=10)
        
        img = Image.fromarray(image)
        img.thumbnail((800, 800))
        photo = ImageTk.PhotoImage(img)
        
        label = tk.Label(window, image=photo)
        label.image = photo
        label.pack(padx=20, pady=10)
        
        h, w = image.shape[:2]
        tk.Label(window, text=f"{w}x{h} pixels", fg="gray").pack(pady=5)

if __name__ == "__main__":
    root = tk.Tk()
    app = ImageResizeApp(root)
    root.mainloop()
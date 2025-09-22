import cv2
import pytesseract
from PIL import Image, ImageTk
import tkinter as tk
from tkinter import filedialog, scrolledtext, messagebox
import os

class BasicOCRApp:
    def __init__(self, root):
        self.root = root
        self.root.title("📝 Basic OCR Application")
        self.root.geometry("900x650")
        self.root.configure(bg="#f0f2f5")

        # Variables
        self.image_path = None
        self.image = None

        # UI
        self.create_ui()

    def create_ui(self):
        # Top button frame
        top_frame = tk.Frame(self.root, bg="#f0f2f5")
        top_frame.pack(fill=tk.X, padx=10, pady=10)

        btn_style = {"padx": 10, "pady": 5, "bd": 1, "font": ("Segoe UI", 10, "bold")}

        tk.Button(top_frame, text="📂 Open Image", bg="#4caf50", fg="white", command=self.open_image, **btn_style).pack(side=tk.LEFT, padx=5)
        tk.Button(top_frame, text="🧾 Extract Text", bg="#2196f3", fg="white", command=self.process_image, **btn_style).pack(side=tk.LEFT, padx=5)
        tk.Button(top_frame, text="💾 Save Text", bg="#ff9800", fg="white", command=self.save_text, **btn_style).pack(side=tk.LEFT, padx=5)
        tk.Button(top_frame, text="🗑️ Delete Image", bg="#f44336", fg="white", command=self.delete_image, **btn_style).pack(side=tk.LEFT, padx=5)

        # Main frame
        content_frame = tk.Frame(self.root, bg="#f0f2f5")
        content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # Image frame
        image_frame = tk.LabelFrame(content_frame, text="Image Preview", font=("Segoe UI", 10, "bold"), bg="white", fg="#333")
        image_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.image_label = tk.Label(image_frame, text="No image loaded", bg="white", anchor="center", fg="gray", font=("Segoe UI", 10))
        self.image_label.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Text frame
        text_frame = tk.LabelFrame(content_frame, text="Extracted Text", font=("Segoe UI", 10, "bold"), bg="white", fg="#333")
        text_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.text_area = scrolledtext.ScrolledText(text_frame, wrap=tk.WORD, font=("Segoe UI", 10))
        self.text_area.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Status bar
        self.status_var = tk.StringVar()
        self.status_var.set("Ready")
        status_bar = tk.Label(self.root, textvariable=self.status_var, bd=1, relief=tk.SUNKEN,
                              anchor=tk.W, bg="#e0e0e0", font=("Segoe UI", 9))
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    def open_image(self):
        file_types = [("Image files", "*.png;*.jpg;*.jpeg;*.bmp;*.tif;*.tiff"), ("All files", "*.*")]
        self.image_path = filedialog.askopenfilename(title="Select Image", filetypes=file_types)
        
        if self.image_path:
            try:
                self.image = cv2.imread(self.image_path)
                self.display_image()
                self.status_var.set(f"Loaded image: {os.path.basename(self.image_path)}")
            except Exception as e:
                messagebox.showerror("Error", f"Could not open image: {str(e)}")

    def display_image(self):
        if self.image is not None:
            img_rgb = cv2.cvtColor(self.image, cv2.COLOR_BGR2RGB)
            h, w = img_rgb.shape[:2]
            max_size = 400

            if h > max_size or w > max_size:
                scale = min(max_size / h, max_size / w)
                img_rgb = cv2.resize(img_rgb, (int(w * scale), int(h * scale)))

            img_pil = Image.fromarray(img_rgb)
            img_tk = ImageTk.PhotoImage(image=img_pil)

            self.image_label.config(image=img_tk, text="")
            self.image_label.image = img_tk

    def process_image(self):
        if self.image is None:
            messagebox.showinfo("Info", "Please open an image first.")
            return

        try:
            self.status_var.set("Processing image...")
            self.root.update()

            gray = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)
            extracted_text = pytesseract.image_to_string(gray)

            self.text_area.delete(1.0, tk.END)
            self.text_area.insert(tk.END, extracted_text)
            self.status_var.set("Text extraction completed")
        except Exception as e:
            messagebox.showerror("Error", f"OCR processing failed: {str(e)}")
            self.status_var.set("Text extraction failed")

    def save_text(self):
        if not self.text_area.get(1.0, tk.END).strip():
            messagebox.showinfo("Info", "No text to save.")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )

        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as file:
                    file.write(self.text_area.get(1.0, tk.END))
                self.status_var.set(f"Text saved to {os.path.basename(file_path)}")
            except Exception as e:
                messagebox.showerror("Error", f"Could not save file: {str(e)}")

    def delete_image(self):
        self.image = None
        self.image_path = None
        self.image_label.config(image="", text="No image loaded", fg="gray")
        self.image_label.image = None
        self.text_area.delete(1.0, tk.END)
        self.status_var.set("Image and text cleared.")

if __name__ == "__main__":
    # Set path to Tesseract if required
    pytesseract.pytesseract.tesseract_cmd = r"C:\Users\User\AppData\Local\Programs\Tesseract-OCR\tesseract.exe"
    
    root = tk.Tk()
    app = BasicOCRApp(root)
    root.mainloop()

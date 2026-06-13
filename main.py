import customtkinter as ctk
from tkinter import filedialog, messagebox
from PIL import Image
import os
import threading
from image_processor import process_image

# إعداد المظهر
ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("ID Photo Adjuster - ضابط صور الهوية")
        self.geometry("650x850")
        self.minsize(600, 800)
        
        self.current_image_path = None

        # خط مخصص للواجهة
        self.font_title = ctk.CTkFont(family="Arial", size=24, weight="bold")
        self.font_text = ctk.CTkFont(family="Arial", size=16)

        self.setup_ui()

    def setup_ui(self):
        self.title_label = ctk.CTkLabel(self, text="تجهيز صور الهوية والمستندات", font=self.font_title)
        self.title_label.pack(pady=15)

        # Options Frame
        self.options_frame = ctk.CTkFrame(self)
        self.options_frame.pack(pady=10, padx=20, fill="x")
        
        # Dimensions and Color Row
        self.row1_frame = ctk.CTkFrame(self.options_frame, fg_color="transparent")
        self.row1_frame.pack(fill="x", pady=10, padx=10)
        
        self.preset_label = ctk.CTkLabel(self.row1_frame, text="وجهة الصورة (المقاس):", font=self.font_text)
        self.preset_label.pack(side="right", padx=10)
        
        self.preset_var = ctk.StringVar(value="أبشر (480x640)")
        self.preset_dropdown = ctk.CTkOptionMenu(self.row1_frame, values=["أبشر (480x640)", "تأشيرة أمريكية (600x600)", "تأشيرة أوروبية شنغن (413x531)"], variable=self.preset_var, font=self.font_text)
        self.preset_dropdown.pack(side="right", padx=10)
        
        self.color_label = ctk.CTkLabel(self.row1_frame, text="لون الخلفية:", font=self.font_text)
        self.color_label.pack(side="right", padx=10)
        
        self.color_var = ctk.StringVar(value="أبيض")
        self.color_dropdown = ctk.CTkOptionMenu(self.row1_frame, values=["أبيض", "أزرق", "رمادي"], variable=self.color_var, font=self.font_text)
        self.color_dropdown.pack(side="right", padx=10)

        # Basic processing checkboxes
        self.row2_frame = ctk.CTkFrame(self.options_frame, fg_color="transparent")
        self.row2_frame.pack(fill="x", pady=10, padx=10)
        
        self.remove_bg_var = ctk.BooleanVar(value=True)
        self.smart_crop_var = ctk.BooleanVar(value=True)
        
        self.bg_checkbox = ctk.CTkCheckBox(self.row2_frame, text="إزالة وتغيير الخلفية", variable=self.remove_bg_var, font=self.font_text)
        self.bg_checkbox.pack(side="right", padx=15)
        
        self.crop_checkbox = ctk.CTkCheckBox(self.row2_frame, text="قص وتوسيط ذكي", variable=self.smart_crop_var, font=self.font_text)
        self.crop_checkbox.pack(side="right", padx=15)

        # Enhancement checkboxes
        self.row3_frame = ctk.CTkFrame(self.options_frame, fg_color="transparent")
        self.row3_frame.pack(fill="x", pady=10, padx=10)
        
        self.auto_enhance_var = ctk.BooleanVar(value=False)
        self.sharpen_var = ctk.BooleanVar(value=False)
        self.reduce_shadows_var = ctk.BooleanVar(value=False)

        self.enhance_checkbox = ctk.CTkCheckBox(self.row3_frame, text="تحسين الإضاءة التلقائي", variable=self.auto_enhance_var, font=self.font_text)
        self.enhance_checkbox.pack(side="right", padx=10)
        
        self.sharpen_checkbox = ctk.CTkCheckBox(self.row3_frame, text="توضيح الملامح (الحدة)", variable=self.sharpen_var, font=self.font_text)
        self.sharpen_checkbox.pack(side="right", padx=10)
        
        self.shadow_checkbox = ctk.CTkCheckBox(self.row3_frame, text="تقليل ظلال الوجه", variable=self.reduce_shadows_var, font=self.font_text)
        self.shadow_checkbox.pack(side="right", padx=10)

        # Image Selection
        self.select_btn = ctk.CTkButton(self, text="اختيار الصورة", font=self.font_text, command=self.load_image)
        self.select_btn.pack(pady=15)

        # Preview
        self.preview_frame = ctk.CTkFrame(self, width=240, height=320)
        self.preview_frame.pack(pady=10)
        self.preview_frame.pack_propagate(False)
        
        self.image_label = ctk.CTkLabel(self.preview_frame, text="لا توجد صورة", font=self.font_text)
        self.image_label.pack(expand=True, fill="both")

        self.process_btn = ctk.CTkButton(self, text="ضبط وحفظ الصورة", font=self.font_text, command=self.start_processing, state="disabled", fg_color="green", hover_color="darkgreen")
        self.process_btn.pack(pady=20)

    def load_image(self):
        file_path = filedialog.askopenfilename(
            title="اختر صورة",
            filetypes=[("Image Files", "*.jpg *.jpeg *.png *.bmp")]
        )
        if file_path:
            self.current_image_path = file_path
            self.show_preview(file_path)
            self.process_btn.configure(state="normal")

    def show_preview(self, path):
        try:
            img = Image.open(path)
            # Adjust preview based on image ratio
            img.thumbnail((240, 320))
            ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=img.size)
            self.image_label.configure(image=ctk_img, text="")
            self.image_label.image = ctk_img
        except Exception as e:
            messagebox.showerror("خطأ", "لا يمكن قراءة الصورة.")

    def start_processing(self):
        if not self.current_image_path:
            return

        save_path = filedialog.asksaveasfilename(
            title="حفظ الصورة",
            defaultextension=".jpg",
            initialfile="ID_Photo_Ready.jpg",
            filetypes=[("JPEG files", "*.jpg")]
        )

        if save_path:
            self.process_btn.configure(state="disabled", text="جاري المعالجة...")
            threading.Thread(target=self.process_and_save, args=(save_path,)).start()

    def process_and_save(self, save_path):
        remove_bg = self.remove_bg_var.get()
        use_smart_crop = self.smart_crop_var.get()
        auto_enhance = self.auto_enhance_var.get()
        sharpen = self.sharpen_var.get()
        reduce_shadows = self.reduce_shadows_var.get()
        
        preset = self.preset_var.get()
        color_str = self.color_var.get()
        
        if "480x640" in preset:
            tw, th = 480, 640
        elif "600x600" in preset:
            tw, th = 600, 600
        elif "413x531" in preset:
            tw, th = 413, 531
        else:
            tw, th = 480, 640
            
        if color_str == "أبيض":
            bg_color = (255, 255, 255)
        elif color_str == "أزرق":
            bg_color = (0, 102, 204) # standard visa blue
        elif color_str == "رمادي":
            bg_color = (192, 192, 192)
        else:
            bg_color = (255, 255, 255)
        
        success, msg = process_image(
            self.current_image_path, 
            save_path, 
            remove_bg=remove_bg, 
            use_smart_crop=use_smart_crop,
            target_width=tw,
            target_height=th,
            bg_color=bg_color,
            auto_enhance=auto_enhance,
            sharpen=sharpen,
            reduce_shadows=reduce_shadows
        )
        
        self.after(0, self.on_process_complete, success, msg, save_path)
        
    def on_process_complete(self, success, msg, save_path):
        self.process_btn.configure(state="normal", text="ضبط وحفظ الصورة")
        if success:
            self.show_preview(save_path)
            file_size_kb = os.path.getsize(save_path) / 1024
            messagebox.showinfo("نجاح", f"{msg}\nحجم الملف النهائي: {file_size_kb:.2f} KB")
        else:
            messagebox.showerror("خطأ", msg)

if __name__ == "__main__":
    app = App()
    app.mainloop()

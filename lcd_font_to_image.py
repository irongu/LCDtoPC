import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
import re

class LCDFontToImage:
    def __init__(self, root):
        self.root = root
        self.root.title("LCD字模转图片工具")
        self.root.geometry("1000x600")
        
        self.main_frame = ttk.Frame(self.root, padding="10")
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        self.input_frame = ttk.LabelFrame(self.main_frame, text="字模代码", padding="10")
        self.input_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 10))
        
        self.code_text = tk.Text(self.input_frame, wrap=tk.WORD, width=50, height=20)
        self.code_text.pack(fill=tk.BOTH, expand=True)
        
        self.output_frame = ttk.LabelFrame(self.main_frame, text="图片预览", padding="10")
        self.output_frame.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.image_label = ttk.Label(self.output_frame, text="请输入字模代码并点击转换", width=40, relief=tk.SUNKEN)
        self.image_label.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        self.settings_frame = ttk.LabelFrame(self.output_frame, text="图片设置")
        self.settings_frame.pack(fill=tk.X, pady=(0, 10))
        
        # 宽度、高度和反色选项
        ttk.Label(self.settings_frame, text="宽度:").grid(row=0, column=0, padx=(0, 5))
        self.width_var = tk.StringVar(value="16")
        self.width_entry = ttk.Entry(self.settings_frame, textvariable=self.width_var, width=10)
        self.width_entry.grid(row=0, column=1, padx=(0, 15))
        
        ttk.Label(self.settings_frame, text="高度:").grid(row=0, column=2, padx=(0, 5))
        self.height_var = tk.StringVar(value="16")
        self.height_entry = ttk.Entry(self.settings_frame, textvariable=self.height_var, width=10)
        self.height_entry.grid(row=0, column=3, padx=(0, 15))
        
        # 反色选项
        self.invert_var = tk.BooleanVar(value=False)
        self.invert_check = ttk.Checkbutton(self.settings_frame, text="反色", variable=self.invert_var)
        self.invert_check.grid(row=0, column=4, padx=(0, 15))
        
        # 取模方式设置
        ttk.Label(self.settings_frame, text="取模方式:").grid(row=1, column=0, padx=(0, 5), sticky=tk.W)
        self.mode_var = tk.StringVar(value="行列式")
        
        self.mode_frame = ttk.Frame(self.settings_frame)
        self.mode_frame.grid(row=1, column=1, columnspan=4, sticky=tk.W)
        
        modes = ["逐列式", "逐行式", "列行式", "行列式"]
        for i, mode in enumerate(modes):
            ttk.Radiobutton(self.mode_frame, text=mode, variable=self.mode_var, value=mode).grid(row=0, column=i, padx=(0, 5))
        
        # 按钮区域
        self.button_frame = ttk.Frame(self.output_frame)
        self.button_frame.pack(fill=tk.X)
        
        self.convert_btn = ttk.Button(self.button_frame, text="转换", command=self.convert)
        self.convert_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        self.save_btn = ttk.Button(self.button_frame, text="保存图片", command=self.save_image)
        self.save_btn.pack(side=tk.LEFT)
        
        self.main_frame.columnconfigure(0, weight=1)
        self.main_frame.columnconfigure(1, weight=1)
        self.main_frame.rowconfigure(0, weight=1)
        
        self.current_image = None
    
    def parse_code(self, code):
        """解析字模代码，提取十六进制数值"""
        hex_values = re.findall(r'0x[0-9a-fA-F]+', code)
        return [int(hv, 16) for hv in hex_values]
    
    def generate_image(self, hex_data, width, height, mode="行列式", invert=False):
        """根据字模数据生成图片
        
        支持四种取模方式：
        - 逐列式：从第一列开始向下每取8个点作为一个字节，取模顺序从低到高
        - 逐行式：从第一行开始向右每取8个点作为一个字节，取模顺序从低到高
        - 列行式：按8×8块处理，先处理一个块的所有列，每列向下取8个点作为一个字节
        - 行列式：按8×8块处理，先处理一个块的所有行，每行向右取8个点作为一个字节
        
        参数:
        - invert: 是否进行反色处理
        """
        img = Image.new('1', (width, height), color=255)
        pixels = img.load()
        index = 0
        
        if mode == "逐行式":
            for y in range(height):
                for x in range(0, width, 8):
                    if index >= len(hex_data):
                        break
                    byte = hex_data[index]
                    index += 1
                    
                    for bit in range(8):
                        if x + bit < width:
                            pixels[x + bit, y] = 0 if (byte & (1 << bit)) else 255
                            
        elif mode == "逐列式":
            for x in range(width):
                for y in range(0, height, 8):
                    if index >= len(hex_data):
                        break
                    byte = hex_data[index]
                    index += 1
                    
                    for bit in range(8):
                        if y + bit < height:
                            pixels[x, y + bit] = 0 if (byte & (1 << bit)) else 255
                            
        elif mode == "列行式":
            block_width = 8
            block_height = 8
            
            for block_y in range(0, height, block_height):
                for block_x in range(0, width, block_width):
                    for x_offset in range(block_width):
                        x = block_x + x_offset
                        if x >= width:
                            continue
                            
                        if index >= len(hex_data):
                            break
                        byte = hex_data[index]
                        index += 1
                        
                        for bit in range(block_height):
                            y = block_y + bit
                            if y < height:
                                pixels[x, y] = 0 if (byte & (1 << bit)) else 255
                          
        else:  # 行列式（默认）
            block_width = 8
            block_height = 8
            
            for block_y in range(0, height, block_height):
                for block_x in range(0, width, block_width):
                    for y_offset in range(block_height):
                        y = block_y + y_offset
                        if y >= height:
                            continue
                            
                        if index >= len(hex_data):
                            break
                        byte = hex_data[index]
                        index += 1
                        
                        for bit in range(block_width):
                            x = block_x + bit
                            if x < width:
                                pixels[x, y] = 0 if (byte & (1 << bit)) else 255
        
        if invert:
            img = img.point(lambda x: 0 if x else 255, mode='1')
        
        return img
    
    def convert(self):
        """转换字模代码为图片"""
        code = self.code_text.get("1.0", tk.END)
        
        hex_data = self.parse_code(code)
        if not hex_data:
            tk.messagebox.showerror("错误", "未找到有效的字模代码")
            return
        
        try:
            width = int(self.width_var.get())
            height = int(self.height_var.get())
        except ValueError:
            tk.messagebox.showerror("错误", "宽度和高度必须为整数")
            return
        
        try:
            mode = self.mode_var.get()
            invert = self.invert_var.get()
            self.current_image = self.generate_image(hex_data, width, height, mode, invert)
            
            self.display_image()
        except Exception as e:
            tk.messagebox.showerror("错误", f"生成图片失败: {str(e)}")
    
    def display_image(self):
        """在预览窗显示图片"""
        if self.current_image:
            orig_width, orig_height = self.current_image.width, self.current_image.height
            
            scale_factor = 10
            new_width = orig_width * scale_factor
            new_height = orig_height * scale_factor
            
            max_size = 300
            if new_width > max_size or new_height > max_size:
                scale = max_size / max(new_width, new_height)
                new_width = int(new_width * scale)
                new_height = int(new_height * scale)
            
            resized_image = self.current_image.resize((new_width, new_height), Image.Resampling.NEAREST)
            
            photo = ImageTk.PhotoImage(resized_image)
            
            self.image_label.config(image=photo, text="", width=new_width)
            self.image_label.image = photo  
            
            self.image_label.pack_configure(fill=tk.BOTH, expand=True, pady=(0, 10))
    
    def save_image(self):
        """保存图片到本地"""
        if not self.current_image:
            tk.messagebox.showerror("错误", "没有可保存的图片")
            return
        
        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG图片", "*.png"), ("BMP图片", "*.bmp"), ("所有文件", "*.*")]
        )
        
        if file_path:
            try:
                self.current_image.save(file_path)
                tk.messagebox.showinfo("成功", f"图片已保存到 {file_path}")
            except Exception as e:
                tk.messagebox.showerror("错误", f"保存图片失败: {str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = LCDFontToImage(root)
    root.mainloop()
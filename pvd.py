import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image
import numpy as np

class PVDSteganography:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("PVD Image Steganography")
        self.root.geometry("600x500")
        
        # PVD range table - based on human vision sensitivity
        self.range_table = [
            (0, 7, 3),      # Range 0: differences 0-7, can embed 3 bits
            (8, 15, 3),     # Range 1: differences 8-15, can embed 3 bits
            (16, 31, 4),    # Range 2: differences 16-31, can embed 4 bits
            (32, 63, 5),    # Range 3: differences 32-63, can embed 5 bits
            (64, 127, 6),   # Range 4: differences 64-127, can embed 6 bits
            (128, 255, 7)   # Range 5: differences 128-255, can embed 7 bits
        ]
        
        # Variables
        self.input_text = tk.StringVar()
        self.input_image_path = tk.StringVar()
        self.output_file_name = tk.StringVar()
        self.decode_image_path = tk.StringVar()
        self.decoded_message = tk.StringVar()
        
        self.create_widgets()
    
    def get_range_index(self, diff):
        """Get the range index for a given difference value"""
        abs_diff = abs(diff)
        for i, (lower, upper, bits) in enumerate(self.range_table):
            if lower <= abs_diff <= upper:
                return i
        return len(self.range_table) - 1
    
    def get_embeddable_bits(self, diff):
        """Get number of bits that can be embedded for a given difference"""
        range_idx = self.get_range_index(diff)
        return self.range_table[range_idx][2]
    
    def encode_text_to_image(self, image_path, text, output_path):
        """Encode text into image using PVD steganography"""
        try:
            img = Image.open(image_path).convert('RGB')
            img_array = np.array(img)
            height, width, channels = img_array.shape
            
            # Add delimiter to mark end of text
            text += '###'
            binary_text = ''.join([format(ord(char), '08b') for char in text])
            
            data_index = 0
            embedded_pixels = []
            
            # Process image in 2-pixel blocks (horizontal pairs)
            for y in range(height):
                for x in range(0, width - 1, 2):  # Process pairs of pixels
                    if data_index >= len(binary_text):
                        break
                    
                    # Get pixel pair from red channel
                    pixel1 = img_array[y, x, 0]
                    pixel2 = img_array[y, x + 1, 0]
                    
                    # Calculate difference
                    diff = pixel2 - pixel1
                    abs_diff = abs(diff)
                    
                    # Get range information
                    range_idx = self.get_range_index(abs_diff)
                    lower, upper, embeddable_bits = self.range_table[range_idx]
                    
                    # Check if we have enough data to embed
                    if data_index + embeddable_bits > len(binary_text):
                        embeddable_bits = len(binary_text) - data_index
                    
                    if embeddable_bits > 0:
                        # Extract secret bits to embed
                        secret_bits = binary_text[data_index:data_index + embeddable_bits]
                        secret_value = int(secret_bits, 2) if secret_bits else 0
                        
                        # Calculate new difference
                        new_diff = lower + secret_value
                        if diff < 0:
                            new_diff = -new_diff
                        
                        # Calculate new pixel values
                        new_pixel2 = pixel1 + new_diff
                        
                        # Ensure pixel values stay within valid range [0, 255]
                        if new_pixel2 < 0:
                            new_pixel1 = pixel1 + new_pixel2
                            new_pixel2 = 0
                            if new_pixel1 < 0:
                                new_pixel1 = 0
                                new_pixel2 = new_diff
                        elif new_pixel2 > 255:
                            new_pixel1 = pixel1 - (new_pixel2 - 255)
                            new_pixel2 = 255
                            if new_pixel1 < 0:
                                new_pixel1 = 0
                                new_pixel2 = 255 - new_diff
                        else:
                            new_pixel1 = pixel1
                        
                        # Update image array
                        img_array[y, x, 0] = new_pixel1
                        img_array[y, x + 1, 0] = new_pixel2
                        
                        data_index += embeddable_bits
                        embedded_pixels.append((x, y, embeddable_bits))
                
                if data_index >= len(binary_text):
                    break
            
            # Save the modified image
            result_img = Image.fromarray(img_array, 'RGB')
            result_img.save(output_path, 'PNG')
            
            return True
            
        except Exception as e:
            messagebox.showerror("Error", f"Encoding failed: {str(e)}")
            return False
    
    def decode_text_from_image(self, image_path):
        """Decode text from image using PVD steganography"""
        try:
            img = Image.open(image_path).convert('RGB')
            img_array = np.array(img)
            height, width, channels = img_array.shape
            
            binary_text = ""
            
            # Process image in 2-pixel blocks (horizontal pairs)
            for y in range(height):
                for x in range(0, width - 1, 2):
                    # Get pixel pair from red channel
                    pixel1 = img_array[y, x, 0]
                    pixel2 = img_array[y, x + 1, 0]
                    
                    # Calculate difference
                    diff = pixel2 - pixel1
                    abs_diff = abs(diff)
                    
                    # Get range information
                    range_idx = self.get_range_index(abs_diff)
                    lower, upper, embeddable_bits = self.range_table[range_idx]
                    
                    # Extract secret value
                    secret_value = abs_diff - lower
                    
                    # Convert to binary and pad with zeros
                    secret_bits = format(secret_value, f'0{embeddable_bits}b')
                    binary_text += secret_bits
            
            # Convert binary to text
            decoded_text = ""
            for i in range(0, len(binary_text), 8):
                byte = binary_text[i:i+8]
                if len(byte) == 8:
                    try:
                        char = chr(int(byte, 2))
                        decoded_text += char
                        # Check for delimiter
                        if decoded_text.endswith('###'):
                            return decoded_text[:-3]
                    except ValueError:
                        continue
            
            return decoded_text
            
        except Exception as e:
            messagebox.showerror("Error", f"Decoding failed: {str(e)}")
            return ""
    
    def browse_encode_image(self):
        """Browse for image file to encode"""
        file_path = filedialog.askopenfilename(
            title="Select Image File",
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp")]
        )
        if file_path:
            self.input_image_path.set(file_path)
    
    def browse_decode_image(self):
        """Browse for image file to decode"""
        file_path = filedialog.askopenfilename(
            title="Select Encoded Image File",
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp")]
        )
        if file_path:
            self.decode_image_path.set(file_path)
    
    def encode_message(self):
        """Encode message into image"""
        text = self.input_text.get()
        image_path = self.input_image_path.get()
        output_path = self.output_file_name.get()

        if not text:
            messagebox.showerror("Error", "Please enter text to hide")
            return
        
        if not image_path:
            messagebox.showerror("Error", "Please select an image file")
            return
        
        if not output_path:
            messagebox.showerror("Error", "Please enter output file name")
            return

        # Ensure output file has .png extension
        if not output_path.lower().endswith('.png'):
            output_path += '.png'

        success = self.encode_text_to_image(image_path, text, output_path)
        if success:
            messagebox.showinfo("Success", f"Message encoded using PVD and saved to {output_path}")
            # Clear input fields
            self.input_text.set("")
            self.input_image_path.set("")
            self.output_file_name.set("")
    
    def decode_message(self):
        """Decode message from image"""
        image_path = self.decode_image_path.get()
        
        if not image_path:
            messagebox.showerror("Error", "Please select an encoded image file")
            return
        
        decoded_text = self.decode_text_from_image(image_path)
        if decoded_text:
            self.decoded_message.set(decoded_text)
            messagebox.showinfo("Success", "Message decoded successfully using PVD!")
        else:
            messagebox.showwarning("Warning", "No hidden message found or decoding failed")
    
    def create_widgets(self):
        """Create and arrange GUI widgets"""
        # Create notebook for tabs
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Encode tab
        encode_frame = ttk.Frame(notebook)
        notebook.add(encode_frame, text="Encode Message (PVD)")
        
        # Decode tab
        decode_frame = ttk.Frame(notebook)
        notebook.add(decode_frame, text="Decode Message (PVD)")
        
        # Info tab
        info_frame = ttk.Frame(notebook)
        notebook.add(info_frame, text="PVD Information")
        
        # Encode tab widgets
        tk.Label(encode_frame, text="Enter text to hide:", font=("Arial", 12)).pack(pady=5)
        text_entry = tk.Text(encode_frame, height=4, width=60)
        text_entry.pack(pady=5)
        text_entry.bind('<KeyRelease>', lambda e: self.input_text.set(text_entry.get("1.0", tk.END).strip()))

        tk.Label(encode_frame, text="Select image file:", font=("Arial", 12)).pack(pady=(20, 5))
        image_frame = tk.Frame(encode_frame)
        image_frame.pack(pady=5)
        tk.Entry(image_frame, textvariable=self.input_image_path, width=50, state='readonly').pack(side=tk.LEFT, padx=(0, 5))
        tk.Button(image_frame, text="Browse", command=self.browse_encode_image).pack(side=tk.LEFT)

        tk.Label(encode_frame, text="Output file name:", font=("Arial", 12)).pack(pady=(20, 5))
        tk.Entry(encode_frame, textvariable=self.output_file_name, width=50).pack(pady=5)
        tk.Label(encode_frame, text="(Extension .png will be added automatically)", font=("Arial", 9), fg="gray").pack()

        tk.Button(encode_frame, text="Encode Message (PVD)", command=self.encode_message, 
                 bg="#4CAF50", fg="white", font=("Arial", 12), pady=5).pack(pady=20)

        # Decode tab widgets
        tk.Label(decode_frame, text="Select encoded image file:", font=("Arial", 12)).pack(pady=5)
        decode_image_frame = tk.Frame(decode_frame)
        decode_image_frame.pack(pady=5)
        tk.Entry(decode_image_frame, textvariable=self.decode_image_path, width=50, state='readonly').pack(side=tk.LEFT, padx=(0, 5))
        tk.Button(decode_image_frame, text="Browse", command=self.browse_decode_image).pack(side=tk.LEFT)

        tk.Button(decode_frame, text="Decode Message (PVD)", command=self.decode_message,
                 bg="#2196F3", fg="white", font=("Arial", 12), pady=5).pack(pady=20)

        tk.Label(decode_frame, text="Decoded message:", font=("Arial", 12)).pack(pady=(20, 5))
        decoded_text = tk.Text(decode_frame, height=6, width=60, state='normal')
        decoded_text.pack(pady=5)
        
        # Info tab widgets
        info_text = """
        Pixel Value Differencing (PVD) Steganography Information:
        
        PVD is an advanced steganographic technique that embeds secret data based on the 
        difference between consecutive pixel pairs. This method offers several advantages:
        
        • Higher embedding capacity compared to LSB
        • Better resistance to statistical attacks
        • Adaptive embedding based on image characteristics
        • Maintains better image quality in edge regions
        
        Range Table Used:
        • Differences 0-7: Can embed 3 bits
        • Differences 8-15: Can embed 3 bits  
        • Differences 16-31: Can embed 4 bits
        • Differences 32-63: Can embed 5 bits
        • Differences 64-127: Can embed 6 bits
        • Differences 128-255: Can embed 7 bits
        
        The algorithm processes pixel pairs horizontally and uses the red channel
        for embedding data. Edge regions (high differences) can hide more data
        while smooth regions (low differences) hide less, making detection harder.
        """
        
        info_label = tk.Text(info_frame, wrap=tk.WORD, height=20, width=70)
        info_label.pack(pady=10, padx=10, fill='both', expand=True)
        info_label.insert('1.0', info_text)
        info_label.config(state='disabled')
        
        # Bind decoded message to text widget
        def update_decoded_text(*args):
            decoded_text.delete("1.0", tk.END)
            decoded_text.insert("1.0", self.decoded_message.get())
        
        self.decoded_message.trace('w', update_decoded_text)
    
    def run(self):
        """Start the GUI application"""
        self.root.mainloop()

# Create and run the application
if __name__ == "__main__":
    app = PVDSteganography()
    app.run()

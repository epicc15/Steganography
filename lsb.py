import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image

class LSBSteganography:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("LSB Image Steganography")
        self.root.geometry("600x500")
        
        # Variables
        self.input_text = tk.StringVar()
        self.input_image_path = tk.StringVar()
        self.output_file_name = tk.StringVar()
        self.decode_image_path = tk.StringVar()
        self.decoded_message = tk.StringVar()
        
        self.create_widgets()
    
    def encode_text_to_image(self, image_path, text, output_path):
        """Encode text into image using LSB steganography"""
        try:
            img = Image.open(image_path)
            encoded_img = img.copy()
            width, height = img.size
            pixels = encoded_img.load()

            # Add delimiter to mark end of text
            text += '###'
            binary_text = ''.join([format(ord(char), '08b') for char in text])

            data_index = 0
            for y in range(height):
                for x in range(width):
                    if data_index < len(binary_text):
                        r, g, b = pixels[x, y]
                        # Modify the LSB of the red channel
                        new_r = (r & ~1) | int(binary_text[data_index])
                        pixels[x, y] = (new_r, g, b)
                        data_index += 1
                    else:
                        encoded_img.save(output_path)
                        return True
            
            encoded_img.save(output_path)
            return True
        except Exception as e:
            messagebox.showerror("Error", f"Encoding failed: {str(e)}")
            return False
    
    def decode_text_from_image(self, image_path):
        """Decode text from image using LSB steganography"""
        try:
            img = Image.open(image_path)
            width, height = img.size
            pixels = img.load()

            binary_text = ""
            for y in range(height):
                for x in range(width):
                    r, g, b = pixels[x, y]
                    # Extract LSB from red channel
                    binary_text += str(r & 1)

            # Convert binary to text
            decoded_text = ""
            for i in range(0, len(binary_text), 8):
                byte = binary_text[i:i+8]
                if len(byte) == 8:
                    char = chr(int(byte, 2))
                    decoded_text += char
                    # Check for delimiter
                    if decoded_text.endswith('###'):
                        return decoded_text[:-3]
            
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
            messagebox.showinfo("Success", f"Message encoded and saved to {output_path}")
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
            messagebox.showinfo("Success", "Message decoded successfully!")
        else:
            messagebox.showwarning("Warning", "No hidden message found or decoding failed")
    
    def create_widgets(self):
        """Create and arrange GUI widgets"""
        # Create notebook for tabs
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Encode tab
        encode_frame = ttk.Frame(notebook)
        notebook.add(encode_frame, text="Encode Message")
        
        # Decode tab
        decode_frame = ttk.Frame(notebook)
        notebook.add(decode_frame, text="Decode Message")
        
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

        tk.Button(encode_frame, text="Encode Message", command=self.encode_message, 
                 bg="#4CAF50", fg="white", font=("Arial", 12), pady=5).pack(pady=20)

        # Decode tab widgets
        tk.Label(decode_frame, text="Select encoded image file:", font=("Arial", 12)).pack(pady=5)
        decode_image_frame = tk.Frame(decode_frame)
        decode_image_frame.pack(pady=5)
        tk.Entry(decode_image_frame, textvariable=self.decode_image_path, width=50, state='readonly').pack(side=tk.LEFT, padx=(0, 5))
        tk.Button(decode_image_frame, text="Browse", command=self.browse_decode_image).pack(side=tk.LEFT)

        tk.Button(decode_frame, text="Decode Message", command=self.decode_message,
                 bg="#2196F3", fg="white", font=("Arial", 12), pady=5).pack(pady=20)

        tk.Label(decode_frame, text="Decoded message:", font=("Arial", 12)).pack(pady=(20, 5))
        decoded_text = tk.Text(decode_frame, height=6, width=60, state='normal')
        decoded_text.pack(pady=5)
        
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
    app = LSBSteganography()
    app.run()

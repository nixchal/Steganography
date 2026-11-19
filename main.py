import cv2
import numpy as np
from tkinter import Tk, filedialog, Label, Entry, Button, Text, END
from cryptography.fernet import Fernet
import customtkinter as ctk
import base64


# --- Utility Functions ---
def generate_key(password):
    """Generate a Fernet encryption key based on the user's password."""
    password = password.encode('utf-8')
    return Fernet(base64.urlsafe_b64encode(password.ljust(32)[:32]))

def encrypt_message(message, key):
    """Encrypt the message using the provided key."""
    return key.encrypt(message.encode('utf-8'))

def decrypt_message(encrypted_message, key):
    """Decrypt the message using the provided key."""
    return key.decrypt(encrypted_message).decode('utf-8')

def hide_message(image, message):
    """Embed a message into the image using LSB steganography."""
    binary_msg = ''.join([format(ord(char), '08b') for char in message]) + '1111111111111110'
    data_index = 0
    img_data = image.flatten()
    
    for i in range(len(img_data)):
        if data_index < len(binary_msg):
            img_data[i] = (img_data[i] & 254) | int(binary_msg[data_index])
            data_index += 1
    return img_data.reshape(image.shape)

def extract_message(image):
    """Extract the hidden message from the image."""
    binary_data = ''
    for pixel in image.flatten():
        binary_data += str(pixel & 1)
        if binary_data[-16:] == '1111111111111110':
            break
    return ''.join([chr(int(binary_data[i:i + 8], 2)) for i in range(0, len(binary_data) - 16, 8)])

# --- GUI Functions ---
def open_image():
    """Open an image file and display its path."""
    global image_path
    image_path = filedialog.askopenfilename(filetypes=[("Image Files", "*.png *.jpg *.jpeg")])
    lbl_status.config(text=f"Selected Image: {image_path.split('/')[-1]}")

def encode_message():
    """Encode a message into the selected image."""
    if not image_path:
        lbl_status.config(text="No image selected!")
        return
    
    image = cv2.imread(image_path)
    message = txt_message.get("1.0", END).strip()
    password = txt_password.get().strip()

    if not message or not password:
        lbl_status.config(text="Message and password cannot be empty!")
        return

    key = generate_key(password)
    encrypted_message = encrypt_message(message, key)
    encoded_image = hide_message(image, encrypted_message.decode('utf-8'))
    
    save_path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("Image Files", "*.png")])
    if save_path:
        cv2.imwrite(save_path, encoded_image)
        lbl_status.config(text=f"Message encoded and saved to {save_path.split('/')[-1]}")

def decode_message():
    """Decode and display the hidden message from an image."""
    if not image_path:
        lbl_status.config(text="No image selected!")
        return
    
    image = cv2.imread(image_path)
    password = txt_password.get().strip()

    if not password:
        lbl_status.config(text="Password cannot be empty!")
        return

    key = generate_key(password)
    try:
        encrypted_message = extract_message(image)
        decrypted_message = decrypt_message(encrypted_message.encode('utf-8'), key)
        lbl_status.config(text="Message decoded successfully!")
        txt_message.delete("1.0", END)
        txt_message.insert(END, decrypted_message)
    except Exception as e:
        lbl_status.config(text=f"Failed to decode message: {str(e)}")

# --- GUI Setup ---
app = ctk.CTk()
app.title("Steganography App")
app.geometry("600x400")

image_path = None

# Labels and Inputs
lbl_instruction = Label(app, text="Select an image, enter your message and password.", font=("Arial", 12))
lbl_instruction.pack(pady=10)

btn_open = Button(app, text="Open Image", command=open_image)
btn_open.pack(pady=5)

lbl_status = Label(app, text="No image selected", fg="red", font=("Arial", 10))
lbl_status.pack(pady=5)

txt_message = Text(app, height=5, width=50)
txt_message.pack(pady=10)
txt_message.insert(END, "Enter your message here...")

lbl_password = Label(app, text="Password:", font=("Arial", 10))
lbl_password.pack(pady=5)

txt_password = Entry(app, show="*", width=30)
txt_password.pack(pady=5)

# Buttons
btn_encode = Button(app, text="Encode Message", command=encode_message)
btn_encode.pack(pady=5)

btn_decode = Button(app, text="Decode Message", command=decode_message)
btn_decode.pack(pady=5)

app.mainloop()


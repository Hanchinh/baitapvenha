import customtkinter as ctk
import socket
import threading
from queue import Queue
from Crypto.Cipher import AES, PKCS1_OAEP
from Crypto.PublicKey import RSA
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad

# --- Cấu hình giao diện ---
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class ClientApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Cấu hình cửa sổ chính
        self.title("AES-RSA Secure Chat Client v1.0")
        self.geometry("700x650")

        # Layout chính (1 cột, 3 hàng: Status -> Chat -> Input)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1) # Hàng chat giãn rộng nhất

        # --- 1. Thanh trạng thái (Hàng 0) ---
        self.status_frame = ctk.CTkFrame(self, height=50, corner_radius=10)
        self.status_frame.grid(row=0, column=0, padx=20, pady=10, sticky="ew")
        self.status_frame.grid_columnconfigure(1, weight=1)

        self.connect_button = ctk.CTkButton(self.status_frame, text="Kết nối Server", command=self.start_connect_thread, width=120)
        self.connect_button.grid(row=0, column=0, padx=15, pady=10)

        self.status_label = ctk.CTkLabel(self.status_frame, text="Chưa kết nối", text_color="#e74c3c", font=ctk.CTkFont(weight="bold")) # Đỏ
        self.status_label.grid(row=0, column=1, padx=15, pady=10, sticky="e")

        # --- 2. Khu vực hiển thị Chat (Hàng 1) ---
        self.chat_textbox = ctk.CTkTextbox(self, state="disabled", font=("Segoe UI", 12), wrap="word")
        self.chat_textbox.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")

        # --- 3. Khu vực nhập liệu (Hàng 2) ---
        self.input_frame = ctk.CTkFrame(self, height=70, corner_radius=10, fg_color="transparent")
        self.input_frame.grid(row=2, column=0, padx=20, pady=(10, 20), sticky="ew")
        self.input_frame.grid_columnconfigure(0, weight=1)

        self.entry_message = ctk.CTkEntry(self.input_frame, placeholder_text="Nhập tin nhắn bảo mật tại đây...", font=("Segoe UI", 12))
        self.entry_message.grid(row=0, column=0, padx=(0, 15), pady=10, sticky="ew")
        self.entry_message.bind("<Return>", self.send_message_thread) # Gửi khi nhấn Enter

        self.send_button = ctk.CTkButton(self.input_frame, text="Gửi", command=self.send_message_thread, width=80, state="disabled")
        self.send_button.grid(row=0, column=1, padx=0, pady=10)

        # --- Biến logic Socket & Mã hóa ---
        self.client_socket = None
        self.client_key = RSA.generate(2048)
        self.aes_key = None
        
        # Queue để cập nhật UI an toàn từ thread khác
        self.ui_queue = Queue()
        self.after(100, self.process_ui_queue)

    # --- Các hàm mã hóa (Giữ nguyên từ code cũ) ---
    def encrypt_message(self, key, message):
        cipher = AES.new(key, AES.MODE_CBC)
        ciphertext = cipher.encrypt(pad(message.encode(), AES.block_size))
        return cipher.iv + ciphertext

    def decrypt_message(self, key, encrypted_message):
        try:
            iv = encrypted_message[:AES.block_size]
            ciphertext = encrypted_message[AES.block_size:]
            cipher = AES.new(key, AES.MODE_CBC, iv)
            decrypted_message = unpad(cipher.decrypt(ciphertext), AES.block_size)
            return decrypted_message.decode()
        except Exception: return "[Lỗi Giải Mã Tin Nhắn]"

    # --- Thread Safety ---
    def display_message(self, sender, message, color="white"):
        """Đưa tin nhắn chat vào queue UI"""
        self.ui_queue.put(("chat", (sender, message, color)))

    def update_status(self, text, color):
        """Đưa trạng thái vào queue UI"""
        self.ui_queue.put(("status", (text, color)))

    def process_ui_queue(self):
        while not self.ui_queue.empty():
            msg_type, data = self.ui_queue.get()
            
            if msg_type == "chat":
                sender, message, color = data
                self.chat_textbox.configure(state="normal")
                
                # Định dạng hiển thị tin nhắn (giống Chat App)
                tag_name = sender.lower()
                
                # In tên người gửi (In đậm)
                self.chat_textbox.insert("end", f"{sender}: ", tag_name)
                
                # In nội dung tin nhắn
                self.chat_textbox.insert("end", f"{message}\n")
                
                # Cuộn xuống cuối
                self.chat_textbox.see("end")
                self.chat_textbox.configure(state="disabled")

            elif msg_type == "status":
                text, color = data
                self.status_label.configure(text=text, text_color=color)
                
                # Bật/tắt nút gửi tùy trạng thái kết nối
                if text == "Đã kết nối":
                    self.send_button.configure(state="normal")
                    self.connect_button.configure(state="disabled")
                else:
                    self.send_button.configure(state="disabled")
                    self.connect_button.configure(state="normal")

        self.after(100, self.process_ui_queue)

    # --- Logic Socket & Đa luồng ---
    def start_connect_thread(self):
        """Khởi động thread kết nối để UI không đơ"""
        self.update_status("Đang kết nối...", "gray")
        self.connect_button.configure(state="disabled")
        conn_thread = threading.Thread(target=self.run_connect_logic, daemon=True)
        conn_thread.start()

    def run_connect_logic(self):
        HOST = 'localhost'
        PORT = 12345
        self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        
        try:
            self.client_socket.connect((HOST, PORT))
            self.update_status("Đã kết nối", "#2ecc71") # Xanh lá
            
            # --- Thực hiện Trao đổi khóa bảo mật ---
            # 1. Nhận public key của server
            server_public_key = RSA.import_key(self.client_socket.recv(2048))

            # 2. Gửi public key của client
            self.client_socket.send(self.client_key.publickey().export_key(format='PEM'))

            # 3. Nhận AES key đã được server mã hóa
            encrypted_aes_key = self.client_socket.recv(2048)

            # 4. Giải mã AES key bằng private key của client
            cipher_rsa = PKCS1_OAEP.new(self.client_key)
            self.aes_key = cipher_rsa.decrypt(encrypted_aes_key)
            
            self.display_message("HỆ THỐNG", "[*] Trao đổi khóa bảo mật thành công. Khung chat hiện tại đã được mã hóa AES-128 end-to-end.", "gray")

            # Khởi động thread NHẬN tin nhắn
            receive_thread = threading.Thread(target=self.receive_messages_logic, daemon=True)
            receive_thread.start()

        except Exception as e:
            self.update_status("Lỗi kết nối", "#e74c3c")
            self.display_message("HỆ THỐNG", f"[Lỗi]: Không thể kết nối tới server. {e}", "#e74c3c")

    def receive_messages_logic(self):
        """Thread liên tục lắng nghe tin nhắn mới từ Server"""
        try:
            while True:
                encrypted_message = self.client_socket.recv(1024)
                if not encrypted_message: break

                decrypted_message = self.decrypt_message(self.aes_key, encrypted_message)
                
                # Hiển thị tin nhắn nhận được là từ người khác
                self.display_message("BẠN CHAT", decrypted_message)

        except Exception:
            self.display_message("HỆ THỐNG", "[-] Mất kết nối tới Server.", "#e74c3c")
        finally:
            self.update_status("Đã mất kết nối", "#e74c3c")
            if self.client_socket: self.client_socket.close()

    def send_message_thread(self, event=None):
        """Đóng gói gửi tin nhắn để không ảnh hưởng gõ phím"""
        # (Tkinter events often pass self and event)
        message = self.entry_message.get()
        if not message or not self.aes_key: return

        # Xóa ô nhập ngay lập tức để cảm giác mượt mà
        self.entry_message.delete(0, 'end')

        # Gửi tin nhắn trong thread riêng
        send_th = threading.Thread(target=self.run_send_logic, args=(message,), daemon=True)
        send_th.start()

    def run_send_logic(self, message):
        """Thực hiện mã hóa và gửi thực tế"""
        try:
            # Hiển thị tin nhắn của chính mình trên UI
            self.display_message("TÔI", message, "#3498db") # Xanh dương

            encrypted_message = self.encrypt_message(self.aes_key, message)
            self.client_socket.send(encrypted_message)
            
            if message == "exit":
                self.client_socket.close()
                self.quit() # Đóng ứng dụng

        except Exception as e:
            self.display_message("HỆ THỐNG", f"[Lỗi gửi]: {e}", "#e74c3c")

if __name__ == "__main__":
    app = ClientApp()
    app.mainloop()
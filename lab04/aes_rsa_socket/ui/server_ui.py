import customtkinter as ctk
import socket
import threading
from queue import Queue
from Crypto.Cipher import AES, PKCS1_OAEP
from Crypto.PublicKey import RSA
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad

# --- Cấu hình giao diện ---
ctk.set_appearance_mode("Dark")  # Chế độ tối
ctk.set_default_color_theme("blue")  # Tông màu xanh

class ServerApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Cấu hình cửa sổ chính
        self.title("AES-RSA Secure Chat Server v1.0")
        self.geometry("800x600")

        # Cấu hình Layout (2 cột, 1 hàng chính)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- Sidebar (Cột trái) ---
        self.sidebar_frame = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, rowspan=2, sticky="nsew")
        
        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="SERVER\nCONTROL", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))

        self.status_label = ctk.CTkLabel(self.sidebar_frame, text="Trạng thái: Đang dừng", text_color="gray")
        self.status_label.grid(row=1, column=0, padx=20, pady=10)

        self.client_count_label = ctk.CTkLabel(self.sidebar_frame, text="Clients kết nối: 0")
        self.client_count_label.grid(row=2, column=0, padx=20, pady=10)

        self.start_button = ctk.CTkButton(self.sidebar_frame, text="Khởi động Server", command=self.start_server_thread)
        self.start_button.grid(row=3, column=0, padx=20, pady=20)

        # --- Khu vực hiển thị Log (Cột phải) ---
        self.main_label = ctk.CTkLabel(self, text="Hoạt động Hệ thống & Log Tin nhắn", font=ctk.CTkFont(size=16, weight="bold"))
        self.main_label.grid(row=0, column=1, padx=20, pady=(20, 10), sticky="ew")

        self.log_textbox = ctk.CTkTextbox(self, width=550, state="disabled", font=("Consolas", 12))
        self.log_textbox.grid(row=1, column=1, padx=20, pady=10, sticky="nsew")

        # --- Biến logic Socket & Mã hóa ---
        self.server_socket = None
        self.clients = [] # List of (socket, aes_key, address)
        self.server_key = RSA.generate(2048)
        self.is_running = False
        
        # Queue để giao tiếp an toàn giữa thread Socket và thread UI
        self.ui_queue = Queue()
        self.after(100, self.process_ui_queue) # Kiểm tra queue mỗi 100ms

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
        except Exception: return "[Lỗi Giải Mã]"

    # --- Giao tiếp an toàn giữa các luồng (Thread Safety) ---
    def log_to_ui(self, message):
        """Đưa message vào queue để thread chính cập nhật UI"""
        self.ui_queue.put(("log", message))

    def update_client_count(self):
        """Yêu cầu cập nhật số lượng client trên UI"""
        self.ui_queue.put(("count", len(self.clients)))

    def process_ui_queue(self):
        """Thread chính (UI) kiểm tra queue và cập nhật interface"""
        while not self.ui_queue.empty():
            msg_type, data = self.ui_queue.get()
            if msg_type == "log":
                self.log_textbox.configure(state="normal")
                self.log_textbox.insert("end", f"{data}\n")
                self.log_textbox.see("end") # Tự động cuộn xuống
                self.log_textbox.configure(state="disabled")
            elif msg_type == "count":
                self.client_count_label.configure(text=f"Clients kết nối: {data}")
        self.after(100, self.process_ui_queue) # Tiếp tục lặp lại

    # --- Logic Socket & Đa luồng ---
    def start_server_thread(self):
        if not self.is_running:
            self.start_button.configure(state="disabled", text="Đang chạy...")
            self.status_label.configure(text="Trạng thái: Đang chạy", text_color="#2ecc71") # Xanh lá
            
            # Chạy logic nhận kết nối trong thread riêng để không đơ UI
            accept_thread = threading.Thread(target=self.run_server_logic, daemon=True)
            accept_thread.start()
            self.is_running = True

    def run_server_logic(self):
        HOST = 'localhost'
        PORT = 12345
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        
        try:
            self.server_socket.bind((HOST, PORT))
            self.server_socket.listen(5)
            self.log_to_ui(f"[*] Server đã khởi động trên {HOST}:{PORT}")
            self.log_to_ui("[*] Đang chờ kết nối từ Client...")

            while True:
                client_socket, client_address = self.server_socket.accept()
                
                # Tạo thread riêng để xử lý mỗi Client
                client_thread = threading.Thread(target=self.handle_client, args=(client_socket, client_address), daemon=True)
                client_thread.start()
        except Exception as e:
            if self.is_running: self.log_to_ui(f"[Lỗi] Server ngừng đột ngột: {e}")

    def handle_client(self, client_socket, client_address):
        addr_str = f"{client_address[0]}:{client_address[1]}"
        self.log_to_ui(f"[+] Kết nối từ: {addr_str}")

        try:
            # 1. Gửi public key của server
            client_socket.send(self.server_key.publickey().export_key(format='PEM'))

            # 2. Nhận public key của client
            client_received_key = RSA.import_key(client_socket.recv(2048))

            # 3. Tạo AES key
            aes_key = get_random_bytes(16)

            # 4. Mã hóa AES key bằng public key của client và gửi
            cipher_rsa = PKCS1_OAEP.new(client_received_key)
            encrypted_aes_key = cipher_rsa.encrypt(aes_key)
            client_socket.send(encrypted_aes_key)
            
            self.log_to_ui(f"[*] Đã trao đổi khóa bảo mật với {addr_str}")

            # Thêm client vào list
            self.clients.append((client_socket, aes_key, client_address))
            self.update_client_count()

            while True:
                encrypted_message = client_socket.recv(1024)
                if not encrypted_message: break

                decrypted_message = self.decrypt_message(aes_key, encrypted_message)
                self.log_to_ui(f"[{addr_str}]: {decrypted_message}")

                # Chuyển tiếp tin nhắn đến tất cả các client khác
                for client, key, addr in self.clients:
                    if client != client_socket:
                        encrypted = self.encrypt_message(key, decrypted_message)
                        client.send(encrypted)

                if decrypted_message == "exit": break

        except Exception:
            self.log_to_ui(f"[-] Lỗi/Mất kết nối với {addr_str}")
        finally:
            # Xóa client khi ngắt kết nối
            for i, (sock, key, addr) in enumerate(self.clients):
                if sock == client_socket:
                    self.clients.pop(i)
                    break
            self.update_client_count()
            client_socket.close()

if __name__ == "__main__":
    app = ServerApp()
    app.mainloop()
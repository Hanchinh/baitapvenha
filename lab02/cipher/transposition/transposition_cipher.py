import math

class TranspositionCipher:
    def __init__(self):
        pass

    def encrypt(self, text, key):
        encrypted_text = ''
        # Lặp qua từng cột từ 0 đến key-1
        for col in range(key):
            pointer = col
            # Duyệt qua các ký tự trong cột đó
            while pointer < len(text):
                encrypted_text += text[pointer]
                pointer += key
        return encrypted_text

    def decrypt(self, text, key):
        # Tính số cột cần thiết
        num_cols = math.ceil(len(text) / key)
        # Tính số hàng
        num_rows = key
        # Tính số ô trống (shade box) ở cột cuối cùng
        num_shaded_boxes = (num_cols * num_rows) - len(text)
        
        decrypted_text = [''] * num_cols
        col = 0
        row = 0
        
        for symbol in text:
            decrypted_text[col] += symbol
            col += 1
            
            # Nếu đã đi hết hàng hoặc chạm vào ô trống ở cột cuối
            if (col == num_cols) or (col == num_cols - 1 and row >= num_rows - num_shaded_boxes):
                col = 0
                row += 1
                
        return ''.join(decrypted_text)
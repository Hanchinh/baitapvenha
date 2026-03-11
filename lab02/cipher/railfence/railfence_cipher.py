class RailFenceCipher:
    def encrypt_text(self, text, num_rails):
        if num_rails <= 1: return text
        # Tạo các hàng trống
        fence = [['' for _ in range(len(text))] for _ in range(num_rails)]
        
        rail = 0
        direction = 1  # 1 là đi xuống, -1 là đi lên

        for i in range(len(text)):
            fence[rail][i] = text[i]
            rail += direction

            # Đảo chiều khi chạm đỉnh hoặc đáy
            if rail == num_rails - 1 or rail == 0:
                direction *= -1

        # Đọc kết quả theo từng hàng
        ciphertext = ''.join([''.join(row) for row in fence])
        return ciphertext

    def decrypt_text(self, ciphertext, num_rails):
        if num_rails <= 1: return ciphertext
        # Bước 1: Xác định cấu trúc của zigzag (đánh dấu vị trí bằng '*')
        fence = [['' for _ in range(len(ciphertext))] for _ in range(num_rails)]
        
        rail = 0
        direction = 1
        for i in range(len(ciphertext)):
            fence[rail][i] = '*'
            rail += direction
            if rail == num_rails - 1 or rail == 0:
                direction *= -1

        # Bước 2: Điền các ký tự từ ciphertext vào các vị trí đã đánh dấu '*'
        index = 0
        for r in range(num_rails):
            for c in range(len(ciphertext)):
                if fence[r][c] == '*' and index < len(ciphertext):
                    fence[r][c] = ciphertext[index]
                    index += 1

        # Bước 3: Đọc lại theo đường zigzag để lấy bản rõ
        result = []
        rail = 0
        direction = 1
        for i in range(len(ciphertext)):
            result.append(fence[rail][i])
            rail += direction
            if rail == num_rails - 1 or rail == 0:
                direction *= -1
                
        return ''.join(result)
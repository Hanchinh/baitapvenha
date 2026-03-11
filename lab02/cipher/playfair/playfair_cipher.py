class PlayFairCipher:
    def __init__(self) -> None:
        pass

    def create_playfair_matrix(self, key):
        key = key.replace("J", "I")  # Chuyển "J" thành "I" trong khóa
        key = key.upper()
        
        # Lọc bỏ các ký tự trùng lặp trong key nhưng vẫn giữ đúng thứ tự
        key_list = []
        for char in key:
            if char not in key_list and char.isalpha():
                key_list.append(char)
        
        key_set = set(key_list)
        alphabet = "ABCDEFGHIKLMNOPQRSTUVWXYZ" # Không có J
        
        remaining_letters = [
            letter for letter in alphabet if letter not in key_set
        ]
        
        matrix = key_list + remaining_letters
        
        # Chuyển list 25 phần tử thành ma trận 5x5
        playfair_matrix = [matrix[i:i+5] for i in range(0, len(matrix), 5)]
        return playfair_matrix

    def find_letter_coords(self, matrix, letter):
        for row in range(len(matrix)):
            for col in range(len(matrix[row])):
                if matrix[row][col] == letter:
                    return row, col
        return None

    def playfair_encrypt(self, plain_text, matrix):
        # Chuyển "J" thành "I" trong văn bản đầu vào
        plain_text = plain_text.replace("J", "I")
        plain_text = plain_text.upper().replace(" ", "")
        
        # Xử lý các cặp ký tự trùng nhau (thêm X vào giữa)
        i = 0
        prepared_text = ""
        while i < len(plain_text):
            a = plain_text[i]
            prepared_text += a
            if i + 1 < len(plain_text):
                b = plain_text[i+1]
                if a == b:
                    prepared_text += "X"
                    i += 1
                else:
                    prepared_text += b
                    i += 2
            else:
                prepared_text += "X" # Nếu lẻ ký tự thì thêm X cuối
                i += 1

        encrypted_text = ""
        for i in range(0, len(prepared_text), 2):
            pair = prepared_text[i:i+2]
            row1, col1 = self.find_letter_coords(matrix, pair[0])
            row2, col2 = self.find_letter_coords(matrix, pair[1])

            if row1 == row2: # Cùng hàng
                encrypted_text += matrix[row1][(col1 + 1) % 5]
                encrypted_text += matrix[row2][(col2 + 1) % 5]
            elif col1 == col2: # Cùng cột
                encrypted_text += matrix[(row1 + 1) % 5][col1]
                encrypted_text += matrix[(row2 + 1) % 5][col2]
            else: # Tạo thành hình chữ nhật
                encrypted_text += matrix[row1][col2]
                encrypted_text += matrix[row2][col1]
                
        return encrypted_text

    def playfair_decrypt(self, cipher_text, matrix):
        cipher_text = cipher_text.upper()
        decrypted_text = ""

        for i in range(0, len(cipher_text), 2):
            pair = cipher_text[i:i+2]
            row1, col1 = self.find_letter_coords(matrix, pair[0])
            row2, col2 = self.find_letter_coords(matrix, pair[1])

            if row1 == row2:
                decrypted_text += matrix[row1][(col1 - 1) % 5]
                decrypted_text += matrix[row2][(col2 - 1) % 5]
            elif col1 == col2:
                decrypted_text += matrix[(row1 - 1) % 5][col1]
                decrypted_text += matrix[(row2 - 1) % 5][col2]
            else:
                decrypted_text += matrix[row1][col2]
                decrypted_text += matrix[row2][col1]

        # Xử lý loại bỏ 'X' phụ (banro)
        banro = ""
        i = 0
        while i < len(decrypted_text):
            if i + 1 < len(decrypted_text):
                # Nếu X nằm giữa 2 chữ giống nhau hoặc X ở cuối
                banro += decrypted_text[i]
                if decrypted_text[i+1] == "X":
                     # Kiểm tra xem có phải X chèn vào giữa 2 chữ giống nhau không
                     if i + 2 < len(decrypted_text) and decrypted_text[i] == decrypted_text[i+2]:
                         i += 2
                     else:
                         banro += decrypted_text[i+1]
                         i += 2
                else:
                    banro += decrypted_text[i+1]
                    i += 2
            else:
                if decrypted_text[i] != "X":
                    banro += decrypted_text[i]
                i += 1
                
        return banro
# stego_bmp.py
import numpy as np
from PIL import Image
import os
import cv2
from skimage.metrics import structural_similarity as ssim

def calc_ssim(path1, path2):
    img1 = cv2.imread(path1)
    img2 = cv2.imread(path2)

    # Конвертация в grayscale (SSIM работает с одноканальными изображениями)
    gray1 = cv2.cvtColor(img1, cv2.COLOR_BGR2GRAY)
    gray2 = cv2.cvtColor(img2, cv2.COLOR_BGR2GRAY)

    score,_ = ssim(gray1, gray2, full=True)
    return score

def calc_mse(path1, path2):
    img1 = cv2.imread(path1)
    img2 = cv2.imread(path2)
    assert img1.shape == img2.shape, "Изображения должны быть одинакового размера"
    
    err = np.sum((img1.astype("float") - img2.astype("float")) ** 2)
    err /= float(img1.shape[0] * img1.shape[1])
    
    return err


def calc_psnr(path1, path2):
    img1 = cv2.imread(path1)
    img2 = cv2.imread(path2)
    mse = np.mean((img1 - img2) ** 2)
    if mse == 0:  # Изображения идентичны
        return float('inf')
    MAX = 255.0  # Для 8-битного изображения
    return 20 * np.log10(MAX / np.sqrt(mse))


def read_image(path):
    # Чтение 8-битного серого BMP-изображения
    img = Image.open(path).convert('L')  # 'L' = grayscale
    return np.array(img, dtype=np.uint8)

def save_image(arr, path):
    # Сохранение массива как 8-битного BMP.
    Image.fromarray(arr, mode='L').save(path)

def extract_bitplane(image, k):
    # Извлекает k-ю битовую плоскость (k=1..8, где 1 — младший бит).
    # Возвращает бинарное изображение: 0 или 255.
    if not (1 <= k <= 8):
        raise ValueError("k must be in 1..8")
    bit = k - 1  # бит 0 = младший
    mask = 1 << bit
    bitplane = (image & mask) >> bit
    binary_img = (bitplane * 255).astype(np.uint8)
    return binary_img

def embed_message(image, k, message_bits):
    # Внедряет биты сообщения в k-ю битовую плоскость.
    # image: np.ndarray (H, W), uint8
    # k: int (1..8)
    # message_bits: list[int] или np.ndarray of 0/1
    # Возвращает новое изображение и количество внедрённых бит
    if not (1 <= k <= 8):
        raise ValueError("k must be in 1..8")
    bit_pos = k - 1
    flat = image.flatten().copy()
    total_pixels = flat.size
    n_bits = min(len(message_bits), total_pixels)
    
    mask_clear = ~(1 << bit_pos) & 0xFF  # очищаем нужный бит
    
    for i in range(n_bits):
        flat[i] = (flat[i] & mask_clear) | (message_bits[i] << bit_pos)
    
    embedded = flat.reshape(image.shape)
    return embedded, n_bits

def extract_message(image, k, num_bits):
    # Извлекает num_bits из k-й битовой плоскости
    bit_pos = k - 1
    flat = image.flatten()
    bits = ((flat[:num_bits] >> bit_pos) & 1).tolist()
    return bits

def text_to_bits(text):
    # Преобразует строку в список битов (MSB first per byte)
    bits = []
    for char in text:
        byte = ord(char)
        for i in range(7, -1, -1):  # от старшего к младшему
            bits.append((byte >> i) & 1)
    return bits

def bits_to_text(bits):
    # Преобразует список битов в строку (по 8 бит на символ)
    chars = []
    for i in range(0, len(bits) - len(bits) % 8, 8):
        byte = 0
        for j in range(8):
            byte = (byte << 1) | bits[i + j]
        chars.append(chr(byte))
        #print(chr(byte),end="")
    return ''.join(chars)
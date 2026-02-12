from stego_bmp import *
import sys
import numpy as np
import matplotlib.pyplot as plt

def plot_metrics(metrics):
    """Построение графиков метрик для всех изображений"""
    
    # Создаем фигуру с тремя подграфиками
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    fig.suptitle('Сравнение метрик качества стеганографии', fontsize=14, fontweight='bold')
    
    # Цвета для разных изображений
    colors = ['blue', 'green', 'red']
    markers = ['o', 's', '^']
    
    # График MSE
    ax = axes[0]
    for p in range(1, 4):
        ax.plot(metrics[p]['k_values'], metrics[p]['mse'], 
                marker=markers[p-1], color=colors[p-1], 
                label=f'Image {p}', linewidth=2, markersize=8)
    ax.set_xlabel('Битовая плоскость (k)', fontsize=12)
    ax.set_ylabel('MSE', fontsize=12)
    ax.set_title('Среднеквадратичная ошибка', fontsize=12)
    ax.grid(True, alpha=0.3)
    ax.legend()
    ax.set_xticks([1, 2, 3])
    
    # График PSNR
    ax = axes[1]
    for p in range(1, 4):
        ax.plot(metrics[p]['k_values'], metrics[p]['psnr'], 
                marker=markers[p-1], color=colors[p-1], 
                label=f'Image {p}', linewidth=2, markersize=8)
    ax.set_xlabel('Битовая плоскость (k)', fontsize=12)
    ax.set_ylabel('PSNR', fontsize=12)
    ax.set_title('Пиковое отношение сигнал/шум', fontsize=12)
    ax.grid(True, alpha=0.3)
    ax.legend()
    ax.set_xticks([1, 2, 3])
    
    # График SSIM
    ax = axes[2]
    for p in range(1, 4):
        ax.plot(metrics[p]['k_values'], metrics[p]['ssim'], 
                marker=markers[p-1], color=colors[p-1], 
                label=f'Image {p}', linewidth=2, markersize=8)
    ax.set_xlabel('Битовая плоскость (k)', fontsize=12)
    ax.set_ylabel('SSIM', fontsize=12)
    ax.set_title('Структурное сходство', fontsize=12)
    ax.grid(True, alpha=0.3)
    ax.legend()
    ax.set_xticks([1, 2, 3])
    
    plt.tight_layout()
    # plt.savefig('stego_metrics_comparison.png', dpi=300, bbox_inches='tight')
    plt.show()

def main():
    # --- Настройки ---
    p="1"
    input_path = p + ".bmp"          # исходное изображение
    output_embedded = "stego8.bmp"         # после внедрения
    output_plane = "plane_"+p+"_"         # битовая плоскость
    message_file = "message.txt"          # ≥30 КБ текста
    k = 8                                 # номер битовой плоскости

    metrics = {
        1: {'mse': [], 'psnr': [], 'ssim': [], 'k_values': []},
        2: {'mse': [], 'psnr': [], 'ssim': [], 'k_values': []},
        3: {'mse': [], 'psnr': [], 'ssim': [], 'k_values': []},
    }
    
    #  Загрузка изображения
    # img = read_image(input_path)

    # # Извлечение битовой плоскости
    # for k1 in range(1,9):
    #     plane = extract_bitplane(img, k1)
    #     save_image(plane, output_plane + f"{k1}.bmp")
    #     print(f"Битовая плоскость k={k1} сохранена в {output_plane}")

    # 3. Чтение и внедрение сообщения

    for p in range(1,4):
        for k in range (1,4):
            print(f"For image stego{p}_{k}.bmp")
            input_path = str(p)+".bmp"
            output_embedded = "stego/stego"+str(p)+"_"+str(k)+".bmp"
            output_plane = "stego/plane_"+str(p)+"_"+str(k)+".bmp"  
            img = read_image(input_path)
            with open(message_file, "r", encoding="utf-8") as f:
                text = f.read()
                text = text[:32768]
            if len(text.encode('utf-8')) < 30_000:
                print("Сообщение меньше 30 КБ!")
            bits = text_to_bits(text)
            stego_img, written = embed_message(img, k, bits)
            save_image(stego_img, output_embedded)

            plane = extract_bitplane(stego_img, k)
            save_image(plane, output_plane)

            # mse=calc_mse(input_path, output_embedded)
            # psnr=calc_psnr(input_path, output_embedded)
            # ssim=calc_ssim(input_path, output_embedded)
            # print(f"MSE {mse} PSNR {psnr} SSIM {ssim}")

            # metrics[p]['mse'].append(mse)
            # metrics[p]['psnr'].append(psnr)
            # metrics[p]['ssim'].append(ssim)
            # metrics[p]['k_values'].append(k)

            #print(f"Внедрено {written} бит в плоскость k={k}")
        
    # plot_metrics(metrics)

    # # 4. Извлечение и проверка
    # extracted_bits = extract_message(stego_img, k, len(bits))
    # recovered_text = bits_to_text(extracted_bits)
    # print(recovered_text)
    # print("Восстановление успешно!" if recovered_text == text else "Ошибка восстановления!")

def hist():
    # fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    # fig.suptitle('Сравнение гистограмм яркости', fontsize=14, fontweight='bold')
    
    # for k in range (1,4):

    #     img = Image.open(f"{k}.bmp")

    #     gray_img = img.convert('L')

    #     histogram = gray_img.histogram()

    #     ax=axes[k-1]
    #     # ax.figure(figsize=(10, 6))
    #     ax.bar(range(256), histogram, width=1, color='gray')
    #     ax.set_title(f'Гистограмма яркости {k}.bmp')
    #     ax.set_xlabel('Яркость')
    #     ax.set_ylabel('Частота')
    
    fig, axes = plt.subplots(3, 3, figsize=(15, 25))
    fig.suptitle('Сравнение гистограмм яркости', fontsize=14, fontweight='bold')
    for p in range(1,4):
        for k in range (1,4):
            img = Image.open(f"stego/stego{p}_{k}.bmp")

            gray_img = img.convert('L')

            histogram = gray_img.histogram()

            ax=axes[p-1][k-1]
            # ax.figure(figsize=(10, 6))
            ax.bar(range(256), histogram, width=1, color='gray')
            ax.set_title(f'Гистограмма яркости stego{p}_{k}.bmp')
            ax.set_xlabel('Яркость')
            ax.set_ylabel('Частота')

    plt.show()

if __name__ == "__main__":
    
    # main()
    hist()
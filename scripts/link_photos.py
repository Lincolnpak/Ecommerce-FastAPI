"""Привязывает фото из app/static/images к товарам: записывает путь в Product.photo_url.

Запуск из корня проекта:  python -m scripts.link_photos
Скрипт можно запускать повторно: он просто ещё раз проставляет те же пути.
Новое фото: положи файл в app/static/images, добавь строку "файл": [id товара] в PHOTOS и запусти скрипт.
"""
from app.config import STATIC_DIR
from app.db import SessionLocal
from app.models import Product

IMAGES_DIR = STATIC_DIR / "images"

# имя файла -> id товаров в базе (у одной модели может быть несколько комплектаций)
PHOTOS: dict[str, list[int]] = {
    "01_HP_Victus_15_FB3093DX.webp": [357],  # Ноутбук HP VICTUS 15-FB3093DX RYZEN 7-7445HS 16G
    "02_Lenovo_IdeaPad_Slim_3i_82XB00C2US.webp": [358],  # Ноутбук LENOVO IP SLIM 3i 82XB00C2US i3-N305 8GB
    "03_Dell_LDC15250.webp": [359, 379],  # Ноутбук DELL LDC15250-7427BLK-PUS i7-1355U 16GB 
    "04_Dell_16_2in1_LDB06250.webp": [360],  # Ноутбук DELL LDB06250-7144BLU-PUS 2in1 ULTRA 7-2
    "05_HP_OmniBook_X_Flip_16_AS0023DX.webp": [361],  # Ноутбук HP OMNIBOOK 3 16-AS0023DX X FLIP 2-in-1 
    "06_HP_OmniBook_3_16_BU0305DX.webp": [362],  # Ноутбук HP OMNIBOOK 3 16-BU0305DX ULTRA 5 225U 8
    "07_HP_OmniBook_3_16_BU007DX.webp": [363],  # Ноутбук HP OMNIBOOK 3 16-BU007DX ULTRA 7 255U 16
    "08_HP_OmniBook_3_17_DG0107DX.webp": [364],  # Ноутбук HP OMNIBOOK 3 17-DG0107DX ULTRA 7-255U 1
    "09_Dell_Alienware_LDA15260.webp": [365],  # Ноутбук DELL ALIENWARE LDA15260-7823BLK-PUS CORE
    "10_ASUS_TUF_FA608UP.webp": [366],  # Ноутбук ASUS TUF FA608UP-A16.R95070 R9-270 32GB 
    "11_HP_ProBook_450_G10.webp": [367],  # Ноутбук HP PROBOOK 450 G10 i5-1335U 16GB 1TB RTX
    "12_HP_Victus_15_FA2120NIA.webp": [368],  # Ноутбук HP VICTUS 15-FA2120NIA CORE7-240H 16GB 5
    "13_HP_15_FD0183WM.webp": [369],  # Ноутбук HP 15-FD0183WM i7-1355U 16GB 1TB FHD IPS
    "14_ASUS_Vivobook_Go_E1504FA.webp": [370],  # Ноутбук ASUS E1504FA-AS52 VIVOBOOK GO R5-7520U 8
    "15_Lenovo_Server_ST45V3.webp": [371],  # Сервер Lenovo ST45V3 4124P/16G/2*960gb ssd/300W
    "16_HP_OmniBook_3_16_BU0170WM.webp": [372],  # Ноутбук HP OMNIBOOK 3 16-BU0170WM ULTRA 7-255U 1
    "17_ASUS_ROG_Strix_G815LM.webp": [373],  # Ноутбук ASUS ROG STRIX G815LM-IS96 ULTRA 9-275HX
    "18_Acer_Aspire_Go_15_AG15_42P_R917.webp": [374],  # Ноутбук ACER ASPIRE GO 15 AG15-42P-R917 R7-7730U
    "19_ASUS_TUF_FX608JMR.webp": [375],  # Ноутбук ASUS TUF FX608JMR-F16.I75060 i7-14650HX 
    "20_Lenovo_Server_TS80X.webp": [376],  # Сервер Lenovo TS80X/E2224G/16G Non-ECC/SSD 1TB
    "22_MSI_Crosshair_16_AI.webp": [378],  # Ноутбук MSI CROSSHAIR 16 AI U9-275HX 32GB 2TB RT
    "25_HP_ProBook_460_G11.webp": [381],  # Ноутбук HP PROBOOK 460 G11 ULTRA 7-155U 8GB 512G
    "26_Lenovo_IdeaPad_Slim_3i_i5.webp": [382],  # Ноутбук LENOVO IP SLIM 3i i5-1334U 8GB 512GB FHD
    "27_Lenovo_IdeaCentre_27IRH9_i7.webp": [610],  # Моноблок LENOVO IDEACENTRE 27IRH9 i7-13Gen 8GB 5
    "28_Lenovo_IdeaCentre_27IRH9_i5.webp": [611],  # Моноблок LENOVO IDEACENTRE 27IRH9 i5-13Gen 16GB 
    "31_Logitech_G102.webp": [333],  # Мышка LOGITECH G 102
    "33_Logitech_M90.webp": [335],  # Мышка LOGITECH M 90
    "34_Logitech_M575S.webp": [336],  # Мышка LOGITECH Wireless M575s
    "35_Logitech_M705.webp": [337],  # Мышка LOGITECH Wireless M705
    "36_Logitech_M187.webp": [338],  # Мышка LOGITECH Wireless M187
    "38_Logitech_M280.webp": [340],  # Мышка LOGITECH Wireless M 280
    "39_Logitech_M650.webp": [341],  # Мышка LOGITECH Wireless M 650
    "40_Galax_Slider_03.webp": [342],  # Мышка GALAX SLIDER-03, Gaming mouse, Optical, 7 
    "41_Logitech_Pebble.webp": [343],  # Мышка LOGITECH Pebble
    "42_Logitech_M170.webp": [344],  # Мышка LOGITECH Wireless M 170
    "47_AOC_CU34G10X.webp": [291],  # Монитор 34 AOC CU34G10X curved
    "48_ASUS_TUF_GAMING_27.webp": [292],  # Монитор 27 ASUS TUF GAMING
    "49_HP_M22F.webp": [295],  # Монитор 22 M22F
    "50_HP_P34HC_G4.webp": [298],  # Монитор HP MONITOR P34HC G4 WQHD USB-C
    "51_Redmi_G34WQ_2026.webp": [300],  # Монитор 34 RedMi G34WQ 2026
    "52_Redmi_G25.webp": [302],  # Монитор 24 RedMi G25 1080p 200Hz 1ms FastIPS HDR
    "53_Redmi_G_Pro_27U_2025.webp": [303],  # Монитор 27 RedMi G pro 27U 2025miniled 4k 160Hz
    "60_KM_L112BK.webp": [256],  # Клавиатура Mechanical Gaming RGB KM-L112BK
    "61_Logitech_K120.webp": [257],  # Клавиатура Logitech Keyboard K 120
    "62_Logitech_MK120.webp": [258],  # Клавиатура Logitech Keyboard MK 120
    "63_Logitech_MK220.webp": [266],  # Клавиатура Logitech Keyboard MK 220
    "64_Logitech_MK270.webp": [263],  # Клавиатура Logitech Keyboard MK 270
    "65_Logitech_MK345.webp": [264],  # Клавиатура Logitech Keyboard MK 345
    "66_Logitech_MK470.webp": [261],  # Клавиатура Logitech Keyboard MK 470
    "67_Logitech_MK540.webp": [262],  # Клавиатура Logitech Keyboard MK 540
    "69_Logitech_MK295.webp": [269],  # Клавиатура Logitech Keyboard MK 295
    "70_ASUS_B760M_F_DDR5.webp": [314],  # Материнка Asus B760 M-F DDR5
    "71_ASUS_Z790_P.webp": [315],  # Материнка ASUS Z790-P
    "72_Gigabyte_B760M_E.webp": [316],  # Материнка Gigabyte B760 M E
    "73_Gigabyte_Z890M_AORUS_ELITE_WIFI7_ICE.webp": [317],  # Материнка Gigabyte Z890M AORUS ELITE WIFI7 ICE
    "74_Esonic_H610.webp": [318],  # Материнка Китай H610 Esonik
    "75_Esonic_H81.webp": [319],  # Материнка Китай H81 Esonik
    "76_Gigabyte_B760M_K_DDR4.webp": [320],  # Материнка Gigabyte B760 M K DDR 4
    "80_Lexar_DDR4_3200_16GB_Laptop.webp": [383],  # Оперативка Lexar DDR4 3200 16 Gb Ноутбук
    "81_Lexar_DDR4_3200_8GB.webp": [384],  # Оперативка Lexar DDR4 3200 8 Gb
    "82_Lexar_DDR4_3200_8GB_Laptop.webp": [385],  # Оперативка Lexar DDR4 3200 8 Gb Ноутбук
    "83_Lexar_DDR4_3200_32GB.webp": [386],  # Оперативка Lexar DDR4 3200 32 Gb
    "84_DDR3_8GB.webp": [387],  # Оперативка Китай DDR3 8 Gb
    "85_Lexar_DDR4_3200_16GB.webp": [388],  # Оперативка Lexar DDR4 3200 16 Gb
    "90_Intel_Core_i3_14100.webp": [426],  # Процессор Intel Core i3 14100
    "91_Intel_Core_i7_14700K.webp": [427],  # Процессор Intel Core i7 -14700K
    "92_Intel_Core_i7_4770.webp": [428],  # Процессор Intel Core i7 -4770
    "93_Intel_Core_i9_14900KF.webp": [429],  # Процессор Intel Core i9 -14900KF
    "100_Toshiba_Canvio_Basics_2TB.webp": [145],  # HDD 2Tb Toshiba Canvio Basics
    "101_Seagate_Expansion_2TB.webp": [146],  # HDD Seagate Expansion 2Tb
    "102_Seagate_Expansion_4TB.webp": [147],  # HDD Seagate Expansion 4Tb
    "104_Lexar_SL260_Air_512GB.webp": [149],  # SSD Lexar 512GB SL260 Air Portable
    "105_Lexar_SL260_Air_1TB.webp": [150],  # SSD Lexar 1TB SL260 Air Portable
    "106_Lexar_SL300_Air_2TB.webp": [151],  # SSD Lexar 2TB SL300 Air Portable
    "107_Toshiba_Canvio_Basics_4TB.webp": [152],  # HDD 4Tb Toshiba Canvio Basics
    "108_WD_My_Passport_4TB.webp": [153],  # HDD WD My Passport 4TB
    "109_Lexar_SL300_Air_1TB.webp": [154],  # SSD Lexar 1TB SL300 Air Portable
}


def main():
    updated = 0
    with SessionLocal() as db:
        for filename, product_ids in PHOTOS.items():
            if not (IMAGES_DIR / filename).exists():
                print(f"Нет файла: {filename}")
                continue
            for product_id in product_ids:
                product = db.get(Product, product_id)
                if product is None:
                    print(f"Нет товара с id={product_id} ({filename})")
                    continue
                product.photo_url = f"/static/images/{filename}"
                updated += 1
        db.commit()
    print(f"Фото привязано к товарам: {updated}")


if __name__ == "__main__":
    main()

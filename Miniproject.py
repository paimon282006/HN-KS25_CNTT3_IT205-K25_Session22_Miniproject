import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger(__name__)

def show_devices(devices_list):
    if len(devices_list) == 0:
        print("\nHệ thống hiện chưa có thiết bị giám sát nào!")
        return
    print("\n" + "=" * 85)
    print(f"{'MÃ THIẾT BỊ':<15} | {'VỊ TRÍ PHÂN XƯỞNG':<25} | {'CHỈ SỐ CŨ':<12} | {'CHỈ SỐ MỚI':<12} | TRẠNG THÁI")
    print("-" * 85)
    for dev in devices_list:
        print(f"{dev['id']:<15} | {dev['location']:<25} | {dev['old_index']:>12,}.0 | {dev['new_index']:>12,}.0 | {dev['status']}")
    print("=" * 85)

def update_indices(devices_list):
    target_id = input("Nhập mã thiết bị cần cập nhật chỉ số: ").strip()
    is_found = False
    target_device = None
    for dev in devices_list:
        if dev["id"] == target_id:
            is_found = True
            target_device = dev
            break
    if is_found == False:
        print("Mã thiết bị này không tồn tại trên hệ thống!")
        return
    while True:
        location = input("Nhập vị trí xưởng mới: ").strip()
        if location == "":
            print("Vị trí xưởng không được để trống!")
            continue
        break
    while True:
        try:
            old_input = input("Nhập chỉ số cũ: ").strip()
            old_idx = float(old_input)
            if old_idx < 0:
                print("Chỉ số điện phải là số lớn hơn hoặc bằng 0!")
                continue
            break
        except ValueError:
            print("Định dạng không hợp lệ! Vui lòng nhập số!")
            logger.error("Kỹ thuật viên nhập sai định dạng số tại ô chỉ số điện")
    while True:
        try:
            new_input = input("Nhập chỉ số mới: ").strip()
            new_idx = float(new_input)
            if new_idx < 0:
                print("Chỉ số điện phải là số lớn hơn hoặc bằng 0!")
                continue
            if new_idx < old_idx:
                print("Chỉ số mới không được nhỏ hơn chỉ số cũ!")
                continue
            break
        except ValueError:
            print("Định dạng không hợp lệ! Vui lòng nhập số!")
            logger.error("Kỹ thuật viên nhập sai định dạng số tại ô chỉ số điện")
    target_device["location"] = location
    target_device["old_index"] = old_idx
    target_device["new_index"] = new_idx
    print(f"\n[Thành công]: Đã cập nhật số liệu cho thiết bị {target_id}.")
    logger.info(f"Đã check-in số liệu cho thiết bị {target_id}")

def trigger_overload_alert(devices_list):
    target_id = input("Nhập mã thiết bị cần duyệt cảnh báo: ").strip()
    is_found = False
    target_device = None
    for dev in devices_list:
        if dev["id"] == target_id:
            is_found = True
            target_device = dev
            break
    if is_found == False:
        print("Mã thiết bị này không tồn tại trên hệ thống!")
        return
    if target_device["status"] == "Overload":
        print("Thiết bị này đã ở trạng thái quá tải từ trước!")
        return
    consumption = target_device["new_index"] - target_device["old_index"]
    if consumption > 5000:
        target_device["status"] = "Overload"
        print(f"\n[Thành công]: Thiết bị {target_id} đã được chuyển sang trạng thái OVERLOAD.")
        logger.warning(f"Thiết bị {target_id} đã vượt ngưỡng tiêu thụ an toàn, chuyển sang OVERLOAD!")
    else:
        print(f"\nThiết bị {target_id} tiêu thụ {consumption:,} kWh (Dưới ngưỡng 5,000 kWh). Giữ nguyên trạng thái.")

def calculate_energy_financials(devices_list):
    if len(devices_list) == 0:
        return 0, 0, 0
    total_kwh = 0
    for dev in devices_list:
        total_kwh += (dev["new_index"] - dev["old_index"])
    base_price = 3000
    total_cost = total_kwh * base_price
    discount_percentage = 0
    if total_kwh >= 50000:
        discount_percentage = 3
    discount_amount = total_cost * (discount_percentage / 100)
    final_cost = total_cost - discount_amount
    return total_kwh, discount_percentage, final_cost

def main():
    devices = [
        {'id': 'M01', 'location': 'Mechanical Shop A', 'old_index': 1200, 'new_index': 4500, 'status': 'Normal'},
        {'id': 'M02', 'location': 'Assembly Line B', 'old_index': 2300, 'new_index': 8500, 'status': 'Overload'}
    ]
    while True:
        print("\n========== HỆ THỐNG GIÁM SÁT NĂNG LƯỢNG ==========")
        print("1. Xem danh sách thiết bị giám sát hiện có")
        print("2. Cập nhật chỉ số điện tiêu thụ (Check-in)")
        print("3. Kích hoạt trạng thái cảnh báo quá tải")
        print("4. Tính tổng lượng điện & Chi phí năng lượng")
        print("5. Thoát chương trình")
        print("==================================================")
        choice = input("Chọn chức năng (1-5): ").strip()
        
        match choice:
            case "1":
                show_devices(devices)
            case "2":
                update_indices(devices)
            case "3":
                trigger_overload_alert(devices)
            case "4":
                print("\n--- BÁO CÁO TÀI CHÍNH NĂNG LƯỢNG ---")
                total_kwh, discount, final_price = calculate_energy_financials(devices)
                print(f"Tổng sản lượng tiêu thụ thực tế: {total_kwh:,} kWh")
                print(f"Phần trăm chiết khấu áp dụng : {discount} %")
                print(f"Tổng chi phí năng lượng thanh toán: {final_price:,} VND")
                logger.info(f"Financial report generated. Total Consumption: {total_kwh} kWh")
            case "5":
                print("\nCảm ơn bạn đã sử dụng dịch vụ")
                logger.info("System shutdown")
                break
            case _:
                print("Lựa chọn sai! Vui lòng nhập đúng số từ 1 đến 5!")

if __name__ == "__main__":
    main()
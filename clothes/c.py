import tkinter as tk
from tkinter import messagebox
import random

# ==========================================
# 資料結構區
# ==========================================
WASH_TIME = 40  # 預設洗衣時間 40 分鐘

users_list = []


def get_or_create_user(student_id):
    """取得或建立使用者資料"""
    for user in users_list:
        if user["學號"] == student_id:
            return user

    new_user = {
        "學號": student_id,
        "爽約次數": 0,
        "未取衣次數": 0,
        "幫拿衣次數": 0,
        "累積金額": 0
    }
    users_list.append(new_user)
    return new_user


def generate_virtual_id():
    """產生 H 開頭 + 8碼隨機數字的虛擬學號"""
    return f"H{random.randint(10000000, 99999999)}"


# 洗衣機 list + dict
washers = []
for i in range(1, 7):
    washers.append({
        "id": i,
        "is_empty": False,
        "remaining_time": random.randint(1, 40),
        "user": generate_virtual_id(),
        "uncollected_time": 0,
        "notified_10m": False
    })

waiting_queue = []

# 顏色標示
GREEN = "green"
RED = "red"
BLACK = "black"


# ==========================================
# Tkinter GUI 應用程式
# ==========================================

class LoginFrame(tk.Frame):
    def __init__(self, master, controller):
        super().__init__(master)
        self.controller = controller
        self.create_widgets()

    def create_widgets(self):
        user_frame = tk.LabelFrame(self, text="使用者登入", padx=10, pady=10)
        user_frame.pack(padx=10, pady=30)

        tk.Label(user_frame, text="學號:").grid(row=0, column=0, sticky="w")
        self.student_id_entry = tk.Entry(user_frame)
        self.student_id_entry.grid(row=0, column=1, sticky="ew", padx=5)
        self.student_id_entry.bind("<Return>", self.controller.login_command)

        self.login_button = tk.Button(user_frame, text="登入", command=self.controller.login_command)
        self.login_button.grid(row=0, column=2, padx=5)

        self.user_info_label = tk.Label(user_frame, text="請輸入學號登入")
        self.user_info_label.grid(row=1, column=0, columnspan=3, sticky="w")

    def update_info(self, message, color=BLACK):
        self.user_info_label.config(text=message, fg=color)


class MainAppFrame(tk.Frame):
    def __init__(self, master, controller):
        super().__init__(master)
        self.controller = controller
        self.create_widgets()

    def create_widgets(self):
        # 狀態與使用者資訊區
        info_frame = tk.Frame(self)
        info_frame.pack(padx=10, pady=5, fill="x")
        self.user_info_label = tk.Label(info_frame, text="", font=("Arial", 10, "bold"))
        self.user_info_label.pack(anchor="w")

        # 機台狀態顯示區
        status_frame = tk.LabelFrame(self, text="洗衣機狀態", padx=10, pady=10)
        status_frame.pack(padx=10, pady=5, fill="x")

        self.washer_labels = []
        for i in range(len(washers)):
            label = tk.Label(status_frame, text="", font=("Courier", 10))
            label.grid(row=i, column=0, sticky="w", pady=2)
            self.washer_labels.append(label)

        # 操作區 (簡化為只剩時間推進與登出)
        self.actions_frame = tk.LabelFrame(self, text="系統操作", padx=10, pady=10)
        self.actions_frame.pack(padx=10, pady=5, fill="x")

        self.advance_time_button = tk.Button(self.actions_frame, text="⏳ 時間推進 5 分鐘",
                                             command=self.controller.advance_time, bg="#e0f7fa", height=2)
        self.advance_time_button.pack(side="left", fill="x", expand=True, padx=5)

        self.logout_button = tk.Button(self.actions_frame, text="🚪 手動登出",
                                       command=self.controller.logout, bg="#ffebee", height=2)
        self.logout_button.pack(side="right", fill="x", expand=True, padx=5)

        # 系統日誌區
        self.log_text_widget = tk.Text(self, height=12, wrap=tk.WORD, state=tk.DISABLED)
        self.log_text_widget.pack(padx=10, pady=5, fill="both", expand=True)

    def log_message(self, message):
        self.log_text_widget.config(state=tk.NORMAL)
        self.log_text_widget.insert(tk.END, "\n" + message)
        self.log_text_widget.see(tk.END)
        self.log_text_widget.config(state=tk.DISABLED)

    def update_user_info_display(self):
        if self.controller.current_user_id:
            user_data = get_or_create_user(self.controller.current_user_id)
            info = f"👤 學號: {user_data['學號']} | 💰 金額: {user_data['累積金額']} | ⚠️ 爽約: {user_data['爽約次數']} | 🚫 未取衣: {user_data['未取衣次數']} | 🤝 幫拿: {user_data['幫拿衣次數']}"
            self.user_info_label.config(text=info, fg="blue")

    def update_status_display(self):
        for i, w in enumerate(washers):
            if w["is_empty"]:
                status_text = f"機台 {w['id']}: ■ 空機"
                status_color = GREEN
            else:
                if w["remaining_time"] > 0:
                    display_time = w["remaining_time"] + 5
                    status_text = f"機台 {w['id']}: ■ 使用中 (使用者: {w['user']:<9}, 剩餘: {display_time:2d} 分鐘)"
                    status_color = RED
                else:
                    status_text = f"機台 {w['id']}: ■ 已洗完 (使用者: {w['user']:<9}, 未取衣: {w['uncollected_time']:2d} 分鐘)"
                    status_color = GREEN
            self.washer_labels[i].config(text=status_text, fg=status_color)
        self.master.update_idletasks()


class LaundryApp:
    def __init__(self, master):
        self.master = master
        master.title("智慧洗衣系統")
        master.geometry("500x650")

        self.current_user_id = None
        self.target_machine_id = None

        self.login_frame = LoginFrame(master, self)
        self.main_app_frame = MainAppFrame(master, self)

        self.show_frame(self.login_frame)

    def show_frame(self, frame_to_show):
        if frame_to_show == self.login_frame:
            self.main_app_frame.pack_forget()
            self.login_frame.pack(fill="both", expand=True)
        elif frame_to_show == self.main_app_frame:
            self.login_frame.pack_forget()
            self.main_app_frame.pack(fill="both", expand=True)
            self.main_app_frame.update_user_info_display()
            self.main_app_frame.update_status_display()

        # 強制 Tkinter 刷新畫面，確保彈出視窗關閉後能順利切回登入頁
        self.master.update()

    def login_command(self, event=None):
        student_id_input = self.login_frame.student_id_entry.get().strip().upper()

        if not student_id_input:
            messagebox.showwarning("輸入錯誤", "學號不能為空！")
            return

        self.current_user_id = student_id_input
        user_data = get_or_create_user(self.current_user_id)

        # 清空舊紀錄並切換畫面
        self.main_app_frame.log_text_widget.config(state=tk.NORMAL)
        self.main_app_frame.log_text_widget.delete('1.0', tk.END)
        self.main_app_frame.log_text_widget.insert(tk.END, "=== 智慧洗衣系統 ===")
        self.main_app_frame.log_text_widget.config(state=tk.DISABLED)
        self.show_frame(self.main_app_frame)

        self.main_app_frame.log_message(f"[系統] {self.current_user_id} 登入成功。")

        # ==========================================
        # 🛠️ 測試專用：每次登入前，無條件強制把所有機台塞滿
        # 這樣就能保證你每次進去「每一台都是使用中」
        # ==========================================
        for w in washers:
            w["is_empty"] = False
            w["remaining_time"] = random.randint(5, 10)  # 隨機給 5~10 分鐘，加快測試
            w["user"] = generate_virtual_id()
            w["uncollected_time"] = 0
            w["notified_10m"] = False
        # ==========================================

        # ⚡ 關鍵修復：在判斷有無空機、跳出視窗前，強制將剛剛塞滿的狀態畫到螢幕上
        self.main_app_frame.update_status_display()
        self.master.update()

        # 自動判斷洗衣邏輯
        empty_washers = [w for w in washers if w["is_empty"]]
        if empty_washers:
            self.target_machine_id = empty_washers[0]["id"]
            self.main_app_frame.log_message(f"[系統] 現場有空機！已為您分配【機台 {self.target_machine_id}】。")

            w = next(w for w in washers if w["id"] == self.target_machine_id)
            w["is_empty"] = False
            w["remaining_time"] = WASH_TIME
            w["user"] = self.current_user_id
            w["notified_10m"] = False
            self.main_app_frame.log_message(
                f"[報到成功] 您已開始使用【機台 {self.target_machine_id}】 ({WASH_TIME} 分鐘)。")
        else:
            # 預約機制
            if len(waiting_queue) >= 12:
                messagebox.showinfo("失敗", "候位人數已滿 (12人)！請稍後再試。")
                self.logout()
                return

            active_machines = [w for w in washers if not w["is_empty"]]
            min_machine = min(active_machines, key=lambda x: x["remaining_time"])
            min_wait = min_machine["remaining_time"] + 5

            self.main_app_frame.log_message(
                f"[系統] 目前最快空出的機台是【機台 {min_machine['id']}】，需等待約 {min_wait} 分鐘。")

            ans = messagebox.askyesno("預約候位",
                                      f"目前最快空出的機台是【機台 {min_machine['id']}】，需等待約 {min_wait} 分鐘。\n\n請問是否確定預約候位？")
            if ans:
                waiting_queue.append(self.current_user_id)
                self.target_machine_id = min_machine['id']
                self.main_app_frame.log_message(
                    f"[成功] 預約成功！您已獲分配【機台 {self.target_machine_id}】 (排第 {len(waiting_queue)} 位)。")
            else:
                self.main_app_frame.log_message("已取消預約。")
                self.target_machine_id = None
                self.logout()  # 取消預約代表目前無事可做，直接登出
                return

        self.main_app_frame.update_status_display()
        self.main_app_frame.update_user_info_display()

    def advance_time(self):
        if not self.current_user_id:
            return

        minutes_passed = 5
        self.main_app_frame.log_message(f"\n系統時間前進了 {minutes_passed} 分鐘...")

        for w in washers:
            is_target = (self.target_machine_id is not None) and (w["id"] == self.target_machine_id)
            is_my_laundry = (w["user"] == self.current_user_id)

            # 1. 處理正在洗衣服的機台
            if not w["is_empty"] and w["remaining_time"] > 0:
                w["remaining_time"] -= minutes_passed
                display_time = w["remaining_time"] + 5

                if is_target:
                    if 0 < display_time <= 10 and not w["notified_10m"]:
                        w["notified_10m"] = True
                        if is_my_laundry:
                            self.main_app_frame.log_message(
                                f"[專屬通知] 您使用的【機台 {w['id']}】還有 {display_time - 5} 分鐘即將洗完！")
                        else:
                            self.main_app_frame.log_message(
                                f"[專屬通知] 您預約的【機台 {w['id']}】當前使用者還有 {display_time} 分鐘即將完成！")

                if w["remaining_time"] <= 0:
                    w["remaining_time"] = 0
                    w["uncollected_time"] = 0
                    if is_my_laundry:
                        self.main_app_frame.log_message(f"[專屬通知] 您使用的【機台 {w['id']}】洗好衣物了！")
                        ans = messagebox.askyesno("洗衣完成",
                                                  f"您使用的【機台 {w['id']}】洗好衣物了！\n\n👉 請問是否現在立刻取衣？")
                        if ans:
                            w["is_empty"] = True
                            w["user"] = None
                            self.main_app_frame.log_message(f"[成功] 您已順利取走衣物，【機台 {w['id']}】現在為空機。")
                        else:
                            self.main_app_frame.log_message("[系統] 了解，機台將開始計算逾時時間。")
                    else:
                        if is_target:
                            self.main_app_frame.log_message(
                                f"[專屬通知] 您預約的【機台 {w['id']}】當前使用者已完成洗衣流程！即將可以使用。")
                        else:
                            # 背景機台全自動清空
                            w["is_empty"] = True
                            w["user"] = None
                            w["remaining_time"] = 0
                            w["uncollected_time"] = 0
                            w["notified_10m"] = False

            # 2. 處理洗完未取衣的機台
            elif not w["is_empty"] and w["remaining_time"] == 0:
                w["uncollected_time"] += minutes_passed

                if is_target:
                    # 幫拿機制：非自己衣服，且逾時 5 分鐘以上
                    if not is_my_laundry and w["uncollected_time"] >= 5:
                        self.main_app_frame.log_message(
                            f"[系統] 前一位使用者已超過 {w['uncollected_time']} 分鐘未取衣。")

                        help_action = False
                        if w["uncollected_time"] < 15:
                            help_action = messagebox.askyesno("幫忙取衣",
                                                              f"前一位使用者已超過 {w['uncollected_time']} 分鐘未取衣。\n\n請問您是否要幫忙取出衣物以開始使用？")

                        if help_action or w["uncollected_time"] >= 15:
                            if help_action:
                                helper_data = get_or_create_user(self.current_user_id)
                                helper_data["幫拿衣次數"] += 1
                                helper_data["累積金額"] += 5
                                self.main_app_frame.log_message("[獎勵] 感謝幫忙！您的「幫拿衣次數」+1，累積金額 +5 元。")

                            if not help_action and w["uncollected_time"] >= 15:
                                self.main_app_frame.log_message(f"[系統] 已強制將前一位使用者的衣物取出，完成淨空。")

                            old_user = get_or_create_user(w["user"])
                            old_user["未取衣次數"] += 1
                            if old_user["未取衣次數"] >= 3:
                                old_user["累積金額"] -= 30
                                old_user["未取衣次數"] = 0

                            w["is_empty"] = True
                            w["user"] = None
                            w["remaining_time"] = 0
                            w["uncollected_time"] = 0
                            w["notified_10m"] = False
                            continue
                        else:
                            self.main_app_frame.log_message("[系統] 未開蓋，需繼續等待。")

                # 違規機制：自己的衣服逾時未取
                if is_my_laundry and w["uncollected_time"] >= 5:
                    user_data = get_or_create_user(self.current_user_id)
                    if w["uncollected_time"] == 5:
                        user_data["未取衣次數"] += 1

                    self.main_app_frame.log_message(
                        f"[違規] 您已超過 {w['uncollected_time']} 分鐘未取衣 (目前累計: {user_data['未取衣次數']} 次)")

                    pickup_action = False
                    if w["uncollected_time"] < 15:
                        pickup_action = messagebox.askyesno("逾時未取",
                                                            f"您已超過 {w['uncollected_time']} 分鐘未取衣！\n\n👉 請問是否現在立刻取衣？")

                    if pickup_action:
                        w["is_empty"] = True
                        w["user"] = None
                        self.main_app_frame.log_message(f"[成功] 您已順利取走衣物，【機台 {w['id']}】現在為空機。")

                    if w["uncollected_time"] >= 15:
                        w["is_empty"] = True
                        w["user"] = None
                        self.main_app_frame.log_message(f"[違規] 已超過 15 分鐘未取衣，已強制將您的衣物取出，完成淨空。")

                    if user_data["未取衣次數"] >= 3:
                        user_data["累積金額"] -= 30
                        user_data["未取衣次數"] = 0
                        self.main_app_frame.log_message(f"[懲罰] 您已滿 3 次未取衣，累積金額 -30 元！")

        # 3. 處理排隊遞補 (專注於使用者正在等的機台)
        target_machine = next((w for w in washers if w["id"] == self.target_machine_id), None)
        if target_machine and target_machine["is_empty"] and self.current_user_id in waiting_queue:
            self.main_app_frame.log_message(
                f"\n[系統通知] 【機台 {self.target_machine_id}】已空出！輪到預約者 {self.current_user_id}。")

            show_up = messagebox.askyesno("機台空出",
                                          f"【機台 {self.target_machine_id}】已空出！輪到您了。\n\n請問是否開始洗衣？")
            waiting_queue.remove(self.current_user_id)

            if show_up:
                target_machine["is_empty"] = False
                target_machine["remaining_time"] = WASH_TIME
                target_machine["user"] = self.current_user_id
                target_machine["uncollected_time"] = 0
                target_machine["notified_10m"] = False
                self.main_app_frame.log_message(f"[成功] 【機台 {self.target_machine_id}】開始洗衣 ({WASH_TIME} 分鐘)。")
            else:
                # 🛠️ 爽約後跳視窗，並且立即登出退回主畫面
                no_show_user = get_or_create_user(self.current_user_id)
                no_show_user["爽約次數"] += 1
                self.main_app_frame.log_message(
                    f"[違規] 您未按時洗衣，爽約次數 +1 (目前累計: {no_show_user['爽約次數']} 次)")

                if no_show_user["爽約次數"] >= 3:
                    no_show_user["累積金額"] -= 50
                    no_show_user["爽約次數"] = 0
                    self.main_app_frame.log_message(f"[懲罰] 滿 3 次爽約，累積金額 -50 元！")
                    messagebox.showwarning("爽約懲罰", "您已滿 3 次爽約，累積金額扣除 50 元！\n\n系統將自動為您登出。")
                else:
                    messagebox.showinfo("放棄預約", "您已放棄本次洗衣，系統將為您自動登出。")

                self.target_machine_id = None
                self.logout()
                return  # ⚡ 立刻中斷執行，防止後面又跳出「流程結束」視窗

        # 4. 背景機台隨機填補機制
        for w in washers:
            if w["is_empty"] and w["id"] != self.target_machine_id and random.random() < 0.6:
                w["is_empty"] = False
                w["remaining_time"] = WASH_TIME
                w["user"] = generate_virtual_id()
                w["uncollected_time"] = 0
                w["notified_10m"] = False

        self.main_app_frame.update_status_display()
        self.main_app_frame.update_user_info_display()

        # 每推進一次時間，檢查使用者是否還有未完成的事項
        self.check_active_status()

    def check_active_status(self):
        """檢查該使用者是否還在洗衣服或排隊中，若否則自動跳轉"""
        is_active = any(w["user"] == self.current_user_id for w in washers) or (self.current_user_id in waiting_queue)

        if not is_active:
            messagebox.showinfo("流程結束", "您的洗衣流程已全部結束！系統將為您登出。")
            self.logout()

    def logout(self):
        """處理手動/自動登出，清空狀態並退回登入畫面"""
        self.current_user_id = None
        self.target_machine_id = None
        self.login_frame.student_id_entry.delete(0, tk.END)
        self.login_frame.update_info("請輸入學號登入", BLACK)
        self.show_frame(self.login_frame)


if __name__ == "__main__":
    root = tk.Tk()
    app = LaundryApp(root)
    root.mainloop()

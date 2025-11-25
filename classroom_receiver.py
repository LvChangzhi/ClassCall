# classroom_receiver.py

import socket
import threading
import time
import tkinter as tk
from tkinter import simpledialog, messagebox
import pyttsx3


class ClassroomReceiverGUI:
    def __init__(self):
        # 创建主窗口
        self.root = tk.Tk()
        self.root.title("教室端接收器")
        self.root.geometry("450x300")
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

        # 默认端口和IP
        self.port = 9999
        self.listen_ips = ['0.0.0.0']  # 默认监听所有接口

        # 创建端口选择区域
        port_frame = tk.Frame(self.root)
        port_frame.pack(fill='x', padx=10, pady=5)

        tk.Label(port_frame, text="监听端口:").pack(side='left')
        self.port_label = tk.Label(port_frame, text=str(self.port))
        self.port_label.pack(side='left', padx=5)
        tk.Button(port_frame, text="修改端口", command=self.change_port).pack(side='left', padx=5)

        # 创建IP选择区域
        ip_frame = tk.Frame(self.root)
        ip_frame.pack(fill='x', padx=10, pady=5)

        tk.Label(ip_frame, text="监听IP:").pack(side='left')
        self.ip_label = tk.Label(ip_frame, text=self.format_ips())
        self.ip_label.pack(side='left', padx=5)
        tk.Button(ip_frame, text="修改IP", command=self.change_ips).pack(side='left', padx=5)

        # 创建当前呼叫显示区域
        current_call_frame = tk.LabelFrame(self.root, text="当前呼叫", padx=10, pady=10)
        current_call_frame.pack(fill='both', expand=True, padx=10, pady=10)

        # 科目显示
        self.subject_label = tk.Label(current_call_frame, text="科目: ", font=("Arial", 12))
        self.subject_label.pack(anchor='w')

        # 学生列表显示
        self.students_label = tk.Label(current_call_frame, text="学生: ", font=("Arial", 14, "bold"))
        self.students_label.pack(anchor='w', pady=(10, 0))

        # 呼叫时间显示
        self.time_label = tk.Label(current_call_frame, text="", font=("Arial", 10))
        self.time_label.pack(anchor='e', pady=(20, 0))

        # 服务器状态
        self.server_running = False
        self.server_thread = None

        # 启动服务器
        self.start_server_in_thread()

    def format_ips(self):
        """格式化显示IP地址"""
        if '0.0.0.0' in self.listen_ips:
            return "所有接口"
        return ", ".join(self.listen_ips[:2]) + ("..." if len(self.listen_ips) > 2 else "")

    def change_port(self):
        """修改监听端口"""
        try:
            new_port = simpledialog.askinteger(
                "修改端口",
                "请输入新的端口号:",
                initialvalue=self.port,
                minvalue=1,
                maxvalue=65535
            )
            if new_port and new_port != self.port:
                # 停止当前服务器
                self.server_running = False
                if self.server_thread:
                    self.server_thread.join(timeout=2)

                # 更新端口
                self.port = new_port
                self.port_label.config(text=str(self.port))

                # 重启服务器
                self.start_server_in_thread()
                messagebox.showinfo("成功", f"端口已更改为 {self.port}")
        except Exception as e:
            messagebox.showerror("错误", f"修改端口失败: {e}")

    def change_ips(self):
        """修改监听IP地址"""
        try:
            current_ips = ",".join(self.listen_ips) if self.listen_ips else ""
            new_ips_str = simpledialog.askstring(
                "修改监听IP",
                "请输入监听IP地址(多个IP用逗号分隔，输入0.0.0.0监听所有接口):",
                initialvalue=current_ips
            )

            if new_ips_str is not None:  # 用户点击确定而不是取消
                new_ips = [ip.strip() for ip in new_ips_str.split(",") if ip.strip()]

                if not new_ips:
                    messagebox.showerror("错误", "至少需要指定一个IP地址")
                    return

                # 特殊处理：如果包含0.0.0.0，则只保留这一个
                if '0.0.0.0' in new_ips:
                    new_ips = ['0.0.0.0']

                # 停止当前服务器
                self.server_running = False
                if self.server_thread:
                    self.server_thread.join(timeout=2)

                # 更新IP
                self.listen_ips = new_ips
                self.ip_label.config(text=self.format_ips())

                # 重启服务器
                self.start_server_in_thread()
                messagebox.showinfo("成功", f"监听IP已更新为: {self.format_ips()}")
        except Exception as e:
            messagebox.showerror("错误", f"修改IP失败: {e}")

    def update_current_call(self, students, subject):
        """更新当前呼叫显示"""
        # 更新科目
        self.subject_label.config(text=f"科目: {subject}")

        # 更新学生列表
        students_text = ", ".join(students)
        self.students_label.config(text=f"学生: {students_text}")

        # 更新时间
        self.time_label.config(text=time.strftime("%Y-%m-%d %H:%M:%S"))

    def speak_names(self, names, subject):
        """
        使用TTS引擎播报学生姓名
        """
        try:
            # 更新GUI显示
            self.update_current_call(names, subject)

            # 初始化TTS引擎
            engine = pyttsx3.init()
            # 设置语速（可选）
            engine.setProperty('rate', 150)
            # 播报内容
            message = f"呼叫学生{'和'.join(names)}，{subject}老师叫你去办公室"
            engine.say(message)
            engine.runAndWait()
        except Exception as e:
            print(f"TTS播报出错: {e}")

    def handle_client(self, client_socket, client_addr):
        """
        处理来自教师端的连接
        """
        try:
            # 接收数据
            data = client_socket.recv(1024).decode('utf-8')

            # 解析数据
            students = []
            subject = "未知"

            if "|" in data:
                parts = data.split("|")
                for part in parts:
                    if part.startswith("CALL:"):
                        students = part[5:].split(',')
                    elif part.startswith("SUBJECT:"):
                        subject = part[8:]
            elif data.startswith("CALL:"):
                # 兼容旧版本数据格式
                students = data[5:].split(',')

            if students:
                # 在新线程中播报，避免阻塞网络监听
                tts_thread = threading.Thread(target=self.speak_names, args=(students, subject))
                tts_thread.daemon = True
                tts_thread.start()
        except Exception as e:
            print(f"处理客户端请求时出错: {e}")
        finally:
            client_socket.close()

    def start_server(self):
        """
        启动TCP服务器监听教师端指令
        """
        servers = []
        try:
            # 为每个IP创建一个服务器socket
            for ip in self.listen_ips:
                try:
                    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                    server.bind((ip, self.port))
                    server.listen(5)
                    servers.append(server)
                except Exception as e:
                    print(f"无法绑定到 {ip}:{self.port} - {e}")

            if not servers:
                print("没有可用的网络接口")
                return

            self.server_running = True

            while self.server_running:
                try:
                    # 轮询所有服务器socket
                    for server in servers:
                        server.settimeout(1.0)  # 设置超时以便能响应停止信号
                        try:
                            client_socket, addr = server.accept()

                            # 为每个连接创建新线程处理，避免阻塞其他连接
                            client_thread = threading.Thread(
                                target=self.handle_client,
                                args=(client_socket, addr)
                            )
                            client_thread.daemon = True
                            client_thread.start()
                        except socket.timeout:
                            # 超时继续下一个服务器
                            continue
                except Exception as e:
                    if self.server_running:
                        print(f"服务器接受连接时出错: {e}")
                        time.sleep(1)  # 出错时短暂休眠再继续尝试
        except Exception as e:
            print(f"服务器启动失败: {e}")
        finally:
            for server in servers:
                try:
                    server.close()
                except:
                    pass

    def start_server_in_thread(self):
        """在单独线程中启动服务器"""
        self.server_thread = threading.Thread(target=self.start_server)
        self.server_thread.daemon = True
        self.server_thread.start()

    def on_closing(self):
        """窗口关闭事件处理"""
        self.server_running = False
        self.root.destroy()

    def run(self):
        """运行GUI主循环"""
        self.root.mainloop()


if __name__ == "__main__":
    try:
        app = ClassroomReceiverGUI()
        app.run()
    except KeyboardInterrupt:
        print("\n教室端已安全退出")

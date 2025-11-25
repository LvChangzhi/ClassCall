# teacher_caller.py

import tkinter as tk
from tkinter import messagebox, ttk
import socket


def send_call_request():
    """
    发送叫号请求到教室端
    """
    ip = ip_entry.get()
    port = int(port_entry.get())
    students = students_entry.get()
    subject = subject_var.get()

    if not ip or not port or not students:
        messagebox.showerror("错误", "请填写所有字段")
        return

    try:
        # 创建TCP客户端套接字
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        # 连接到教室端
        client_socket.connect((ip, port))
        # 构造并发送消息（使用自定义协议）
        message = f"CALL:{students}|SUBJECT:{subject}"
        client_socket.send(message.encode('utf-8'))
        # 关闭连接
        client_socket.close()
        messagebox.showinfo("成功", "叫号指令已发送")
    except Exception as e:
        messagebox.showerror("连接失败", f"无法连接到教室端\n{str(e)}")


# 创建主窗口
root = tk.Tk()
root.title("教师叫号控制台")
root.geometry("300x350")

# IP地址输入框
tk.Label(root, text="教室端IP:").pack(pady=5)
ip_entry = tk.Entry(root)
ip_entry.pack(pady=5)
ip_entry.insert(0, "127.0.0.1")  # 默认值

# 端口号输入框
tk.Label(root, text="端口:").pack(pady=5)
port_entry = tk.Entry(root)
port_entry.pack(pady=5)
port_entry.insert(0, "9999")  # 默认值

# 学生姓名输入框（多个用逗号分隔）
tk.Label(root, text="学生姓名(逗号分隔):").pack(pady=5)
students_entry = tk.Entry(root)
students_entry.pack(pady=5)

# 科目选择下拉框
tk.Label(root, text="任课科目:").pack(pady=5)
subject_var = tk.StringVar()
subject_combo = ttk.Combobox(root, textvariable=subject_var,
                            values=["语文", "数学", "英语", "物理", "化学", "生物", "历史", "地理", "政治"],
                            state="readonly")
subject_combo.pack(pady=5)
subject_combo.set("语文")  # 默认值

# 发送按钮
send_button = tk.Button(root, text="发送叫号", command=send_call_request)
send_button.pack(pady=20)

# 启动GUI事件循环
root.mainloop()

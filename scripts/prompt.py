"""Local-only setup dialog. No fields are passed through command arguments."""
from oauth import Stop


def credentials(validate):
    try:
        import tkinter as tk
        from tkinter import ttk
        root = tk.Tk()
    except Exception:
        raise Stop('无法启动本机窗口。请检查 Tk 和桌面环境，或在私人终端使用 login --app 应用名。') from None
    root.title('百度网盘随存随取 · 本机配置')
    root.resizable(False, False)
    frame = ttk.Frame(root, padding=24)
    frame.grid()
    ttk.Label(frame, text='连接自己的百度网盘应用', font=('', 16, 'bold')).grid(
        row=0, columnspan=2, sticky='w', pady=(0, 12))
    fields = []
    for i, label in enumerate(('应用名称', 'App Key', 'Secret Key'), 1):
        ttk.Label(frame, text=label).grid(row=i, column=0, sticky='w', padx=(0, 14))
        field = ttk.Entry(frame, width=36, show='*' if i > 1 else '', exportselection=False)
        field.grid(row=i, column=1, pady=5)
        fields.append(field)
    ttk.Label(frame, text='将打开百度授权页。成功后，应用密钥和令牌会保存到\n本机系统凭据库，并替换本机旧授权。仅在私人电脑使用。').grid(
        row=4, columnspan=2, sticky='w', pady=(12, 0))
    error = ttk.Label(frame, foreground='#bb3322')
    error.grid(row=5, columnspan=2, sticky='w', pady=6)
    result = []

    def submit(event=None):
        name, ak, sk = (field.get().strip() for field in fields)
        try:
            validate(name)
        except Stop:
            return error.configure(text='请填写应用名称，不要填写路径。')
        if not ak or not sk:
            return error.configure(text='请填入两项应用密钥。')
        result.extend((name, ak, sk))
        root.destroy()

    ttk.Button(frame, text='取消', command=root.destroy).grid(row=6, column=0)
    ttk.Button(frame, text='继续授权', command=submit).grid(row=6, column=1, sticky='e')
    root.bind('<Return>', submit)
    root.bind('<Escape>', lambda event: root.destroy())
    fields[0].focus_set()
    root.mainloop()
    if not result:
        raise Stop('已取消，未修改本机授权。')
    return result

"""Prepare a private runtime and optionally connect from a desktop Agent."""
import argparse
import sys

def prepare():
    if sys.version_info < (3, 9):
        sys.exit('请助手选择已安装的 Python 3.9 或更高版本。')
    try:
        import tkinter
    except ImportError:
        sys.exit('请助手切换到带 Tk 的本机 Python。')
    import oauth
    oauth.vault()


def connect(replace=False):
    import oauth
    from save import component
    vault = oauth.vault()
    if not replace and vault.get_password(oauth.service, 'active'):
        record = oauth.session('status')
        import time
        if record['renewable'] or record['expires'] > time.time():
            print('已找到可续期的本机授权记录。' if record['renewable'] else '已有旧版有效记录，重新配置一次可开启自动续期。')
            return
    print('正在启动本机配置窗口。请在窗口填写应用名称、AK 和 SK，再到百度确认授权。', flush=True)
    oauth.session('login', validate=component)
    if not oauth.session('status')['renewable']:
        sys.exit('未验证到可续期记录，请检查系统凭据库。')
    print('本机可续期授权记录已验证。')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['prepare', 'connect', 'reconfigure'])
    action = parser.parse_args().action
    import oauth
    try:
        prepare()
    except oauth.Stop as exc:
        sys.exit(str(exc))
    if action == 'prepare':
        print('本机运行环境已就绪，未启动授权。')
        return
    import oauth
    try:
        connect(action == 'reconfigure')
    except oauth.Stop as exc:
        sys.exit(str(exc))
    except Exception:
        sys.exit('未完成配置，请助手检查桌面访问权限、系统凭据库和本机回调端口。')


if __name__ == '__main__':
    try:
        main()
    except OSError:
        sys.exit('本机环境准备失败，请助手检查本机桌面和系统凭据库。')

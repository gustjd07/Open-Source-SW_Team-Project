"""Launch a desktop interface or analyze an image from the command line."""
import argparse
import base64
import json
from pathlib import Path
import cv2
from analyzer import analyze, load_image, save_image, render_report, fit_image


def gui():
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk
    root = tk.Tk()
    root.title('Thumbnail Analyzer | 썸네일 이미지 분석기')
    root.geometry('1050x760')
    root.minsize(700, 500)
    state = {'report': None, 'result': None, 'photo': None}
    toolbar = ttk.Frame(root, padding=12)
    toolbar.pack(fill='x')
    status = tk.StringVar(value='이미지를 선택하면 밝기, 대비, 채도, 선명도와 대표 색상을 분석합니다.')
    panel = ttk.Label(root, anchor='center', text='JPG / PNG / WEBP 이미지 선택')
    panel.pack(fill='both', expand=True, padx=12, pady=8)
    def refresh(event=None):
        if state['report'] is None: return
        display = fit_image(state['report'], max(100, panel.winfo_width()-12), max(100, panel.winfo_height()-12))
        ok, data = cv2.imencode('.png', display)
        if ok:
            state['photo'] = tk.PhotoImage(data=base64.b64encode(data.tobytes()).decode('ascii'), format='png')
            panel.configure(image=state['photo'], text='')
    def choose():
        path = filedialog.askopenfilename(filetypes=[('Images', '*.jpg *.jpeg *.png *.webp *.bmp'), ('All files', '*.*')])
        if not path: return
        try:
            image = load_image(path)
            state['result'] = analyze(image)
            state['report'] = render_report(image, state['result'])
            status.set(f"분석 완료: {Path(path).name}")
            save_btn.configure(state='normal')
            json_btn.configure(state='normal')
            refresh()
        except Exception as exc:
            messagebox.showerror('분석 오류', str(exc))
    def export(is_json=False):
        ext = '.json' if is_json else '.png'
        path = filedialog.asksaveasfilename(defaultextension=ext, filetypes=[('JSON' if is_json else 'PNG', '*' + ext)])
        if not path: return
        try:
            if is_json:
                Path(path).write_text(json.dumps(state['result'], indent=2, ensure_ascii=False), encoding='utf-8')
            else: save_image(path, state['report'])
            status.set(f'저장 완료: {path}')
        except Exception as exc: messagebox.showerror('저장 오류', str(exc))
    ttk.Button(toolbar, text='이미지 선택', command=choose).pack(side='left', padx=4)
    save_btn = ttk.Button(toolbar, text='결과 PNG 저장', command=export, state='disabled')
    save_btn.pack(side='left', padx=4)
    json_btn = ttk.Button(toolbar, text='데이터 JSON 저장', command=lambda: export(True), state='disabled')
    json_btn.pack(side='left', padx=4)
    ttk.Label(root, textvariable=status, padding=12).pack(fill='x')
    panel.bind('<Configure>', refresh)
    root.mainloop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('image', nargs='?', help='Input image; omit to open the desktop UI')
    parser.add_argument('--output', default='report.png', help='Output report PNG path')
    parser.add_argument('--json', dest='json_path', help='Optional JSON metrics path')
    args = parser.parse_args()
    if not args.image:
        gui()
        return
    image = load_image(args.image)
    result = analyze(image)
    save_image(args.output, render_report(image, result))
    if args.json_path:
        p = Path(args.json_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False, indent=2))
    print(f'Report saved: {args.output}')

if __name__ == '__main__':
    main()

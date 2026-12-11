"""Tkinter desktop interface for FaceShield."""
import base64
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import cv2
from privacy import FaceDetector, read_image, save_image, protect_faces


class FaceShieldApp:
    def __init__(self, root):
        self.root = root
        self.detector = FaceDetector()
        self.image = self.result = None
        self.source = None
        self.faces = []
        self.photos = []
        self.strength = tk.IntVar(value=80)
        self.mode = tk.StringVar(value='pixelate')
        self.status = tk.StringVar(value='Open an image or try the included sample.')
        root.title('FaceShield | Photo Privacy Tool')
        root.minsize(900, 630)
        root.geometry('1000x680')
        panel = ttk.Frame(root, padding=18)
        panel.pack(fill='both', expand=True)
        ttk.Label(panel, text='FaceShield', font=('Arial', 24, 'bold')).pack(anchor='w')
        ttk.Label(panel, text='Automatic face masking • Local processing • Original preserved').pack(anchor='w', pady=(0, 14))
        toolbar = ttk.Frame(panel)
        toolbar.pack(fill='x')
        ttk.Button(toolbar, text='Open image', command=self.open_image).pack(side='left', padx=(0, 6))
        ttk.Button(toolbar, text='Try sample', command=self.sample).pack(side='left')
        self.save_button = ttk.Button(toolbar, text='Save result', command=self.save, state='disabled')
        self.save_button.pack(side='right')
        controls = ttk.Frame(panel)
        controls.pack(fill='x', pady=12)
        ttk.Label(controls, text='Filter:').pack(side='left')
        for mode in ('pixelate', 'blur'):
            ttk.Radiobutton(controls, text=mode.title(), variable=self.mode, value=mode, command=self.refresh).pack(side='left', padx=5)
        ttk.Label(controls, text='Strength:').pack(side='left', padx=(20, 5))
        tk.Scale(controls, from_=1, to=100, orient='horizontal', variable=self.strength,
                 showvalue=True, length=220, command=lambda _: self.refresh()).pack(side='left')
        previews = ttk.Frame(panel)
        self.labels = []
        for index, caption in enumerate(('Original', 'Protected')):
            frame = ttk.LabelFrame(previews, text=caption, padding=6)
            frame.grid(row=0, column=index, sticky='nsew', padx=5)
            previews.columnconfigure(index, weight=1)
            label = ttk.Label(frame, text='No image', anchor='center')
            label.pack(fill='both', expand=True)
            self.labels.append(label)
        previews.rowconfigure(0, weight=1)
        ttk.Label(panel, text='Check every face before sharing. Detection and masking are not guaranteed.', foreground='#805500').pack(side='bottom', anchor='w')
        ttk.Label(panel, textvariable=self.status, wraplength=850).pack(side='bottom', anchor='w', pady=(12, 3))
        previews.pack(fill='both', expand=True)

    def open_image(self):
        path = filedialog.askopenfilename(filetypes=[('Images', '*.png *.jpg *.jpeg *.bmp *.webp'), ('All files', '*.*')])
        if path:
            self.load(path)

    def sample(self):
        self.load(Path(__file__).parent / 'assets' / 'sample.png')

    def load(self, path):
        try:
            image = read_image(path)
            faces = self.detector.detect(image)
        except (OSError, ValueError, RuntimeError, cv2.error) as e:
            messagebox.showerror('Image error', str(e))
            return
        self.image, self.faces, self.source = image, faces, Path(path)
        self.refresh()

    def preview(self, image):
        h, w = image.shape[:2]
        scale = min(350/w, 350/h, 1)
        resized = cv2.resize(image, (max(1, round(w*scale)), max(1, round(h*scale))), interpolation=cv2.INTER_AREA)
        ok, data = cv2.imencode('.png', resized)
        if not ok:
            raise ValueError('Preview encoding failed.')
        return tk.PhotoImage(data=base64.b64encode(data.tobytes()).decode('ascii'))

    def refresh(self):
        if self.image is None:
            return
        self.result = protect_faces(self.image, self.faces, self.strength.get(), self.mode.get())
        self.photos = [self.preview(self.image), self.preview(self.result)]
        for label, photo in zip(self.labels, self.photos):
            label.configure(image=photo, text='')
        if self.faces:
            self.status.set(f'Detected faces: {len(self.faces)} | {self.mode.get()} | Strength: {self.strength.get()}')
            self.save_button.configure(state='normal')
        else:
            self.status.set('No faces detected. Try a clear, front-facing photo. Saving is disabled.')
            self.save_button.configure(state='disabled')

    def save(self):
        if self.result is None or not self.faces:
            return
        path = filedialog.asksaveasfilename(defaultextension='.png', initialfile='protected.png',
                                            filetypes=[('PNG', '*.png'), ('JPEG', '*.jpg')])
        if not path:
            return
        if Path(path).resolve() == self.source.resolve():
            messagebox.showerror('Save error', 'Choose a different file to preserve the original.')
            return
        try:
            save_image(path, self.result)
            self.status.set(f'Saved: {path}')
        except (OSError, ValueError, cv2.error) as e:
            messagebox.showerror('Save error', str(e))


def launch():
    root = tk.Tk()
    FaceShieldApp(root)
    root.mainloop()

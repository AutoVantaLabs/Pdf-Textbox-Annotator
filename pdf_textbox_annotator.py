#!/usr/bin/env python3
import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
import fitz  # PyMuPDF
from PIL import Image, ImageTk


def resource_path(relative_path: str) -> str:
    if getattr(sys, "_MEIPASS", None):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath(os.path.dirname(__file__)), relative_path)


class PDFTextBoxAnnotator:
    def __init__(self, root):
        self.root = root
        self.root.title("PDF Text Box Annotator")

        self.doc = None
        self.pdf_path = None
        self.current_page_index = 0
        self.zoom = 1.5

        self.canvas_image = None
        self.tk_img = None
        self.drag_start = None
        self.drag_rect = None

        # Undo stack: list of dicts with annotation details
        self.undo_stack = []
        # Redo stack: same structure as undo stack
        self.redo_stack = []

        self._set_window_icon()
        self._build_ui()

    def _set_window_icon(self):
        try:
            icon_path = resource_path("pdf_textbox_annotator_icon.ico")
            if os.path.exists(icon_path):
                self.root.iconbitmap(icon_path)
        except Exception:
            pass

    def _build_ui(self):
        toolbar = tk.Frame(self.root)
        toolbar.pack(side=tk.TOP, fill=tk.X, padx=6, pady=6)

        tk.Button(toolbar, text="Open PDF", command=self.open_pdf).pack(side=tk.LEFT, padx=2)
        tk.Button(toolbar, text="Previous", command=self.prev_page).pack(side=tk.LEFT, padx=2)
        tk.Button(toolbar, text="Next", command=self.next_page).pack(side=tk.LEFT, padx=2)
        tk.Button(toolbar, text="Zoom -", command=self.zoom_out).pack(side=tk.LEFT, padx=2)
        tk.Button(toolbar, text="Zoom +", command=self.zoom_in).pack(side=tk.LEFT, padx=2)
        tk.Button(toolbar, text="Undo", command=self.undo_last_annotation).pack(side=tk.LEFT, padx=2)
        tk.Button(toolbar, text="Redo", command=self.redo_last_annotation).pack(side=tk.LEFT, padx=2)
        tk.Button(toolbar, text="Save As", command=self.save_pdf).pack(side=tk.LEFT, padx=2)

        self.page_label = tk.Label(toolbar, text="No PDF loaded")
        self.page_label.pack(side=tk.LEFT, padx=10)

        canvas_frame = tk.Frame(self.root)
        canvas_frame.pack(fill=tk.BOTH, expand=True)

        self.vbar = tk.Scrollbar(canvas_frame, orient=tk.VERTICAL)
        self.vbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.hbar = tk.Scrollbar(canvas_frame, orient=tk.HORIZONTAL)
        self.hbar.pack(side=tk.BOTTOM, fill=tk.X)

        self.canvas = tk.Canvas(
            canvas_frame,
            bg="#808080",
            xscrollcommand=self.hbar.set,
            yscrollcommand=self.vbar.set
        )
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.vbar.config(command=self.canvas.yview)
        self.hbar.config(command=self.canvas.xview)

        self.canvas.bind("<ButtonPress-1>", self.on_mouse_down)
        self.canvas.bind("<B1-Motion>", self.on_mouse_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_mouse_up)

        self.root.bind("<Control-z>", lambda event: self.undo_last_annotation())
        self.root.bind("<Control-y>", lambda event: self.redo_last_annotation())

    def open_pdf(self):
        path = filedialog.askopenfilename(
            title="Open PDF",
            filetypes=[("PDF files", "*.pdf")]
        )
        if not path:
            return

        try:
            if self.doc:
                self.doc.close()
            self.doc = fitz.open(path)
            self.pdf_path = path
            self.current_page_index = 0
            self.undo_stack = []
            self.redo_stack = []
            self.render_page()
        except Exception as e:
            messagebox.showerror("Open failed", f"Could not open PDF:\n\n{e}")

    def render_page(self):
        if not self.doc:
            return

        page = self.doc[self.current_page_index]
        matrix = fitz.Matrix(self.zoom, self.zoom)
        pix = page.get_pixmap(matrix=matrix, alpha=False)

        mode = "RGB" if pix.n < 4 else "RGBA"
        img = Image.frombytes(mode, [pix.width, pix.height], pix.samples)

        self.tk_img = ImageTk.PhotoImage(img)
        self.canvas.delete("all")
        self.canvas_image = self.canvas.create_image(0, 0, anchor="nw", image=self.tk_img)
        self.canvas.config(scrollregion=(0, 0, img.width, img.height))

        self.page_label.config(
            text=f"Page {self.current_page_index + 1} / {len(self.doc)} | Zoom {self.zoom:.1f}x"
        )

    def prev_page(self):
        if self.doc and self.current_page_index > 0:
            self.current_page_index -= 1
            self.render_page()

    def next_page(self):
        if self.doc and self.current_page_index < len(self.doc) - 1:
            self.current_page_index += 1
            self.render_page()

    def zoom_in(self):
        if self.doc:
            self.zoom = min(self.zoom + 0.25, 5.0)
            self.render_page()

    def zoom_out(self):
        if self.doc:
            self.zoom = max(self.zoom - 0.25, 0.5)
            self.render_page()

    def on_mouse_down(self, event):
        if not self.doc:
            return
        x = self.canvas.canvasx(event.x)
        y = self.canvas.canvasy(event.y)
        self.drag_start = (x, y)
        if self.drag_rect:
            self.canvas.delete(self.drag_rect)
            self.drag_rect = None

    def on_mouse_drag(self, event):
        if not self.doc or not self.drag_start:
            return

        x0, y0 = self.drag_start
        x1 = self.canvas.canvasx(event.x)
        y1 = self.canvas.canvasy(event.y)

        if self.drag_rect:
            self.canvas.coords(self.drag_rect, x0, y0, x1, y1)
        else:
            self.drag_rect = self.canvas.create_rectangle(
                x0, y0, x1, y1,
                outline="blue",
                width=2,
                dash=(4, 2)
            )

    def on_mouse_up(self, event):
        if not self.doc or not self.drag_start:
            return

        x0, y0 = self.drag_start
        x1 = self.canvas.canvasx(event.x)
        y1 = self.canvas.canvasy(event.y)
        self.drag_start = None

        rect = fitz.Rect(
            min(x0, x1) / self.zoom,
            min(y0, y1) / self.zoom,
            max(x0, x1) / self.zoom,
            max(y0, y1) / self.zoom
        )

        if self.drag_rect:
            self.canvas.delete(self.drag_rect)
            self.drag_rect = None

        if rect.width < 8 or rect.height < 8:
            return

        text = simpledialog.askstring("Insert text", "Enter text for the text box:")
        if text is None or not text.strip():
            return

        try:
            self._add_annotation(
                page_index=self.current_page_index,
                rect=rect,
                text=text.strip(),
                push_undo=True,
                clear_redo=True
            )
            self.render_page()
        except Exception as e:
            messagebox.showerror("Annotation failed", f"Could not create text box:\n\n{e}")

    def _add_annotation(self, page_index, rect, text, push_undo=True, clear_redo=False):
        page = self.doc[page_index]
        annot = page.add_freetext_annot(
            rect,
            text,
            fontsize=12,
            fontname="Helv",
            text_color=(0, 0, 0),
            fill_color=None,
            align=fitz.TEXT_ALIGN_LEFT,
        )
        annot.update()

        action = {
            "page_index": page_index,
            "rect": [rect.x0, rect.y0, rect.x1, rect.y1],
            "text": text,
            "xref": annot.xref,
        }

        if push_undo:
            self.undo_stack.append(action)

        if clear_redo:
            self.redo_stack = []

        return annot

    def undo_last_annotation(self):
        if not self.doc:
            return

        if not self.undo_stack:
            messagebox.showinfo("Undo", "There is nothing to undo.")
            return

        try:
            action = self.undo_stack.pop()
            page_index = action["page_index"]
            annot_xref = action["xref"]
            page = self.doc[page_index]

            annot_to_delete = None
            annot = page.first_annot
            while annot:
                if annot.xref == annot_xref:
                    annot_to_delete = annot
                    break
                annot = annot.next

            if annot_to_delete is None:
                messagebox.showwarning("Undo", "The last annotation could not be found.")
                self.render_page()
                return

            page.delete_annot(annot_to_delete)
            self.redo_stack.append(action)
            self.render_page()
        except Exception as e:
            messagebox.showerror("Undo failed", f"Could not undo the last annotation:\n\n{e}")

    def redo_last_annotation(self):
        if not self.doc:
            return

        if not self.redo_stack:
            messagebox.showinfo("Redo", "There is nothing to redo.")
            return

        try:
            action = self.redo_stack.pop()
            rect = fitz.Rect(*action["rect"])

            annot = self._add_annotation(
                page_index=action["page_index"],
                rect=rect,
                text=action["text"],
                push_undo=False,
                clear_redo=False
            )

            action["xref"] = annot.xref
            self.undo_stack.append(action)
            self.render_page()
        except Exception as e:
            messagebox.showerror("Redo failed", f"Could not redo the last annotation:\n\n{e}")

    def save_pdf(self):
        if not self.doc:
            return

        path = filedialog.asksaveasfilename(
            title="Save annotated PDF as",
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")]
        )
        if not path:
            return

        try:
            self.doc.save(path, garbage=4, deflate=True)
            messagebox.showinfo("Saved", f"Annotated PDF saved to:\n\n{path}")
        except Exception as e:
            messagebox.showerror("Save failed", f"Could not save PDF:\n\n{e}")


def main():
    root = tk.Tk()
    root.geometry("1100x800")
    PDFTextBoxAnnotator(root)
    root.mainloop()


if __name__ == "__main__":
    main()

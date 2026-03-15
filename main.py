import os
import re
import threading
import markdown
from tkhtmlview import HTMLLabel
import customtkinter as ctk
from dotenv import load_dotenv
from langchain_community.document_loaders import YoutubeLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

# ── env ────────────────────────────────────────────────────────────────────────
load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# ── theme ──────────────────────────────────────────────────────────────────────
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

BG        = "#0d0d0f"
SURFACE   = "#16161a"
SURFACE2  = "#1e1e24"
BORDER    = "#2a2a35"
ACCENT    = "#6c63ff"
ACCENT2   = "#a78bfa"
TEXT      = "#e8e8f0"
MUTED     = "#6b6b80"
SUCCESS   = "#22d3a5"
ERROR     = "#ff6b6b"
WARNING   = "#f59e0b"

FONT_MONO  = ("Courier New", 12)
FONT_BODY  = ("Segoe UI", 12)
FONT_SMALL = ("Segoe UI", 10)
FONT_TITLE = ("Segoe UI", 22, "bold")
FONT_SUB   = ("Segoe UI", 11)

# ── core logic ─────────────────────────────────────────────────────────────────
chain       = None
vectorstore = None

def load_transcript(url):
    loader = YoutubeLoader.from_youtube_url(url, add_video_info=False)
    return loader.load()

def clean_docs(docs):
    for doc in docs:
        doc.page_content = re.sub(r'\b\d{10,}\b', '', doc.page_content)
        doc.page_content = re.sub(r'\n{3,}', '\n\n', doc.page_content).strip()
    return docs

def split_docs(docs):
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    return splitter.split_documents(docs)

def build_vectorstore(chunks):
    embeddings = GoogleGenerativeAIEmbeddings(
        model="gemini-embedding-001",
        google_api_key=GOOGLE_API_KEY
    )
    return FAISS.from_documents(chunks, embeddings)

def build_chain(vs):
    llm = ChatGoogleGenerativeAI(
        model="gemini-3-flash-preview",
        google_api_key=GOOGLE_API_KEY,
        temperature=0
    )
    retriever = vs.as_retriever(search_kwargs={"k": 4})
    prompt = PromptTemplate.from_template("""
You are an assistant that answers questions strictly based on the provided transcript context.
If the answer is not found in the transcript, respond with "I couldn't find that in the transcript."
Do not use any outside knowledge. Do not make anything up.

Context:
{context}

Question:
{question}

Answer:
""")
    def format_docs(docs):
        return "\n\n".join(d.page_content for d in docs)

    return (
        {"context": retriever | format_docs, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )

# ── app ────────────────────────────────────────────────────────────────────────
class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("YouTube QA")
        self.geometry("960x700")
        self.minsize(800, 600)
        self.configure(fg_color=BG)
        self._build_ui()

    # ── ui construction ────────────────────────────────────────────────────────
    def _build_ui(self):
        # left panel
        self.left = ctk.CTkFrame(self, fg_color=SURFACE, corner_radius=0, width=320)
        self.left.pack(side="left", fill="y")
        self.left.pack_propagate(False)
        self._build_left_panel()

        # right panel
        self.right = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        self.right.pack(side="right", fill="both", expand=True)
        self._build_right_panel()

    def _build_left_panel(self):
        pad = {"padx": 24, "pady": 0}

        # logo
        logo_frame = ctk.CTkFrame(self.left, fg_color="transparent")
        logo_frame.pack(fill="x", padx=24, pady=(32, 28))
        ctk.CTkLabel(logo_frame, text="▶", font=("Segoe UI", 26), text_color=ACCENT).pack(side="left")
        ctk.CTkLabel(logo_frame, text=" YouTube QA", font=FONT_TITLE, text_color=TEXT).pack(side="left")

        self._divider(self.left)

        # url section
        ctk.CTkLabel(self.left, text="YOUTUBE URL", font=("Segoe UI", 9, "bold"),
                     text_color=MUTED).pack(anchor="w", padx=24, pady=(20, 6))

        self.url_entry = ctk.CTkEntry(
            self.left, placeholder_text="https://youtube.com/watch?v=...",
            fg_color=SURFACE2, border_color=BORDER, text_color=TEXT,
            placeholder_text_color=MUTED, font=FONT_SMALL,
            corner_radius=8, height=38
        )
        self.url_entry.pack(fill="x", padx=24)

        self.load_btn = ctk.CTkButton(
            self.left, text="Load Video",
            fg_color=ACCENT, hover_color="#5a52e0",
            text_color="white", font=("Segoe UI", 12, "bold"),
            corner_radius=8, height=40,
            command=self._on_load
        )
        self.load_btn.pack(fill="x", padx=24, pady=(10, 0))

        self._divider(self.left, pady=24)

        # status section
        ctk.CTkLabel(self.left, text="STATUS", font=("Segoe UI", 9, "bold"),
                     text_color=MUTED).pack(anchor="w", padx=24, pady=(0, 10))

        self.status_dot = ctk.CTkLabel(self.left, text="● No video loaded",
                                        font=FONT_SMALL, text_color=MUTED)
        self.status_dot.pack(anchor="w", padx=24)

        self.progress = ctk.CTkProgressBar(self.left, fg_color=SURFACE2,
                                            progress_color=ACCENT, corner_radius=4, height=4)
        self.progress.pack(fill="x", padx=24, pady=(12, 0))
        self.progress.set(0)

        self._divider(self.left, pady=24)

        # info section
        ctk.CTkLabel(self.left, text="VIDEO INFO", font=("Segoe UI", 9, "bold"),
                     text_color=MUTED).pack(anchor="w", padx=24, pady=(0, 10))

        self.info_box = ctk.CTkTextbox(
            self.left, fg_color=SURFACE2, text_color=MUTED,
            font=FONT_SMALL, corner_radius=8, height=120,
            border_color=BORDER, border_width=1
        )
        self.info_box.pack(fill="x", padx=24)
        self.info_box.insert("end", "Load a video to see info here.")
        self.info_box.configure(state="disabled")

        # spacer + clear btn
        ctk.CTkFrame(self.left, fg_color="transparent", height=1).pack(fill="x", expand=True)

        self.clear_btn = ctk.CTkButton(
            self.left, text="Clear Chat",
            fg_color=SURFACE2, hover_color=BORDER,
            text_color=MUTED, font=FONT_SMALL,
            corner_radius=8, height=34,
            command=self._clear_chat
        )
        self.clear_btn.pack(fill="x", padx=24, pady=24)

    def _build_right_panel(self):
        # header
        header = ctk.CTkFrame(self.right, fg_color=SURFACE, corner_radius=0, height=56)
        header.pack(fill="x")
        header.pack_propagate(False)
        ctk.CTkLabel(header, text="Chat with your video",
                     font=FONT_SUB, text_color=MUTED).pack(side="left", padx=24)
        self.model_badge = ctk.CTkLabel(header, text="gemini-3-flash-preview  •  temp 0",
                                         font=("Segoe UI", 9), text_color=MUTED,
                                         fg_color=SURFACE2, corner_radius=6)
        self.model_badge.pack(side="right", padx=24, ipadx=8, ipady=4)

        # chat area
        self.chat = ctk.CTkScrollableFrame(
            self.right, fg_color=BG, corner_radius=0,
            scrollbar_button_color=BORDER, scrollbar_button_hover_color=ACCENT
        )
        self.chat.pack(fill="both", expand=True, padx=0)

        # welcome message
        self._add_system_msg("👋  Load a YouTube video on the left, then ask me anything about it.")

        # input bar
        input_bar = ctk.CTkFrame(self.right, fg_color=SURFACE, corner_radius=0, height=72)
        input_bar.pack(fill="x", side="bottom")
        input_bar.pack_propagate(False)

        self.q_entry = ctk.CTkEntry(
            input_bar, placeholder_text="Ask a question about the video...",
            fg_color=SURFACE2, border_color=BORDER, text_color=TEXT,
            placeholder_text_color=MUTED, font=FONT_BODY,
            corner_radius=10, height=42
        )
        self.q_entry.pack(side="left", fill="x", expand=True, padx=(16, 8), pady=15)
        self.q_entry.bind("<Return>", lambda e: self._on_ask())

        self.ask_btn = ctk.CTkButton(
            input_bar, text="Ask →",
            fg_color=ACCENT, hover_color="#5a52e0",
            text_color="white", font=("Segoe UI", 12, "bold"),
            corner_radius=10, height=42, width=90,
            command=self._on_ask
        )
        self.ask_btn.pack(side="right", padx=(0, 16), pady=15)

    # ── ui helpers ─────────────────────────────────────────────────────────────
    def _divider(self, parent, pady=0):
        ctk.CTkFrame(parent, fg_color=BORDER, height=1).pack(
            fill="x", padx=24, pady=pady
        )

    def _add_system_msg(self, text):
        frame = ctk.CTkFrame(self.chat, fg_color="transparent")
        frame.pack(fill="x", padx=20, pady=(16, 4))
        ctk.CTkLabel(frame, text=text, font=FONT_SMALL, text_color=MUTED,
                     wraplength=580, justify="left").pack(anchor="w")

    def _add_bubble(self, text, role="user"):
        is_user = role == "user"
        outer = ctk.CTkFrame(self.chat, fg_color="transparent")
        outer.pack(fill="x", padx=20, pady=4)

        if is_user:
            # user bubble — plain label, right aligned, purple
            bubble = ctk.CTkFrame(outer, fg_color=ACCENT, corner_radius=12)
            bubble.pack(anchor="e")
            ctk.CTkLabel(
                bubble, text=text,
                font=FONT_BODY, text_color="white",
                wraplength=520, justify="left"
            ).pack(padx=14, pady=10)
        else:
            # assistant bubble — full width, markdown rendered as HTML
            bubble = ctk.CTkFrame(outer, fg_color=SURFACE2, corner_radius=12)
            bubble.pack(anchor="w", fill="x")

            html_body = markdown.markdown(
                text,
                extensions=["extra", "nl2br"]
            )
            html = f"""
                <div style="
                    font-family: Segoe UI, sans-serif;
                    font-size: 13px;
                    color: {TEXT};
                    background-color: {SURFACE2};
                    padding: 6px 2px;
                    line-height: 1.6;
                ">
                    {html_body}
                </div>
            """
            html_label = HTMLLabel(bubble, html=html, background=SURFACE2)
            html_label.pack(padx=12, pady=10, fill="x")
            html_label.fit_height()

        self.chat._parent_canvas.yview_moveto(1.0)

    def _add_thinking(self):
        frame = ctk.CTkFrame(self.chat, fg_color="transparent")
        frame.pack(fill="x", padx=20, pady=4)
        lbl = ctk.CTkLabel(frame, text="⏳  Thinking...",
                            font=FONT_SMALL, text_color=ACCENT2)
        lbl.pack(anchor="w")
        self.chat._parent_canvas.yview_moveto(1.0)
        return frame

    def _set_status(self, text, color=MUTED):
        self.status_dot.configure(text=f"● {text}", text_color=color)

    def _update_info(self, text):
        self.info_box.configure(state="normal")
        self.info_box.delete("1.0", "end")
        self.info_box.insert("end", text)
        self.info_box.configure(state="disabled")

    def _clear_chat(self):
        for widget in self.chat.winfo_children():
            widget.destroy()
        self._add_system_msg("👋  Load a YouTube video on the left, then ask me anything about it.")

    # ── event handlers ─────────────────────────────────────────────────────────
    def _on_load(self):
        url = self.url_entry.get().strip()
        if not url:
            self._set_status("Please enter a URL", ERROR)
            return

        self.load_btn.configure(state="disabled", text="Loading...")
        self._set_status("Loading transcript...", WARNING)
        self.progress.set(0.1)

        thread = threading.Thread(target=self._load_worker, args=(url,), daemon=True)
        thread.start()

    def _load_worker(self, url):
        global chain, vectorstore
        try:
            self.after(0, lambda: self.progress.set(0.2))
            self.after(0, lambda: self._set_status("Fetching transcript...", WARNING))
            docs = load_transcript(url)
            docs = clean_docs(docs)

            self.after(0, lambda: self.progress.set(0.4))
            self.after(0, lambda: self._set_status("Splitting into chunks...", WARNING))
            chunks = split_docs(docs)

            self.after(0, lambda: self.progress.set(0.6))
            self.after(0, lambda: self._set_status("Building vector store...", WARNING))
            vectorstore = build_vectorstore(chunks)

            self.after(0, lambda: self.progress.set(0.85))
            self.after(0, lambda: self._set_status("Building QA chain...", WARNING))
            chain = build_chain(vectorstore)

            self.after(0, lambda: self.progress.set(1.0))
            self.after(0, lambda: self._set_status("Ready", SUCCESS))

            info = f"✓ Loaded successfully\n\nChunks: {len(chunks)}\nURL: {url[:50]}..."
            self.after(0, lambda: self._update_info(info))
            self.after(0, lambda: self._add_system_msg(f"✅  Video loaded! {len(chunks)} chunks indexed. Ask away."))
            self.after(0, lambda: self.load_btn.configure(state="normal", text="Load Video"))

        except Exception as e:
            self.after(0, lambda: self._set_status(f"Error: {str(e)[:40]}", ERROR))
            self.after(0, lambda: self._add_system_msg(f"❌  Failed to load video: {e}"))
            self.after(0, lambda: self.load_btn.configure(state="normal", text="Load Video"))
            self.after(0, lambda: self.progress.set(0))

    def _on_ask(self):
        if chain is None:
            self._add_system_msg("⚠️  Please load a video first.")
            return

        question = self.q_entry.get().strip()
        if not question:
            return

        self.q_entry.delete(0, "end")
        self._add_bubble(question, role="user")
        self.ask_btn.configure(state="disabled")

        thinking = self._add_thinking()
        thread = threading.Thread(
            target=self._ask_worker,
            args=(question, thinking),
            daemon=True
        )
        thread.start()

    def _ask_worker(self, question, thinking_widget):
        try:
            answer = chain.invoke(question)
            self.after(0, thinking_widget.destroy)
            self.after(0, lambda: self._add_bubble(answer, role="assistant"))
        except Exception as e:
            self.after(0, thinking_widget.destroy)
            self.after(0, lambda: self._add_bubble(f"Error: {e}", role="assistant"))
        finally:
            self.after(0, lambda: self.ask_btn.configure(state="normal"))


# ── entry point ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app = App()
    app.mainloop()
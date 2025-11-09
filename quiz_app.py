

import json
import os
import random
import tkinter as tk
from tkinter import ttk, messagebox, filedialog


def ensure_data_files():
    """Ensure the scores file exists."""
    if not os.path.exists("scores.json"):
        with open("scores.json", "w", encoding="utf-8") as f:
            json.dump([], f)

def load_quiz_from_file(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def save_quiz_to_file(quiz_data, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(quiz_data, f, indent=2, ensure_ascii=False)

def save_score_record(record):
    ensure_data_files()
    with open("scores.json", "r+", encoding="utf-8") as f:
        try:
            scores = json.load(f)
        except json.JSONDecodeError:
            scores = []
        scores.append(record)
        f.seek(0)
        json.dump(scores, f, indent=2, ensure_ascii=False)
        f.truncate()

def load_scores():
    ensure_data_files()
    with open("scores.json", "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []

# ---------- Default sample quiz (used if user wants an example) ----------

SAMPLE_QUIZ = {
    "title": "General Knowledge Sample",
    "questions": [
        {
            "question": "What is the capital of France?",
            "options": ["Madrid", "Berlin", "Paris", "Rome"],
            "answer_index": 2,
            "points": 1
        },
        {
            "question": "Which planet is known as the Red Planet?",
            "options": ["Earth", "Mars", "Jupiter", "Venus"],
            "answer_index": 1,
            "points": 1
        },
        {
            "question": "2 + 2 * 2 = ?",
            "options": ["6", "8", "4", "2"],
            "answer_index": 0,
            "points": 1
        }
    ]
}

# ---------- GUI Application ----------

class QuizApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Simple Quiz Platform")
        self.root.geometry("700x500")

        # App state
        self.current_quiz = None
        self.current_questions = []
        self.current_index = 0
        self.selected_option = tk.IntVar()
        self.username_var = tk.StringVar()

        # Create main UI
        self.create_main_frame()

    def create_main_frame(self):
        frame = ttk.Frame(self.root, padding=12)
        frame.pack(fill="both", expand=True)

        title = ttk.Label(frame, text="Simple Quiz Platform", font=("TkDefaultFont", 18, "bold"))
        title.pack(pady=8)

        user_frame = ttk.Frame(frame)
        user_frame.pack(pady=6)
        ttk.Label(user_frame, text="Your name:").pack(side="left")
        ttk.Entry(user_frame, textvariable=self.username_var).pack(side="left", padx=6)

        # Buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(pady=12)

        ttk.Button(btn_frame, text="Load Quiz from File", command=self.load_quiz_file).grid(row=0, column=0, padx=6, pady=4)
        ttk.Button(btn_frame, text="Create New Quiz", command=self.open_create_quiz_window).grid(row=0, column=1, padx=6, pady=4)
        ttk.Button(btn_frame, text="Use Sample Quiz", command=self.load_sample_quiz).grid(row=0, column=2, padx=6, pady=4)
        ttk.Button(btn_frame, text="View High Scores", command=self.show_scores_window).grid(row=1, column=0, padx=6, pady=4)
        ttk.Button(btn_frame, text="Quit", command=self.root.quit).grid(row=1, column=1, padx=6, pady=4)

        # Area to show loaded quiz info
        self.quiz_info = tk.Text(frame, height=15, wrap="word", state="disabled")
        self.quiz_info.pack(fill="both", expand=True, pady=8)

    # ---------- Load / Sample quiz ----------

    def load_quiz_file(self):
        path = filedialog.askopenfilename(title="Open quiz JSON", filetypes=[("JSON files", "*.json")])
        if not path:
            return
        try:
            quiz = load_quiz_from_file(path)
            self.set_current_quiz(quiz)
            messagebox.showinfo("Loaded", f"Quiz '{quiz.get('title','(no title)')}' loaded.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load quiz: {e}")

    def load_sample_quiz(self):
        self.set_current_quiz(SAMPLE_QUIZ)
        messagebox.showinfo("Sample Loaded", "Sample quiz loaded. Click 'Start Quiz' inside quiz info to take it.")

    def set_current_quiz(self, quiz):
        # Basic validation
        if "questions" not in quiz or not isinstance(quiz["questions"], list):
            messagebox.showerror("Invalid Quiz", "Quiz JSON must include a 'questions' list.")
            return
        self.current_quiz = quiz
        self.display_quiz_info()

    def display_quiz_info(self):
        self.quiz_info.configure(state="normal")
        self.quiz_info.delete("1.0", tk.END)
        if not self.current_quiz:
            self.quiz_info.insert(tk.END, "No quiz loaded.\n")
        else:
            title = self.current_quiz.get("title", "Untitled")
            questions = self.current_quiz["questions"]
            self.quiz_info.insert(tk.END, f"Title: {title}\n")
            self.quiz_info.insert(tk.END, f"Questions: {len(questions)}\n\n")
            self.quiz_info.insert(tk.END, "Preview of first 3 questions:\n")
            for i, q in enumerate(questions[:3], start=1):
                self.quiz_info.insert(tk.END, f"\n{i}. {q.get('question')}\n")
                for j, opt in enumerate(q.get("options", [])):
                    self.quiz_info.insert(tk.END, f"   {chr(65+j)}. {opt}\n")
            self.quiz_info.insert(tk.END, "\n\nTo start the quiz, press the button below.\n")
            start_btn = ttk.Button(self.quiz_info, text="Start Quiz", command=self.start_quiz)
            # embed button in Text widget:
            self.quiz_info.window_create(tk.END, window=start_btn)
        self.quiz_info.configure(state="disabled")

    # ---------- Create Quiz Window ----------

    def open_create_quiz_window(self):
        CreateQuizWindow(self)

    # ---------- Taking the quiz ----------

    def start_quiz(self):
        if not self.current_quiz:
            messagebox.showwarning("No quiz", "Load or create a quiz first.")
            return
        # Prepare questions (shallow copy); shuffle order for variety
        self.current_questions = list(self.current_quiz["questions"])
        random.shuffle(self.current_questions)
        self.current_index = 0
        self.score = 0
        self.total_possible = sum(q.get("points", 1) for q in self.current_questions)
        self.open_quiz_window()

    def open_quiz_window(self):
        self.quiz_window = tk.Toplevel(self.root)
        self.quiz_window.title(self.current_quiz.get("title", "Quiz"))
        self.quiz_window.geometry("650x420")

        self.question_label = ttk.Label(self.quiz_window, wraplength=600, font=("TkDefaultFont", 12))
        self.question_label.pack(pady=12)

        self.option_vars = []
        self.option_rbs = []
        for i in range(4):  # up to 4 visible options; more can be supported by modifying layout
            rb = ttk.Radiobutton(self.quiz_window, variable=self.selected_option, value=i)
            rb.pack(anchor="w", padx=20, pady=4)
            self.option_rbs.append(rb)

        nav_frame = ttk.Frame(self.quiz_window)
        nav_frame.pack(pady=12)
        ttk.Button(nav_frame, text="Previous", command=self.prev_question).grid(row=0, column=0, padx=6)
        ttk.Button(nav_frame, text="Next", command=self.next_question).grid(row=0, column=1, padx=6)
        ttk.Button(nav_frame, text="Finish", command=self.finish_quiz).grid(row=0, column=2, padx=6)

        self.show_question()

    def show_question(self):
        q = self.current_questions[self.current_index]
        self.question_label.config(text=f"Q{self.current_index+1}: {q.get('question')}")
        options = q.get("options", [])
        # update radio buttons — hide extra if fewer options
        for i in range(4):
            if i < len(options):
                text = options[i]
                self.option_rbs[i].config(text=f"{chr(65+i)}. {text}", value=i)
                self.option_rbs[i].pack(anchor="w", padx=20, pady=4)
            else:
                # hide unused radio
                self.option_rbs[i].pack_forget()
        # default select nothing
        self.selected_option.set(-1)

    def prev_question(self):
        if self.current_index > 0:
            self.current_index -= 1
            self.show_question()

    def next_question(self):
        # Record current answer
        q = self.current_questions[self.current_index]
        selected = self.selected_option.get()
        if selected == -1:
            # allow skipping but warn
            if not messagebox.askyesno("Skip", "You didn't select an answer. Skip anyway?"):
                return
        else:
            correct = q.get("answer_index", 0)
            points = q.get("points", 1)
            if selected == correct:
                self.score += points
        # move to next or finish
        if self.current_index < len(self.current_questions) - 1:
            self.current_index += 1
            self.show_question()
        else:
            self.finish_quiz()

    def finish_quiz(self):
        # Ask final confirmation to compute score (in case user skipped some)
        if not messagebox.askyesno("Finish", "Are you sure you want to finish the quiz?"):
            return
        # For simplicity we don't re-evaluate skipped questions (they're 0)
        name = self.username_var.get().strip() or "Anonymous"
        percent = (self.score / self.total_possible) * 100 if self.total_possible else 0
        messagebox.showinfo("Result", f"{name}, your score: {self.score}/{self.total_possible}\nPercent: {percent:.2f}%")
        # Save the result
        record = {
            "name": name,
            "quiz_title": self.current_quiz.get("title", "Untitled"),
            "score": self.score,
            "total": self.total_possible,
            "percent": round(percent, 2)
        }
        save_score_record(record)
        self.quiz_window.destroy()

    # ---------- Scores window ----------

    def show_scores_window(self):
        scores = load_scores()
        if not scores:
            messagebox.showinfo("Scores", "No scores recorded yet.")
            return
        w = tk.Toplevel(self.root)
        w.title("High Scores")
        w.geometry("600x400")
        tree = ttk.Treeview(w, columns=("name", "quiz", "score", "total", "percent"), show="headings")
        tree.heading("name", text="Name")
        tree.heading("quiz", text="Quiz")
        tree.heading("score", text="Score")
        tree.heading("total", text="Total")
        tree.heading("percent", text="Percent")
        tree.pack(fill="both", expand=True)
        # show latest scores first
        for s in reversed(scores[-100:]):  # limit to last 100 for performance
            tree.insert("", tk.END, values=(s.get("name"), s.get("quiz_title"), s.get("score"), s.get("total"), s.get("percent")))

# ---------- Create Quiz Window Class ----------

class CreateQuizWindow:
    def __init__(self, app: QuizApp):
        self.app = app
        self.window = tk.Toplevel(app.root)
        self.window.title("Create New Quiz")
        self.window.geometry("720x600")
        self.quiz = {"title": "New Quiz", "questions": []}
        self.current_q = {"question": "", "options": ["", "", "", ""], "answer_index": 0, "points": 1}
        self.build_ui()

    def build_ui(self):
        frame = ttk.Frame(self.window, padding=10)
        frame.pack(fill="both", expand=True)

        # Title
        ttk.Label(frame, text="Quiz Title:").pack(anchor="w")
        self.title_entry = ttk.Entry(frame)
        self.title_entry.insert(0, self.quiz["title"])
        self.title_entry.pack(fill="x", pady=4)

        self.questions_listbox = tk.Listbox(frame, height=8)
        self.questions_listbox.pack(fill="x", pady=8)

        # Question editor
        ttk.Label(frame, text="Question:").pack(anchor="w")
        self.question_text = tk.Text(frame, height=3)
        self.question_text.pack(fill="x", pady=4)

        # Options
        self.option_vars = [tk.StringVar() for _ in range(4)]
        for i in range(4):
            row = ttk.Frame(frame)
            row.pack(fill="x", pady=3)
            ttk.Radiobutton(row, variable=tk.IntVar(value=0), value=0).pack_forget()  # placeholder
            ttk.Label(row, text=f"Option {chr(65+i)}:").pack(side="left")
            ttk.Entry(row, textvariable=self.option_vars[i]).pack(side="left", fill="x", expand=True, padx=6)

        # Correct answer dropdown and points
        ctrl_row = ttk.Frame(frame)
        ctrl_row.pack(fill="x", pady=6)
        ttk.Label(ctrl_row, text="Correct Option (A-D):").pack(side="left")
        self.correct_var = tk.StringVar(value="A")
        ttk.Combobox(ctrl_row, textvariable=self.correct_var, values=["A","B","C","D"], width=3).pack(side="left", padx=6)

        ttk.Label(ctrl_row, text="Points:").pack(side="left", padx=6)
        self.points_spin = tk.Spinbox(ctrl_row, from_=1, to=100, width=5)
        self.points_spin.pack(side="left")

        btn_row = ttk.Frame(frame)
        btn_row.pack(pady=10)
        ttk.Button(btn_row, text="Add Question", command=self.add_question).pack(side="left", padx=6)
        ttk.Button(btn_row, text="Remove Selected Question", command=self.remove_selected_question).pack(side="left", padx=6)
        ttk.Button(btn_row, text="Save Quiz to File", command=self.save_quiz_file).pack(side="left", padx=6)
        ttk.Button(btn_row, text="Load Questions from File", command=self.load_questions_from_file).pack(side="left", padx=6)
        ttk.Button(btn_row, text="Use Sample Questions", command=self.use_sample_questions).pack(side="left", padx=6)

    def add_question(self):
        q_text = self.question_text.get("1.0", tk.END).strip()
        opts = [v.get().strip() for v in self.option_vars]
        # validation
        if not q_text:
            messagebox.showerror("Error", "Question text cannot be empty.")
            return
        if not all(opts):
            messagebox.showerror("Error", "All 4 options must be provided (fill blanks or use placeholders).")
            return
        correct = ord(self.correct_var.get().upper()) - 65
        points = int(self.points_spin.get())
        q_obj = {"question": q_text, "options": opts, "answer_index": correct, "points": points}
        self.quiz["questions"].append(q_obj)
        self.questions_listbox.insert(tk.END, q_text[:80])
        # clear inputs
        self.question_text.delete("1.0", tk.END)
        for v in self.option_vars:
            v.set("")
        self.correct_var.set("A")
        self.points_spin.delete(0, tk.END)
        self.points_spin.insert(0, "1")
        messagebox.showinfo("Added", "Question added to quiz.")

    def remove_selected_question(self):
        idx = self.questions_listbox.curselection()
        if not idx:
            messagebox.showwarning("Select", "Select a question to remove.")
            return
        i = idx[0]
        self.questions_listbox.delete(i)
        self.quiz["questions"].pop(i)
        messagebox.showinfo("Removed", "Question removed.")

    def save_quiz_file(self):
        title = self.title_entry.get().strip() or "Untitled Quiz"
        self.quiz["title"] = title
        path = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON files","*.json")], initialfile=f"{title}.json")
        if not path:
            return
        try:
            save_quiz_to_file(self.quiz, path)
            messagebox.showinfo("Saved", f"Quiz saved to {path}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save quiz: {e}")

    def load_questions_from_file(self):
        path = filedialog.askopenfilename(title="Open quiz JSON", filetypes=[("JSON files", "*.json")])
        if not path:
            return
        try:
            data = load_quiz_from_file(path)
            if "questions" in data:
                self.quiz = {"title": data.get("title", "Imported Quiz"), "questions": data["questions"]}
                self.questions_listbox.delete(0, tk.END)
                for q in self.quiz["questions"]:
                    self.questions_listbox.insert(tk.END, q.get("question", "")[:80])
                self.title_entry.delete(0, tk.END)
                self.title_entry.insert(0, self.quiz["title"])
                messagebox.showinfo("Imported", "Questions imported.")
            else:
                messagebox.showerror("Invalid", "Selected file is not a quiz (missing 'questions').")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to import: {e}")

    def use_sample_questions(self):
        self.quiz = SAMPLE_QUIZ.copy()
        self.questions_listbox.delete(0, tk.END)
        for q in self.quiz["questions"]:
            self.questions_listbox.insert(tk.END, q.get("question", "")[:80])
        self.title_entry.delete(0, tk.END)
        self.title_entry.insert(0, self.quiz.get("title", "Sample Quiz"))
        messagebox.showinfo("Loaded", "Sample questions loaded into editor.")

# ---------- Main ----------

def main():
    ensure_data_files()
    root = tk.Tk()
    app = QuizApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()

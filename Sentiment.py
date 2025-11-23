import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import pandas as pd
from textblob import TextBlob
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

# Theme configuration
THEME = {
    'bg_primary': '#f5f5f5',
    'bg_secondary': '#ffffff',
    'accent': '#2196F3',
    'accent_hover': '#1976D2',
    'text_primary': '#212121',
    'text_secondary': '#757575',
    'positive': '#4CAF50',
    'negative': '#f44336',
    'neutral': '#9E9E9E',
    'border': '#e0e0e0',
    'font_header': ('Segoe UI', 16, 'bold'),
    'font_body': ('Segoe UI', 10),
    'font_button': ('Segoe UI', 10, 'bold'),
}

class SentimentAnalyzer:
    """Model: Handles data loading and sentiment analysis"""
    
    def __init__(self):
        self.df = None
        self.sentiment_counts = {"positive": 0, "negative": 0, "neutral": 0}
        self.selected_column = None
        self.file_path = None
        
    def load_file(self, file_path):
        """Load CSV or Excel file"""
        self.file_path = file_path
        try:
            if file_path.endswith(('.xlsx', '.xls')):
                self.df = pd.read_excel(file_path)
            else:
                try:
                    self.df = pd.read_csv(file_path, encoding='utf-8')
                except UnicodeDecodeError:
                    self.df = pd.read_csv(file_path, encoding='latin1')
            return True, self.df.columns.tolist()
        except Exception as e:
            return False, str(e)
    
    def classify_text(self, text):
        """Classify sentiment using TextBlob"""
        if not isinstance(text, str):
            text = str(text)
        blob = TextBlob(text)
        sentiment = blob.sentiment.polarity
        
        if sentiment > 0:
            return "positive"
        elif sentiment < 0:
            return "negative"
        else:
            return "neutral"
    
    def analyze_texts(self, column_name, count):
        """Analyze sentiments for specified number of entries"""
        if column_name not in self.df.columns:
            return False, "Selected column does not exist."
        
        texts = self.df[column_name].dropna().tolist()
        
        # If count is None, analyze all entries
        if count is None:
            count = len(texts)
        
        if len(texts) < count:
            return False, f"Not enough entries. Column contains only {len(texts)} entries."
        
        self.sentiment_counts = {"positive": 0, "negative": 0, "neutral": 0}
        results = []
        
        for text in texts[:count]:
            sentiment = self.classify_text(text)
            self.sentiment_counts[sentiment] += 1
            results.append((text, sentiment))
        
        return True, results
    
    def get_file_info(self):
        """Get loaded file information"""
        if self.df is not None:
            return f"{self.file_path.split('/')[-1]} ({len(self.df)} rows)"
        return "No file loaded"


class SentimentApp:
    """Controller and View: Main application class"""
    
    def __init__(self, root):
        self.root = root
        self.model = SentimentAnalyzer()
        self.analyzing = False
        self.chart_frame = None
        
        self.setup_window()
        self.create_header()
        self.create_main_layout()
        self.create_status_bar()
        self.update_status("Ready - Load a file to begin")
        
    def setup_window(self):
        """Configure main window"""
        self.root.title("Sentiment Analysis Tool")
        self.root.geometry("1000x650")
        self.root.configure(bg=THEME['bg_primary'])
        self.root.minsize(900, 600)
        
    def create_header(self):
        """Create application header"""
        header = tk.Frame(self.root, bg=THEME['accent'], height=70)
        header.pack(fill=tk.X, side=tk.TOP)
        header.pack_propagate(False)
        
        title_label = tk.Label(
            header,
            text="Sentiment Analysis Tool",
            font=THEME['font_header'],
            bg=THEME['accent'],
            fg='white'
        )
        title_label.pack(side=tk.LEFT, padx=20, pady=15)
        
        subtitle_label = tk.Label(
            header,
            text="Analyze sentiment from CSV and Excel files instantly",
            font=('Segoe UI', 9),
            bg=THEME['accent'],
            fg='white'
        )
        subtitle_label.pack(side=tk.LEFT, padx=(0, 20))
        
        # Info button
        info_btn = tk.Button(
            header,
            text="ℹ About",
            font=THEME['font_body'],
            bg=THEME['accent'],
            fg='white',
            relief=tk.FLAT,
            cursor='hand2',
            command=self.show_about_dialog
        )
        info_btn.pack(side=tk.RIGHT, padx=20)
        self.add_button_hover(info_btn, THEME['accent'], THEME['accent_hover'])
        
    def create_main_layout(self):
        """Create main content layout using grid"""
        container = tk.Frame(self.root, bg=THEME['bg_primary'])
        container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Configure grid weights
        container.grid_columnconfigure(0, weight=1, minsize=350)
        container.grid_columnconfigure(1, weight=2, minsize=600)
        container.grid_rowconfigure(0, weight=1)
        
        # Left panel: Controls
        self.create_control_panel(container)
        
        # Right panel: Results
        self.create_results_panel(container)
        
    def create_control_panel(self, parent):
        """Create left control panel"""
        control_panel = tk.Frame(parent, bg=THEME['bg_primary'])
        control_panel.grid(row=0, column=0, sticky='nsew', padx=(0, 5))
        
        # Step 1: File Loading
        self.create_section_frame(
            control_panel,
            "Step 1: Load File",
            self.create_file_section
        )
        
        # Step 2: Column Selection
        self.create_section_frame(
            control_panel,
            "Step 2: Select Text Column",
            self.create_column_section
        )
        
        # Step 3: Analysis Options
        self.create_section_frame(
            control_panel,
            "Step 3: Analyze Entries",
            self.create_analysis_section
        )
        
    def create_section_frame(self, parent, title, content_creator):
        """Create a labeled section frame"""
        frame = tk.LabelFrame(
            parent,
            text=title,
            font=('Segoe UI', 10, 'bold'),
            bg=THEME['bg_secondary'],
            fg=THEME['text_primary'],
            relief=tk.SOLID,
            borderwidth=1
        )
        frame.pack(fill=tk.X, padx=5, pady=5)
        content_creator(frame)
        
    def create_file_section(self, parent):
        """Create file loading section"""
        btn_frame = tk.Frame(parent, bg=THEME['bg_secondary'])
        btn_frame.pack(pady=10, padx=10)
        
        self.load_btn = self.create_styled_button(
            btn_frame,
            "📂 Load CSV/Excel File",
            self.load_file,
            primary=True
        )
        self.load_btn.pack()
        
        self.file_info_label = tk.Label(
            parent,
            text="No file loaded",
            font=('Segoe UI', 8),
            bg=THEME['bg_secondary'],
            fg=THEME['text_secondary']
        )
        self.file_info_label.pack(pady=(0, 10))
        
    def create_column_section(self, parent):
        """Create column selection section"""
        list_frame = tk.Frame(parent, bg=THEME['bg_secondary'])
        list_frame.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)
        
        # Listbox with scrollbar
        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.column_listbox = tk.Listbox(
            list_frame,
            selectmode=tk.SINGLE,
            height=6,
            font=THEME['font_body'],
            yscrollcommand=scrollbar.set,
            relief=tk.SOLID,
            borderwidth=1
        )
        self.column_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.column_listbox.yview)
        
        # Confirm button
        self.confirm_column_btn = self.create_styled_button(
            parent,
            "✓ Confirm Column Selection",
            self.confirm_column,
            primary=False
        )
        self.confirm_column_btn.pack(pady=(5, 10))
        self.confirm_column_btn.config(state=tk.DISABLED)
        
        # Selected column label
        self.selected_column_label = tk.Label(
            parent,
            text="No column selected",
            font=('Segoe UI', 8, 'italic'),
            bg=THEME['bg_secondary'],
            fg=THEME['text_secondary']
        )
        self.selected_column_label.pack(pady=(0, 10))
        
    def create_analysis_section(self, parent):
        """Create analysis options section"""
        label = tk.Label(
            parent,
            text="Analyze first:",
            font=THEME['font_body'],
            bg=THEME['bg_secondary'],
            fg=THEME['text_primary']
        )
        label.pack(pady=(10, 5))
        
        btn_frame = tk.Frame(parent, bg=THEME['bg_secondary'])
        btn_frame.pack(pady=5, padx=10)
        
        self.entry_buttons = []
        for count in [10, 50, 100]:
            btn = self.create_styled_button(
                btn_frame,
                f"{count} entries",
                lambda c=count: self.analyze_sentiments(c),
                primary=False,
                width=10
            )
            btn.pack(side=tk.LEFT, padx=3)
            btn.config(state=tk.DISABLED)
            self.entry_buttons.append(btn)
        
        # Full dataset button
        full_btn = self.create_styled_button(
            parent,
            "📊 Analyze Full Dataset",
            lambda: self.analyze_sentiments(None),
            primary=True,
            width=20
        )
        full_btn.pack(pady=(10, 5))
        full_btn.config(state=tk.DISABLED)
        self.entry_buttons.append(full_btn)
        
        # Analyzing indicator
        self.analyzing_label = tk.Label(
            parent,
            text="",
            font=('Segoe UI', 9, 'italic'),
            bg=THEME['bg_secondary'],
            fg=THEME['accent']
        )
        self.analyzing_label.pack(pady=(5, 10))
        
    def create_results_panel(self, parent):
        """Create right results panel"""
        results_panel = tk.Frame(parent, bg=THEME['bg_primary'])
        results_panel.grid(row=0, column=1, sticky='nsew', padx=(5, 0))
        
        # Configure grid
        results_panel.grid_rowconfigure(1, weight=1)
        results_panel.grid_columnconfigure(0, weight=1)
        
        # Summary section
        summary_frame = tk.LabelFrame(
            results_panel,
            text="Summary",
            font=('Segoe UI', 10, 'bold'),
            bg=THEME['bg_secondary'],
            fg=THEME['text_primary'],
            relief=tk.SOLID,
            borderwidth=1
        )
        summary_frame.grid(row=0, column=0, sticky='ew', pady=(0, 5))
        
        self.summary_label = tk.Label(
            summary_frame,
            text="No analysis yet - Select entries to analyze",
            font=('Segoe UI', 10),
            bg=THEME['bg_secondary'],
            fg=THEME['text_secondary'],
            pady=10
        )
        self.summary_label.pack()
        
        # Chart button
        self.chart_btn = self.create_styled_button(
            summary_frame,
            "📊 Show Sentiment Chart",
            self.toggle_chart,
            primary=True,
            width=20
        )
        self.chart_btn.pack(pady=(0, 10))
        self.chart_btn.config(state=tk.DISABLED)
        
        # Results section
        results_frame = tk.LabelFrame(
            results_panel,
            text="Detailed Results",
            font=('Segoe UI', 10, 'bold'),
            bg=THEME['bg_secondary'],
            fg=THEME['text_primary'],
            relief=tk.SOLID,
            borderwidth=1
        )
        results_frame.grid(row=1, column=0, sticky='nsew')
        
        # Text widget with scrollbar
        text_container = tk.Frame(results_frame, bg=THEME['bg_secondary'])
        text_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        scrollbar = tk.Scrollbar(text_container)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.results_text = tk.Text(
            text_container,
            wrap=tk.WORD,
            font=THEME['font_body'],
            yscrollcommand=scrollbar.set,
            relief=tk.FLAT,
            state=tk.DISABLED,
            bg=THEME['bg_secondary']
        )
        self.results_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.results_text.yview)
        
        # Configure text tags
        self.results_text.tag_config("positive", foreground=THEME['positive'], font=('Segoe UI', 9, 'bold'))
        self.results_text.tag_config("negative", foreground=THEME['negative'], font=('Segoe UI', 9, 'bold'))
        self.results_text.tag_config("neutral", foreground=THEME['neutral'], font=('Segoe UI', 9, 'bold'))
        self.results_text.tag_config("text", foreground=THEME['text_primary'])
        
    def create_status_bar(self):
        """Create bottom status bar"""
        status_bar = tk.Frame(self.root, bg=THEME['accent'], height=30)
        status_bar.pack(fill=tk.X, side=tk.BOTTOM)
        status_bar.pack_propagate(False)
        
        self.status_label = tk.Label(
            status_bar,
            text="Ready",
            font=('Segoe UI', 9),
            bg=THEME['accent'],
            fg='white',
            anchor=tk.W
        )
        self.status_label.pack(side=tk.LEFT, padx=10)
        
    def create_styled_button(self, parent, text, command, primary=True, width=None):
        """Create a styled button with hover effect"""
        bg_color = THEME['accent'] if primary else THEME['bg_primary']
        fg_color = 'white' if primary else THEME['text_primary']
        hover_color = THEME['accent_hover'] if primary else THEME['border']
        
        btn = tk.Button(
            parent,
            text=text,
            font=THEME['font_button'],
            bg=bg_color,
            fg=fg_color,
            relief=tk.FLAT,
            cursor='hand2',
            command=command,
            padx=15,
            pady=8,
            width=width
        )
        
        self.add_button_hover(btn, bg_color, hover_color)
        return btn
    
    def add_button_hover(self, button, normal_color, hover_color):
        """Add hover effect to button"""
        button.bind('<Enter>', lambda e: button.config(bg=hover_color))
        button.bind('<Leave>', lambda e: button.config(bg=normal_color))
        
    def update_status(self, message):
        """Update status bar message"""
        self.status_label.config(text=message)
        
    def load_file(self):
        """Handle file loading"""
        file_path = filedialog.askopenfilename(
            filetypes=[("CSV files", "*.csv"), ("Excel files", "*.xlsx;*.xls")]
        )
        
        if not file_path:
            return
        
        success, result = self.model.load_file(file_path)
        
        if success:
            # Update column listbox
            self.column_listbox.delete(0, tk.END)
            for col in result:
                self.column_listbox.insert(tk.END, col)
            
            # Update UI
            self.file_info_label.config(text=self.model.get_file_info())
            self.confirm_column_btn.config(state=tk.NORMAL)
            self.update_status(f"Loaded: {self.model.get_file_info()}")
            
            # Reset previous selections
            self.model.selected_column = None
            self.selected_column_label.config(text="No column selected")
            for btn in self.entry_buttons:
                btn.config(state=tk.DISABLED)
        else:
            messagebox.showerror("Error", f"Failed to load file:\n{result}")
            self.update_status("Error loading file")
    
    def confirm_column(self):
        """Confirm column selection"""
        selection = self.column_listbox.curselection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a text column from the list.")
            return
        
        column_name = self.column_listbox.get(selection[0])
        self.model.selected_column = column_name
        self.selected_column_label.config(text=f"Selected: {column_name}")
        
        # Enable analysis buttons
        for btn in self.entry_buttons:
            btn.config(state=tk.NORMAL)
        
        self.update_status(f"Column selected: {column_name}")
    
    def analyze_sentiments(self, count):
        """Analyze sentiments for specified number of entries"""
        if not self.model.selected_column:
            messagebox.showwarning("Warning", "Please confirm your column selection first.")
            return
        
        # Determine count for display
        if count is None:
            # Get total entries in column
            total_entries = len(self.model.df[self.model.selected_column].dropna())
            display_count = f"all {total_entries}"
            actual_count = None
        else:
            display_count = count
            actual_count = count
        
        # Show analyzing indicator
        self.analyzing_label.config(text=f"Analyzing {display_count} entries...")
        self.root.update()
        
        # Disable buttons during analysis
        for btn in self.entry_buttons:
            btn.config(state=tk.DISABLED)
        
        # Perform analysis
        success, result = self.model.analyze_texts(self.model.selected_column, actual_count)
        
        if success:
            self.display_results(result, len(result))
            self.chart_btn.config(state=tk.NORMAL)
            self.update_status(f"Analyzed {len(result)} entries from {self.model.selected_column}")
        else:
            messagebox.showerror("Error", result)
            self.update_status("Analysis failed")
        
        # Clear analyzing indicator and re-enable buttons
        self.analyzing_label.config(text="")
        for btn in self.entry_buttons:
            btn.config(state=tk.NORMAL)
    
    def display_results(self, results, total):
        """Display sentiment analysis results"""
        # Update summary
        counts = self.model.sentiment_counts
        summary_text = f"Positive: {counts['positive']} | Negative: {counts['negative']} | Neutral: {counts['neutral']} (Total: {total})"
        self.summary_label.config(text=summary_text, fg=THEME['text_primary'])
        
        # Display detailed results
        self.results_text.config(state=tk.NORMAL)
        self.results_text.delete(1.0, tk.END)
        
        for i, (text, sentiment) in enumerate(results, 1):
            # Truncate long text
            truncated = self.truncate_text(text, 25)
            self.results_text.insert(tk.END, f"{i}. ", "text")
            self.results_text.insert(tk.END, f"[{sentiment.upper()}]", sentiment)
            self.results_text.insert(tk.END, f"\n   {truncated}\n\n", "text")
        
        self.results_text.config(state=tk.DISABLED)
        
        # Close chart if open (it will need to be regenerated)
        if self.chart_frame:
            self.chart_frame.destroy()
            self.chart_frame = None
            self.chart_btn.config(text="📊 Show Sentiment Chart")
    
    def truncate_text(self, text, max_words=25):
        """Truncate text to maximum number of words"""
        words = str(text).split()
        if len(words) > max_words:
            return ' '.join(words[:max_words]) + '...'
        return str(text)
    
    def toggle_chart(self):
        """Toggle chart display"""
        if self.chart_frame:
            self.chart_frame.destroy()
            self.chart_frame = None
            self.chart_btn.config(text="📊 Show Sentiment Chart")
        else:
            self.show_chart()
            self.chart_btn.config(text="✕ Hide Chart")
    
    def show_chart(self):
        """Display sentiment distribution pie chart"""
        if not self.model.sentiment_counts:
            return
        
        # Create chart frame in results panel
        self.chart_frame = tk.LabelFrame(
            self.root,
            text="Sentiment Distribution",
            font=('Segoe UI', 10, 'bold'),
            bg=THEME['bg_secondary'],
            fg=THEME['text_primary'],
            relief=tk.SOLID,
            borderwidth=1
        )
        
        # Place it as a floating frame
        self.chart_frame.place(relx=0.98, rely=0.12, anchor='ne', width=350, height=350)
        
        # Create matplotlib figure
        fig = Figure(figsize=(4, 4), facecolor=THEME['bg_secondary'])
        ax = fig.add_subplot(111)
        
        labels = list(self.model.sentiment_counts.keys())
        sizes = list(self.model.sentiment_counts.values())
        colors = [THEME['negative'], THEME['neutral'], THEME['positive']]
        
        # Filter out zero values
        filtered_data = [(l, s, c) for l, s, c in zip(labels, sizes, colors) if s > 0]
        if filtered_data:
            labels, sizes, colors = zip(*filtered_data)
        
        ax.pie(
            sizes,
            labels=[l.capitalize() for l in labels],
            colors=colors,
            autopct='%1.1f%%',
            startangle=90,
            textprops={'fontsize': 9}
        )
        ax.axis('equal')
        
        # Embed in Tkinter
        canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Add close button
        close_btn = tk.Button(
            self.chart_frame,
            text="✕",
            font=('Segoe UI', 10, 'bold'),
            bg=THEME['bg_secondary'],
            fg=THEME['text_secondary'],
            relief=tk.FLAT,
            cursor='hand2',
            command=self.toggle_chart,
            padx=5,
            pady=2
        )
        close_btn.place(relx=0.95, rely=0.02, anchor='ne')
    
    def show_about_dialog(self):
        """Show about dialog"""
        dialog = tk.Toplevel(self.root)
        dialog.title("About Sentiment Analysis Tool")
        dialog.geometry("500x400")
        dialog.configure(bg=THEME['bg_secondary'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Header
        header = tk.Label(
            dialog,
            text="Sentiment Analysis Tool",
            font=('Segoe UI', 14, 'bold'),
            bg=THEME['bg_secondary'],
            fg=THEME['accent']
        )
        header.pack(pady=(20, 10))
        
        # Description
        description = (
            "Analyze sentiment of text data from CSV or Excel files.\n\n"
            "Features:\n"
            "• Load text data from CSV or Excel files\n"
            "• Select any text column for analysis\n"
            "• Analyze 10, 50, or 100 entries at once\n"
            "• Color-coded sentiment results\n"
            "• Interactive pie chart visualization\n\n"
            "Powered by TextBlob for sentiment analysis"
        )
        
        desc_label = tk.Label(
            dialog,
            text=description,
            font=THEME['font_body'],
            bg=THEME['bg_secondary'],
            fg=THEME['text_primary'],
            justify=tk.LEFT,
            wraplength=450
        )
        desc_label.pack(padx=20, pady=10)
        
        # Close button
        close_btn = self.create_styled_button(
            dialog,
            "Close",
            dialog.destroy,
            primary=True
        )
        close_btn.pack(pady=20)


def main():
    root = tk.Tk()
    app = SentimentApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
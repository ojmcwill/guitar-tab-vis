"""
GUI interface for chord creation using tkinter.

This module provides a graphical user interface for creating guitar chords
instead of using command-line input.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional
from PIL import Image, ImageTk
from core import ChordFactory
from input_output import FileManager, ChordImageGenerator


class ChordCreatorUI:
    """GUI for creating guitar chords."""
    
    def __init__(self):
        """Initialize the chord creator UI."""
        self.root = tk.Tk()
        self.root.title("Guitar Chord Creator")
        self.root.geometry("700x400")
        self.root.resizable(False, False)
        
        self.factory = ChordFactory()
        self.result_chord = None
        self.fret_entries = []
        self.left_entries = []  # For left side navigation
        
        self._create_widgets()
        self._setup_key_bindings()
        
    def _create_widgets(self):
        """Create all UI widgets."""
        # Main frame with padding
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Title
        title_label = ttk.Label(main_frame, text="Create New Chord", 
                               font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # === LEFT SIDE: Chord Properties ===
        left_frame = ttk.Frame(main_frame)
        left_frame.grid(row=1, column=0, sticky=(tk.W, tk.N), padx=(0, 40))
        
        # Root note
        ttk.Label(left_frame, text="Root Note:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.root_var = tk.StringVar(value="C")
        root_entry = ttk.Entry(left_frame, textvariable=self.root_var, width=15)
        root_entry.grid(row=0, column=1, sticky=tk.W, pady=5)
        self.left_entries.append(root_entry)
        ttk.Label(left_frame, text="(e.g., C, F#, Bb)", 
                 font=('Arial', 8), foreground='gray').grid(row=0, column=2, sticky=tk.W, padx=5)
        
        # Chord type
        ttk.Label(left_frame, text="Chord Type:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.type_var = tk.StringVar(value="maj")
        type_entry = ttk.Entry(left_frame, textvariable=self.type_var, width=15)
        type_entry.grid(row=1, column=1, sticky=tk.W, pady=5)
        self.left_entries.append(type_entry)
        ttk.Label(left_frame, text="(e.g., maj, min7, 7#9)", 
                 font=('Arial', 8), foreground='gray').grid(row=1, column=2, sticky=tk.W, padx=5)
        
        # Voicing
        ttk.Label(left_frame, text="Voicing:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.voicing_var = tk.StringVar(value="open")
        voicing_entry = ttk.Entry(left_frame, textvariable=self.voicing_var, width=15)
        voicing_entry.grid(row=2, column=1, sticky=tk.W, pady=5)
        self.left_entries.append(voicing_entry)
        ttk.Label(left_frame, text="(e.g., open, E barre)", 
                 font=('Arial', 8), foreground='gray').grid(row=2, column=2, sticky=tk.W, padx=5)
        
        # Slash chord section
        self.is_slash_var = tk.BooleanVar(value=False)
        self.slash_check = ttk.Checkbutton(left_frame, text="Slash chord?", 
                                      variable=self.is_slash_var,
                                      command=self._toggle_bass)
        self.slash_check.grid(row=3, column=0, columnspan=2, sticky=tk.W, pady=5)
        self.left_entries.append(self.slash_check)
        
        ttk.Label(left_frame, text="Bass Note:").grid(row=4, column=0, sticky=tk.W, pady=5)
        self.bass_var = tk.StringVar()
        self.bass_entry = ttk.Entry(left_frame, textvariable=self.bass_var, 
                                    width=15, state='disabled')
        self.bass_entry.grid(row=4, column=1, sticky=tk.W, pady=5)
        self.left_entries.append(self.bass_entry)
        
        # Custom fret number section
        self.use_custom_fret_var = tk.BooleanVar(value=False)
        self.custom_fret_check = ttk.Checkbutton(left_frame, text="Custom fret number?", 
                                           variable=self.use_custom_fret_var,
                                           command=self._toggle_custom_fret)
        self.custom_fret_check.grid(row=5, column=0, columnspan=2, sticky=tk.W, pady=5)
        self.left_entries.append(self.custom_fret_check)
        
        ttk.Label(left_frame, text="Fret Number:").grid(row=6, column=0, sticky=tk.W, pady=5)
        self.fret_number_var = tk.StringVar()
        self.fret_number_entry = ttk.Entry(left_frame, textvariable=self.fret_number_var, 
                                          width=15, state='disabled')
        self.fret_number_entry.grid(row=6, column=1, sticky=tk.W, pady=5)
        self.left_entries.append(self.fret_number_entry)
        
        # === RIGHT SIDE: Fret Positions ===
        right_frame = ttk.Frame(main_frame)
        right_frame.grid(row=1, column=1, sticky=(tk.W, tk.N))
        
        frets_label = ttk.Label(right_frame, text="Fret Positions", 
                               font=('Arial', 12, 'bold'))
        frets_label.grid(row=0, column=0, columnspan=2, pady=(0, 5))
        
        ttk.Label(right_frame, text="(-1 = muted, 0 = open)", 
                 font=('Arial', 8), foreground='gray').grid(row=1, column=0, columnspan=2, pady=(0, 10))
        
        # String labels and entries
        string_names = ['e (high)', 'B', 'G', 'D', 'A', 'E (low)']
        
        for i, string_name in enumerate(string_names):
            ttk.Label(right_frame, text=f"{string_name}:", width=8).grid(row=i+2, column=0, 
                                                                          sticky=tk.E, padx=5, pady=3)
            entry = ttk.Entry(right_frame, width=8)
            entry.grid(row=i+2, column=1, padx=5, pady=3)
            entry.insert(0, "0")
            self.fret_entries.append(entry)
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=2, column=0, columnspan=2, pady=20)
        
        create_btn = ttk.Button(button_frame, text="Create Chord", 
                               command=self._create_chord, width=15)
        create_btn.grid(row=0, column=0, padx=5)
        
        cancel_btn = ttk.Button(button_frame, text="Cancel", 
                               command=self.root.destroy, width=15)
        cancel_btn.grid(row=0, column=1, padx=5)
    
    def _toggle_bass(self):
        """Toggle bass note entry based on slash chord checkbox."""
        if self.is_slash_var.get():
            self.bass_entry.config(state='normal')
        else:
            self.bass_entry.config(state='disabled')
            self.bass_var.set('')
    
    def _toggle_custom_fret(self):
        """Toggle custom fret number entry."""
        if self.use_custom_fret_var.get():
            self.fret_number_entry.config(state='normal')
        else:
            self.fret_number_entry.config(state='disabled')
            self.fret_number_var.set('')
    
    def _setup_key_bindings(self):
        """Setup arrow key navigation for all entries."""
        # Left side navigation
        for i, widget in enumerate(self.left_entries):
            if isinstance(widget, ttk.Entry):
                widget.bind('<Up>', self._make_left_navigate_handler(i, -1))
                widget.bind('<Down>', self._make_left_navigate_handler(i, 1))
                widget.bind('<Return>', self._make_left_navigate_handler(i, 1))
                widget.bind('<Right>', self._make_horizontal_jump_handler('right'))
            elif isinstance(widget, ttk.Checkbutton):
                # For checkboxes, Enter toggles them
                widget.bind('<Return>', self._make_checkbox_toggle_handler(widget))
                widget.bind('<Up>', self._make_left_navigate_handler(i, -1))
                widget.bind('<Down>', self._make_left_navigate_handler(i, 1))
                widget.bind('<Right>', self._make_horizontal_jump_handler('right'))
        
        # Right side navigation (fret entries)
        for i, entry in enumerate(self.fret_entries):
            entry.bind('<Up>', self._make_fret_navigate_handler(i, -1))
            entry.bind('<Down>', self._make_fret_navigate_handler(i, 1))
            entry.bind('<Return>', self._make_fret_navigate_handler(i, 1))
            entry.bind('<Left>', self._make_horizontal_jump_handler('left'))
    
    def _make_left_navigate_handler(self, current_idx, direction):
        """Create a navigation handler for left side widgets."""
        def handler(event):
            next_idx = current_idx + direction
            if 0 <= next_idx < len(self.left_entries):
                widget = self.left_entries[next_idx]
                widget.focus_set()
                # Select text if it's an Entry
                if isinstance(widget, ttk.Entry) and str(widget['state']) != 'disabled':
                    widget.select_range(0, tk.END)
            return 'break'
        return handler
    
    def _make_fret_navigate_handler(self, current_idx, direction):
        """Create a navigation handler for fret entries."""
        def handler(event):
            next_idx = current_idx + direction
            if 0 <= next_idx < len(self.fret_entries):
                self.fret_entries[next_idx].focus_set()
                self.fret_entries[next_idx].select_range(0, tk.END)
            return 'break'
        return handler
    
    def _make_checkbox_toggle_handler(self, checkbox):
        """Create a handler to toggle checkbox on Enter."""
        def handler(event):
            checkbox.invoke()
            return 'break'
        return handler
    
    def _make_horizontal_jump_handler(self, direction):
        """Create a handler to jump between left and right sides."""
        def handler(event):
            if direction == 'right':
                # Jump from left side to right side (first fret entry)
                if self.fret_entries:
                    self.fret_entries[0].focus_set()
                    self.fret_entries[0].select_range(0, tk.END)
            else:  # direction == 'left'
                # Jump from right side to left side (last valid entry)
                for widget in reversed(self.left_entries):
                    if isinstance(widget, ttk.Entry) and str(widget['state']) != 'disabled':
                        widget.focus_set()
                        widget.select_range(0, tk.END)
                        break
                    elif isinstance(widget, ttk.Checkbutton):
                        widget.focus_set()
                        break
            return 'break'
        return handler
    
    def _show_chord_image(self, image_path: str, chord_name: str):
        """Display the chord image in a modal popup window."""
        # Create a new top-level window
        img_window = tk.Toplevel(self.root)
        img_window.title(f"Chord: {chord_name}")
        img_window.resizable(False, False)
        
        # Make it modal (blocks interaction with parent)
        img_window.transient(self.root)
        img_window.grab_set()
        
        # Load and display the image
        try:
            img = Image.open(image_path)
            photo = ImageTk.PhotoImage(img)
            
            # Create label with image
            img_label = tk.Label(img_window, image=photo)
            img_label.image = photo  # Keep a reference
            img_label.pack(padx=10, pady=10)
            
            # Add close button
            close_btn = ttk.Button(img_window, text="Close", 
                                   command=img_window.destroy, width=15)
            close_btn.pack(pady=(0, 10))
            
            # Center the window
            img_window.update_idletasks()
            width = img_window.winfo_width()
            height = img_window.winfo_height()
            x = (img_window.winfo_screenwidth() // 2) - (width // 2)
            y = (img_window.winfo_screenheight() // 2) - (height // 2)
            img_window.geometry(f'+{x}+{y}')
            
            # Wait for the window to be closed
            self.root.wait_window(img_window)
            
        except Exception as e:
            messagebox.showerror("Error", f"Could not display image: {str(e)}")
    
    def _create_chord(self):
        """Create the chord with user input."""
        try:
            # Get values
            root = self.root_var.get().strip()
            chord_type = self.type_var.get().strip()
            voicing = self.voicing_var.get().strip()
            bass = self.bass_var.get().strip() if self.is_slash_var.get() else None
            
            # Get fret number
            fret_number = None
            if self.use_custom_fret_var.get():
                try:
                    fret_number = int(self.fret_number_var.get().strip())
                    if fret_number < 1:
                        messagebox.showerror("Error", "Fret number must be 1 or higher.")
                        return
                except ValueError:
                    messagebox.showerror("Error", "Invalid fret number. Please enter a number.")
                    return
            
            # Validate inputs
            if not root or not chord_type or not voicing:
                messagebox.showerror("Error", "Please fill in root, chord type, and voicing.")
                return
            
            # Get fret positions
            frets = []
            for i, entry in enumerate(self.fret_entries):
                try:
                    fret = int(entry.get().strip())
                    if fret < -1 or fret > 24:
                        messagebox.showerror("Error", 
                                           f"Invalid fret for string {i+1}. Use -1 for muted, 0-24 for frets.")
                        return
                    frets.append(fret)
                except ValueError:
                    messagebox.showerror("Error", 
                                       f"Invalid fret for string {i+1}. Please enter a number.")
                    return
            
            # Create chord
            chord = self.factory.create_chord(
                root=root,
                chord_type=chord_type,
                voicing=voicing,
                frets=frets,
                bass=bass,
                fret_number=fret_number
            )
            
            self.result_chord = chord
            
            # Ask about saving
            save = messagebox.askyesno("Save Chord", 
                                      f"Chord created: {chord}\n\nSave chord to file?")
            
            if save:
                fm = FileManager()
                filepath = fm.save_chord_text(chord)
                
                # Ask about image generation
                gen_image = messagebox.askyesno("Generate Image", 
                                               f"Saved to: {filepath}\n\nGenerate chord image?")
                
                if gen_image:
                    generator = ChordImageGenerator()
                    image_path = generator.generate(chord)
                    
                    # Display the chord image in a popup first
                    self._show_chord_image(image_path, str(chord))
                    
                    # Show success message
                    messagebox.showinfo("Success", 
                                      f"Chord created and saved!\n\nText: {filepath}\nImage: {image_path}")
                else:
                    messagebox.showinfo("Success", f"Chord saved to: {filepath}")
            else:
                messagebox.showinfo("Success", f"Chord created: {chord}")
            
            # Close main window
            self.root.destroy()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error creating chord: {str(e)}")
    
    def run(self):
        """Run the UI main loop."""
        self.root.mainloop()
        return self.result_chord


def create_chord_with_ui():
    """Create a chord using the GUI interface."""
    ui = ChordCreatorUI()
    return ui.run()


import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import numpy as np
import pydub
from scipy.signal import butter, lfilter, lfilter_zi
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk

# --- Core Application Class ---
class AudioEditorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Python Audio Editor")
        self.root.geometry("1000x700")

        # Style configuration
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self.style.configure("TButton", padding=6, relief="flat", background="#ccc")
        self.style.configure("TFrame", background="#f0f0f0")
        self.style.configure("TLabelframe", background="#f0f0f0")
        self.style.configure("TLabelframe.Label", background="#f0f0f0")

        # Audio data holders
        self.audio_segment = None
        self.audio_data = None
        self.sample_rate = None
        self.clipboard = None
        self.selection_start = None
        self.selection_end = None

        # UI Setup
        self._setup_menu()
        self._setup_main_frames()
        self._setup_toolbar()
        self._setup_waveform_display()
        self._setup_effects_panel()

        self.root.protocol("WM_DELETE_WINDOW", self._on_closing)

    def _setup_menu(self):
        """Creates the main menu bar."""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Import Audio", command=self.import_audio)
        file_menu.add_command(label="Export Modified Audio", command=self.export_audio)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self._on_closing)
        menubar.add_cascade(label="File", menu=file_menu)

    def _setup_main_frames(self):
        """Sets up the main layout frames."""
        self.top_frame = ttk.Frame(self.root, padding=10)
        self.top_frame.pack(side=tk.TOP, fill=tk.X)

        self.middle_frame = ttk.Frame(self.root, padding=10)
        self.middle_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

    def _setup_toolbar(self):
        """Creates the editing toolbar."""
        toolbar_frame = ttk.LabelFrame(self.top_frame, text="Editing Tools", padding=10)
        toolbar_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)

        ttk.Button(toolbar_frame, text="Cut", command=self.cut_selection).pack(side=tk.LEFT, padx=5)
        ttk.Button(toolbar_frame, text="Copy", command=self.copy_selection).pack(side=tk.LEFT, padx=5)
        ttk.Button(toolbar_frame, text="Paste", command=self.paste_selection).pack(side=tk.LEFT, padx=5)
        ttk.Button(toolbar_frame, text="Delete", command=self.delete_selection).pack(side=tk.LEFT, padx=5)
        ttk.Button(toolbar_frame, text="Split", command=self.split_audio).pack(side=tk.LEFT, padx=5)
        ttk.Button(toolbar_frame, text="Clear Selection", command=self.clear_selection).pack(side=tk.LEFT, padx=5)

    def _setup_waveform_display(self):
        """Creates the waveform plot area."""
        waveform_frame = ttk.LabelFrame(self.middle_frame, text="Waveform View", padding=10)
        waveform_frame.pack(fill=tk.BOTH, expand=True)

        self.fig, self.ax = plt.subplots(figsize=(12, 4))
        self.fig.patch.set_facecolor('#f0f0f0')
        self.ax.set_facecolor('#ffffff')
        self.ax.set_title("Import an audio file to begin")
        
        self.canvas = FigureCanvasTkAgg(self.fig, master=waveform_frame)
        self.canvas_widget = self.canvas.get_tk_widget()
        self.canvas_widget.pack(fill=tk.BOTH, expand=True)
        
        # Add navigation toolbar for zooming and panning
        toolbar = NavigationToolbar2Tk(self.canvas, waveform_frame)
        toolbar.update()
        self.canvas_widget.pack(fill=tk.BOTH, expand=True)

        # Bind mouse events for selection
        self.cid_press = self.canvas.mpl_connect('button_press_event', self.on_press)
        self.cid_release = self.canvas.mpl_connect('button_release_event', self.on_release)

    def _setup_effects_panel(self):
        """Creates the effects panel."""
        effects_frame = ttk.LabelFrame(self.top_frame, text="Audio Effects", padding=10)
        effects_frame.pack(side=tk.RIGHT, fill=tk.X, padx=10)

        ttk.Button(effects_frame, text="6-Band EQ", command=self.open_eq_window).pack(side=tk.LEFT, padx=5)
        ttk.Button(effects_frame, text="Reverb", command=self.open_reverb_window).pack(side=tk.LEFT, padx=5)
        ttk.Button(effects_frame, text="Flanger", command=self.open_flanger_window).pack(side=tk.LEFT, padx=5)

    # --- Audio I/O ---
    def import_audio(self):
        """Opens a file dialog to import an audio file."""
        filepath = filedialog.askopenfilename(
            title="Import Audio File",
            filetypes=(("Audio Files", "*.wav *.mp3 *.ogg"), ("All files", "*.*"))
        )
        if not filepath:
            return

        try:
            self.audio_segment = pydub.AudioSegment.from_file(filepath)
            # Convert to mono for easier processing
            if self.audio_segment.channels > 1:
                 self.audio_segment = self.audio_segment.set_channels(1)

            self.sample_rate = self.audio_segment.frame_rate
            self.audio_data = np.array(self.audio_segment.get_array_of_samples())
            self.update_waveform_plot()
            self.clear_selection()
        except Exception as e:
            messagebox.showerror("Error", f"Could not open file: {e}")

    def export_audio(self):
        """Opens a file dialog to export the modified audio."""
        if self.audio_segment is None:
            messagebox.showwarning("Warning", "No audio loaded to export.")
            return

        filepath = filedialog.asksaveasfilename(
            title="Export Modified Audio",
            defaultextension=".wav",
            filetypes=(("WAV file", "*.wav"), ("MP3 file", "*.mp3"), ("OGG file", "*.ogg"))
        )
        if not filepath:
            return

        try:
            # Recreate AudioSegment from modified numpy data
            modified_segment = pydub.AudioSegment(
                self.audio_data.tobytes(),
                frame_rate=self.sample_rate,
                sample_width=self.audio_segment.sample_width,
                channels=1
            )
            file_format = filepath.split('.')[-1]
            modified_segment.export(filepath, format=file_format)
            messagebox.showinfo("Success", f"Audio exported successfully to {filepath}")
        except Exception as e:
            messagebox.showerror("Error", f"Could not export audio: {e}")

    # --- Waveform Plot and Selection ---
    def update_waveform_plot(self):
        """Redraws the waveform plot with current audio data."""
        self.ax.clear()
        if self.audio_data is not None:
            time = np.linspace(0., len(self.audio_data) / self.sample_rate, num=len(self.audio_data))
            self.ax.plot(time, self.audio_data, color='b')
            self.ax.set_xlabel("Time (s)")
            self.ax.set_ylabel("Amplitude")
            self.ax.set_title("Audio Waveform")
            self.ax.grid(True)
        else:
            self.ax.set_title("Import an audio file to begin")

        self.canvas.draw()

    def on_press(self, event):
        """Handles mouse press for selection start."""
        if event.inaxes != self.ax: return
        self.selection_start = event.xdata
        self.selection_span = self.ax.axvspan(self.selection_start, self.selection_start, color='red', alpha=0.3)
        self.canvas.draw()

    def on_release(self, event):
        """Handles mouse release for selection end."""
        if event.inaxes != self.ax or self.selection_start is None: return
        self.selection_end = event.xdata
        
        # Ensure start is before end
        if self.selection_start > self.selection_end:
            self.selection_start, self.selection_end = self.selection_end, self.selection_start
        
        # Redraw the final selection
        self.selection_span.remove()
        self.selection_span = self.ax.axvspan(self.selection_start, self.selection_end, color='red', alpha=0.3)
        self.canvas.draw()
        print(f"Selected from {self.selection_start:.2f}s to {self.selection_end:.2f}s")
    
    def clear_selection(self):
        """Clears the current selection."""
        self.selection_start = None
        self.selection_end = None
        if hasattr(self, 'selection_span') and self.selection_span in self.ax.patches:
            self.selection_span.remove()
        self.canvas.draw()


    def _get_selection_indices(self):
        """Converts time selection to array indices."""
        if self.selection_start is None or self.selection_end is None or self.audio_data is None:
            return None, None
        
        start_index = int(self.selection_start * self.sample_rate)
        end_index = int(self.selection_end * self.sample_rate)
        return max(0, start_index), min(len(self.audio_data), end_index)

    # --- Editing Operations ---
    def cut_selection(self):
        start_idx, end_idx = self._get_selection_indices()
        if start_idx is None:
            messagebox.showwarning("Warning", "No selection to cut.")
            return
        
        self.clipboard = self.audio_data[start_idx:end_idx].copy()
        self.audio_data = np.concatenate((self.audio_data[:start_idx], self.audio_data[end_idx:]))
        self.update_waveform_plot()
        self.clear_selection()

    def copy_selection(self):
        start_idx, end_idx = self._get_selection_indices()
        if start_idx is None:
            messagebox.showwarning("Warning", "No selection to copy.")
            return
        
        self.clipboard = self.audio_data[start_idx:end_idx].copy()
        messagebox.showinfo("Info", "Selection copied to clipboard.")

    def paste_selection(self):
        if self.clipboard is None:
            messagebox.showwarning("Warning", "Clipboard is empty.")
            return
        
        # Paste at the beginning of the selection, or at the start if no selection
        paste_idx = 0
        if self.selection_start is not None:
             paste_idx = int(self.selection_start * self.sample_rate)

        self.audio_data = np.concatenate((self.audio_data[:paste_idx], self.clipboard, self.audio_data[paste_idx:]))
        self.update_waveform_plot()

    def delete_selection(self):
        start_idx, end_idx = self._get_selection_indices()
        if start_idx is None:
            messagebox.showwarning("Warning", "No selection to delete.")
            return
        
        self.audio_data = np.concatenate((self.audio_data[:start_idx], self.audio_data[end_idx:]))
        self.update_waveform_plot()
        self.clear_selection()
    
    def split_audio(self):
        if self.selection_start is None:
            messagebox.showwarning("Warning", "Make a selection to define the split point (split will occur at the start of the selection).")
            return
            
        split_idx = int(self.selection_start * self.sample_rate)
        part1 = self.audio_data[:split_idx]
        part2 = self.audio_data[split_idx:]
        
        # For simplicity, we'll just keep the first part and discard the second in this UI
        # A real DAW would create a new clip/track
        if messagebox.askyesno("Split", f"This will split the audio at {self.selection_start:.2f}s and keep the first part. Proceed?"):
            self.audio_data = part1
            self.update_waveform_plot()
            self.clear_selection()


    # --- Effects Windows and Application ---
    def _apply_effect(self, effect_func, *args):
        """Generic function to apply an effect to a selection or the whole track."""
        start_idx, end_idx = self._get_selection_indices()
        
        if start_idx is not None: # Apply to selection
            target_data = self.audio_data[start_idx:end_idx]
            processed_data = effect_func(target_data, *args)
            self.audio_data[start_idx:end_idx] = processed_data
        else: # Apply to whole track
            self.audio_data = effect_func(self.audio_data, *args)
            
        self.update_waveform_plot()

    def open_eq_window(self):
        if self.audio_data is None:
            messagebox.showwarning("Warning", "Load audio before applying effects.")
            return
        EQWindow(self, self.apply_eq_effect)

    def open_reverb_window(self):
        if self.audio_data is None:
            messagebox.showwarning("Warning", "Load audio before applying effects.")
            return
        ReverbWindow(self, self.apply_reverb_effect)

    def open_flanger_window(self):
        if self.audio_data is None:
            messagebox.showwarning("Warning", "Load audio before applying effects.")
            return
        FlangerWindow(self, self.apply_flanger_effect)
    
    # --- Effect Processing Functions ---
    def apply_eq_effect(self, data, gains):
        """Applies a 6-band EQ. `gains` is a list of 6 gain values in dB."""
        bands = [100, 300, 800, 2000, 5000, 10000] # Center frequencies
        q_factors = [0.7, 1.0, 1.0, 1.5, 1.5, 2.0]
        
        processed_data = data.astype(np.float32)

        # Low-shelf filter for the first band
        b, a = self._peaking_eq(bands[0], q_factors[0], gains[0], self.sample_rate, filter_type='low_shelf')
        processed_data = lfilter(b, a, processed_data)

        # Peaking filters for the middle bands
        for i in range(1, 5):
            b, a = self._peaking_eq(bands[i], q_factors[i], gains[i], self.sample_rate)
            processed_data = lfilter(b, a, processed_data)
        
        # High-shelf filter for the last band
        b, a = self._peaking_eq(bands[5], q_factors[5], gains[5], self.sample_rate, filter_type='high_shelf')
        processed_data = lfilter(b, a, processed_data)
        
        return processed_data.astype(data.dtype)

    def _peaking_eq(self, f0, Q, db_gain, fs, filter_type='peaking'):
        """Helper to create EQ filter coefficients."""
        A = 10**(db_gain / 40.0)
        w0 = 2 * np.pi * f0 / fs
        alpha = np.sin(w0) / (2 * Q)
        
        if filter_type == 'peaking':
            b0 = 1 + alpha * A
            b1 = -2 * np.cos(w0)
            b2 = 1 - alpha * A
            a0 = 1 + alpha / A
            a1 = -2 * np.cos(w0)
            a2 = 1 - alpha / A
        elif filter_type == 'low_shelf':
            b0 = A * ((A + 1) - (A - 1) * np.cos(w0) + 2 * np.sqrt(A) * alpha)
            b1 = 2 * A * ((A - 1) - (A + 1) * np.cos(w0))
            b2 = A * ((A + 1) - (A - 1) * np.cos(w0) - 2 * np.sqrt(A) * alpha)
            a0 = (A + 1) + (A - 1) * np.cos(w0) + 2 * np.sqrt(A) * alpha
            a1 = -2 * ((A - 1) + (A + 1) * np.cos(w0))
            a2 = (A + 1) + (A - 1) * np.cos(w0) - 2 * np.sqrt(A) * alpha
        elif filter_type == 'high_shelf':
            b0 = A * ((A + 1) + (A - 1) * np.cos(w0) + 2 * np.sqrt(A) * alpha)
            b1 = -2 * A * ((A - 1) + (A + 1) * np.cos(w0))
            b2 = A * ((A + 1) + (A - 1) * np.cos(w0) - 2 * np.sqrt(A) * alpha)
            a0 = (A + 1) - (A - 1) * np.cos(w0) + 2 * np.sqrt(A) * alpha
            a1 = 2 * ((A - 1) - (A + 1) * np.cos(w0))
            a2 = (A + 1) - (A - 1) * np.cos(w0) - 2 * np.sqrt(A) * alpha
        else:
            raise ValueError("Unknown filter type")
            
        return np.array([b0, b1, b2]) / a0, np.array([a0, a1, a2]) / a0


    def apply_reverb_effect(self, data, decay, wet_dry_mix, room_size):
        """Applies a simple reverb effect."""
        # Simple reverb using multiple feedback comb filters and all-pass filters
        # This is a highly simplified model (Gardner Reverb)
        data_float = data.astype(np.float32)
        
        # Delay lengths based on room size (primes to avoid resonance)
        delay_lengths = [int(d * room_size * self.sample_rate) for d in [0.0297, 0.0371, 0.0411, 0.0437]]
        buffers = [np.zeros(d) for d in delay_lengths]
        buffer_ptrs = [0] * 4
        
        output = np.zeros_like(data_float)
        
        for i in range(len(data_float)):
            s_in = data_float[i]
            s_out = 0
            for j in range(4):
                s_old = buffers[j][buffer_ptrs[j]]
                buffers[j][buffer_ptrs[j]] = s_in + s_old * decay
                s_out += s_old
                buffer_ptrs[j] = (buffer_ptrs[j] + 1) % len(buffers[j])
            
            output[i] = s_out / 4

        mixed = (1 - wet_dry_mix) * data_float + wet_dry_mix * output
        # Prevent clipping
        mixed = np.clip(mixed, np.iinfo(data.dtype).min, np.iinfo(data.dtype).max)
        return mixed.astype(data.dtype)

    def apply_flanger_effect(self, data, rate, depth, feedback, wet_dry_mix):
        """Applies a flanger effect."""
        data_float = data.astype(np.float32)
        max_delay_samples = int(self.sample_rate * depth / 1000.0) # depth in ms
        delay_buffer = np.zeros(max_delay_samples + 1)
        output = np.zeros_like(data_float)
        
        lfo = (np.sin(2 * np.pi * rate * np.arange(len(data_float)) / self.sample_rate) + 1) / 2
        last_out = 0

        for i in range(len(data_float)):
            delay_samples = max_delay_samples * lfo[i]
            int_delay = int(delay_samples)
            frac_delay = delay_samples - int_delay
            
            # Linear interpolation for fractional delay
            delayed_sample = (1 - frac_delay) * delay_buffer[int_delay] + frac_delay * delay_buffer[int_delay + 1]
            
            output[i] = data_float[i] + delayed_sample * wet_dry_mix
            delay_buffer = np.roll(delay_buffer, 1)
            delay_buffer[0] = data_float[i] + last_out * feedback
            last_out = delayed_sample
        
        # Prevent clipping
        output = np.clip(output, np.iinfo(data.dtype).min, np.iinfo(data.dtype).max)
        return output.astype(data.dtype)


    def _on_closing(self):
        """Handles the window closing event."""
        if messagebox.askokcancel("Quit", "Do you want to quit? Unsaved changes will be lost."):
            self.root.destroy()

# --- Effects Windows ---

class EQWindow(tk.Toplevel):
    def __init__(self, parent, callback):
        super().__init__(parent.root)
        self.title("6-Band Equalizer")
        self.transient(parent.root)
        self.parent = parent
        self.callback = callback
        
        self.gains = [tk.DoubleVar(value=0) for _ in range(6)]
        bands = ["100Hz", "300Hz", "800Hz", "2kHz", "5kHz", "10kHz"]

        main_frame = ttk.Frame(self, padding=20)
        main_frame.pack(expand=True, fill=tk.BOTH)

        for i in range(6):
            frame = ttk.Frame(main_frame)
            frame.pack(side=tk.LEFT, padx=10, fill=tk.Y)
            ttk.Label(frame, text=bands[i]).pack()
            scale = ttk.Scale(frame, from_=12, to=-12, orient=tk.VERTICAL, variable=self.gains[i], length=200)
            scale.pack(pady=5)
            ttk.Label(frame, textvariable=self.gains[i]).pack()
        
        btn_frame = ttk.Frame(self, padding=10)
        btn_frame.pack(fill=tk.X)
        ttk.Button(btn_frame, text="Apply", command=self.apply).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="Cancel", command=self.destroy).pack(side=tk.RIGHT)

    def apply(self):
        gain_values = [var.get() for var in self.gains]
        self.parent._apply_effect(self.callback, gain_values)
        self.destroy()

class ReverbWindow(tk.Toplevel):
    def __init__(self, parent, callback):
        super().__init__(parent.root)
        self.title("Reverb")
        self.transient(parent.root)
        self.parent = parent
        self.callback = callback
        
        self.decay = tk.DoubleVar(value=0.5)
        self.wet_dry = tk.DoubleVar(value=0.3)
        self.room_size = tk.DoubleVar(value=0.7)

        # Presets
        presets = {
            "Small Room": (0.4, 0.2, 0.5),
            "Hall": (0.8, 0.4, 0.9),
            "Cavern": (0.95, 0.6, 1.0)
        }

        def apply_preset(event):
            preset_name = preset_combo.get()
            d, wd, rs = presets[preset_name]
            self.decay.set(d)
            self.wet_dry.set(wd)
            self.room_size.set(rs)

        main_frame = ttk.Frame(self, padding=20)
        main_frame.pack(expand=True, fill=tk.BOTH)

        preset_combo = ttk.Combobox(main_frame, values=list(presets.keys()))
        preset_combo.pack(pady=10)
        preset_combo.set("Select a Preset")
        preset_combo.bind("<<ComboboxSelected>>", apply_preset)
        
        self._create_knob(main_frame, "Decay (0-1)", self.decay, 0, 1)
        self._create_knob(main_frame, "Wet/Dry Mix (0-1)", self.wet_dry, 0, 1)
        self._create_knob(main_frame, "Room Size (0-1)", self.room_size, 0, 1)

        btn_frame = ttk.Frame(self, padding=10)
        btn_frame.pack(fill=tk.X, side=tk.BOTTOM)
        ttk.Button(btn_frame, text="Apply", command=self.apply).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="Cancel", command=self.destroy).pack(side=tk.RIGHT)
    
    def _create_knob(self, parent, label_text, var, from_, to_):
        frame = ttk.Frame(parent)
        frame.pack(pady=5, fill=tk.X)
        ttk.Label(frame, text=label_text).pack(side=tk.LEFT)
        ttk.Scale(frame, from_=from_, to=to_, variable=var, orient=tk.HORIZONTAL).pack(side=tk.RIGHT, expand=True, fill=tk.X)

    def apply(self):
        self.parent._apply_effect(self.callback, self.decay.get(), self.wet_dry.get(), self.room_size.get())
        self.destroy()

class FlangerWindow(tk.Toplevel):
    def __init__(self, parent, callback):
        super().__init__(parent.root)
        self.title("Flanger")
        self.transient(parent.root)
        self.parent = parent
        self.callback = callback

        self.rate = tk.DoubleVar(value=0.5)      # LFO Rate in Hz
        self.depth = tk.DoubleVar(value=3.0)     # Depth in ms
        self.feedback = tk.DoubleVar(value=0.5)  # Feedback (0-1)
        self.wet_dry = tk.DoubleVar(value=0.5)   # Wet/Dry Mix (0-1)

        main_frame = ttk.Frame(self, padding=20)
        main_frame.pack(expand=True, fill=tk.BOTH)

        self._create_knob(main_frame, "Rate (Hz)", self.rate, 0.1, 10)
        self._create_knob(main_frame, "Depth (ms)", self.depth, 1, 10)
        self._create_knob(main_frame, "Feedback", self.feedback, 0, 0.95) # Avoid >1 for stability
        self._create_knob(main_frame, "Wet/Dry Mix", self.wet_dry, 0, 1)

        btn_frame = ttk.Frame(self, padding=10)
        btn_frame.pack(fill=tk.X, side=tk.BOTTOM)
        ttk.Button(btn_frame, text="Apply", command=self.apply).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="Cancel", command=self.destroy).pack(side=tk.RIGHT)

    def _create_knob(self, parent, label_text, var, from_, to_):
        frame = ttk.Frame(parent)
        frame.pack(pady=5, fill=tk.X)
        ttk.Label(frame, text=label_text).pack(side=tk.LEFT, padx=5)
        ttk.Scale(frame, from_=from_, to=to_, variable=var, orient=tk.HORIZONTAL).pack(side=tk.RIGHT, expand=True, fill=tk.X, padx=5)

    def apply(self):
        self.parent._apply_effect(self.callback, self.rate.get(), self.depth.get(), self.feedback.get(), self.wet_dry.get())
        self.destroy()

# --- Main Execution ---
if __name__ == "__main__":
    root = tk.Tk()
    app = AudioEditorApp(root)
    root.mainloop()
